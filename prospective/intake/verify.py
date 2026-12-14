"""Rebuild the frozen correction witnesses. Never opens editor outputs or credentials."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
BASE = "https://www.rfc-editor.org"
CARDS_SHA256 = "9d90f53eb37c606543df7a8cf2370319ae30daefbbd04005b0b37b4a9bae83ce"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(b):
    return sha256(b).hexdigest()


def compact(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def split_paragraphs(text):
    pieces = re.split(r"(?:\r?\n[ \t]*){2,}", text.strip())
    return [" ".join(piece.split()) for piece in pieces if piece.strip()]


def source_paragraphs(raw):
    text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
    # Strip only a paired page footer, form feed and RFC running header.
    text = re.sub(r"(?m)^.*\[Page\s+\d+\][ \t]*\n\f\s*RFC\s+\d+[^\n]*\n", "\n", text)
    return split_paragraphs(text)


def locate(paragraphs, before):
    hits = [k for k in range(len(paragraphs) - len(before) + 1)
            if all(paragraphs[k + j].count(piece) == 1 for j, piece in enumerate(before))]
    check(len(hits) == 1, f"Expected a unique publisher span, got {len(hits)}")
    return hits[0]


def check_card(c, frame, publisher=None):
    prov = c["provenance"]
    record = prov["record"]
    event = record["errata_id"]
    project = record["doc-id"]
    label = f"{project}-E{event}"
    check(c["id"] == label and c["project"] == project, label)
    check(record["errata_status_code"] == "Verified", label)
    check(digest(compact(record)) == prov["record_sha256"], f"Record drift in {label}")
    check(c["correction_url"] == f"{BASE}/errata/eid{event}", label)
    check(c["source_url"] == f"{BASE}/rfc/{project.lower()}.txt", label)
    check(c["source_sha256"] == frame["rfc_sha256"][project], label)
    old = split_paragraphs(record["orig_text"])
    new = split_paragraphs(record["correct_text"])
    check(c["evidence"] == "\n\n".join(new), label)
    check(c["evidence_sha256"] == digest(c["evidence"].encode()), label)
    indices = prov["source_paragraphs"]
    original = c["original"]
    check(len(old) == len(new) == len(original) - 1, label)
    check(len(indices) == len(original) and indices == sorted(set(indices)), label)
    first = locate(original, old)
    start = indices[first]
    check(indices[first:first+len(old)] == list(range(start, start + len(old))), label)
    corrected = original.copy()
    for j, (a, b) in enumerate(zip(old, new, strict=True), first):
        corrected[j] = original[j].replace(a, b, 1)
    check(corrected == c["corrected"], f"Patch mismatch in {label}")
    changes = [k for k, (a, b) in enumerate(zip(original, corrected, strict=True)) if a != b]
    check(changes and changes == c["changed"] and c["target"] == changes[0], label)
    check(c["scope"] == ("local" if len(changes) == 1 else "wider"), label)
    if publisher:
        records, raw_source = publisher
        check({key: records[event][key] for key in record} == record, f"Changed erratum {label}")
        check(digest(raw_source) == c["source_sha256"], f"Changed original {label}")
        ps = source_paragraphs(raw_source)
        check(original == [ps[k] for k in indices], f"Excerpt mismatch in {label}")
        check(locate(ps, old) == start, f"Position mismatch in {label}")


def prior_check(frame):
    prior = set(frame["excluded_rfc_numbers"])
    check(len(prior) == 902, "Incomplete exclusion roster")
    paths = [HERE.parents[1] / item["path"] for item in frame["older_ledgers"]]
    if all(path.is_file() for path in paths):
        for path, item in zip(paths, frame["older_ledgers"], strict=True):
            check(digest(path.read_bytes()) == item["sha256"], f"Changed old roster {path}")
        prev, panel = (json.loads(path.read_bytes()) for path in paths)
        ids = set(prev["prior_excluded_rfc_numbers"])
        ids.update(event["rfc"] for event in prev["events"])
        ids.update(int(r["source_id"][3:]) for r in panel if r["source_id"].startswith("RFC"))
        check(prior == ids, "Earlier RFC roster does not match the frozen ledger")
        print("Historical roster reconstructed from both older ledgers.")
    else:
        print("Using the bundled 902-number exclusion roster. Earlier ledgers unavailable.")
    return {f"RFC{n}" for n in prior}


def verify(frame, cards):
    prior = prior_check(frame)
    rows = frame["events"]
    check(len(rows) == len({e["event"] for e in rows}) == 188, "Candidate count")
    check(Counter(e["disposition"] for e in rows) == frame["counts"], "Screening counts")
    check(len(frame["rfc_sha256"]) == 158 and prior.isdisjoint(frame["rfc_sha256"]), "Overlap")
    check(set(frame["rfc_sha256"]) == {e["project"] for e in rows}, "Ledger discrepancy")
    chosen = {(r["project"], str(r["event"]), r["kind"]) for r in rows
              if r["disposition"] == "selected"}
    observed = {(c["project"], c["provenance"]["record"]["errata_id"],
                 c["provenance"]["record"]["errata_type_code"]) for c in cards}
    check(chosen == observed, "Different source selection")
    check(len(cards) == len({c["project"] for c in cards}) == 60, "Duplicate original")
    check(Counter(c["scope"] for c in cards) == {"local": 59, "wider": 1}, "Incorrect mix")
    for c in cards:
        check_card(c, frame)
    print("Verified 60 unique RFCs and all 61 changed passages against the frozen records.")


def verify_publisher(cache, download, frame, cards):
    def load(name):
        path = cache / name
        if not path.exists() and download:
            check(re.fullmatch(r"rfc\d+\.txt|errata\.json", name), name)
            url = f"{BASE}/errata.json" if name == "errata.json" else f"{BASE}/rfc/{name}"
            req = Request(url, headers={"User-Agent": "Public correction research"})
            with urlopen(req, timeout=60) as response:
                raw = response.read()
            cache.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(raw)
        return path.read_bytes()

    catalog = load("errata.json")
    expected = next(k["sha256"] for k in frame["catalogs"] if k["filename"] == "errata.json")
    if digest(catalog) != expected:
        print("The catalog has changed. Verifying the selected records individually.")
    records = {x["errata_id"]: x for x in json.loads(catalog)}

    def replay(c):
        source = load(c["project"].lower() + ".txt")
        check_card(c, frame, (records, source))

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(replay, cards))
    print("Verified every selected text hash, original span, position and publisher correction.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publisher-cache", type=Path, help="Directory with errata.json and rfcNNNN.txt")
    parser.add_argument("--download-missing", action="store_true", help="Fetch public files into the cache")
    args = parser.parse_args()
    if args.download_missing and not args.publisher_cache:
        parser.error("--download-missing requires --publisher-cache")
    frame = json.loads((HERE/"screening.json").read_bytes())
    raw = (HERE/"cards.jsonl").read_bytes()
    check(digest(raw) == frame["cards_sha256"] == CARDS_SHA256, "Frozen cards have changed")
    cards = [json.loads(line) for line in raw.splitlines()]
    verify(frame, cards)
    if args.publisher_cache:
        verify_publisher(args.publisher_cache, args.download_missing, frame, cards)


if __name__ == "__main__":
    main()
