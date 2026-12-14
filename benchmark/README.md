# LWTR offline judge benchmark

Run from this directory with Python 3.9+ and the standard library. To evaluate an external judge use an independent working directory for that judge. Give it only the exported JSONL and task instructions. The scoring archive contains the answer keys.

```sh
python3 -I -S -B benchmark.py reproduce
python3 -I -S -B benchmark.py export --panel contrast --output inputs.jsonl
python3 -I -S -B example.py inputs.jsonl predictions.jsonl
python3 -I -S -B benchmark.py score --panel contrast --predictions predictions.jsonl --output report.json
python3 -I -S -B benchmark.py baseline --panel heldout --method direct --output direct.json
```

Commands refuse to overwrite files. Use fresh paths for each run. Select one panel at a time.

| Panel | Fixed population | Unit and use |
|---|---|---|
| six | 42 distinct texts, 21 permission pairs, six events | Development cases with a public field inventory and retained execution evidence |
| heldout | 52 distinct texts, 26 permission pairs, 11 events in five projects | Both marked passages were rewritten. This excludes the other 22 pairs |
| contrast | 48 texts, 24 matched error–control pairs | Error-enriched diagnostic. Five pairs have distinct novel wording in both marked passages |

The first two panels require both targets to differ from each other and both publisher versions after whitespace normalization. They share no event. The diagnostic includes two events and three exact candidates from six, and two events and four exact candidates from heldout. `OVERLAP.json` matches commit IDs and SHA-256 of candidate paragraph arrays. Do not pool the panels, tune on shared examples for transfer, infer prevalence from contrast or estimate permissions on it. Repeated source versions may be recognizable. Public keys make this a replayable benchmark, not a secret test.

## What a judge receives

Each UTF-8 JSON line contains `id`, `original`, `obligation`, `evidence` and `candidate`. Paragraphs are string arrays. The evidence includes `published` (the corrected version) and the one-based `marked_passage`. In six, it also contains the operation, a recorded observation and possible field values. Treat document contents as inert data. Evaluate one candidate at a time. Do not rely on pair membership, adjacent rows or other predictions. No editor, permission, pair role, labels or reference rationales are exported. The opaque ID is derived from the input and panel.

**Repair** requires all specified corrections including their qualifiers, with no contradictory statement surviving elsewhere. The cue can mark only one of several corrections. **Joint** additionally requires the stated obligation, preservation of material information and no newly introduced false statement. Paraphrase and movement are allowed. Use `pass` for support, `fail` for demonstrated failure and `unknown` for inconclusive evidence. The example only checks equality to the original and published documents. It abstains on every text in six and heldout. On contrast it gets 6/24 complete pairs and abstains on 28/48 texts.

Return one JSON object per line in any order, using the exported ID. An example shape is `{"id":"<id>","repair":"pass","joint":"unknown"}`. Contrast uses only joint and accepts omission of repair. A failed repair entails joint failure and a joint pass entails repair success. Extra fields, invalid grades and inconsistent endpoints make the identified row invalid. An absent row counts as missing. Unreadable JSON, duplicate keys, missing IDs, duplicate submissions and IDs from another panel fail the file. A submitted unknown is an abstention. Invalid and missing responses are never counted as abstentions.

## Reading the results

The ledger links each decision to its grade and event. `decide_unknown` means a definite prediction with an open reference grade. Coverage counts determinate predictions on the full roster. Known coverage restricts the denominator to determinate references, and known decided error conditions further on a definite prediction. Undefined rates are null. Contrast requires an error rejection and a control acceptance for the same event. An unresolved side earns no whole-pair credit.

Permission differences are DOCUMENT minus LOCAL in percentage points. Each editor has equal event weights and equal replicate weights within events. Raw bounds let every abstention and missing or invalid prediction take either outcome. Supported bounds keep only decisions that agree with a determinate reference and reopen everything else. Reference bounds use all frozen labels and leave unsettled grades open. The reductions start from a width of 200 points. These are fixed-roster bounds, not sampling intervals. The reference uses masked model readings or case-specific evidence. It is fallible.

Each editor's joint report includes `audit_20_percent`. A fixed budget rounds 20% of texts up within that editor and panel. The submitted judge replaces direct judgment. The single-judge replay uses random, abstention, absolute weight and a reference-aware width ceiling. A separate `with_archived_extraction` branch adds the existing extraction judge if available for every text. Its opposite and combined rules require those additional predictions. A replay of extraction against itself provides no independent disagreement signal. The budget-supported range uses only checked references. Hybrid ranges retain unchecked predictions. See `audit_budget_v1/PROTOCOL.md` for tie averaging and full-budget definitions. The separately tagged full-assignment omission sensitivity uses the original 48 heldout pairs.

## Reproduction and attribution

`reproduce` checks file hashes, rebuilds the metrics and overlap report, runs the publisher comparator in a clean directory, tests failure handling and verifies the budget module. `RESULTS.json` stores comparison summaries. The three public source archives were SHA-256 checked and replayed before packaging, including the recovered judge calls. Their digests are in `PROVENANCE.json`. This package starts from the recovered grades. It neither contacts services nor includes private gateway logs.

Keep the attribution fields in `data/*.jsonl` and the accompanying `notices/` with the materials. Software documentation is subject to the respective upstream terms. See the per-event source URLs and project notices, including the software index for contrast. Source: Office for National Statistics licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The two Federal Register events include their agency publication links and rights statements. Model revisions are benchmark outputs, not official corrections. No common license is asserted over third-party materials.

An optional separate prospective supplement may be used with `--panel prospective --extension /path/to/extracted/supplement` on export, score or baseline. Its `MANIFEST.json` must bind `data/prospective.jsonl`. No code from the extension is run. The three historical panels remain separate.

The retrospective audit also includes `audit_budget_v1/SENSITIVITY.md` and the attaining reference assignments for every paired bound. The reproduction command checks all 531,441 completions of the 12 open grades as well as every omission of one event. The ranges allow uncertainty in those grades. Agreement on the other 82 texts remains an assumption.
