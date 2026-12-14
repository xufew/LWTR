# How easily can a strict permission ordering disappear?

These are retrospective sensitivity calculations for a fixed collection of edits and grades. They describe the effect of withdrawing support for a judgment. They give no probability that the judgment is wrong. The two RFC samples overlap. Repeated readings of the same text also overlap.

## Archived results

The main comparison uses one reference per panel and editor. Four historical software groups, two original RFC groups and two expanded RFC groups give eight comparisons. Six already allow zero. In each of the other two, reopening one settled grade or dropping one event suffices to erase the lead for document-wide editing.

| Panel and editor | Initial bounds (pp) | Individually pivotal grades / settled | Sole pivotal event | Up to one reopening (pp) | Up to two (pp) | Up to three (pp) |
|---|---|---:|---|---|---|---|
| Six software events, Qwen | [8.33, 8.33] | 11/20 | PY-SITE-USER | [−8.33, 25.00] | [−25.00, 41.67] | [−33.33, 50.00] |
| All eligible RFC pairs, Qwen | [1.28, 14.10] | 21/39 | RFC 1542 | [−6.41, 21.79] | [−14.10, 29.49] | [−21.79, 37.18] |

For example, the second reading exercise reopened the Qwen document-wide edit of RFC 3530. That one observed change gave [−6.41, 14.10] pp. The sensitivity envelope permits either endpoint to move under a different one-grade withdrawal. Its upper endpoint therefore reaches 21.79 pp. Each of the two separate rereadings and their joint reference already permits zero for both editors in the expanded RFC sample.

## Definition and computation

The score difference is document-wide minus local. Within an editor and event, sum repeated signed assignments to the same text before computing its contribution. A row carries coefficient c, including the event weight. A pass contributes [c,c], a failure [0,0], and an unknown [min(0,c), max(0,c)]. A settled grade can be reopened once, across all its occurrences. Unknowns stay open.

Let [L,U] be the sum of the row intervals [l,h]. Reopening a settled text can lower L by l − min(0,c) and raise U by max(0,c) − h. For each endpoint separately, sort these nonnegative changes in descending order and sum the first k. This gives the extrema over every set of at most k withdrawals because exchanging any selected change for a larger unselected one cannot worsen the objective. Different sets may attain the two endpoints. The resulting envelope need not be attainable as one pair of endpoints after any particular k withdrawals.

A strict direction exists if L > 0 or U < 0. The minimum number of withdrawals is the first prefix whose cumulative change reaches L for a positive lead or −U for a negative lead. For event deletion, replace text changes by the event's sum of lower contributions for a positive lead or the negative sum of its upper contributions for a negative lead. Keep only positive changes. Dropping whole events precedes renormalizing the remaining weights by a common positive factor, so the sign test uses the remaining numerator. At least one event must survive. A deletion can remove or reverse the lead. The software deletion unit is a correction event, which can share a project with other events. Each RFC event here corresponds to a distinct RFC.

An existing tie or open comparison has both minima zero. A blank minimum in the CSV (null in JSON) denotes an impossible deletion. The pivotal counts ask how many individual withdrawals or deletions would each destroy an existing lead. Comparisons without a lead have no pivotal cases by definition. Signs are computed with exact fractions before rounding percentage points.

## Reproduction

Run with Python 3.10 or newer and the standard library.

```sh
python3 -I -S -B robustness.py
python3 -I -S -B test_robustness.py
```

Inputs are the historical audit records, the original RFC draw and the expanded pair and label files. The scripts accept sibling study directories or the same paths under `inputs/`. In the anonymous tree the required files are `benchmark/audit_budget_v1/RECORDS.jsonl`, `prospective/budget_input.jsonl`, `census/rfc47_pairs.csv` and `census/results/labels.csv`.

`results/robust.csv` gives all 14 rows including six alternative rereading rows. `results/robust.json` lists the corresponding witnesses, including the full list of individually pivotal grades and events. Each pair in `k_witness` contains the texts behind the lower and upper endpoint separately. The tests enumerate all grade patterns on five small layouts, all withdrawals and event deletions, and every binary completion of each reopened set.

For another panel, call `robust(rows)` with one tuple `(event, text_id, coefficient, grade)` per distinct event and text. Use exact normalized fractions and `pass`, `fail` or `unknown`. Retain zero coefficients and all events. All settled rows are eligible for withdrawal in this function.
