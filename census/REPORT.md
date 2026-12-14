# Supplementary replay of all eligible RFC pairs

The 47 pairs represent 24 RFCs. The first draw contributed 48 grades. The 23 remaining pairs added 43 texts. All results condition on the same edits. The earlier prospective tables are unchanged.

| Grade set | Pass | Fail | Open |
|---|---:|---:|---:|
| Original draw | 39 | 4 | 5 |
| Additional texts | 35 | 4 | 4 |
| Census preserving archived grades | 74 | 8 | 9 |
| Full timed rereading | 73 | 8 | 10 |

## Which decision changes?

The initial draw, the census and the full rereading answer different questions. With all repeats, the Qwen interval excludes zero if the prior grades are retained. Removing RFC 1542 puts zero back in the interval. The timed rereading also reopens the document-wide version of RFC 3530. Both readings accepted the owner correction but were unsure whether holding a filehandle implies already having it open. Only one of 48 archived grades changes.

| Grades | Editor | Full interval (pp) | Checks to sign, random | Checks to sign, weight |
|---|---|---:|---:|---:|
| a | GLM | [-1.28, 10.26] | unreachable | unreachable |
| a | Qwen | [-3.85, 7.69] | unreachable | unreachable |
| b | GLM | [-3.85, 7.69] | unreachable | unreachable |
| b | Qwen | [0.00, 11.54] | unreachable | unreachable |
| reference | GLM | [-8.97, 10.26] | unreachable | unreachable |
| reference | Qwen | [1.28, 14.10] | 42.00 | 40.86 |
| timed | GLM | [-8.97, 10.26] | unreachable | unreachable |
| timed | Qwen | [-6.41, 14.10] | unreachable | unreachable |

## Width and mistakes at 19 checks

Gain averages two reductions in percentage points. FP and FR sum expected false passes and false rejections found for the new GLM direct run with E0. Neither an abstention nor an invalid answer is counted as a mistake.

| Grades | Priority | Gain | FP | FR | Total errors |
|---|---|---:|---:|---:|---:|
| reference | random | 37.35 | 1.67 | 0.00 | 1.67 |
| reference | opposite | 37.35 | 1.67 | 0.00 | 1.67 |
| reference | abstain | 42.38 | 0.10 | 0.00 | 0.10 |
| reference | weight | 69.23 | 0.00 | 0.00 | 0.00 |
| reference | combined | 69.23 | 0.00 | 0.00 | 0.00 |
| timed | random | 36.54 | 1.67 | 0.00 | 1.67 |
| timed | opposite | 36.54 | 1.67 | 0.00 | 1.67 |
| timed | abstain | 42.38 | 0.10 | 0.00 | 0.10 |
| timed | weight | 66.35 | 0.00 | 0.00 | 0.00 |
| timed | combined | 66.35 | 0.00 | 0.00 | 0.00 |

Across 24 source omissions, weight priority removed 29.75 to 34.08 more points than random checks. The sources at the extremes were RFC4028-E632 and RFC3530-E2613.

## Eight graders on the same 91 texts

E0 gives the original excerpt and correction. E1 adds the same two nearby paragraphs to both methods. Unknown references stay open under both conditions. The six columns from Correct through Unverified partition all assignments. Detected counts failures rejected by the grader. Pairs requires both sides of a known opposing pair to be correct.

| Grader | Correct | FP | FR | Abstain | Invalid | Unverified | Detected | Pairs | Known tokens | Median job s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GLM/direct/E0 | 73 | 8 | 0 | 0 | 1 | 9 | 0/8 | 0/1 | 70299 | 3.26 |
| GLM/direct/E1 | 73 | 8 | 0 | 0 | 1 | 9 | 0/8 | 0/1 | 86141 | 3.37 |
| GLM/structured/E0 | 54 | 8 | 0 | 21 | 0 | 8 | 0/8 | 0/1 | 125667 | 7.07 |
| GLM/structured/E1 | 66 | 7 | 0 | 9 | 0 | 9 | 0/8 | 0/1 | 141809 | 7.04 |
| Qwen/direct/E0 | 72 | 8 | 2 | 0 | 0 | 9 | 0/8 | 0/1 | 71430 | 6.65 |
| Qwen/direct/E1 | 60 | 7 | 9 | 0 | 6 | 9 | 1/8 | 0/1 | 105286 | 9.55 |
| Qwen/structured/E0 | 62 | 7 | 0 | 11 | 3 | 8 | 0/8 | 0/1 | 118306 | 22.74 |
| Qwen/structured/E1 | 49 | 8 | 0 | 21 | 4 | 9 | 0/8 | 0/1 | 136632 | 26.04 |

The 762 client attempts include 34 rate limits. 728 jobs returned text, and 713 passed the parser. Known tokens total 855,570. Usage is missing on 34 attempts. The run spanned 1818.32 s. Of 96 identical GLM requests across studies, 94 retained both joint label and parser status. See results/repeat.csv.

