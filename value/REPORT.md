# Prospective check of audit returns

The primary comparison is the gain from checking larger absolute frequency differences before drawing randomly among nonzero differences. Each policy pays for the same 20% of the initial pool, rounded up for each editor. Positive differences below refer to percentage points of width removed. These are expectations over random ordering, conditional on the recorded revisions.

| Scope | Checks | Possible extra gain | Forecast | Observed | Weight | Nonzero lottery |
|---|---:|---:|---:|---:|---:|---:|
| Qwen | 27 | −0.29 to 0.59 | −0.02 | −0.08 | 2.46 | 2.54 |
| GLM | 10 | −0.59 to 1.47 | 0.95 | 1.03 | 4.04 | 3.01 |
| Editor mean | 37 total | −0.44 to 1.03 | 0.47 | 0.48 | 3.25 | 2.77 |

The [protocol](PROTOCOL.md) precedes both the [edit inputs](edit.freeze.json) and the [predictions](forecast.freeze.json). The task contains one genuine correction, restated as a question, and a protected source file. The corrected paragraph was shown. This is a test of audit allocation for two literal fields. A successful check does not validate a whole revision.

All 90 upstream changes (20 projects) were eligible. Each editor had three attempts under each permission. All 1,080 assignments returned valid patches. Of 1,088 recorded attempts, eight rate limits have unknown usage and were retried successfully. Known token use totals 437,329. The initial rule settled 884 passes and four failures. The other 192 slots correspond to 183 charged records (135 Qwen and 48 GLM) or 179 unique records. The independent implementation evidence confirmed 67 pairs of fields. The remaining 112 texts were unresolved under the fixed rule. After every check the document-wide minus local intervals still contain zero, at [−22.22,14.07] for Qwen and [−4.07,0.37] for GLM.

## How much could the forecast get wrong?

In 17 projects the two policies gave every influential text the same probability. The advantage was forced to zero even without looking at the outcomes. Only three projects tested a nontrivial prediction, and only two had an observed advantage.

| Separate project budget | Cases | Forecast | Observed |
|---|---:|---:|---:|
| PostgreSQL | 11 | 1.40 | 1.82 |
| ripgrep | 6 | 3.97 | 4.17 |
| scikit-image | 2 | 0.60 | 0.00 |

The mean absolute error across these three was 0.40 for the notation feature, 1.59 for universal resolution, 1.65 for one pooled rate and 1.99 for zero gain. Across 20 projects it was 0.06, 0.24, 0.25 and 0.30. [Detailed metrics](results/report.json) include bias, rank correlation, threshold decisions, all six budgets and starting and final intervals. The stricter check gives the same outcomes. Leave-one-project gains range from 0.16 to 0.53, leave-one-correction from 0.15 to 0.52 and leave-one-index from 0.23 to 0.52. The paired [project resampling](results/correction.sensitivity.json) endpoints are −0.08 and 1.23. This is a composition diagnostic.

## Exploratory checks after the primary analysis

The pre-specified product rule removed 7.37 points. A [simpler format rule](format.posthoc.json) removed 6.95. Among positive weights, prefer records containing two or more arrows, then break ties randomly. Sorting these groups internally by weight reproduces the product policy. All 111 records with fewer than two arrows were left open. Of the other 68, all but one passed. The product rule largely anticipates the parser. The three records with absolute net counts above one are in the same file. Omitting their three events together makes the primary gain zero.

Three [unparsed texts](semantic.posthoc.json) state an obsolete answer in prose. Treating these as failures changes Qwen’s interval to [−21.85,13.33] and moves the mean gain from 0.479 to 0.475. These examples cannot measure the frequency of errors in prose. Dropping scikit-image leaves only two informative projects, where the universal resolution forecast narrowly beats the feature (MAE 0.303 versus 0.308). The primary grades and forecasts are unchanged.

For comparison, the earlier RFC replay gave gains over nonzero sampling of 31.44, 0.00 and 0.47 points for the 47 source-weighted pairs, the same pairs equally weighted and the full 354 pairs, respectively. Those retrospective grades are conditional on masked model readings. They do not measure the new field-level outcome.
