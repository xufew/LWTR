"""Load the anonymized panel records, checking the release digest and public identifiers."""
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
ARCHIVES = {"six": (42, 6), "heldout": (52, 11), "contrast": (48, 24)}
EDITORS = ("Qwen", "GLM")
JUDGES = ("direct", "structured")
PYTHON = [sys.executable, "-I", "-S", "-B"]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def load(panel, extension=None):
    base = extension if panel == "prospective" else ROOT
    check((extension is not None) == (panel == "prospective"), "only prospective requires --extension")
    name = f"data/{panel}.jsonl"
    content = (base / name).read_bytes()
    check(sha256(content).hexdigest() == read(base / "MANIFEST.json")[name], f"{panel} digest mismatch")
    rows = [json.loads(s) for s in content.splitlines()]
    if panel == "prospective":
        size, events = len(rows), len(rows) // 2
        check(0 < size <= 60 and size % 2 == 0, "expected one to thirty pairs")
        events_seen = {}
        for row in rows:
            row.setdefault("uid", row["id"])
            event, editor, arm = row["event"], row["editor"], row["arm"]
            check(isinstance(event, str) and event and row["source"] == event and editor in EDITORS
                  and type(row["replicate"]) is int and row["replicate"] > 0, "invalid prospective assignment")
            events_seen.setdefault((event, editor, row["replicate"]), set()).add(arm)
            for method in ("reference", *JUDGES):
                grades = row[method]
                if method != "reference" and grades is None:
                    continue
                check(isinstance(grades, dict) and all(grades.get(k) in ("pass", "fail", "unknown")
                                                       for k in ("repair", "joint")), "invalid stored grade")
        check(len(events_seen) == events and all(a == {"LOCAL", "DOCUMENT"} for a in events_seen.values()),
              "prospective pairing mismatch")
    else:
        size, events = ARCHIVES[panel]
    check(len(rows) == len({r["id"] for r in rows}) == len({r["uid"] for r in rows}) == size
          and len({r["source"] for r in rows}) == events, f"{panel} roster mismatch")
    for r in rows:
        check(r["id"] == digest([panel, r["packet"]])[:24], "input digest mismatch")
        check(set(r["packet"]) == {"original", "candidate", "obligation", "evidence"}, "unexpected input field")
    return sorted(rows, key=lambda r: r["id"])
