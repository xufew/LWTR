"""Rebuild nearby RFC prose from the frozen intake and event column only.

Use --publisher-cache DIR for offline replay with rfcNNNN.txt files. Otherwise
download from RFC Editor. All indices are zero-based in intake.source_paragraphs.
Each direction is searched independently up to six positions, counting skipped
positions. A missing side stays absent, with no replacement from the other side.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path
import re
import runpy
from urllib.request import Request, urlopen


HERE = Path(__file__).resolve().parent
INTAKE = HERE.parent / "prospective_audit_v1" / "intake"
verify = runpy.run_path(str(INTAKE / "verify.py"))
check = verify["check"]
digest = verify["digest"]
source_paragraphs = verify["source_paragraphs"]


def is_prose(text):
    """8–175 tokens, >=60% with a letter pair, a function word and no table markers."""
    words = text.split()
    return (
        8 <= len(words) <= 175
        and 5 * sum(bool(re.search(r"[a-zA-Z]{2}", word)) for word in words) >= 3 * len(words)
        and re.search(r"\b(a|an|the|and|or|in|of|to|for|on|by|with|is|are|be|that|if)\b", text, re.I)
        and not re.search(r"\||-{4}|\.{4}", text)
    )


def select(paragraphs, target, excluded):
    indices = []
    for step in (-1, 1):
        for distance in range(1, 7):
            i = target + step * distance
            if not 0 <= i < len(paragraphs):
                break
            if i not in excluded and is_prose(paragraphs[i]):
                indices.append(i)
                break
    return indices


def build(card, cache):
    event = card["id"]
    filename = event.split("-")[0].lower() + ".txt"
    url = card["source_url"]
    check(re.fullmatch(r"rfc\d+\.txt", filename) and
          url == f"https://www.rfc-editor.org/rfc/{filename}", event)
    if cache:
        raw = (cache / filename).read_bytes()
    else:
        with urlopen(Request(url, headers={"User-Agent": "Public correction research"}), timeout=60) as f:
            raw = f.read()
    check(digest(raw) == card["source_sha256"], f"Publisher bytes changed for {event}")
    paragraphs = source_paragraphs(raw)
    excluded = card["provenance"]["source_paragraphs"]
    check(len(set(excluded)) == len(excluded) == 2 and
          [paragraphs[i] for i in excluded] == card["original"], f"Excerpt mismatch for {event}")
    target = excluded[card["target"]]
    indices = select(paragraphs, target, excluded)
    return {
        "extra": [paragraphs[i] for i in indices],
        "indices": indices,
        "source_url": url,
        "source_sha256": digest(raw),
        "target_index": target,
        "excerpt_indices": excluded,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publisher-cache", type=Path, help="Read RFC text files offline")
    parser.add_argument("--check", action="store_true", help="Verify context.json without rewriting it")
    args = parser.parse_args()
    with (HERE / "rfc47_pairs.csv").open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        col = next(rows).index("event")
        events = sorted({row[col] for row in rows})
    raw = (INTAKE / "cards.jsonl").read_bytes()
    check(digest(raw) == verify["CARDS_SHA256"], "Frozen intake has changed")
    cards = {c["id"]: c for c in map(json.loads, raw.splitlines()) if c["id"] in events}
    check(len(events) == len(cards) == 24, "Expected 24 intake events")
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = dict(zip(events, pool.map(lambda e: build(cards[e], args.publisher_cache), events), strict=True))
    path = HERE / "context.json"
    content = (json.dumps(records, indent=2, ensure_ascii=False) + "\n").encode()
    if args.check:
        check(content == path.read_bytes(), "Context differs from publisher replay")
    else:
        path.write_bytes(content)
    print(f"Verified {len(records)} originals, {sum(len(r['extra']) for r in records.values())} added paragraphs.")
    for event, record in records.items():
        if len(record["extra"]) < 2:
            print(event, "target", record["target_index"], "included", record["indices"])


if __name__ == "__main__":
    main()
