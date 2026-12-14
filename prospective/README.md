# A prospective evaluation on 60 RFC corrections

Extract LWTR-prospective-audit-v1.zip to an empty directory. From that directory run

```sh
python3 -I -S -B replay.py
```

Python 3.10 or later is sufficient. The offline path uses only the standard library. The manifest binds the contents of the supplement. It detects accidental changes, without authenticating the local study clock or the manifest itself.

- [Protocol](PROTOCOL.md) records the design and the selection of one rewrite pair per eligible source, capped at 30 sources.
- [Source frame](intake/README.md) documents the screen, text alignment and exclusions. The [publisher notices](intake/SOURCE_NOTICES.md) cover the quoted source materials. Keep them with any extracts. The task cards and model texts are research materials. The historical RFC and its verified erratum remain the cited authorities.
- [Results](REPORT.md) distinguishes assignment failures from editorial errors and whole-document grades from target repair. RESULTS.json also gives counts per permission, stratum, editor and grader. The budget simulation and all single-event omissions are in BUDGET.json.
- edit.freeze.json commits to the source file, study instructions, prompts, scoring code and ordered requests. judge.freeze.json adds the resulting draw and blind packets. The freezes are local digests. Request digests use the public editor names. Each exported reply also carries a wire digest of the original request. The local transport validated those digests and the response hashes before exporting candidate text, status and usage. Raw headers, internal routes, network diagnostics and credentials are excluded.
- selection.json links each assignment to the resulting document, pair and final draw. Repetitions count in the assignment denominators. A violation of the editing permission fails the assignment even if a model replied. A missing or malformed grader response remains separate from an explicit abstention.
- blind/ contains the two shuffled lists and readings/ the separate model assessments. See READING.md for their instructions. Both sessions use the same model family and public evidence. Agreement supplies a partial reference, with no independent expert labels. The replayer checks candidate quotations and regenerates consensus and its alternatives. It cannot verify the interpretation of a quote.
- JUDGMENTS.json contains the grader decisions. The offline scorer reconstructs these decisions from the exported responses. The script checks the permission intervals against a second implementation and checks the tied-weight prediction for the one-pair-per-source draw.

## Score a different judge

Extract the separate LWTR-benchmark-v1.zip. In its root, set P to the absolute path of this extracted supplement, then run

```sh
python3 -I -S -B benchmark.py export --panel prospective --extension "$P" --output inputs.jsonl
python3 -I -S -B example.py inputs.jsonl predictions.jsonl
python3 -I -S -B benchmark.py score --panel prospective --extension "$P" --predictions predictions.jsonl --output report.json
```

Give an external judge only the exported inputs and task instructions. Replace the example predictions with one JSON line per text, using its id and two fields repair and joint, each pass, fail or unknown. A missing line indicates a missing response. Use a fresh path for each output. The assessment concerns the selected rewrite pairs. It cannot estimate error prevalence over the full set of assigned requests.
