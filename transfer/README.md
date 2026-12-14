# When does checking a revision narrow a comparison?

The [results](REPORT.md) separate two questions. Can an automatic reader identify the value a revision asserts? Once it can, does checking the largest coefficients first remove materially more uncertainty than a lottery that already skips cancelling texts?

## Offline verification

Keep the released `transfer/`, `value/`, `prospective/`, `facts/` and `population/` directories together. From this directory, run

```sh
python3 -I -S -B tests.py
python3 -I -S -B replay.py
python3 -I -S -B paired.py
python3 -I -S -B mismatch.py
```

The tests exhaust small audits, including ties, empty pools and cancelling records. Replay uses ordinary Python, stored inputs and responses. It rebuilds the earlier readings and controls, checks the corroborating evidence and eligibility for the transfer study, reconstructs request hashes, predictions and selection probabilities, then recomputes outcomes. An independent count using signed assignments and rational tie probabilities checks both endpoints, both lotteries, weight priority and the hindsight ceiling. The scripts fail if an existing result differs. No downloaded program or model output is run. Source downloads and live model access are unnecessary.

A third command checks [paired delivery](results/paired.json). During collection, after seeing invalid patches concentrated in one condition, we added this exploratory analysis. It removes both arms of a matched attempt if either patch was missing, malformed or disallowed. It recomputes the denominator and budget per editor on the remaining matched attempts. This post-assignment subset does not replace the primary analysis.

The last command reconstructs the [17 string mismatches](results/mismatch.json) after inspecting the new outcomes. It checks the original and extracted strings, then computes two hypothetical extremes in which we reopen every mismatch or credit all of them. This diagnostic retains all selection probabilities. Neither extreme changes the original results.

## Where to find the evidence

- [Earlier study](../value/README.md), [recheck design](RECHECK.md), [original extraction receipt](prior.freeze.json), [results](prior/report.json) and [every reading](prior/ledger.json). The three previously discussed superseded values and all 179 distinct revisions enter. The grade attached to each text in the earlier study is unchanged.
- [Transfer design](TRANSFER.md), [plan receipt](plan.freeze.json) and [two supplementary checks](SUPPLEMENT.md). The boundary rule was devised on a shared development error. We report its transfer separately. The original agreement procedure remains primary.
- [Python](intake/python/), [tools](intake/tools/) and [data systems](intake/data/) contain the source records, extraction rules and attribution. Retain the notices. [Inputs](inputs.json) give all retained events, exclusions and reconstructed values. Upstream fixes are real, the two-passage tasks are constructed from them. Codex sessions selected the sources and implemented the reference checks. No independent reader verified the meaning of every model response.
- The [edit receipt](edit.freeze.json) commits to the inputs, code and request hashes. [Editing responses](edit.replies.json) include failures. The [prediction receipt](prediction.freeze.json) binds those responses and all policies before the [extraction receipt](extract.freeze.json) and [extraction responses](extract.replies.json). The [result receipt](results.freeze.json) binds the primary report, ledger and sensitivity draws. These are local timestamps and checksums. They do not establish public registration.
- The [ledger](results/ledger.json) joins assignments to text identifiers, grades, extracted spans, controls and per-record costs. For exact matches and unchanged targets the text is recoverable from the source record and stored patch. [Results](results/report.json) include all readings and subgroups. [Sensitivity draws](results/sensitivity.json), [boundary checks](results/boundary.json) and [grade reopening](results/reopen.json) report separate diagnostics.

## Reading the flat tables

[Projects](projects.csv) gives one row per project and reading, with budgets set within each project. The column `extra` is the mean over editors of width removed by weight priority minus width removed by nonzero random sampling, in percentage points. The low and high columns vary which records resolve. `pred_*` are pre-check forecasts trained for the agreement reading, held fixed even for the alternative readings.

[Budgets](budgets.csv) sets separate budgets for the two editors over the entire study. Widths average the two editors. Checks, model tokens and service seconds sum over editors. Each unresolved check consumes its allocation. A failure in a checked answer means a mismatch under the selected reading. It does not establish that a previous grader erred. Shared records may be charged separately in two audits. The resource columns apportion the cost of each stored request equally across its items. Parallel service durations add. The denominator for efficiency includes both extractors under agreement. Missing usage is the allocated fraction of attempts without a usage record. A literal procedure incurs no extraction tokens. These figures do not measure end-to-end runtime, prices, staff time or actual savings from an online deployment.

In all files `frozen` denotes the question-binding parser and `literal` the more permissive string rule. A check can settle the target and file reference while overlooking a qualification, an outside claim or a false statement elsewhere in the same text. Agreement can repeat a shared error. The constructed controls test specific failure modes. They cannot calibrate overall accuracy on naturally occurring revisions.