## What changes one factor at a time?

Only correct decisions on the common set count toward the first-only and second-only columns. Changes in coverage and mistakes use all settled texts. See results/contrasts.csv for all 24 omissions.

| First | Second | Common | Only first correct | Only second correct | Coverage change | Mistake change |
|---|---|---:|---:|---:|---:|---:|
| GLM/direct/E0 | Qwen/direct/E0 | 81 | 2 | 0 | 1 | 2 |
| GLM/direct/E0 | GLM/structured/E0 | 61 | 0 | 0 | -19 | 0 |
| GLM/direct/E0 | GLM/direct/E1 | 80 | 0 | 0 | 0 | 0 |
| GLM/direct/E1 | Qwen/direct/E1 | 75 | 9 | 1 | -5 | 8 |
| GLM/direct/E1 | GLM/structured/E1 | 72 | 0 | 0 | -8 | -1 |
| GLM/structured/E0 | Qwen/structured/E0 | 53 | 0 | 0 | 7 | -1 |
| GLM/structured/E0 | GLM/structured/E1 | 57 | 0 | 0 | 11 | -1 |
| GLM/structured/E1 | Qwen/structured/E1 | 52 | 0 | 0 | -16 | 1 |
| Qwen/direct/E0 | Qwen/structured/E0 | 69 | 0 | 2 | -13 | -3 |
| Qwen/direct/E0 | Qwen/direct/E1 | 76 | 7 | 1 | -6 | 6 |
| Qwen/direct/E1 | Qwen/structured/E1 | 54 | 1 | 6 | -19 | -8 |
| Qwen/structured/E0 | Qwen/structured/E1 | 46 | 0 | 0 | -12 | 1 |

## How much machine time did checking take?

Two concurrent sessions took 421.08 s elapsed. Summing both item clocks gives 826.73 s, with median 8.96 s and p95 10.64 s per double reading. The table uses fresh grades only. Cost includes the required screens and retry waits. Mistake discovery also charges any direct grade needed for that text. Figures below simulate serial checks under uniform tie breaking with fixed recorded times.

| Budget | Policy | Width checks | Gain (pp) | Width s | pp/min | Error checks | Errors | Error s | Errors/h |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| nominal20 | random | 19.00 | 36.33 | 172.61 | 12.63 | 19.00 | 1.70 | 388.38 | 15.73 |
| nominal20 | opposite | 19.00 | 36.72 | 2566.84 | 0.86 | 19.00 | 1.68 | 2566.84 | 2.36 |
| nominal20 | abstain | 19.00 | 42.36 | 2564.89 | 0.99 | 19.00 | 0.10 | 2564.89 | 0.14 |
| nominal20 | weight | 19.00 | 66.37 | 177.16 | 22.48 | 19.00 | 0.00 | 299.20 | 0.00 |
| nominal20 | combined | 19.00 | 66.35 | 2571.38 | 1.55 | 19.00 | 0.00 | 2571.38 | 0.00 |
| time20 | random | 17.11 | 32.68 | 155.31 | 12.63 | 8.49 | 0.83 | 117.50 | 25.37 |
| time20 | opposite | setup exceeds budget in at least one editor | — | — | — | — | — | — | — |
| time20 | abstain | setup exceeds budget in at least one editor | — | — | — | — | — | — | — |
| time20 | weight | 16.60 | 58.00 | 154.64 | 22.50 | 10.10 | 0.00 | 129.90 | 0.00 |
| time20 | combined | setup exceeds budget in at least one editor | — | — | — | — | — | — | — |
| time50 | random | 44.50 | 85.52 | 404.19 | 12.69 | 20.41 | 1.84 | 352.27 | 18.81 |
| time50 | opposite | setup exceeds budget in at least one editor | — | — | — | — | — | — | — |
| time50 | abstain | setup exceeds budget in at least one editor | — | — | — | — | — | — | — |
| time50 | weight | 44.31 | 116.39 | 402.86 | 17.34 | 26.25 | 1.07 | 390.54 | 9.88 |
| time50 | combined | setup exceeds budget in at least one editor | — | — | — | — | — | — | — |
| time100 | random | 91.00 | 175.00 | 826.73 | 12.70 | 39.89 | 3.46 | 766.69 | 16.22 |
| time100 | opposite | setup exceeds budget in at least one editor | — | — | — | — | — | — | — |
| time100 | abstain | setup exceeds budget in at least one editor | — | — | — | — | — | — | — |
| time100 | weight | 91.00 | 175.00 | 826.73 | 12.70 | 45.68 | 4.94 | 787.02 | 22.59 |
| time100 | combined | setup exceeds budget in at least one editor | — | — | — | — | — | — | — |

Time budgets are fractions of the full double-reading time within each editor. The item budget nominal20 counts 9 plus 10 checks. Ratios use the mean benefit divided by mean cost. No difference here is a population effect or a measure of expert effort.
