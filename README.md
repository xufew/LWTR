# LWTR evaluation materials

**Comparing Local and Document-Wide Editing Permissions with Published Corrections**

The seven packages let readers evaluate a new grader, trace grades to revisions and replay the fixed-budget comparisons without calling a model. They cover the historical rewrite panels, matched errors, prospective RFC draw, supplementary census, population analysis, executable facts, a prospective test of audit gains and a transfer test on new projects. Earlier permission studies and private service logs are outside this release.

## Reproduce the results

Download the repository, extract it and run this command in the directory that contains this README. Use Python 3.10 or later. No additional libraries, credentials or network access are required.

```sh
python3 -I -S -B reproduce.py
```

The command checks the release manifests, replays all seven packages and compares the stored graders with the external scoring interface. The default replay uses stored fixtures. To compare those fixtures with fresh SQLite and ECMAScript results, install Node.js with support for String.prototype.at and run `python3 -I -S -B reproduce.py --probes`. Only the fixed, authored expressions run.

| Question | Where to look |
|---|---|
| Which judgments can a new grader reproduce? | [Grader instructions and scoring](benchmark/README.md) |
| What do 21 checks buy on 94 rewrites? | [Budget results](benchmark/audit_budget_v1/REPORT.md) and [sensitivity to unresolved judgments](benchmark/audit_budget_v1/SENSITIVITY.md) |
| Which old cases appear in more than one panel? | [Overlap ledger](benchmark/OVERLAP.json) |
| How were the 60 new RFC corrections selected? | [Source screening](prospective/intake/README.md) and [protocol](prospective/PROTOCOL.md) |
| What happened in the 24 pairs selected in advance? | [Results and event ledger](prospective/REPORT.md), [reading A](prospective/readings/A.jsonl) and [reading B](prospective/readings/B.jsonl) |
| What happens when all 47 eligible RFC pairs are included? | [Supplementary results](census/REPORT.md), [paired comparisons](census/results/contrasts.csv) and [audit costs](census/results/timing.json) |
| How do the audit results change across target populations? | [Population analysis](population/REPORT.md), [protocol](population/PROTOCOL.md) and [sensitivity checks](population/ROBUSTNESS.md) |
| How do graders handle facts checked with SQLite and ECMAScript? | [Executable facts](facts/REPORT.md) and [protocol](facts/PROTOCOL.md) |

The [transfer study](transfer/README.md) rechecks 179 distinct revisions with two masked extractors. Its [new-project test](transfer/REPORT.md) compares fixed-budget policies with identical edits, includes constructed controls and reports how much the policy comparison depends on individual grades. See the [project-level predictions and outcomes](transfer/projects.csv) and [full budget curves](transfer/budgets.csv).

The [software correction study](value/README.md) uses a separate field-level endpoint. The editor receives the corrected passage. The reference checks two literal fields and leaves prose ungraded. The local [protocol](value/PROTOCOL.md) and [predictions](value/forecast.freeze.json) precede computation of the new checked [outcomes](value/REPORT.md).

Keep the matched-error panel separate from the two historical rewrite panels. The prospective RFC study uses one pair per eligible source. The later census includes all eligible pairs from the same 24 RFCs, preserves the first 48 grades and reports a separate full rereading. Its 91 texts differ from the 94 in the historical audit. The two masked Codex readings share a model family. Their agreement provides a partial reference, and unresolved grades stay open.

## Evaluate a new grader

Run these commands from the repository root. The included example compares each text with the published versions. Replace it with a grader of your choice. Give that grader only the exported file and the grading instructions. The rest of the repository includes answer keys.

```sh
python3 -I -S -B benchmark/benchmark.py export --panel prospective --extension prospective --output inputs.jsonl
python3 -I -S -B benchmark/example.py inputs.jsonl predictions.jsonl
python3 -I -S -B benchmark/benchmark.py score --panel prospective --extension prospective --predictions predictions.jsonl --output scores.json
```

Use fresh output paths on each run. For the historical panels, choose `six`, `heldout` or `contrast` and omit `--extension prospective`.

## Individual downloads

- [Historical judge benchmark and audit budgets](packages/LWTR-benchmark-v1.zip)
- [Prospective RFC study](packages/LWTR-prospective-audit-v1.zip)
- [Supplementary RFC census, decision costs and eight grader configurations](packages/LWTR-rfc-census-v1.zip)
- [RFC population analysis](packages/LWTR-rfc-population-v1.zip)
- [Executable facts](packages/LWTR-executable-facts-v1.zip)
- [Prospective returns from 90 software corrections](packages/LWTR-prospective-value-v1.zip)
- [Checks of unresolved texts and transfer to new projects](packages/LWTR-resolution-transfer-v1.zip)
- [SHA-256 checksums](SHA256SUMS)

The [benchmark](benchmark/), [prospective](prospective/), [census](census/), [population](population/), [facts](facts/), [value](value/) and [transfer](transfer/) directories mirror their respective ZIPs. Extract the packages as siblings. The prospective value replay uses the prospective, population and facts directories. Transfer additionally requires the value directory. See the [population instructions](population/README.md) and [executable facts instructions](facts/README.md). The population ZIP includes a copy of [the RFC source notices](prospective/intake/SOURCE_NOTICES.md). Keep the [upstream notices](benchmark/notices/) and [RFC attribution](prospective/intake/SOURCE_NOTICES.md) with the relevant materials. Model revisions are research outputs and can contain factual errors.
