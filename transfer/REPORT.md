# Checking the reported answer and allocating the next check

## Earlier corrections, retrospective

We checked 179 distinct revisions. The controls include 360 correct/incorrect pairs and 270 indeterminate passages. The Both column counts pairs with two correct decisions. Skip counts abstentions on determinate items. Forced counts decisions on indeterminate items.

| Reading | Pass | Fail | Open | Both | False pass | False rejection | Skip | Forced |
|---|---|---|---|---|---|---|---|---|
| frozen | 67 | 0 | 112 | 90 | 0 | 0 | 540 | 0 |
| literal | 160 | 5 | 14 | 174 | 0 | 0 | 372 | 168 |
| GLM | 173 | 6 | 0 | 354 | 1 | 5 | 0 | 8 |
| Qwen | 176 | 3 | 0 | 359 | 1 | 0 | 0 | 0 |
| agreement | 173 | 3 | 3 | 351 | 1 | 0 | 8 | 0 |
| boundary | 173 | 3 | 3 | 351 | 0 | 0 | 9 | 0 |

Of the original 112 open records, under agreement 107 matched both fields, three retained the superseded answer and two remained open. Another record originally graded as a pass became unresolved. The three superseded values had already been inspected. On a wrong fd escape sequence both extractors dropped the last character. The boundary sensitivity was designed after seeing this event.

| Reading | Nonzero | Weight | Extra | Qwen bounds | GLM bounds |
|---|---|---|---|---|---|
| frozen | 2.774 | 3.253 | 0.479 | [-22.222, 14.074] | [-4.074, 0.370] |
| literal | 6.468 | 7.070 | 0.602 | [-5.185, -0.000] | [-0.000, -0.000] |
| GLM | 7.006 | 7.593 | 0.587 | [-0.000, -0.000] | [-0.000, -0.000] |
| Qwen | 7.006 | 7.593 | 0.587 | [-1.111, -1.111] | [-0.000, -0.000] |
| agreement | 6.891 | 7.481 | 0.590 | [-1.111, -0.000] | [-0.000, -0.000] |

## New projects, prospective

All 219 submitted corrections from 102 projects met the eligibility criteria. 73 projects had one correction. The style requests were 99 inline and 120 prose. We assigned 4,380 edits. The fixed denominator includes failures. [Protocol](TRANSFER.md) · [Grade-free predictions](prediction.freeze.json) · [All project results](projects.csv).

We checked 986 distinct revisions. The controls include 524 correct/incorrect pairs and 393 indeterminate passages. The Both column counts pairs with two correct decisions. Skip counts abstentions on determinate items. Forced counts decisions on indeterminate items.

| Reading | Pass | Fail | Open | Both | False pass | False rejection | Skip | Forced |
|---|---|---|---|---|---|---|---|---|
| frozen | 17 | 0 | 969 | 131 | 0 | 0 | 786 | 0 |
| literal | 281 | 3 | 702 | 262 | 0 | 0 | 524 | 262 |
| GLM | 905 | 27 | 54 | 517 | 0 | 7 | 0 | 12 |
| Qwen | 903 | 28 | 55 | 523 | 0 | 1 | 0 | 0 |
| agreement | 893 | 17 | 76 | 510 | 0 | 0 | 14 | 0 |
| boundary | 890 | 17 | 79 | 510 | 0 | 0 | 14 | 0 |

Every prior and transfer check here concerns a reported answer and a file reference. A pair of agreeing spans can repeat the same error. No estimate of whole-document factual accuracy follows from these tables.

### At 20% of each editor’s open pool

Before and After give the pass-rate difference in percentage points, document-wide minus local, before checks and after exhausting the pool. The three right columns report width removed at 20% under two policies and the difference for each editor. This is an expectation over uniform tie breaking. Width reduction is insensitive to which way a grade is settled.

