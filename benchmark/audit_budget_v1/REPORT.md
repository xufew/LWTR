# Which texts are worth checking?

This retrospective replay asks how far a fixed number of checks can narrow the document-wide minus local joint pass-rate interval. A check reveals the archived reference, which can remain unresolved. It costs one read in either case. The 94 distinct texts come from 47 pairs in which both permissions produced rewrites. We analyze each editor separately within each panel.

## Four starting points

| Panel | Editor | Events | Pairs | Texts | FP | FN | Unresolved | Direct (pp) | Reference (pp) |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| heldout | GLM | 10 | 13 | 26 | 1 | 0 | 2 | [0.00, 0.00] | [0.00, 20.00] |
| heldout | Qwen | 9 | 13 | 26 | 1 | 1 | 5 | [11.11, 11.11] | [-33.33, 0.00] |
| six_source | GLM | 6 | 11 | 22 | 4 | 0 | 5 | [-8.33, 0.00] | [-16.67, 25.00] |
| six_source | Qwen | 6 | 10 | 20 | 11 | 0 | 0 | [0.00, 0.00] | [8.33, 8.33] |

The direct judge returned 63 correct decisions, 17 false passes (FP), one false fail (FN), one abstention and 12 decisions on unresolved texts. Both graders returned valid responses for all 94 texts after recovery. These references are evidence-based readings from the original studies. They share assumptions with those studies.

## Supported bounds and confirmed errors

At each budget, the audited-only interval starts at [−100, 100] pp in every stratum. Widths and reductions average the four strata equally. Counts sum across them. All entries average over uniform tie breaking without replacement. The final row of each block can see which references are settled. It bounds width reduction alone.

| Budget | Reads | Rule | Width left (pp) | Reduction (pp) | Reduction (%) | FP found | FN found | Total errors found | Unresolved reads |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 5% | 7 | Random | 187.23 | 12.77 | 6.38 | 1.07 | 0.08 | 1.14 | 0.99 |
| 5% | 7 | Opposite grades | 189.73 | 10.27 | 5.13 | 0.41 | 0.00 | 0.41 | 2.55 |
| 5% | 7 | Abstention | 187.18 | 12.82 | 6.41 | 1.26 | 0.20 | 1.46 | 0.85 |
| 5% | 7 | Largest weight | 178.21 | 21.79 | 10.89 | 0.34 | 0.20 | 0.54 | 0.49 |
| 5% | 7 | Combined | 182.94 | 17.06 | 8.53 | 0.30 | 0.15 | 0.45 | 1.19 |
| 5% | 7 | Width ceiling | 176.94 | 23.06 | 11.53 | 0.39 | 0.22 | 0.61 | 0.00 |
| 10% | 11 | Random | 179.60 | 20.40 | 10.20 | 1.88 | 0.12 | 1.99 | 1.49 |
| 10% | 11 | Opposite grades | 182.86 | 17.14 | 8.57 | 0.78 | 0.00 | 0.78 | 3.83 |
| 10% | 11 | Abstention | 179.59 | 20.41 | 10.20 | 2.17 | 0.30 | 2.48 | 1.28 |
| 10% | 11 | Largest weight | 167.84 | 32.16 | 16.08 | 0.71 | 0.30 | 1.01 | 0.98 |
| 10% | 11 | Combined | 172.33 | 27.67 | 13.84 | 0.45 | 0.23 | 0.68 | 1.78 |
| 10% | 11 | Width ceiling | 165.42 | 34.58 | 17.29 | 0.85 | 0.33 | 1.18 | 0.00 |
| 20% | 21 | Random | 161.00 | 39.00 | 19.50 | 3.57 | 0.23 | 3.80 | 2.75 |
| 20% | 21 | Opposite grades | 163.10 | 36.90 | 18.45 | 1.95 | 0.13 | 2.08 | 4.72 |
| 20% | 21 | Abstention | 160.88 | 39.12 | 19.56 | 4.10 | 0.60 | 4.70 | 2.31 |
| 20% | 21 | Largest weight | 142.46 | 57.54 | 28.77 | 1.63 | 0.60 | 2.23 | 2.21 |
| 20% | 21 | Combined | 148.42 | 51.58 | 25.79 | 1.56 | 0.46 | 2.02 | 3.42 |
| 20% | 21 | Width ceiling | 137.08 | 62.92 | 31.46 | 1.97 | 0.67 | 2.63 | 0.00 |
| 30% | 29 | Random | 145.74 | 54.26 | 27.13 | 5.19 | 0.31 | 5.50 | 3.74 |
| 30% | 29 | Opposite grades | 147.68 | 52.32 | 26.16 | 3.76 | 0.22 | 3.98 | 5.52 |
| 30% | 29 | Abstention | 145.71 | 54.29 | 27.14 | 5.92 | 0.80 | 6.72 | 3.17 |
| 30% | 29 | Largest weight | 125.88 | 74.12 | 37.06 | 3.75 | 0.80 | 4.55 | 3.19 |
| 30% | 29 | Combined | 129.97 | 70.03 | 35.01 | 2.85 | 0.62 | 3.47 | 4.60 |
| 30% | 29 | Width ceiling | 118.19 | 81.81 | 40.90 | 4.26 | 0.89 | 5.15 | 0.00 |
| 50% | 47 | Random | 111.88 | 88.12 | 44.06 | 8.50 | 0.50 | 9.00 | 6.00 |
| 50% | 47 | Opposite grades | 113.31 | 86.69 | 43.35 | 7.46 | 0.43 | 7.90 | 7.28 |
| 50% | 47 | Abstention | 111.47 | 88.53 | 44.27 | 9.38 | 1.00 | 10.38 | 5.50 |
| 50% | 47 | Largest weight | 92.46 | 107.54 | 53.77 | 7.85 | 1.00 | 8.85 | 5.86 |
| 50% | 47 | Combined | 95.20 | 104.80 | 52.40 | 7.33 | 1.00 | 8.33 | 7.92 |
| 50% | 47 | Width ceiling | 81.94 | 118.06 | 59.03 | 8.53 | 1.00 | 9.53 | 0.00 |
| 100% | 94 | Random | 23.75 | 176.25 | 88.12 | 17.00 | 1.00 | 18.00 | 12.00 |
| 100% | 94 | Opposite grades | 23.75 | 176.25 | 88.12 | 17.00 | 1.00 | 18.00 | 12.00 |
| 100% | 94 | Abstention | 23.75 | 176.25 | 88.12 | 17.00 | 1.00 | 18.00 | 12.00 |
| 100% | 94 | Largest weight | 23.75 | 176.25 | 88.12 | 17.00 | 1.00 | 18.00 | 12.00 |
| 100% | 94 | Combined | 23.75 | 176.25 | 88.12 | 17.00 | 1.00 | 18.00 | 12.00 |
| 100% | 94 | Width ceiling | 23.75 | 176.25 | 88.12 | 17.00 | 1.00 | 18.00 | 12.00 |

