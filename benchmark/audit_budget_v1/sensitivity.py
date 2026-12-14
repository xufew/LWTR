"""Paired finite-panel bounds for budget.py. No service calls, no additional judgments."""
import argparse
from collections import defaultdict
from fractions import Fraction
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Keep the audit driver importable under python -I without adding directories to sys.path.
spec = importlib.util.spec_from_file_location("audit_driver", ROOT / "budget.py")
driver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver)
check = driver.check
METRICS = ("weight_minus_random_width_pp", "abstain_minus_random_errors", "abstain_minus_weight_errors")
LABELS = ("unknown", "pass", "fail")


def probabilities(units, rule, k):
    fixed, group, take = driver.buckets(units, rule, k)
    probs = {u.uid: Fraction(0) for u in units}
    for u in fixed:
        probs[u.uid] = Fraction(1)
    for u in group:
        probs[u.uid] = Fraction(take, len(group))
    check(sum(probs.values()) == k, "selection probabilities do not sum to budget")
    return probs


def ledger(rows, percent):
    """Return exact per-shared-ID, per-grade contributions to paired differences."""
    strata = defaultdict(list)
    for r in rows:
        check(set(r) == driver.FIELDS, "bad ledger schema")
        strata[r["panel"], r["editor"]].append(r)
    check(bool(strata), "no strata")
    labels = {}
    effects = defaultdict(lambda: {y: [Fraction(0) for _ in METRICS] for y in LABELS})
    design = []
    for (panel, editor), group in sorted(strata.items()):
        units, den, events = driver.collapse(group)
        k = (len(units) * percent + 99) // 100
        design.append(dict(panel=panel, editor=editor, events=events, texts=len(units), reads=k))
        rnd, wt, abst = [probabilities(units, method, k) for method in ("random", "weight", "abstain")]
        for u in units:
            # IDs identify same-source text. Sharing spans editors as well as repeated assignments.
            i = u.uid
            key = (panel, u.event, i)
            check(labels.setdefault(key, u.reference) == u.reference, "shared ID has inconsistent reference")
            for y in LABELS:
                v = effects[key][y]
                if y != "unknown":
                    v[0] += (wt[i] - rnd[i]) * Fraction(100 * abs(u.c), len(strata) * den)
                    if (u.direct, y) in {("pass", "fail"), ("fail", "pass")}:
                        v[1] += abst[i] - rnd[i]
                        v[2] += abst[i] - wt[i]
    return design, labels, effects


def estimate(rows, percent=20, witnesses=False):
    design, labels, effects = ledger(rows, percent)
    open_ids = sorted(i for i in labels if labels[i] == "unknown")
    out = {"strata": design, "shared_texts": len(labels), "unknown": len(open_ids),
           "reads": sum(d["reads"] for d in design), "metrics": {}}
    for j, metric in enumerate(METRICS):
        obs = sum((effects[i][y][j] for i, y in labels.items()), Fraction(0))
        entry = {"observed": driver.rounded(obs)}
        for name, opt in (("lower", min), ("upper", max)):
            choices = {i: opt(LABELS, key=lambda y: effects[i][y][j]) for i in open_ids}
            total = obs + sum(effects[i][y][j] for i, y in choices.items())
            check((total <= obs if name == "lower" else total >= obs), "baseline outside range")
            entry[name] = driver.rounded(total)
            if witnesses:
                entry[name + "_witness"] = [
                    dict(panel=p, event=e, id=uid, reference=y) for (p, e, uid), y in choices.items()]
        out["metrics"][metric] = entry
    return out


def omission(rows, percent, key):
    """Keep the same strata and drop an entire event or source family across all editors."""
    full = {(r["panel"], r["editor"]) for r in rows}
    out = []
    for panel, omitted in sorted({key(r) for r in rows}):
        kept = [r for r in rows if key(r) != (panel, omitted)]
        same = {(r["panel"], r["editor"]) for r in kept} == full
        result = estimate(kept, percent) if same else {"unavailable": "empty stratum"}
        out.append(dict(panel=panel, omitted=omitted, removed_assignments=len(rows)-len(kept), **result))
    return out


def analyze(rows, percent=20):
    """Accept the same paired records as budget.analyze. No archived constants here."""
    check(type(percent) is int and 1 <= percent <= 100, "expected integer percent from 1 to 100")
    rows = list(rows)
    return {"percent": percent, "overall": estimate(rows, percent, witnesses=True),
            "leave_event_out": omission(rows, percent, lambda r: (r["panel"], r["event"]))}