| Reading | Editor | Open pool | Budget | Before | After | Nonzero | Weight | Extra |
|---|---|---|---|---|---|---|---|---|
| frozen | GLM | 459 | 92 | [-22.740, 23.014] | [-21.279, 22.922] | 0.351 | 0.075 | -0.276 |
| frozen | Qwen | 614 | 123 | [-28.311, 27.763] | [-28.311, 27.763] | 0.000 | 0.000 | 0.000 |
| literal | GLM | 459 | 92 | [-22.740, 23.014] | [-16.804, 14.155] | 3.344 | 5.669 | 2.325 |
| literal | Qwen | 614 | 123 | [-28.311, 27.763] | [-21.826, 20.274] | 3.212 | 4.126 | 0.914 |
| GLM | GLM | 459 | 92 | [-22.740, 23.014] | [-6.393, -1.370] | 9.207 | 15.527 | 6.320 |
| GLM | Qwen | 614 | 123 | [-28.311, 27.763] | [-0.183, 0.457] | 12.745 | 18.208 | 5.464 |
| Qwen | GLM | 459 | 92 | [-22.740, 23.014] | [-6.393, -1.187] | 9.166 | 15.518 | 6.352 |
| Qwen | Qwen | 614 | 123 | [-28.311, 27.763] | [-0.548, -0.091] | 12.787 | 18.391 | 5.605 |
| agreement | GLM | 459 | 92 | [-22.740, 23.014] | [-7.123, -0.548] | 8.856 | 14.756 | 5.900 |
| agreement | Qwen | 614 | 123 | [-28.311, 27.763] | [-0.822, 0.731] | 12.535 | 18.096 | 5.561 |

The primary contrast is **5.731 pp**. Its pre-check range was [-4.972, 11.072]. The forecast from old text features gave 6.051 pp. Boundary sensitivity gave 5.745 pp.

### Width removed at every budget, agreement reading

| Budget | random | nonzero | rounds | weight | format | resolution | format_weight | product | oracle |
|---|---|---|---|---|---|---|---|---|---|
| 5% | 2.358 | 2.687 | 2.771 | 5.883 | 2.211 | 2.231 | 3.943 | 5.719 | 6.210 |
| 10% | 4.716 | 5.373 | 5.542 | 10.533 | 4.866 | 5.037 | 9.038 | 10.407 | 11.142 |
| 20% | 9.387 | 10.695 | 11.032 | 16.426 | 10.252 | 10.597 | 15.869 | 16.277 | 17.078 |
| 30% | 14.103 | 16.068 | 16.627 | 20.950 | 15.690 | 16.209 | 20.778 | 20.910 | 22.009 |
| 50% | 23.446 | 26.713 | 27.534 | 29.909 | 26.464 | 27.329 | 29.796 | 30.212 | 31.781 |
| 100% | 46.849 | 46.849 | 46.849 | 46.849 | 46.849 | 46.849 | 46.849 | 46.849 | 46.849 |

The oracle ranks texts by realized width removed. It has access to the outcomes. Rounds gives each correction one positive-weight draw per round. Format ranks records with two or more arrows first among nonzero records. Product multiplies the absolute coefficient by the development probability. See [all curves and costs](budgets.csv).

### Separate project budgets

| Projects | Count | Zero MAE | All settle MAE | Common MAE | Feature MAE | Feature best |
|---|---|---|---|---|---|---|
| diagnostic | 102 | 4.700 | 1.031 | 1.107 | 1.056 | False |
| opportunity | 55 | 8.716 | 1.911 | 2.053 | 1.959 | False |

Opportunity restricts to projects in which selection probabilities differ for at least one positive weight. A project with identical probabilities has zero gain and zero forecast error by construction. Errors are mean absolute errors in percentage points. Project budgets and pooled budgets answer different questions.

### Composition and possible loss of decisions

| Sensitivity | Result (pp) |
|---|---|
| omit_project | [5.404, 5.988] |
| omit_event | [5.489, 5.802] |
| omit_repeat | [3.980, 5.652] |
| quantiles | [4.467, 7.108] |
| inline request, fresh budgets | 0.000 |
| prose request, fresh budgets | 10.469 |
| Reopen up to 1 | [5.484, 5.744] |
| Reopen up to 10 | [4.074, 5.861] |
| Reopen up to 2 | [5.272, 5.757] |
| Reopen up to 20 | [2.853, 5.990] |
| Reopen up to 5 | [4.779, 5.796] |

