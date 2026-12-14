# All local RFC assignments and audit sensitivity

This extension reuses the original 720 assignments. It studies all 708 assignments on the 59 locally repairable RFCs, tests how averaging changes audit returns and revisits the stability of rankings in earlier panels. See [results](REPORT.md), [protocol](PROTOCOL.md) and [withdrawal calculations](ROBUSTNESS.md).

## Replay

Run `python3 -I -S -B reproduce.py` from the parent release. The extension expects sibling directories `prospective`, `census` and `benchmark` from that release. The individual extension archive needs the same siblings. Python 3.10 or newer suffices. No credentials or requests are needed.

For just this folder run the following commands from here.

```sh
python3 -I -S -B population.py
python3 -I -S -B robustness.py
python3 -I -S -B sensitivity.py
python3 -I -S -B stress.py
python3 -I -S -B test_robustness.py
python3 -I -S -B tests.py
```

Each computation rejects a mismatch with previously written numeric outputs. The scripts reconstruct missing results in a writable copy. The main release additionally checks the integrity of the supplied files before starting.

## How to audit one item

1. Select its event and ID from [the text ledger](results/ledger.csv). For the full panel the coefficient includes the factor 1/59. Both permission counts refer to the same source and editor. The ledger lists site-open records. The full slot list and candidate paragraphs are in `../prospective/selection.json`.
2. For an added item, find the ID in [queue A](blind/A.jsonl) and [queue B](blind/B.jsonl), then inspect the evidence quoted in [reading A](readings/A.jsonl) and [reading B](readings/B.jsonl). The instructions are in `../prospective/READING.md`. Two separate Codex sessions received a queue and these instructions. They used the same family and could recognize repeated material. A matching label provides a conditional reference. Do not treat the agreement rate as an estimate of accuracy.
3. For existing labels use `../census/results/labels.csv`, field `reference`. Keep the original 48 and the subsequent 43. A common source-text receives one grade across editors. In an editor-specific audit, each editor pays separately. In the [grader check](results/screening.csv), each source-text counts only once.
4. Check [assignment counts](results/counts.csv), [per-source differences](results/event_effects.csv), [single omissions](results/omissions.csv), [alternative readings](results/read_variants.csv) and [grade withdrawals](results/sensitivity.json). In the alternatives, reference uses the retained census and agreement on the additional readings. Timed replaces the retained census with its later rereading. A and B use the respective individual readings from the later census exercise and the extension. Session letters do not imply a particular assessor identity across studies.

## Files and assumptions

The [reading receipt](read.freeze.json) binds the roster, evidence and queue order. The [screen receipt](screens.freeze.json) binds the 164 additional requests. The extension uses two GLM-5.2 screens on the original evidence, with the original public scorer. The grader never sees the event ID, assigned permission or label. No request logs from the private transport are needed. [Attempt accounting](results/usage.json) excludes unknown usage from the token total. [Source resampling](results/resampling.json) is a post hoc diagnostic. Its values are in net counts with divisor 177.

Use [per-editor curves](results/by_editor.csv) or [summary curves](results/targets.csv) at 10, 20, 30, 50 and 100 percent. Each editor gets its own rounded-up budget. Random ties are integrated exactly. The recorded ceiling selects known resolvable items by influence. It cannot be used as an implementable policy. Counterfactual selection bounds for that row hold its hindsight order fixed. For actual policies, unseen_low/high allow any text to settle or stay open, prior_low/high keep the known census outcomes fixed and low/high also fix the newly settled grades. All envelopes allow unknowns to become decidable. Costs count attempts to check a text, including checks yielding no verdict. A false pass accepts a reference failure. A false rejection rejects a reference pass. Neither an invalid reply nor an abstention establishes an error.

The RFCs and correction excerpts remain subject to their original terms. Retain [the publisher records and notices](../prospective/intake/SOURCE_NOTICES.md). The derivative model outputs are research materials and may contain errors. Keep the queues and answers apart in a new blinded evaluation.

## Plan an audit before grading

Run `python3 -I -S -B plan.py --rfc` to reconstruct the main caps from the assignment records, without loading any semantic grades. For a new editor, supply one JSON object per assignment in `slots.jsonl`. Use stable identifiers for identical delivered documents on the same source, including repetitions. Set id to null and needs_review to false for failed deliveries. Put both permissions in the file. Use the same eligibility decision for each appearance of a text on one source. For example, these two occurrences cancel.

```json
{"event":"doc1","arm":"LOCAL","replicate":1,"id":"text1","needs_review":true}
{"event":"doc1","arm":"DOCUMENT","replicate":1,"id":"text1","needs_review":true}
```

```sh
python3 -I -S -B plan.py --input slots.jsonl --target source --percent 20
python3 -I -S -B plan.py --input slots.jsonl --target pair --percent 20
```

Choose the target to match the scientific question. The returned blocks list texts in descending order of their impact on interval width. For the last partially selected block, sample uniformly without replacement. The two endpoints in extra_over_random_pp are worst and best attainable differences against a uniformly random audit of the same size. An upper endpoint close to zero rules out a substantial width advantage even if the most favorable checks happen to resolve.