def archived():
    import hashlib
    file = ROOT / "RECORDS.jsonl"
    provenance = json.loads((ROOT / "PROVENANCE.json").read_text())
    check(hashlib.sha256(file.read_bytes()).hexdigest() == provenance["records_sha256"], "bad source digest")
    rows = driver.read(file)
    data = analyze(rows)
    # Project families are an additional dependence check specific to the two archive panels.
    data["leave_family_out"] = omission(rows, 20, lambda r: (r["panel"], r["event"].split("-")[0]))
    return data


def report(data):
    def text(v):
        return f"{v['observed']:+.4f} [{v['lower']:+.4f}, {v['upper']:+.4f}]"

    lines = [
        "# Which fixed-budget comparisons survive uncertainty?",
        "",
        "This retrospective sensitivity analysis reuses 94 texts. The first number in each cell "
        "is the expected paired difference when all 12 unresolved references remain open. "
        "Brackets give sharp bounds allowing each unresolved reference to remain open, pass or fail. "
        "Positive differences favor the first policy. Every policy spends the same number of checks "
        "within a stratum, rounding the 20% budget up separately per stratum.",
        "",
        "Weight means largest absolute coefficient first. Abstention means a returned unknown from "
        "at least one judge. A read costs one check even if its reference remains open. "
        "Width reduction averages four strata in percentage points. Direct errors are totals across "
        "strata, counting both false passes and false fails. Expected counts can be fractional.",
        "",
        "## Full panel and event omissions",
        "",
        "Each omission removes every replicate and permission of that event from every editor in "
        "its panel. We reconstruct event weights, text counts, scores, tie groups and budgets on "
        "the remaining assignments. The other panel remains in the estimate.", ""]
    header = [
        "| Omission | Checks | Open texts | Width, weight − random (pp) | Errors, abstention − random | Errors, abstention − weight |",
        "|---|---:|---:|---:|---:|---:|"]
    for key in ("leave_event_out", "leave_family_out"):
        if key == "leave_family_out":
            lines += ["", "## Source families", "",
                      "As a broader check, remove all events with a common source prefix within the "
                      "panel. These nine omission scenarios overlap the event checks above. The two "
                      "Python events, for example, leave together under PY.", ""]
        lines.extend(header)
        groups = ([data["overall"]] if key == "leave_event_out" else []) + data[key]
        for out in groups:
            vals = [text(out["metrics"][m]) for m in METRICS]
            lines.append(f"| {out.get('omitted', 'None')} | {out['reads']} | {out['unknown']} | "
                         + " | ".join(vals) + " |")
    lines += ["", "## What changes first?", ""]
    for i, label in enumerate(("Extra width removed by weight over random",
                               "Extra direct errors detected by abstention over random",
                               "Extra direct errors detected by abstention over weight")):
        key = METRICS[i]
        cases = data["leave_event_out"]
        weakest = min(cases, key=lambda x: x["metrics"][key]["lower"])
        robust = sum(x["metrics"][key]["lower"] > 0 for x in cases)
        lines += [f"- {label}. The difference stays strictly positive under all completions for {robust} of "
                  f"{len(cases)} event omissions. The smallest lower bound occurs without "
                  f"{weakest['omitted']}, at {text(weakest['metrics'][key])}."]
    lines += [
        "",
        "A priority that narrows uncertainty can still miss errors. The full-panel advantage of "
        "abstention over random for finding errors can change sign with unresolved grades alone. "
        "Its advantage over weight can change sign after removing MPL-PROJECTION. Deleting one "
        "event can change how many checks a policy receives as well as which texts it selects.",
        "",
        "## Calculation",
        "",
        "Before opening any reference, compute each text's selection probability under each rule. "
        "Texts above the cutoff have probability one. A tie of t texts for b remaining checks "
        "gives each probability b/t. The probability is zero below the cutoff. Selection is without "
        "replacement. Because these outcomes add over texts, marginal probabilities suffice.",
        "",
        "For width, multiply the difference in probabilities by the absolute text coefficient, "
        "by 100 divided by the number of strata, and by an indicator that the reference is settled. "
        "For error counts, multiply the probability difference by an indicator that a settled "
        "reference contradicts a direct pass or fail. A direct abstention or missing judgment "
        "supplies no confirmed error. The same candidate reference applies to both policies and "
        "every occurrence of the same text in a source event, including appearances under different editors.",
        "",
        "Sum contributions for a shared text before optimizing over its three possible labels. "
        "Hold settled references fixed. For each contrast add the minimum contribution from "
        "each open text to the settled total for the lower bound, or each maximum for the "
        "upper bound. Each endpoint is attainable because the admissible set imposes no "
        "cross-text constraints. Different contrasts may require different completions. "
        "SENSITIVITY.json lists one attaining assignment per full-panel endpoint. The ranges "
        "describe this finite panel under the allowed labels. They have no sampling interpretation.",
        "",
        "## Reproduction",
        "",
        "Run the following commands from this directory with Python 3.9+ and its standard library.",
        "",
        "~~~sh",
        "python3 -I -S -B sensitivity.py verify",
        "python3 -I -S -B sensitivity.py run --input RECORDS.jsonl --output /tmp/paired-bounds.json",
        "~~~",
        "",
        "Verification checks the published audit contrasts, all 531,441 possible full-panel "
        "label assignments via exact counting, each endpoint witness, and a test case with a "
        "shared text and opposing direct grades across editors. The portable analysis function "
        "sensitivity.analyze(rows, percent=20) follows the assignment schema in PROTOCOL.md. "
        "It returns the overall results and leave-event-out checks. It marks omissions that would "
        "empty a stratum as unavailable. Prefix-family omissions apply only to the archive."]
    return "\n".join(lines) + "\n"


