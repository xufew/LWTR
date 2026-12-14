# Which fixed-budget comparisons survive uncertainty?

This retrospective sensitivity analysis reuses 94 texts. The first number in each cell is the expected paired difference when all 12 unresolved references remain open. Brackets give sharp bounds allowing each unresolved reference to remain open, pass or fail. Positive differences favor the first policy. Every policy spends the same number of checks within a stratum, rounding the 20% budget up separately per stratum.

Weight means largest absolute coefficient first. Abstention means a returned unknown from at least one judge. A read costs one check even if its reference remains open. Width reduction averages four strata in percentage points. Direct errors are totals across strata, counting both false passes and false fails. Expected counts can be fractional.

## Full panel and event omissions

Each omission removes every replicate and permission of that event from every editor in its panel. We reconstruct event weights, text counts, scores, tie groups and budgets on the remaining assignments. The other panel remains in the estimate.

| Omission | Checks | Open texts | Width, weight − random (pp) | Errors, abstention − random | Errors, abstention − weight |
|---|---:|---:|---:|---:|---:|
| None | 21 | 12 | +18.5484 [+16.4615, +20.5631] | +0.8986 [-0.4825, +1.8395] | +2.4714 [+1.2929, +3.7544] |
| CLICK-CALLBACK-ARGS | 19 | 12 | +17.8356 [+15.6103, +19.8453] | +1.3947 [+0.0500, +2.5879] | +3.1500 [+2.0833, +4.6712] |
| CLICK-OPTION-NAME | 19 | 7 | +16.9939 [+16.1890, +18.4249] | +0.8391 [+0.1763, +1.1801] | +2.5944 [+1.5278, +3.2444] |
| FLASK-AS-VIEW | 19 | 12 | +17.7034 [+15.5964, +19.7270] | +0.7470 [-0.5409, +1.6068] | +2.2929 [+1.1607, +3.5403] |
| FLASK-QUERY-STRING | 19 | 12 | +17.8356 [+15.6103, +19.8453] | +0.9780 [-0.3667, +1.9629] | +2.7333 [+1.6667, +4.0462] |
| GIT-DIFF-ADDED | 20 | 12 | +18.3721 [+16.2651, +20.6632] | +0.1601 [-1.1312, +1.1485] | +2.4714 [+1.2679, +3.7794] |
| GIT-HOOK-REF-UPDATE | 19 | 10 | +20.0952 [+17.9882, +20.6739] | +0.7659 [-0.0864, +1.6068] | +2.2333 [+2.0833, +3.3833] |
| NODE-HTTP-SETHEADERS | 20 | 12 | +18.3907 [+16.3037, +20.5738] | +1.1294 [-0.2293, +2.0478] | +2.9000 [+1.7333, +4.1500] |
| NODE-NET-ADDRESS | 20 | 12 | +17.8797 [+15.7927, +19.6268] | +0.9021 [-0.4755, +1.7696] | +2.5429 [+1.4357, +3.8203] |
| NODE-QUERY-DECODER | 19 | 12 | +17.7034 [+15.5964, +19.7270] | +0.7470 [-0.5409, +1.5689] | +2.2929 [+1.1607, +3.5024] |
| REQUESTS-HISTORY | 19 | 12 | +18.2144 [+16.1074, +20.6739] | +0.7659 [-0.5030, +1.6068] | +2.2333 [+1.0417, +3.3833] |
| REQUESTS-JSON-STATUS | 19 | 12 | +17.8356 [+15.6103, +19.8453] | +0.8391 [-0.5056, +1.7167] | +2.5944 [+1.5278, +3.8000] |
| MPL-CALLBACK | 20 | 9 | +19.7321 [+17.9640, +21.7468] | +1.0483 [-0.3278, +1.7594] | +2.2509 [+1.0973, +3.0922] |
| MPL-PROJECTION | 20 | 12 | +16.8502 [+14.3529, +18.8649] | +0.4244 [-0.9517, +1.1355] | +0.9464 [-0.2071, +2.0794] |
| PY-SITE-USER | 20 | 11 | +20.2183 [+17.9640, +22.2329] | +0.5932 [-0.5607, +1.5350] | +1.7541 [+0.7255, +3.1179] |
| PY-SSL-DEFAULTS | 20 | 11 | +20.2183 [+17.9640, +22.2329] | +0.9372 [-0.4389, +1.8705] | +2.0426 [+0.8890, +3.3005] |
| SK-VOTE-WEIGHTS | 20 | 12 | +15.3571 [+14.0751, +17.3718] | +1.0244 [-0.3295, +1.8910] | +2.8381 [+1.6095, +3.7377] |
| SP-VORONOI-POINTS | 20 | 12 | +16.8502 [+14.3529, +18.8649] | +1.0791 [-0.2969, +2.1236] | +1.6012 [+0.4476, +3.0675] |

