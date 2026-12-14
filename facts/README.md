# Executable examples for revision grading

Read the [design](PROTOCOL.md) and [report](REPORT.md) before using any labels. This is a supplementary controlled diagnostic. Each task is an authored example sheet, with model-generated edits in one panel and deliberately matched correct and incorrect cross-references in another. The two panels reuse the same calls. The records do not measure prevalence on published documents.

## Verification

Keep this directory beside the original `prospective` and `census` directories. With Python 3.10 or later, run the following commands here.

```sh
python3 -I -S -B analyze.py
python3 -I -S -B tests.py
```

The default offline replay uses the [recorded outputs](fixtures.json). To verify the actual results, install Node.js with support for String.prototype.at and run `python3 -I -S -B analyze.py --execute`. SQLite 3.50.4 and Node.js 22.22.3 supplied the archived results. Only fixed expressions in [probes.py](probes.py) are executed. All candidate and grader replies stay data.

## Evidence and use

The [SQLite reference](https://www.sqlite.org/lang_corefunc.html) and [ECMAScript 2025 string methods](https://tc39.es/ecma262/2025/multipage/text-processing.html) identify the operations. Each item gives a specific source anchor, inputs and observed outputs. No vendor prose or implementation is bundled. The examples, editing obligations and controlled contrasts were written for this study. Use each operation as the smallest resampling unit. Sixteen operations in one engine can share failure modes.

For generated edits the verifier recognizes only the requested literal mappings. Read [study.py](study.py) for the exact grammar. A correct binding does not verify surrounding prose. Missing or ambiguous mappings stay unresolved, including prose that might communicate the right result. For controlled pairs the result of a third expression equals exactly one of two distinct preceding results. The only word changed is the reference to the first or second example. This makes the verdict testable independently of the grader. Do not pool the two panels.

The three freeze manifests bind the assigned inputs, settings and order of jobs in each list. Actual concurrent dispatch can differ in time order. Each reply has a job ID, public request digest, recorded response fields and attempt accounting. For a fresh grader export only messages in the jobs from `study.make('contrast')` or `study.make('generated')`. Keep reference fields, pairing IDs, traces and results hidden. The model calls were made at temperature zero for scoring and 0.7 for editing. The score parser and exact quote checks are shared with the earlier RFC experiments. The package supports offline verification without service credentials.

## An additional check after grading

Run `python3 -I -S -B links.py` for a post hoc check on the 32 controlled pairs. This deliberately narrow parser reads only the two visible corrected paragraphs and one candidate. It recognizes the fixed sentence forms, checks the first two literal results and resolves the ordinal against the third expected result. It abstains on other syntax. No execution output or paired candidate enters its decision. Its performance on this exact template has no transfer interpretation. The [ledger](results/links.json) also records the two decisions for each ordinal contrast by method as ordered counts, with the true version first.
