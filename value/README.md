# Prospective audit of software corrections

This supplement checks how much an audit can gain by prioritizing texts with larger absolute differences in frequency. The primary comparator samples uniformly among nonzero differences, with exactly the same budget. [Protocol](PROTOCOL.md) · [Results](REPORT.md) · [Pre-check forecasts](forecast.freeze.json) · [Assignment ledger](results/ledger.json).

## Offline reproduction

Keep this directory next to the released `prospective`, `population` and `facts` directories. Run the following commands with standard Python (the collection interpreter is recorded in the edit receipt).

```sh
python3 -I -S -B tests.py
python3 -I -S -B replay.py
python3 -I -S -B plan.py --benchmark
python3 -I -S -B posthoc.py
python3 -I -S -B stress.py
```

The first command checks small examples exhaustively. The second verifies the upstream observations, generates the same prompts and selections, checks the stored forecasts before reading the new outcomes, then reproduces the results. It independently checks all final bounds by counting signed successes and unknown assignments. Run in a clean, unmodified release. Never run generated texts as code. The third command verifies each budget from a ledger stripped of the new reference fields. The last two commands check the exploratory format and prose sensitivities separately. For your own audit use `plan.py --input slots.jsonl --percent 20` with one editor and the same five fields as the population planner. Give repeated texts the same ID within a source and include failed assignments as null IDs. The output gives inclusion probabilities and bounds versus the nonzero lottery. It does not assign a universal probability of resolving a new text.

## Sources and timing

- [Python](intake/python_cases/README.md), [command line](intake/cli_cases/README.md) and [databases](intake/db_cases/README.md) document collection, versions and attribution. Retain the source notices and licenses. Codex sessions selected and inspected the changes. The database intake note uses “by hand” for individual inspection as opposed to an automatic search rule. No separate person assigned outcome grades. Old and new records may be restatements. The benchmark does not estimate the prevalence of errors in upstream documentation.
- [Design](design.freeze.json) identifies the local protocol. The [edit receipt](edit.freeze.json) binds source files, eligibility, old training data, rules, analysis and opaque request digests. Preflight verified the supplied answer keys. It did not grade new outputs. The authors selected cases and wrote the matching rules. The corroboration uses other evidence from the same software projects. It is not an independent review of the prose.
- [Predictions](forecast.freeze.json) bind the edits and the retained [responses](edit.replies.json). Fields in the intervals are percentage points. The [results receipt](results.freeze.json) binds the later checked [report](results/report.json) and sensitivity draws. Receipt times are local records. They do not establish public registration. Private credentials, raw transport files and provider-specific code are unnecessary for replay.
- Each request supplied the corrected first passage. The file reference already appeared in the second. Both editing permissions can succeed by applying the supplied change. Each key must appear once with a JSON string. An explicit wrong value fails even if another field is unclear. In the stricter sensitivity check a pass also requires the original positions and exactly two arrows. Neither procedure certifies surrounding prose.
- Policies draw from the same full open pool and round budgets up separately for each editor. A check with no result still costs one. All tie breaks are integrated analytically. Times, prices and human effort are outside this comparison. The project resampling percentiles are descriptive.