The minimum number of settled agreement records whose removal can erase a positive gain is 58. The quantiles describe 2,000 paired project resamples. They do not cover variation across new services, fresh generations, or new annotation rules. [Reopening assumptions](SUPPLEMENT.md).

### Allocation costs at 20% under agreement

| Policy | Checks | Settled | Unresolved | Fail | Known tokens | Service seconds | pp / 1k tokens |
|---|---|---|---|---|---|---|---|
| random | 215.000 | 199.168 | 15.832 | 4.007 | 32980.245 | 386.340 | 0.285 |
| nonzero | 215.000 | 197.985 | 17.015 | 4.341 | 32993.614 | 384.635 | 0.324 |
| rounds | 215.000 | 196.880 | 18.120 | 3.796 | 32995.476 | 389.167 | 0.334 |
| weight | 215.000 | 200.732 | 14.268 | 2.696 | 32999.602 | 393.297 | 0.498 |
| format | 215.000 | 192.903 | 22.097 | 4.746 | 33052.487 | 382.363 | 0.310 |
| resolution | 215.000 | 197.094 | 17.906 | 6.139 | 32975.086 | 378.111 | 0.321 |
| format_weight | 215.000 | 195.879 | 19.121 | 3.296 | 33085.757 | 391.915 | 0.480 |
| product | 215.000 | 197.468 | 17.532 | 3.453 | 33016.505 | 390.084 | 0.493 |
| oracle | 215.000 | 215.000 | 0.000 | 3.049 | 33035.014 | 390.345 | 0.517 |

Charges split the cost of a stored batch evenly among its records. The numerator is the mean across editors and the token denominator sums both editor audits. No re-batching, staffing or monetary cost is inferred.

### Collection accounting

| Phase | Requests | Attempts | Completed | Limited | Unknown usage | Known tokens | Service seconds |
|---|---|---|---|---|---|---|---|
| Earlier extraction | 294 | 294 | 294 | 0 | 0 | 213801 | 2064.966 |
| New editing | 2280 | 2281 | 2280 | 1 | 1 | 1006897 | 17031.892 |
| New extraction | 608 | 608 | 608 | 0 | 0 | 376615 | 4250.912 |

A total of 4,341 patches were delivered. The 34 invalid replacements all came from GLM under document-wide permission. Five local patches included the restricted second field, four returning it unchanged. These 39 rejections came from 15 requests. Six other patches left the faulty passage unchanged. This yielded 2,206 exact matches, 45 initial failures and 2,129 open assignments. Of the open assignments, 2,122 came from the prose condition. The checker rejected 10 GLM and 11 Qwen spans that did not match the supplied passages.

## What changes the conclusion?

- At 20% the agreement-based gain is positive for 51 out of the 55 informative project budgets, zero for one and negative for three. The feature forecast has higher error than assuming full resolution. Multiplying by the fitted probability can break ties in the integer weights here, but cannot reverse two unequal positive weights.
- Under the original binding rule, weight priority removed 0.138 points less than the nonzero lottery. The gain depends on what the grader can settle, particularly on the prose requests. The two styles were assigned to different corrections.
- [All mismatches](results/mismatch.json) include six number words, five unit expressions, two articles and one each involving quotation marks, a letter case difference, grouping digits, or selecting a module instead of a key. None of these extracted values repeated the original error literally. Withholding all 17 would give 5.771 points. A mismatch count cannot be used as an estimate of factual errors.
- [Paired delivery](results/paired.json) drops both members if either patch was rejected. In this exploratory comparison the agreement gain becomes 5.746 points. The GLM interval changes from [−7.123, −0.548] to [−4.541, 2.081] and the Qwen interval from [−0.822, 0.731] to [−0.914, 0.640]. Neither permission wins under every treatment of delivery failures.
