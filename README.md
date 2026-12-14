# LWTR evaluation materials

**Comparing Local and Document-Wide Editing Permissions with Published Corrections**

The two packages let readers evaluate a new grader, trace grades to revisions and replay the fixed-budget comparisons without calling a model. They cover the rewrite, matched-error and prospective RFC experiments. Earlier permission studies and private service logs are outside this release.

## Reproduce the results

Download the repository, extract it and run this command in the directory that contains this README. Use Python 3.10 or later. No additional libraries, credentials or network access are required.

```sh
python3 -I -S -B reproduce.py
```

The command checks the release manifests, replays both studies and compares the stored graders with the external scoring interface. It writes temporary files outside the data directories.

| Question | Where to look |
|---|---|
| Which judgments can a new grader reproduce? | [Grader instructions and scoring](benchmark/README.md) |
| What do 21 checks buy on 94 rewrites? | [Budget results](benchmark/audit_budget_v1/REPORT.md) and [sensitivity to unresolved judgments](benchmark/audit_budget_v1/SENSITIVITY.md) |
| Which old cases appear in more than one panel? | [Overlap ledger](benchmark/OVERLAP.json) |
| How were the 60 new RFC corrections selected? | [Source screening](prospective/intake/README.md) and [protocol](prospective/PROTOCOL.md) |
| What happened in the 24 qualifying RFC pairs? | [Results and event ledger](prospective/REPORT.md), [reading A](prospective/readings/A.jsonl) and [reading B](prospective/readings/B.jsonl) |

Keep the matched-error panel separate from the two historical rewrite panels. The RFC study uses one pair per eligible source. The two masked Codex readings share a model family. Their agreement provides a partial reference, and unresolved grades stay open.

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
- [SHA-256 checksums](SHA256SUMS)

The [benchmark](benchmark/) and [prospective](prospective/) directories contain the same files as the two ZIPs. Each package has a separate README and offline entry point. Keep the [upstream notices](benchmark/notices/) and [RFC attribution](prospective/intake/SOURCE_NOTICES.md) with the relevant materials. Model revisions are research outputs and can contain factual errors.
