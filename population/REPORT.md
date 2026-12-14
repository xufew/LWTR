# What changes when the same revisions are reweighted?

This is an exploratory analysis after the original RFC study and census. No editor requests were added. Counts and labels in the earlier releases stay fixed.

## A check before requesting any grades

The absolute normalized coefficient of a text, in percentage points, is the interval width settled by a successful check. For a fixed budget and review order, subtract the random inclusion probability from the policy inclusion probability and multiply by this width. Summing only positive products bounds the possible extra gain over random order. Negative products alone give the lower bound. Each unknown grade can either settle or stay open. Known outcomes fix their terms. This calculation needs the observed assignments, the target weights and tie rules. It makes no prediction about correctness and assumes the order does not adapt to earlier outcomes.

| Target | Checks | Random | Weight | Extra | Prior cap | Ceiling with known resolvability | Direct errors found, random / weight |
|---|---:|---:|---:|---:|---:|---:|---:|
| 47 pairs, equal eligible RFCs | 19 | 37.35 | 69.23 | 31.89 | 55.40 | 71.15 | 1.67 / 0.00 |
| 47 pairs, equal pairs | 19 | 35.95 | 36.37 | 0.41 | 0.46 | 40.40 | 1.67 / 1.70 |
| 47 pairs, contribution using 177 per editor | 19 | 4.78 | 4.83 | 0.05 | 0.06 | 5.37 | 1.67 / 1.70 |
| 354 pairs, equal RFCs | 36 | 9.23 | 9.93 | 0.69 | 1.01 | 10.73 | 3.72 / 3.67 |

Gains are mean width reductions over editors, in percentage points, computed before rounding. The prior cap uses only selection probabilities and coefficients. In contrast, the ceiling is an absolute gain from a policy that knows which checks settle a grade. The first three rows share 91 texts. Their initial widths average 194.87, 191.30 and 25.42 points. The third row describes only the selected pairs' contribution. The last starts at 48.59 after site matching and covers all assignments. The same nominal budget of 20% yields 9 and 10 checks in the selected sample and 19 and 17 in the full one. Error totals sum over editors.

The full audit has 174 editor-specific records. Of those, 168 have absolute multiplicity one, two have multiplicity two and four cancel. For Qwen, dropping cancellations makes weight and random order coincide. For GLM only two records then differ in weight. If we also know which census references settled, the advantage is between 0.61 and 0.83 points before the additional readings. The final 0.69 points is conditional on these particular references.

## Is the permission difference determined?

| Editor | Site only | Plus census | Plus new readings | Model grades needed to lose sign | Any grades | RFCs |
|---|---|---|---|---:|---:|---:|
| Qwen | [−25.42, 25.42] | [−13.56, 15.82] | [2.26, 7.34] | 4 | 2 | 2 |
| GLM | [−27.12, 19.21] | [−14.12, 6.21] | [−3.39, −0.56] | 1 | 1 | 1 |

Each editor has 177 local and 177 document-wide assignments. Known pass differences are +6 and −4 respectively. The unresolved net counts range from −2 to +7 and −2 to +3. Each percentage uses the full denominator. There are 173 different site-open source-texts because one ID on RFC 4294 occurs under both editors. The census supplies 91 labels, three cancellations require no new reading and two masked model sessions assessed each of the remaining 79. The sessions agreed on 62 passes, 12 failures and one unknown. Four disagreements stay open.

The full Qwen interval excludes zero in all 59 single-source omissions. GLM loses its direction on removal of RFC 5496 or RFC 7139. Separately, resampling 59 whole RFCs with replacement 20,000 times under seed 1214 gives outer endpoint percentiles of [−5.65, 14.69] and [−7.34, 2.26]. These are the 500th lower endpoint and 19,500th upper endpoint in sorted order. The check varies source composition only. A conditional sign need not generalize.

## Which errors do the screens find?

The masked readings identify 20 failures across nine standards. Direct GLM grading rejects two, accepts the other 18 and produces one invalid reply among the reference passes. Extraction rejects one, accepts 15 and abstains on four failures. In the 173-item check, direct grading gets 137 decisions right, against 136 for accepting every text. The high correct count mainly reflects how many references pass. Only the texts still open after the site rule appear here. The same model family produced both sets of masked readings, which may share interpretation errors.
