"""Serial-time replay for PROTOCOL.md. compute(rows) uses no files or global RNG."""
from bisect import bisect_left, bisect_right
from fractions import Fraction
from itertools import groupby
from math import ceil, lcm, sqrt
from operator import itemgetter
from random import Random
from statistics import median


ORDERS = 4096
SEED = 20261214
EDITORS = ("Qwen", "GLM")
POLICIES = ("random", "opposite", "abstain", "weight", "combined")
BUDGETS = {"nominal20": None, "time20": 20, "time50": 50, "time100": 100}
TARGETS = {"width100": 100, "width50": 50, "width25": 25, "sign": None}
KNOWN = ("pass", "fail")


def _priority(row, policy):
    a, b = row["direct"], row["structured"]
    opposite = int(a in KNOWN and b in KNOWN and a != b)
    weight = abs(row["c"])
    return {"random": 0, "opposite": opposite, "abstain": int("unknown" in (a, b)),
            "weight": weight, "combined": weight * (1 + opposite)}[policy]


def _prepare(rows):
    # Exact comparisons at both timing cutoffs and interval boundaries. Decimal
    # string conversion preserves reported wall seconds, even for fractional times.
    wall = [tuple(Fraction(str(r[k])) for k in ("seconds", "direct_s", "structured_s"))
            for r in rows]
    if any(v < 0 for t in wall for v in t):
        raise ValueError("Negative elapsed time")
    tick = 10 * lcm(*(v.denominator for t in wall for v in t))
    times = [tuple(int(v * tick) for v in t) for t in wall]
    denom = lcm(*(r["c"].denominator for r in rows))
    sources = len({r["event"] for r in rows})
    scale = denom * sources
    lo = hi = 0
    items = []
    for r, (read, direct, _) in zip(rows, times):
        w = int(r["c"] * denom)
        lo += min(w, 0)
        hi += max(w, 0)
        # When known, a pass collapses the row interval to w and a fail to 0.
        graded = r["timed"] in KNOWN
        value = w if r["timed"] == "pass" else 0
        rise = value - min(w, 0) if graded else 0
        drop = max(w, 0) - value if graded else 0
        fp = int(r["direct"] == "pass" and r["timed"] == "fail")
        fr = int(r["direct"] == "fail" and r["timed"] == "pass")
        items.append((read, direct, rise, drop, fp, fr))
    read_all, direct_all, structured_all = map(sum, zip(*times))
    end_lo = lo + sum(i[2] for i in items)
    end_hi = hi - sum(i[3] for i in items)
    meta = dict(items=len(rows), sources=sources, nominal_checks=ceil(len(rows) / 5),
                full_read_s=read_all / tick, full_direct_s=direct_all / tick,
                full_structured_s=structured_all / tick,
                initial_interval_pp=[100 * lo / scale, 100 * hi / scale],
                final_interval_pp=[100 * end_lo / scale, 100 * end_hi / scale],
                initial_width_pp=100 * (hi - lo) / scale,
                final_width_pp=100 * (end_hi - end_lo) / scale)
    return meta, (items, tick, scale, lo, hi, read_all, direct_all + structured_all)