At 20%, rounding up gives 4 and 5 reads for Qwen and GLM on the six sources, and 6 reads per editor on the five projects. Weighting reduces uncertainty the most among the five implementable policies at this budget. Prioritizing abstentions finds more direct errors. On the six sources, Qwen's four highest-weight texts were already graded correctly. Checking them narrows the range by 66.67 pp and misses all 11 false passes.

Across all rules and all possible tie breaks at the five budgets through 50%, the supported intervals still include zero and a nonzero value in every stratum. With all texts checked, only six-source Qwen has a strictly positive interval. Other strata retain some unresolved grades.

## Diagnostic only: temporarily keep unchecked direct grades

The five-project Qwen stratum is the sole direct lead ruled out by its reference. Checking a text replaces its direct grade with the archived reference, even when this reopens a decision. A withdrawal includes a tie, a range containing zero, or a provisional lead for local editing. The percentages below describe the choice of tied texts in this one stratum at 20%.

| Rule | Keep document lead | Exact tie | Open | Local lead | Withdraw | Withdraw with no confirmed error found | Find both errors |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random | 41.25% | 10.10% | 44.14% | 4.52% | 58.75% | 17.21% | 4.62% |
| Opposite grades | 54.71% | 0.00% | 45.29% | 0.00% | 45.29% | 20.38% | 1.19% |
| Abstention | 13.33% | 20.00% | 33.33% | 33.33% | 86.67% | 0.00% | 33.33% |
| Largest weight | 3.33% | 20.00% | 43.33% | 33.33% | 96.67% | 10.00% | 33.33% |
| Combined | 12.24% | 2.45% | 68.18% | 17.13% | 87.76% | 14.69% | 19.23% |
| Width ceiling | 8.33% | 50.00% | 0.00% | 41.67% | 91.67% | 0.00% | 41.67% |

The largest-weight rule draws six of ten tied texts. Of 210 subsets, 203 withdraw the lead, 182 find at least one error, and 70 find both. In 21 subsets an unresolved check alone withdraws the lead. The full reference [−33.33, 0] permits a tie, so even a provisional local lead cannot establish a reversal. The six-source Qwen direct tie, by contrast, misses a positive reference. It remains a tie after the four largest-weight checks.

## Dependence on GIT-DIFF-ADDED

The five-project Qwen rewrite subset contains a false pass on the document-wide edit and a false fail on its local counterpart in a single Git event. Removing the entire event and renormalizing the remaining events gives the following rates. Full assignment spans 48 pairs across both editors, 24 of them Qwen. The table reports Qwen only.

| Qwen population | Events | Pairs | Direct (pp) | Reference (pp) |
|---|---:|---:|---|---|
| Both rewritten | 9 | 13 | [11.11, 11.11] | [-33.33, 0.00] |
| Both rewritten, omit Git event | 8 | 12 | [0.00, 0.00] | [-25.00, 12.50] |
| All assigned | 12 | 24 | [8.33, 8.33] | [-20.83, 12.50] |
| All assigned, omit Git event | 11 | 22 | [0.00, 0.00] | [-18.18, 18.18] |

The broader assignment interval already permits the direct lead. The two populations overlap. RESULTS.json includes every event omission, the per-stratum curves, and the sign probabilities computed for each subset before averaging. See PROTOCOL.md for definitions and commands.
