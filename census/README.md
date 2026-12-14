# LWTR | All eligible RFC rewrites and audit costs

This supplementary analysis extends the one-pair-per-source draw after its results were known. It reuses the original edits. It adds 23 pairs on 14 of the same 24 RFCs and no new sources. Keep the prospective draw and this analysis separate.

## Offline replay

Use Python 3.10 or later with the standard library. Run in the directory containing this file.

```sh
python3 -I -S -B replay.py
python3 -I -S -B tests.py
```

The script checks the release manifest, the two prior archives, the original draw and delivered passages, shuffled reading packets and verbatim quotations. It reconstructs the crossed requests, parses the stored answers, enumerates compatible grades by source, checks budgets and reruns the serial-time simulation. No models, credentials or network access are required. The inputs directory contains the two unchanged earlier releases for standalone use. In the research checkout the script also accepts the original archives in sibling experiment folders. Elapsed times come from stored receipts. Running the replay does not reproduce a model's latency.

## Follow an individual text

- Start with [the 94 positions](rfc47_pairs.csv). Repeated IDs identify the same text within a source. The last two columns distinguish pairs and individual texts retained from the draw.
- Match an ID to [the base packet](blind/all91_E0.jsonl) and [the additional context](context.json) by event. The two extra paragraphs flank the target in the historical RFC and are outside the editing obligation. See [the source notices](blind/SOURCE_NOTICES.md). The original publisher materials and notices retain their terms.
- [Reading A](readings/A.jsonl) and [reading B](readings/B.jsonl) contain start and finish events, candidate quotations and reasons. Each session worked in a separate order under [these instructions](blind/READING.md). The sessions share a model family. They can agree on a mistake. They may recognize recurring source passages. Disagreement or uncertainty stays open. These are model readings.
- [Label ledger](results/labels.csv) gives the signed coefficient c and the reference, timed, a and b grades. The main reference preserves 48 existing grades and uses fresh agreement on the other 43. Timed uses only the fresh agreement on all 91. For older judgments see readings/ in the prospective archive in inputs. [Per-source contributions](results/by_source.csv) give conditional differences in percentage points before averaging over sources. [Omission bounds](results/leave_one_bounds.csv) remove all appearances of each RFC together.
- [Grader outputs](results/predictions.csv) link to the 728 stored replies via job IDs. Blank predictions are unusable. A valid unknown is an abstention. A decision against an open reference is unverified. A false pass accepts a reference failure, and a false rejection rejects a reference pass. Agreement is conditional on the grade being verified, so always report its denominator. [The eight cells](results/factorial.json) include editor strata, paired discrimination and target repair. [Paired contrasts](results/contrasts.csv) vary one factor at a time. Deltas are second minus first in texts. Common counts require a settled reference and two decisions. Each omission removes one RFC from both editors.
- The request settings and texts are in jobs.py, scorer.py and three.py. Inputs and order are bound by read.freeze.json and judge.freeze.json. These are local timestamped digests. The exported response records retain provider-checked public model labels, hashes, client attempts and usage. Raw headers, private deployment aliases and credentials are excluded. Unknown usage is never imputed. Repeated provider-side work cannot be observed.
- For external scoring, export only the user packet and matching instructions for the desired arm from jobs.make(). Keep the ID as a separate join key. The other files contain identities and answer keys.

## Budget interpretation

[Historical stops](results/first_budget.csv) and [all 490 budgets](results/historical_curves.csv) use the earlier 94 distinct texts. That set and the 91 RFC texts are different. A strict ranking excludes zero. In the CSV files, 100, 50 and 25 are probabilities that the remaining width is at most the specified number of percentage points. A missing stopping budget means the target cannot be reached.

[The RFC curves](results/rfc_curves.csv), [stops](results/rfc_stops.csv), [budget summaries](results/budgets.json) and [leave-one-out results](results/omit_source.csv) average uniformly over tied checks. Width gains average the two editor-specific gains. Error discoveries sum counts across editors and concern the new GLM direct run with base evidence. Opposite prioritizes explicit conflicts with the GLM extraction run. Abstain prioritizes either valid abstention. Combined doubles the absolute coefficient on explicit conflicts. This replay prices grade access in checks. It does not use an unknown grade to close an interval.

[Timed replay](results/timing.json) uses fresh readings throughout. The full price of a check is the sum of two observed item times from release through valid submission, including tool and scheduling overhead within the item. For a screen the price is the elapsed time from first dispatch to final receipt, including backoff. The [request-only sensitivity](results/timing_request_only.json) charges the sum of individual request durations instead. Timing is conditional on this execution. The two sessions ran concurrently. Summing times models serial work, so these figures differ from the elapsed batch clock. Policies requiring a global screen cannot begin if that screen exceeds the allocated budget. For mistake discovery, random and weight also pay for the direct grade on each text they inspect. A policy does not skip a costly item to fit the budget. Equal-time outcomes are simulated with 4,096 random tie orders per editor and policy. Monte Carlo standard errors describe tie simulation only, not uncertainty across sources or repeated service calls.

In the standalone archive, the vector figure is included in figures/. To redraw it optionally with Matplotlib, run `python3 figures/gen_fig_rfc_budget.py results/rfc_curves.csv`. The replay itself requires only the standard library.

## Scope

Read [the protocol](PROTOCOL.md) and [results](REPORT.md) together. The same 24 source texts supply the basis for all comparisons. The expanded evidence is available only to the graders. All cells use the same partial reference. The method comparison includes differences in format and quote validation. A shared blind spot can persist across both readings and both grading families. Neither full automation nor agreement establishes semantic truth.
