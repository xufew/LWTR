"""Exact fixed-budget replay. Python 3.9+, standard library only."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
import json
from math import comb, lcm
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PERCENT = (5, 10, 20, 30, 50, 100)
POLICIES = ("random", "opposite", "abstain", "weight", "combined", "ceiling")
FIELDS = {"panel", "editor", "event", "arm", "replicate", "id", "direct", "structured", "reference"}
SIGNS = ("document", "local", "tie", "open")


def check(test, reason):
    if not test:
        raise ValueError(reason)


@dataclass(frozen=True)
class Observable:
    magnitude: int
    direct: str
    structured: str


def priority(policy, x):
    """No text ID, event name, arm, reference label or coverage flag is visible here."""
    opposite = int({x.direct, x.structured} == {"pass", "fail"})
    abstain = int("unknown" in (x.direct, x.structured))
    return {"random": 0, "opposite": opposite, "abstain": abstain,
            "weight": x.magnitude, "combined": x.magnitude * (1 + opposite)}[policy]


@dataclass(frozen=True)
class Unit:
    event: str
    uid: str
    c: int
    direct: str
    structured: str
    reference: str

    def score(self, policy):
        if policy == "ceiling":
            return abs(self.c) * (self.reference != "unknown")
        return priority(policy, Observable(abs(self.c), self.direct, self.structured))

    def contribution(self, label):
        if label == "pass":
            return self.c, self.c
        if label == "fail":
            return 0, 0
        return min(self.c, 0), max(self.c, 0)

    def delta(self, audited_only):
        old = self.contribution(None if audited_only else self.direct)
        new = self.contribution(self.reference)
        return new[0] - old[0], new[1] - old[1]

    def indicators(self):
        fp = self.direct == "pass" and self.reference == "fail"
        fn = self.direct == "fail" and self.reference == "pass"
        return dict(fp=fp, fn=fn, unresolved=self.reference == "unknown",
                    direct_abstain=self.direct == "unknown", direct_missing=self.direct is None,
                    structured_abstain=self.structured == "unknown", structured_missing=self.structured is None,
                    confirmed_error_events=int(fp or fn))


def collapse(rows):
    """Keep undelivered assignments in denominators. A missing delivery scores zero."""
    check(rows, "empty stratum")
    pairs, labels, repeats = defaultdict(set), {}, Counter()
    for r in rows:
        event, arm, rep, uid = r["event"], r["arm"], r["replicate"], r["id"]
        check(isinstance(event, str) and event.strip() and type(rep) is int and rep > 0, "event or repeat")
        check(arm in ("DOCUMENT", "LOCAL") and arm not in pairs[event, rep], "bad or repeated assignment")
        pairs[event, rep].add(arm)
        repeats[event] += int(arm == "DOCUMENT")
        grades = (r["direct"], r["structured"], r["reference"])
        if uid is None:
            check(grades == (None, None, None), "grade supplied for undelivered text")
            continue
        check(isinstance(uid, str) and uid.strip(), "bad text id")
        check(all(g in (None, "pass", "fail", "unknown") for g in grades)
              and grades[-1] is not None, "grade must be pass/fail/unknown or null technical failure")
        check(labels.setdefault(uid, (event, *grades)) == (event, *grades), "inconsistent duplicate id")
    check(all(len(a) == 2 for a in pairs.values()), "unpaired assignments")
    mult = lcm(*repeats.values())
    num = Counter()
    for r in rows:
        if r["id"] is not None:
            sign = 1 if r["arm"] == "DOCUMENT" else -1
            num[r["id"]] += sign * (mult // repeats[r["event"]])
    units = [Unit(e, uid, num[uid], d, s, y) for uid, (e, d, s, y) in sorted(labels.items())]
    return units, mult * len(repeats), len(repeats)


def interval(units, method):
    lo = hi = 0
    for u in units:
        a, b = u.contribution(getattr(u, method) if method else None)
        lo += a
        hi += b
    return lo, hi


def sign(lo, hi):
    if lo > 0:
        return "document"
    if hi < 0:
        return "local"
    return "tie" if lo == hi == 0 else "open"


def wrong_lead(lo, hi, ref):
    return (lo > 0 and ref[1] <= 0) or (hi < 0 and ref[0] >= 0)


def disjoint(lo, hi, ref):
    return hi < ref[0] or lo > ref[1]


def buckets(units, policy, k):
    """Return mandatory items, a single boundary tie group, and the number drawn from it."""
    ordered = sorted(units, key=lambda u: u.score(policy), reverse=True)
    fixed = []
    for _, bucket in groupby(ordered, key=lambda u: u.score(policy)):
        group = list(bucket)
        if len(group) > k - len(fixed):
            return fixed, group, k - len(fixed)
        fixed.extend(group)
        if len(fixed) == k:
            break
    return fixed, [], 0


def endpoint_counts(group, take, audited_only):
    """Exact multiplicities for every possible joint endpoint shift, without enumerating subsets."""
    changes = Counter(u.delta(audited_only) for u in group)
    counts = Counter({(0, 0, 0): 1})
    remain = len(group)
    for (a, b), count in changes.items():
        remain -= count
        updated = Counter()
        for (picked, lo, hi), multiplicity in counts.items():
            first, last = max(0, take - picked - remain), min(count, take - picked)
            for m in range(first, last + 1):
                updated[picked + m, lo + m*a, hi + m*b] += multiplicity * comb(count, m)
        counts = updated
    check(sum(counts.values()) == comb(len(group), take), "incorrect tie count")
    return {(a, b): n for (picked, a, b), n in counts.items() if picked == take}


def rounded(x):
    return round(float(x), 9)


def pp(value, den):
    return rounded(Fraction(100 * value, den))


def line(pair, den):
    return [pp(x, den) for x in pair]


def summarize(base, fixed, group, take, audited_only, ref, den):
    a, b = base
    for u in fixed:
        da, db = u.delta(audited_only)
        a += da
        b += db
    possibilities = endpoint_counts(group, take, audited_only)
    n = sum(possibilities.values())
    mean_lo = mean_hi = 0
    signs = Counter()
    widths = []
    for (da, db), count in possibilities.items():
        lo, hi = a + da, b + db
        if audited_only:
            check(lo <= ref[0] <= ref[1] <= hi, "unsupported exclusion")
        widths.append(hi - lo)
        mean_lo += count * lo
        mean_hi += count * hi
        signs[sign(lo, hi)] += count
        signs["disjoint"] += count * disjoint(lo, hi, ref)
        signs["excluded_lead"] += count * wrong_lead(lo, hi, ref)
    result = {"mean_endpoints_pp": line((Fraction(mean_lo, n), Fraction(mean_hi, n)), den),
              "mean_width_pp": pp(Fraction(mean_hi - mean_lo, n), den),
              "width_range_pp": line((min(widths), max(widths)), den),
              "sign_probability": {key: rounded(Fraction(signs[key], n)) for key in SIGNS}}
    if audited_only:
        reduction = Fraction((base[1] - base[0])*n - mean_hi + mean_lo, n)
        result["reduction_pp"] = pp(reduction, den)
        result["reduction_per_read_pp"] = pp(reduction / (len(fixed)+take), den) if fixed or take else None
        result["reduction_pct"] = pp(reduction, base[1] - base[0]) if base[1] > base[0] else None
        return result
    result["p_disjoint"] = rounded(Fraction(signs["disjoint"], n))
    result["p_excluded_lead"] = rounded(Fraction(signs["excluded_lead"], n))
    result["p_initial_excluded_lead_withdrawn"] = (
        rounded(Fraction(n-signs[sign(*base)], n)) if wrong_lead(*base, ref) else None)
    result["p_initial_disjoint_removed"] = (
        rounded(Fraction(n-signs["disjoint"], n)) if disjoint(*base, ref) else None)
    return result


def replay(units, den, policy, k):
    fixed, group, take = buckets(units, policy, k)
    p = Fraction(take, len(group)) if group else Fraction(0)
    totals = Counter()
    for batch, probability in ((fixed, 1), (group, p)):
        for u in batch:
            for label, value in u.indicators().items():
                totals[label] += probability * value
    fp = sum(u.indicators()["fp"] for u in units)
    fn = sum(u.indicators()["fn"] for u in units)
    ref = interval(units, "reference")
    result = {"reads": k, "mandatory": len(fixed), "tie_size": len(group), "tie_take": take,
              "possible_subsets": comb(len(group), take),
              "expected_fp": rounded(totals["fp"]), "expected_fn": rounded(totals["fn"]),
              "expected_errors": rounded(totals["fp"] + totals["fn"]),
              "fp_recall": rounded(totals["fp"]/fp) if fp else None,
              "fn_recall": rounded(totals["fn"]/fn) if fn else None,
              "expected_unresolved": rounded(totals["unresolved"]),
              "expected_resolved": rounded(k - totals["unresolved"])}
    for name, audited_only in (("supported", True), ("hybrid", False)):
        base = interval(units, None if audited_only else "direct")
        result[name] = summarize(base, fixed, group, take, audited_only, ref, den)
    # Error detection and withdrawal are different outcomes. Resolving no errors
    # can still widen a hybrid interval if the read itself is inconclusive.
    clean = [u for u in group if not u.indicators()["confirmed_error_events"]]
    fixed_err = sum(u.indicators()["confirmed_error_events"] for u in fixed)
    total = result["possible_subsets"]
    no_err = comb(len(clean), take) if not fixed_err else 0
    result["p_any_error_found"] = rounded(Fraction(total - no_err, total))
    all_err = 0
    if fp + fn:
        needed = fp + fn - fixed_err
        if len(group) - len(clean) == needed and needed <= take:
            all_err = comb(len(clean), take - needed)
    result["p_all_errors_found"] = rounded(Fraction(all_err, total)) if fp + fn else None
    direct = interval(units, "direct")
    if wrong_lead(*direct, ref):
        withdrawn_no_err = 0
        if no_err:
            da = sum(u.delta(False)[0] for u in fixed)
            db = sum(u.delta(False)[1] for u in fixed)
            for (a, b), count in endpoint_counts(clean, take, False).items():
                if sign(direct[0] + da + a, direct[1] + db + b) != sign(*direct):
                    withdrawn_no_err += count
        result["hybrid"]["p_withdrawn_and_no_error_found"] = rounded(Fraction(withdrawn_no_err, total))
    if k == len(units):
        check(result["supported"]["mean_endpoints_pp"] == line(ref, den)
              == result["hybrid"]["mean_endpoints_pp"], "failed full-coverage replay")
        check(result["expected_fp"] == fp and result["expected_fn"] == fn, "failed full error count")
    return result


def baseline(rows):
    units, den, events = collapse(rows)
    counts = Counter()
    mistakes = set()
    for u in units:
        counts.update(u.indicators())
        if u.indicators()["fp"] or u.indicators()["fn"]:
            mistakes.add(u.event)
    counts["confirmed_error_events"] = len(mistakes)
    return dict(events=events, pairs=len(rows)//2, unique_texts=len(units), counts=dict(counts),
                zero_weight=sum(u.c == 0 for u in units),
                **{label: line(interval(units, label), den) for label in ("reference", "direct", "structured")},
                initial=line(interval(units, None), den))


def omissions(rows):
    events = sorted(set(r["event"] for r in rows))
    return {e: baseline([r for r in rows if r["event"] != e]) for e in events} if len(events) > 1 else {}


def stratum(rows):
    units, den, _ = collapse(rows)
    widths = {}
    for percent in PERCENT:
        k = (len(units)*percent + 99) // 100
        block = {policy: replay(units, den, policy, k) for policy in POLICIES}
        check(all(cell["supported"]["reduction_pp"] <= block["ceiling"]["supported"]["reduction_pp"]
                  for cell in block.values()), "oracle bound violation")
        widths[str(percent)] = block
    return {"baseline": baseline(rows), "percent": widths, "leave_event_out": omissions(rows),
            "coefficient_pp": {u.uid: pp(u.c, den) for u in units}}


def analyze(rows):
    """Analyze a sequence of paired assignments, grouped by panel and editor."""
    panels = defaultdict(lambda: defaultdict(list))
    for r in rows:
        check(set(r) == FIELDS, "unexpected or missing fields")
        check(all(isinstance(r[f], str) and r[f].strip() for f in ("panel", "editor")), "group key")
        panels[r["panel"]][r["editor"]].append(r)
    check(panels, "empty ledger")
    return {p: {e: stratum(group) for e, group in editors.items()} for p, editors in panels.items()}


def read(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def dumps(data):
    return json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n"


def archived():
    provenance = json.loads((ROOT / "PROVENANCE.json").read_text())
    for name, key in (("RECORDS.jsonl", "records_sha256"), ("ALL_ASSIGNED.jsonl", "all_assigned_sha256")):
        check(sha256((ROOT / name).read_bytes()).hexdigest() == provenance[key], "ledger hash mismatch")
    records = read(ROOT / "RECORDS.jsonl")
    all_assigned = read(ROOT / "ALL_ASSIGNED.jsonl")
    check(len(records) == len({r["id"] for r in records}) == 94, "need 94 distinct records")
    check(len(all_assigned) == 96 and len({r["id"] for r in all_assigned}) == 79, "full roster mismatch")
    for r in records:
        if r["panel"] == "heldout":
            check(dict(r, panel="all_assigned") in all_assigned, "selected grade differs")
    replayed = analyze(records)
    expected = {
        ("six_source", "Qwen"): (20, 6, 11, 0, 0, [0, 0], [8.33, 8.33]),
        ("six_source", "GLM"): (22, 6, 4, 0, 5, [-8.33, 0], [-16.67, 25]),
        ("heldout", "Qwen"): (26, 9, 1, 1, 5, [11.11, 11.11], [-33.33, 0]),
        ("heldout", "GLM"): (26, 10, 1, 0, 2, [0, 0], [0, 20])}
    for (p, e), target in expected.items():
        b = replayed[p][e]["baseline"]
        check((b["unique_texts"], b["events"], b["counts"]["fp"], b["counts"]["fn"],
               b["counts"]["unresolved"], [round(x, 2) for x in b["direct"]],
               [round(x, 2) for x in b["reference"]]) == target, "historical rates do not match")
        check(b["initial"] == [-100, 100] and not b["counts"]["direct_missing"]
              and not b["counts"]["structured_missing"], "changed coverage")
    sensitivity = {}
    for ed in ("GLM", "Qwen"):
        rows = [r for r in all_assigned if r["editor"] == ed]
        sensitivity[ed] = {"baseline": baseline(rows), "leave_event_out": omissions(rows)}
    aggregates = {}
    groups = [g for panel in replayed.values() for g in panel.values()]
    for percent in PERCENT:
        aggregates[str(percent)] = {}
        for policy in POLICIES:
            cells = [g["percent"][str(percent)][policy] for g in groups]
            summary = {k: rounded(sum(c[k] for c in cells))
                       for k in ("expected_fp", "expected_fn", "expected_errors", "expected_unresolved")}
            summary["reads"] = sum(c["reads"] for c in cells)
            for k in ("mean_width_pp", "reduction_pp", "reduction_pct"):
                summary[k] = rounded(sum(c["supported"][k] for c in cells) / len(cells))
            aggregates[str(percent)][policy] = summary
    return {"panels": replayed, "aggregate_by_percent": aggregates, "all_assigned_sensitivity": sensitivity}


NAMES = {"random": "Random", "opposite": "Opposite grades", "abstain": "Abstention",
         "weight": "Largest weight", "combined": "Combined", "ceiling": "Width ceiling"}


def display(pair):
    return f"[{pair[0]:.2f}, {pair[1]:.2f}]"


def report(data):
    groups = data["panels"]
    git = groups["heldout"]["Qwen"]["percent"]
    rows = [
        "# Which texts are worth checking?",
        "",
        "This retrospective replay asks how far a fixed number of checks can narrow the "
        "document-wide minus local joint pass-rate interval. A check reveals the archived "
        "reference, which can remain unresolved. It costs one read in either case. "
        "The 94 distinct texts come from 47 pairs in which both permissions "
        "produced rewrites. We analyze each editor separately within each panel.",
        "",
        "## Four starting points",
        "",
        "| Panel | Editor | Events | Pairs | Texts | FP | FN | Unresolved | Direct (pp) | Reference (pp) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---|"]
    for panel, editors in groups.items():
        for editor, group in editors.items():
            b = group["baseline"]
            c = b["counts"]
            rows.append(f"| {panel} | {editor} | {b['events']} | {b['pairs']} | {b['unique_texts']} | "
                        f"{c['fp']} | {c['fn']} | {c['unresolved']} | {display(b['direct'])} | "
                        f"{display(b['reference'])} |")
    rows += [
        "",
        "The direct judge returned 63 correct decisions, 17 false passes (FP), one false fail (FN), "
        "one abstention and 12 decisions on unresolved texts. Both graders returned valid responses "
        "for all 94 texts after recovery. These references are evidence-based readings from the original "
        "studies. They share assumptions with those studies.",
        "",
        "## Supported bounds and confirmed errors",
        "",
        "At each budget, the audited-only interval starts at [−100, 100] pp in every stratum. "
        "Widths and reductions average the four strata equally. Counts sum across them. All entries "
        "average over uniform tie breaking without replacement. The final row of each block can see "
        "which references are settled. It bounds width reduction alone.",
        "",
        "| Budget | Reads | Rule | Width left (pp) | Reduction (pp) | Reduction (%) | FP found | FN found | Total errors found | Unresolved reads |",
        "|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for pct, block in data["aggregate_by_percent"].items():
        for rule in POLICIES:
            c = block[rule]
            rows.append(f"| {pct}% | {c['reads']} | {NAMES[rule]} | {c['mean_width_pp']:.2f} | "
                        f"{c['reduction_pp']:.2f} | {c['reduction_pct']:.2f} | {c['expected_fp']:.2f} | "
                        f"{c['expected_fn']:.2f} | {c['expected_errors']:.2f} | {c['expected_unresolved']:.2f} |")
    rows += [
        "",
        "At 20%, rounding up gives 4 and 5 reads for Qwen and GLM on the six sources, and 6 reads "
        "per editor on the five projects. Weighting reduces uncertainty the most among the five "
        "implementable policies at this budget. Prioritizing abstentions finds more direct errors. "
        "On the six sources, Qwen's four highest-weight texts were already graded correctly. "
        "Checking them narrows the range by 66.67 pp and misses all 11 false passes.",
        "",
        "Across all rules and all possible tie breaks at the five budgets through 50%, the supported "
        "intervals still include zero and a nonzero value in every stratum. With all texts checked, "
        "only six-source Qwen has a strictly positive interval. Other strata retain some unresolved grades.",
        "",
        "## Diagnostic only: temporarily keep unchecked direct grades",
        "",
        "The five-project Qwen stratum is the sole direct lead ruled out by its reference. Checking "
        "a text replaces its direct grade with the archived reference, even when this reopens a decision. "
        "A withdrawal includes a tie, a range containing zero, or a provisional lead for local editing. "
        "The percentages below describe the choice of tied texts in this one stratum at 20%.",
        "",
        "| Rule | Keep document lead | Exact tie | Open | Local lead | Withdraw | Withdraw with no confirmed error found | Find both errors |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for rule in POLICIES:
        cell = git["20"][rule]
        h = cell["hybrid"]
        probs = h["sign_probability"]
        vals = [probs[k] for k in ("document", "tie", "open", "local")] + [
            h["p_initial_excluded_lead_withdrawn"], h["p_withdrawn_and_no_error_found"], cell["p_all_errors_found"]]
        rows.append(f"| {NAMES[rule]} | " + " | ".join(f"{x*100:.2f}%" for x in vals) + " |")
    rows += [
        "",
        "The largest-weight rule draws six of ten tied texts. Of 210 subsets, 203 withdraw "
        "the lead, 182 find at least one error, and 70 find both. In 21 subsets an unresolved "
        "check alone withdraws the lead. The full reference [−33.33, 0] permits a tie, so even "
        "a provisional local lead cannot establish a reversal. The six-source Qwen direct tie, "
        "by contrast, misses a positive reference. It remains a tie after the four largest-weight checks.",
        "",
        "## Dependence on GIT-DIFF-ADDED",
        "",
        "The five-project Qwen rewrite subset contains a false pass on the document-wide edit and a "
        "false fail on its local counterpart in a single Git event. Removing the entire event "
        "and renormalizing the remaining events gives the following rates. Full assignment spans "
        "48 pairs across both editors, 24 of them Qwen. The table reports Qwen only.",
        "",
        "| Qwen population | Events | Pairs | Direct (pp) | Reference (pp) |",
        "|---|---:|---:|---|---|"]
    for pop, analysis in (("Both rewritten", groups["heldout"]["Qwen"]),
                          ("All assigned", data["all_assigned_sensitivity"]["Qwen"])):
        for label, b in ((pop, analysis["baseline"]),
                         (pop + ", omit Git event", analysis["leave_event_out"]["GIT-DIFF-ADDED"])):
            rows.append(f"| {label} | {b['events']} | {b['pairs']} | {display(b['direct'])} | "
                        f"{display(b['reference'])} |")
    rows += [
        "",
        "The broader assignment interval already permits the direct lead. The two populations overlap. "
        "RESULTS.json includes every event omission, the per-stratum curves, and the sign probabilities "
        "computed for each subset before averaging. See PROTOCOL.md for definitions and commands."]
    return "\n".join(rows) + "\n"


def tex(data):
    lines = [r"\begin{table}[t]", r"\centering", r"\small",
             r"\caption{Retrospective checks at 20\% (21 of 94 texts). "
             r"Gain is the mean reduction in interval width (pp) across four strata, using checked references alone. "
             r"FP and FN count direct false passes and false fails found. "
             r"Withdraw is the percentage of tied selections that remove the five-project Qwen lead "
             r"when unchecked direct grades are retained. Only the last row uses reference availability.}",
             r"\label{tab:fixed-audit-budget}", r"\setlength{\tabcolsep}{3pt}",
             r"\begin{tabular}{@{}lrrrr@{}}", r"\toprule",
             r"Rule & Gain & FP & FN & Withdraw (\%) \\", r"\midrule"]
    for rule in POLICIES:
        if rule == "ceiling":
            lines.append(r"\midrule")
        a = data["aggregate_by_percent"]["20"][rule]
        h = data["panels"]["heldout"]["Qwen"]["percent"]["20"][rule]["hybrid"]
        lines.append(f"{NAMES[rule]} & {a['reduction_pp']:.2f} & {a['expected_fp']:.2f} & "
                     f"{a['expected_fn']:.2f} & {100*h['p_initial_excluded_lead_withdrawn']:.2f}" + r" \\")
    return "\n".join(lines + [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])


def self_test(data):
    """Test shared-text cancellation, missing returns, order invariance and independent enumeration."""
    from itertools import combinations

    def row(arm, uid, rep):
        return dict(panel="p", editor="e", event="x", arm=arm, id=uid, replicate=rep,
                    direct=None, structured="unknown" if uid else None, reference="pass" if uid else None)

    rows = [row("DOCUMENT", "a", 1), row("LOCAL", "a", 1),
            row("DOCUMENT", "b", 2), row("LOCAL", None, 2)]
    sample = analyze(rows)["p"]["e"]
    check(sample["baseline"]["initial"] == [0, 50] and sample["baseline"]["reference"] == [50, 50]
          and sample["coefficient_pp"] == {"a": 0, "b": 50}, "incorrect duplicate or missing delivery")
    check(sample == analyze(reversed(rows))["p"]["e"], "replay depends on input order")
    check(priority("abstain", Observable(1, None, "pass")) == 0, "technical gap treated as abstention")
    groups = [g for panel in data["panels"].values() for g in panel.values()]
    check(all(cell["supported"]["sign_probability"]["open"] == 1
              for g in groups for pct, rules in g["percent"].items() if pct != "100"
              for cell in rules.values()), "unexpected early determination")
    # Independent row-wise enumeration of the pivotal 6-of-10 case.
    cohort = [r for r in read(ROOT / "RECORDS.jsonl") if r["panel"] == "heldout" and r["editor"] == "Qwen"]
    size = Counter(r["event"] for r in cohort)
    high = [r["id"] for r in cohort if size[r["event"]] == 2]
    check(len(high) == 10, "weight order")
    counts = Counter()
    for subset in combinations(high, 6):
        lo = hi = errors = width = 0
        for r in cohort:
            c = (1 if r["arm"] == "DOCUMENT" else -1) * (4 // size[r["event"]])
            chosen = r["id"] in subset
            grade = r["reference"] if chosen else r["direct"]
            if grade == "pass":
                lo += c
                hi += c
            if grade == "unknown":
                lo += min(c, 0)
                hi += max(c, 0)
            if not chosen or grade == "unknown":
                width += abs(c)
            elif grade != r["direct"]:
                errors += 1
        counts["withdraw"] += lo <= 0
        counts["any"] += errors > 0
        counts["both"] += errors == 2
        counts["no_error_withdrawn"] += lo <= 0 and errors == 0
        counts["residual"] += width
    check(counts == {"withdraw": 203, "any": 182, "both": 70,
                     "no_error_withdrawn": 21, "residual": 5292}, "6-of-10 enumeration differs")
    cell = data["panels"]["heldout"]["Qwen"]["percent"]["20"]["weight"]
    check(cell["supported"]["mean_width_pp"] == pp(counts["residual"], 18 * 210)
          and cell["hybrid"]["p_initial_excluded_lead_withdrawn"] == rounded(Fraction(203, 210))
          and cell["hybrid"]["p_withdrawn_and_no_error_found"] == rounded(Fraction(21, 210))
          and cell["p_any_error_found"] == rounded(Fraction(182, 210))
          and cell["p_all_errors_found"] == rounded(Fraction(70, 210)), "DP differs from enumeration")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("write", help="regenerate the archived results")
    commands.add_parser("verify", help="verify the archived results offline")
    custom = commands.add_parser("run", help="compute new panels without changing the archive")
    custom.add_argument("--input", type=Path, required=True)
    custom.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "run":
        check(args.input.resolve() != args.output.resolve(), "output would overwrite input")
        args.output.write_bytes(dumps(analyze(read(args.input))).encode())
        return
    data = archived()
    self_test(data)
    for name, text in (("RESULTS.json", dumps(data)), ("REPORT.md", report(data)), ("table.tex", tex(data))):
        path = ROOT / name
        if args.action == "write":
            path.write_bytes(text.encode())
        else:
            check(path.read_bytes() == text.encode(), f"artifact differs: {name}")
    print("Checked 94 texts, 4 strata, 6 budgets, 6 rules, 48 full-assignment pairs and 210 tied subsets.")


if __name__ == "__main__":
    main()