## Source families

As a broader check, remove all events with a common source prefix within the panel. These nine omission scenarios overlap the event checks above. The two Python events, for example, leave together under PY.

| Omission | Checks | Open texts | Width, weight − random (pp) | Errors, abstention − random | Errors, abstention − weight |
|---|---:|---:|---:|---:|---:|
| CLICK | 18 | 7 | +16.6401 [+15.8351, +18.1273] | +1.3192 [+0.6424, +1.6601] | +3.2000 [+2.1500, +3.8500] |
| FLASK | 17 | 12 | +17.0008 [+14.7673, +18.9056] | +0.7909 [-0.4364, +1.6763] | +2.5667 [+1.5833, +3.8278] |
| GIT | 19 | 10 | +21.7017 [+19.2734, +22.2804] | +0.1826 [-0.7265, +1.1295] | +2.4833 [+2.3333, +3.7583] |
| NODE | 18 | 12 | +17.0901 [+14.9831, +18.9874] | +0.9742 [-0.3364, +1.7205] | +2.6500 [+1.5417, +3.8303] |
| REQUESTS | 18 | 12 | +17.8910 [+15.6575, +20.6669] | +0.6525 [-0.6020, +1.4652] | +2.2889 [+1.0934, +3.3833] |
| MPL | 18 | 9 | +18.4970 [+16.3965, +20.5117] | +0.5352 [-0.8330, +1.1709] | +1.0394 [-0.0725, +1.8390] |
| PY | 18 | 10 | +20.2455 [+17.7358, +22.2602] | +0.5077 [-0.6462, +1.4648] | +0.5714 [-0.4571, +1.9544] |
| SK | 20 | 12 | +15.3571 [+14.0751, +17.3718] | +1.0244 [-0.3295, +1.8910] | +2.8381 [+1.6095, +3.7377] |
| SP | 20 | 12 | +16.8502 [+14.3529, +18.8649] | +1.0791 [-0.2969, +2.1236] | +1.6012 [+0.4476, +3.0675] |

## What changes first?

- Extra width removed by weight over random. The difference stays strictly positive under all completions for 17 of 17 event omissions. The smallest lower bound occurs without SK-VOTE-WEIGHTS, at +15.3571 [+14.0751, +17.3718].
- Extra direct errors detected by abstention over random. The difference stays strictly positive under all completions for 2 of 17 event omissions. The smallest lower bound occurs without GIT-DIFF-ADDED, at +0.1601 [-1.1312, +1.1485].
- Extra direct errors detected by abstention over weight. The difference stays strictly positive under all completions for 16 of 17 event omissions. The smallest lower bound occurs without MPL-PROJECTION, at +0.9464 [-0.2071, +2.0794].

A priority that narrows uncertainty can still miss errors. The full-panel advantage of abstention over random for finding errors can change sign with unresolved grades alone. Its advantage over weight can change sign after removing MPL-PROJECTION. Deleting one event can change how many checks a policy receives as well as which texts it selects.

## Calculation

Before opening any reference, compute each text's selection probability under each rule. Texts above the cutoff have probability one. A tie of t texts for b remaining checks gives each probability b/t. The probability is zero below the cutoff. Selection is without replacement. Because these outcomes add over texts, marginal probabilities suffice.

For width, multiply the difference in probabilities by the absolute text coefficient, by 100 divided by the number of strata, and by an indicator that the reference is settled. For error counts, multiply the probability difference by an indicator that a settled reference contradicts a direct pass or fail. A direct abstention or missing judgment supplies no confirmed error. The same candidate reference applies to both policies and every occurrence of the same text in a source event, including appearances under different editors.

Sum contributions for a shared text before optimizing over its three possible labels. Hold settled references fixed. For each contrast add the minimum contribution from each open text to the settled total for the lower bound, or each maximum for the upper bound. Each endpoint is attainable because the admissible set imposes no cross-text constraints. Different contrasts may require different completions. SENSITIVITY.json lists one attaining assignment per full-panel endpoint. The ranges describe this finite panel under the allowed labels. They have no sampling interpretation.

## Reproduction

Run the following commands from this directory with Python 3.9+ and its standard library.

~~~sh
python3 -I -S -B sensitivity.py verify
python3 -I -S -B sensitivity.py run --input RECORDS.jsonl --output /tmp/paired-bounds.json
~~~

Verification checks the published audit contrasts, all 531,441 possible full-panel label assignments via exact counting, each endpoint witness, and a test case with a shared text and opposing direct grades across editors. The portable analysis function sensitivity.analyze(rows, percent=20) follows the assignment schema in PROTOCOL.md. It returns the overall results and leave-event-out checks. It marks omissions that would empty a stratum as unavailable. Prefix-family omissions apply only to the archive.