def self_test(data):
    from collections import Counter

    rows = driver.read(ROOT / "RECORDS.jsonl")
    full = data["overall"]
    check(full["shared_texts"] == 94 and full["unknown"] == 12 and full["reads"] == 21,
          "historical roster does not match")
    check(len(data["leave_event_out"]) == 17 and len(data["leave_family_out"]) == 9,
          "omission roster mismatch")
    benchmark = json.loads((ROOT / "RESULTS.json").read_text())["aggregate_by_percent"]["20"]
    random, abstain, weight = (benchmark[m] for m in ("random", "abstain", "weight"))
    ledger_diffs = (weight["reduction_pp"] - random["reduction_pp"],
                    abstain["expected_errors"] - random["expected_errors"],
                    abstain["expected_errors"] - weight["expected_errors"])
    _, labels, effects = ledger(rows, 20)
    for j, key in enumerate(METRICS):
        entry = full["metrics"][key]
        check(abs(ledger_diffs[j] - entry["observed"]) < 1e-7, "original contrasts differ")
        # Count all ternary completions, coalescing equal sums with multiplicity.
        counts = Counter({Fraction(0): 1})
        for i, y in sorted(labels.items()):
            if y == "unknown":
                updated = Counter()
                for subtotal, count in counts.items():
                    for alternative in LABELS:
                        updated[subtotal + effects[i][alternative][j]] += count
                counts = updated
        check(sum(counts.values()) == 3**12, "completion count mismatch")
        for name, end in (("lower", min(counts)), ("upper", max(counts))):
            check(driver.rounded(end + sum(effects[i][y][j] for i, y in labels.items())) == entry[name],
                  "counted extremum mismatch")
            witness = {(r["panel"], r["event"], r["id"]): r["reference"]
                       for r in entry[name + "_witness"]}
            check(set(witness) == {i for i, y in labels.items() if y == "unknown"}, "incomplete witness")
            completed = [dict(r, reference=witness.get((r["panel"], r["event"], r["id"]),
                                                      r["reference"])) for r in rows]
            check(estimate(completed)["metrics"][key]["observed"] == entry[name],
                  "endpoint is not attainable")
    # One shared unresolved text has opposite direct grades. At most one editor can be wrong.
    test = []
    for editor, direct in (("e1", "pass"), ("e2", "fail")):
        for j in range(4):
            test.append(dict(panel="p", event="x", editor=editor, replicate=j//2 + 1,
                             arm="DOCUMENT" if j % 2 == 0 else "LOCAL", id=editor+str(j) if j else "same",
                             reference="pass" if j else "unknown", direct="pass" if j else direct,
                             structured="pass" if j else "unknown"))
    result = analyze(test)
    shared = result["overall"]["metrics"][METRICS[1]]
    check((shared["observed"], shared["lower"], shared["upper"]) == (0, 0, 0.75),
          "cross-editor identity not respected")
    check("unavailable" in result["leave_event_out"][0], "empty stratum not flagged")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("write")
    commands.add_parser("verify")
    custom = commands.add_parser("run")
    custom.add_argument("--input", type=Path, required=True)
    custom.add_argument("--output", type=Path, required=True)
    custom.add_argument("--percent", type=int, default=20)
    args = parser.parse_args()
    if args.action == "run":
        check(args.input.resolve() != args.output.resolve(), "cannot overwrite input")
        args.output.write_bytes(driver.dumps(analyze(driver.read(args.input), args.percent)).encode())
        return
    data = archived()
    self_test(data)
    for name, content in (("SENSITIVITY.json", driver.dumps(data)), ("SENSITIVITY.md", report(data))):
        path = ROOT / name
        if args.action == "write":
            path.write_bytes(content.encode())
        else:
            check(path.read_bytes() == content.encode(), f"stale artifact: {name}")
    print("Checked 531441 completions, six witnesses, 17 event omissions and nine source-family omissions.")


if __name__ == "__main__":
    main()