def _simulate(rows, editor, policy, prepared):
    items, tick, scale, lo, hi, read_all, screen_all = prepared
    prescreen = policy not in ("random", "weight")
    setup = screen_all if prescreen else 0
    rng = Random(f"{SEED}/{editor}/{policy}")
    ranked = sorted(((_priority(r, policy), i) for i, r in enumerate(rows)),
                    key=itemgetter(0), reverse=True)
    groups = [[items[i] for _, i in g] for _, g in groupby(ranked, itemgetter(0))]
    n = len(items)
    nominal = ceil(n / 5)
    caps = {key: None if pct is None else read_all * pct // 100
            for key, pct in BUDGETS.items()}
    # Sums of checks, read ticks, additional direct ticks, gain, false passes,
    # false rejections and squared outcome for Monte Carlo standard errors.
    totals = {key: {"width": [0] * 7, "errors": [0] * 7} for key in caps}
    hits = {key: [] for key in TARGETS}
    # Width <= target, using integer units and rounding the required gain up.
    needed = {key: hi - lo - (pct * scale // 100)
              for key, pct in TARGETS.items() if pct is not None}
    for _ in range(ORDERS):
        reads, priced, gains, rises, drops, fps, frs = ([0] for _ in range(7))
        for group in groups:
            if len(group) > 1:
                rng.shuffle(group)
            for read, direct, rise, drop, fp, fr in group:
                reads.append(reads[-1] + read)
                priced.append(priced[-1] + read + (0 if prescreen else direct))
                gains.append(gains[-1] + rise + drop)
                rises.append(rises[-1] + rise)
                drops.append(drops[-1] + drop)
                fps.append(fps[-1] + fp)
                frs.append(frs[-1] + fr)
        for key, cap in caps.items():
            if cap is not None and cap < setup:
                continue
            for task, costs in (("width", reads), ("errors", priced)):
                k = nominal if cap is None else bisect_right(costs, cap - setup) - 1
                sums = totals[key][task]
                sums[0] += k
                sums[1] += reads[k]
                sums[2] += costs[k] - reads[k]
                sums[3] += gains[k]
                sums[4] += fps[k]
                sums[5] += frs[k]
                sums[6] += (gains[k] if task == "width" else fps[k] + frs[k]) ** 2
        # Both interval endpoints move monotonically. Strict sign excludes zero.
        for key, gain in needed.items():
            k = bisect_left(gains, gain)
            if k <= n:
                hits[key].append((k, (reads[k] + (setup if k else 0)) / tick))
        k = min(bisect_right(rises, -lo), bisect_right(drops, hi))
        if k <= n:
            hits["sign"].append((k, (reads[k] + (setup if k else 0)) / tick))

    budgets = {}
    for key, cap in caps.items():
        feasible = cap is None or setup <= cap
        budgets[key] = {}
        for task, sums in totals[key].items():
            count, read, extra, gain, fp, fr, squares = sums
            outcome = gain if task == "width" else fp + fr
            variance = (ORDERS * squares - outcome ** 2) / (ORDERS ** 2 * (ORDERS - 1))
            out = dict(feasible=feasible, budget_s=cap / tick if cap is not None else None,
                       checks=count / ORDERS, screen_s=setup / tick if feasible else 0,
                       reads_s=read / (tick * ORDERS), extra_direct_s=extra / (tick * ORDERS))
            if task == "width":
                out.update(gain_pp=100 * gain / (ORDERS * scale),
                           gain_pp_mcse=100 * sqrt(variance) / scale)
            else:
                out.update(false_pass=fp / ORDERS, false_reject=fr / ORDERS,
                           direct_errors=(fp + fr) / ORDERS, direct_errors_mcse=sqrt(variance))
            budgets[key][task] = _rates(out)
    return dict(required_screen_s=setup / tick, budgets=budgets,
                targets={k: _stop(v) for k, v in hits.items()}), hits


def _rates(out):
    seconds = out["charged_s"] = out["screen_s"] + out["reads_s"] + out["extra_direct_s"]
    name, value = ("pp", out["gain_pp"]) if "gain_pp" in out else ("errors", out["direct_errors"])
    out[name + "_per_min"] = 60 * value / seconds if seconds else None
    out[name + "_per_hour"] = 3600 * value / seconds if seconds else None
    return out


def _stop(hits):
    if not hits:
        return dict(attainable=False, mean_s=None, median_s=None, p95_s=None, mean_checks=None)
    counts, times = zip(*hits)
    return dict(attainable=True, mean_s=sum(times) / ORDERS, median_s=median(times),
                p95_s=sorted(times)[ceil(0.95 * ORDERS) - 1], mean_checks=sum(counts) / ORDERS)


def _joint(a, b, task):
    # Each editor retains its own budget. Width is an equal-editor mean,
    # elapsed time and discovered mistakes are sums. Independent RNG streams.
    out = {k: a[k] + b[k] for k in ("checks", "screen_s", "reads_s", "extra_direct_s")}
    out.update(feasible=a["feasible"] and b["feasible"], checks_per_editor=out["checks"] / 2,
               budget_s=None if a["budget_s"] is None else a["budget_s"] + b["budget_s"])
    if task == "width":
        out.update(gain_pp=(a["gain_pp"] + b["gain_pp"]) / 2,
                   gain_pp_mcse=sqrt(a["gain_pp_mcse"] ** 2 + b["gain_pp_mcse"] ** 2) / 2)
    else:
        out.update({k: a[k] + b[k] for k in ("false_pass", "false_reject", "direct_errors")})
        out["direct_errors_mcse"] = sqrt(a["direct_errors_mcse"] ** 2 + b["direct_errors_mcse"] ** 2)
    return _rates(out)


def compute(rows):
    """Return JSON-compatible expected costs and outcomes. No results depend on row order."""
    by_editor = {e: sorted((r for r in rows if r["editor"] == e), key=lambda r: r["id"])
                 for e in EDITORS}
    if not all(by_editor.values()) or sum(map(len, by_editor.values())) != len(rows):
        raise ValueError("Expected both Qwen and GLM, with no other editors")
    if any(len({r["id"] for r in rs}) != len(rs) for rs in by_editor.values()):
        raise ValueError("Duplicate item within editor")
    if any(r["timed"] not in (*KNOWN, "unknown") or
           any(r[k] not in (*KNOWN, "unknown", None) for k in ("direct", "structured"))
           for r in rows):
        raise ValueError("Expected pass/fail/unknown or None for invalid screens")
    editors, prepared = {}, {}
    for e in EDITORS:
        editors[e], prepared[e] = _prepare(by_editor[e])
        editors[e]["policies"] = {}
    macro = {k: sum(editors[e][k] for e in EDITORS)
             for k in ("items", "nominal_checks", "full_read_s", "full_direct_s", "full_structured_s")}
    for k in ("initial_width_pp", "final_width_pp"):
        macro[k] = sum(editors[e][k] for e in EDITORS) / 2
    macro["policies"] = {}
    for policy in POLICIES:
        samples = {}
        for e in EDITORS:
            result, samples[e] = _simulate(by_editor[e], e, policy, prepared[e])
            editors[e]["policies"][policy] = result
        a, b = (editors[e]["policies"][policy] for e in EDITORS)
        budgets = {key: {t: _joint(a["budgets"][key][t], b["budgets"][key][t], t)
                         for t in ("width", "errors")} for key in BUDGETS}
        targets = {}
        for key in TARGETS:
            pairs = zip(*(samples[e][key] for e in EDITORS))
            targets[key] = _stop([(i + j, t + u) for (i, t), (j, u) in pairs])
        macro["policies"][policy] = dict(required_screen_s=a["required_screen_s"] + b["required_screen_s"],
                                         budgets=budgets, targets=targets)
    return dict(editors=editors, macro=macro, method=dict(
        orders_per_editor_policy=ORDERS, seed=SEED,
        ties="Uniform shuffles of ID-sorted ties via Python Random('seed/editor/policy'), independent streams.",
        budgets="Ceil 20% of items or 20/50/100% of full serial double-read seconds per editor. Longest affordable prefix, no skipping.",
        charges="Opposite, abstain and combined require both full screens. Random and weight add direct grade costs only for audited items in errors. Unaffordable setup spends zero for that editor and marks infeasible.",
        rates="Ratios of means. Macro sums checks, errors and charged time, averaging pp across editors. A zero denominator gives null.",
        targets="Width <= cutoff in pp or strict sign, using width costs. Each editor stops separately. Macro sums paired stopping times, impossible if either fails. Nearest-rank p95.",
        limits="Recorded serial service times held fixed. No parallelism, scheduling delay between jobs, or timing resampling. MCSE and quantiles reflect tie order only, conditional on fresh labels."))
