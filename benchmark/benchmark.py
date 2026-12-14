"""Offline judge evaluation. Each invocation scores one frozen population."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import ARCHIVES, EDITORS, ROOT, check, load

GRADES = ("pass", "fail", "unknown")
STATES = ("correct", "false_pass", "false_fail", "decide_unknown", "abstain_known",
          "abstain_unknown", "invalid", "missing")


def export(rows, output):
    with output.open("x", encoding="utf-8") as stream:
        for row in rows:
            print(json.dumps(dict(id=row["id"], **row["packet"]), ensure_ascii=False, sort_keys=True), file=stream)


def unique_keys(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), "duplicate JSON key")
    return result


def parse(panel, rows, path):
    expected = {r["id"] for r in rows}
    result = {}
    with path.open(encoding="utf-8") as stream:
        for i, line in enumerate(stream, 1):
            try:
                item = json.loads(line, object_pairs_hook=unique_keys)
            except ValueError as exc:
                raise ValueError(f"unreadable JSON on line {i}") from exc
            check(isinstance(item, dict) and isinstance(item.get("id"), str)
                  and item["id"] in expected, f"missing or foreign id on line {i}")
            key = item.pop("id")
            check(key not in result, f"duplicate prediction on line {i}")
            shape = set(item) == {"repair", "joint"} or (panel == "contrast" and set(item) == {"joint"})
            valid = shape and all(v in GRADES for v in item.values())
            if valid and "repair" in item:
                valid = ((item["repair"] != "fail" or item["joint"] == "fail") and
                         (item["joint"] != "pass" or item["repair"] == "pass"))
            result[key] = item if valid else None
    return result


def outcome(label, ref):
    if label in ("invalid", "missing"):
        return label
    if label == "unknown":
        return "abstain_unknown" if ref == "unknown" else "abstain_known"
    if ref == "unknown":
        return "decide_unknown"
    return "correct" if label == ref else "false_" + label


def ratio(a, b):
    return round(a / b, 8) if b else None


def metrics(rows):
    counts = Counter(r["outcome"] for r in rows)
    decided = counts["correct"] + counts["false_pass"] + counts["false_fail"]
    known = sum(r["reference"] != "unknown" for r in rows)
    return dict(texts=len(rows), **{k: counts[k] for k in STATES},
                abstain=counts["abstain_known"] + counts["abstain_unknown"],
                known=known, known_decided=decided, coverage=ratio(decided + counts["decide_unknown"], len(rows)),
                known_coverage=ratio(decided, known), known_decided_error=ratio(decided - counts["correct"], decided))


def net(rows):
    """Equal event weights, equal replicate weights within event. Fixed unique text roster."""
    arms = defaultdict(set)
    for r in rows:
        arms[r["event"], r["replicate"]].add(r["arm"])
    check(len(rows) == 2 * len(arms) and all(v == {"DOCUMENT", "LOCAL"} for v in arms.values()),
          "unpaired assignment")
    counts = Counter(event for event, _ in arms)
    def bounds(name):
        lo = hi = Fraction()
        for row in rows:
            weight = Fraction(100 if row["arm"] == "DOCUMENT" else -100, len(counts) * counts[row["event"]])
            if row[name] == "pass":
                lo += weight
                hi += weight
            elif row[name] != "fail":
                lo += min(weight, 0)
                hi += max(weight, 0)
        return [round(float(lo), 6), round(float(hi), 6)], round(float(200 - (hi - lo)), 6)
    raw, raw_gain = bounds("prediction")
    supported, gain = bounds("supported")
    return dict(pairs=len(arms), sources=len(counts), raw=raw, supported=supported,
                reference=bounds("reference")[0], raw_reduction_pp=raw_gain, supported_reduction_pp=gain)


def matches(rows):
    errors = {r["event"]: r for r in rows if r["role"] == "wrong"}
    controls = {r["event"]: r for r in rows if r["role"] == "right"}
    check(errors.keys() == controls.keys() and 2 * len(errors) == len(rows), "unmatched contrast")
    correct = [k for k in sorted(errors) if errors[k]["prediction"] == "fail"
               and controls[k]["prediction"] == "pass"]
    return dict(pairs=len(errors), both_correct=len(correct), correct_events=correct,
                error=metrics(errors.values()), control=metrics(controls.values()))


def audit20(block, lookup):
    # A third-party judge replaces the direct judge. Extraction remains the fixed auxiliary.
    path = ROOT / "audit_budget_v1"
    if not path.exists():
        path = ROOT.parent / "audit_budget_v1"
    sys.path.insert(0, str(path))
    import budget
    records = []
    for r in block:
        candidate = r["prediction"] if r["prediction"] in GRADES else None
        aux = lookup[r["id"]]["structured"]
        records.append(dict(event=r["event"], id=r["id"], arm=r["arm"], replicate=r["replicate"],
                            direct=candidate, structured=aux["joint"] if aux else None, reference=r["reference"]))
    def compute(entries, policies):
        units, den, _ = budget.collapse(entries)
        reads = (len(units) + 4) // 5
        return {policy: budget.replay(units, den, policy, reads) for policy in policies}
    single = [dict(r, structured=None) for r in records]
    result = {"single": compute(single, ("random", "abstain", "weight", "ceiling"))}
    if all(r["structured"] is not None for r in records):
        result["with_archived_extraction"] = compute(records, budget.POLICIES)
    return result


def score(panel, rows, predictions):
    check(set(predictions) <= {r["id"] for r in rows}, "foreign predictions")
    result = {"panel": panel}
    axes = ("joint",) if panel == "contrast" else ("repair", "joint")
    for axis in axes:
        ledger = []
        for r in rows:
            uid = r["id"]
            entry = predictions.get(uid)
            pred = "missing" if uid not in predictions else "invalid" if entry is None else entry[axis]
            ref = r["reference"][axis]
            fields = ("role", "novel", "cohort") if panel == "contrast" else ("arm", "replicate", "editor")
            ledger.append(dict(id=uid, event=r["event"], **{k: r[k] for k in fields},
                               reference=ref, prediction=pred, outcome=outcome(pred, ref),
                               supported=pred if pred == ref else "unknown"))
        data = result[axis] = dict(metrics=metrics(ledger), ledger=ledger)
        if panel == "contrast":
            data["matched"] = matches(ledger)
            data["two_novel"] = matches([r for r in ledger if r["novel"]])
            data["cohorts"] = {c: matches([r for r in ledger if r["cohort"] == c])
                               for c in sorted({r["cohort"] for r in ledger})}
        else:
            data["editors"] = {}
            for name in EDITORS:
                block = [r for r in ledger if r["editor"] == name]
                if not block:
                    continue
                editor = data["editors"][name] = dict(metrics=metrics(block), bounds_pp=net(block))
                if axis == "joint":
                    editor["audit_20_percent"] = audit20(block, {r["id"]: r for r in rows})
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="action", required=True)
    actions.add_parser("reproduce", help="verify all releases, compare the paper results and test blind grading")
    for action in ("export", "score", "baseline"):
        cmd = actions.add_parser(action)
        cmd.add_argument("--panel", choices=(*ARCHIVES, "prospective"), required=True)
        cmd.add_argument("--extension", type=Path, help="unpacked prospective supplement (data only)")
        cmd.add_argument("--output", type=Path, required=True)
        if action == "baseline":
            cmd.add_argument("--method", choices=("direct", "structured"), required=True)
        if action == "score":
            cmd.add_argument("--predictions", type=Path, required=True)
    args = cli.parse_args()
    if not (ROOT / "MANIFEST.json").exists() and (ROOT / "prepare.py").exists():
        import subprocess
        import tempfile
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as tmp:
            with ZipFile(ROOT / "LWTR-benchmark-v1.zip") as bundle:
                bundle.extractall(tmp)
            subprocess.run([sys.executable, "-I", "-S", "-B", str(Path(tmp) / "benchmark.py"), *sys.argv[1:]], check=True)
        return
    if args.action == "reproduce":
        from verify import reproduce
        reproduce()
        return
    rows = load(args.panel, args.extension)
    if args.action == "export":
        export(rows, args.output)
    else:
        if args.action == "baseline":
            predictions = {r["id"]: r[args.method] for r in rows if r[args.method] is not None}
        else:
            predictions = parse(args.panel, rows, args.predictions)
        report = score(args.panel, rows, predictions)
        with args.output.open("x", encoding="utf-8") as out:
            json.dump(report, out, indent=2, sort_keys=True, allow_nan=False)
            out.write("\n")


if __name__ == "__main__":
    main()
