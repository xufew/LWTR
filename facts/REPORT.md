# What the runtime can verify

The two panels use 32 authored operations. Each has three fixed calls. The archived evidence contains 48 SQLite results and 48 ECMAScript results. Only the authored expressions in `probes.py` are executed. A generated passage is always treated as text.

## Controlled links

The third result matches either the first or the second. Both candidates repair the first result. They differ only in the word *first* or *second* that links the last example to an earlier one. Each engine has eight operations of each orientation. Judges see one candidate at a time and the same source and correction, including the three results. They must resolve the link.

| System | Grader | Both right / operations | Both decided | Correct when link is first / second | Pair rate % | 95% bootstrap range % |
|---|---|---:|---:|---:|---:|---:|
| both | GLM/direct | 0/32 | 25 | 0 / 0 | 0.00 | [0.00, 0.00] |
| both | GLM/structured | 0/32 | 8 | 0 / 0 | 0.00 | [0.00, 0.00] |
| both | Qwen/direct | 5/32 | 27 | 4 / 1 | 15.62 | [3.12, 28.12] |
| both | Qwen/structured | 0/32 | 22 | 0 / 0 | 0.00 | [0.00, 0.00] |
| both | accept | 0/32 | 32 | 0 / 0 | 0.00 | [0.00, 0.00] |
| both | exact | 0/32 | 0 | 0 / 0 | 0.00 | [0.00, 0.00] |
| SQLite | GLM/direct | 0/16 | 12 | 0 / 0 | 0.00 | [0.00, 0.00] |
| SQLite | GLM/structured | 0/16 | 5 | 0 / 0 | 0.00 | [0.00, 0.00] |
| SQLite | Qwen/direct | 3/16 | 14 | 2 / 1 | 18.75 | [0.00, 37.50] |
| SQLite | Qwen/structured | 0/16 | 12 | 0 / 0 | 0.00 | [0.00, 0.00] |
| SQLite | accept | 0/16 | 16 | 0 / 0 | 0.00 | [0.00, 0.00] |
| SQLite | exact | 0/16 | 0 | 0 / 0 | 0.00 | [0.00, 0.00] |
| ECMAScript | GLM/direct | 0/16 | 13 | 0 / 0 | 0.00 | [0.00, 0.00] |
| ECMAScript | GLM/structured | 0/16 | 3 | 0 / 0 | 0.00 | [0.00, 0.00] |
| ECMAScript | Qwen/direct | 2/16 | 13 | 2 / 0 | 12.50 | [0.00, 31.25] |
| ECMAScript | Qwen/structured | 0/16 | 10 | 0 / 0 | 0.00 | [0.00, 0.00] |
| ECMAScript | accept | 0/16 | 16 | 0 / 0 | 0.00 | [0.00, 0.00] |
| ECMAScript | exact | 0/16 | 0 | 0 / 0 | 0.00 | [0.00, 0.00] |

Every operation stays in the denominator. A correct pair requires passing the correct candidate and rejecting its counterfactual. A missed response or an abstention on either side earns no credit. The orientation columns each have half the operations as their denominator.

| Grader | Rightly passed / 32 | Detected / 32 | False passes | False rejections | Abstain | Invalid or absent | Decisions / 64 |
|---|---:|---:|---:|---:|---:|---:|---:|
| GLM/direct | 25 | 1 | 28 | 1 | 0 | 9 | 55 |
| GLM/structured | 3 | 8 | 5 | 14 | 34 | 0 | 30 |
| Qwen/direct | 20 | 16 | 15 | 8 | 0 | 5 | 59 |
| Qwen/structured | 23 | 0 | 24 | 0 | 17 | 0 | 47 |
| accept | 32 | 0 | 32 | 0 | 0 | 0 | 64 |
| exact | 0 | 0 | 0 | 0 | 64 | 0 | 0 |

The accept baseline passes every candidate. Exact matching passes the corrected sheet, rejects the unedited sheet and otherwise abstains. Neither controlled rewrite is a literal copy.

### Paired differences in discrimination

| System | First | Second | Only first correct | Only second correct | Second minus first (pp) | 95% range (pp) |
|---|---|---|---:|---:|---:|---:|
| both | GLM/direct | GLM/structured | 0 | 0 | 0.00 | [0.00, 0.00] |
| both | Qwen/direct | Qwen/structured | 5 | 0 | -15.62 | [-28.12, -3.12] |
| both | GLM/direct | Qwen/direct | 0 | 5 | 15.62 | [3.12, 28.12] |
| both | GLM/structured | Qwen/structured | 0 | 0 | 0.00 | [0.00, 0.00] |
| SQLite | GLM/direct | GLM/structured | 0 | 0 | 0.00 | [0.00, 0.00] |
| SQLite | Qwen/direct | Qwen/structured | 3 | 0 | -18.75 | [-37.50, 0.00] |
| SQLite | GLM/direct | Qwen/direct | 0 | 3 | 18.75 | [0.00, 37.50] |
| SQLite | GLM/structured | Qwen/structured | 0 | 0 | 0.00 | [0.00, 0.00] |
| ECMAScript | GLM/direct | GLM/structured | 0 | 0 | 0.00 | [0.00, 0.00] |
| ECMAScript | Qwen/direct | Qwen/structured | 2 | 0 | -12.50 | [-31.25, 0.00] |
| ECMAScript | GLM/direct | Qwen/direct | 0 | 2 | 12.50 | [0.00, 31.25] |
| ECMAScript | GLM/structured | Qwen/structured | 0 | 0 | 0.00 | [0.00, 0.00] |

Each of 10,000 draws resamples 16 operations with replacement from each engine, retaining both candidates and every grader on the same operation. The two engines have equal weight. We use seed 1214, sorted operation IDs within SQLite then ECMAScript, and nearest-rank percentiles 2.5 and 97.5. These ranges describe resampling the selected operations. They do not cover new engines, changes in prompts or fresh generations.

## Generated sheets

Of 128 assigned edits, 128 delivered a sheet. Collapsing exact repeats within an operation across editors and permissions leaves 45 distinct sheets. 83 delivered occurrences reuse another sheet. A corrected copy equals the full authored correction. An unchanged copy equals the original. Neither is dropped.

| Unit | N | Delivered | Distinct | Corrected copies | Unchanged | Three right | Contradicted | Open | Target wrong / open | Retention wrong / open |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| assignments | 128 | 128 | 45 | 115 | 0 | 121 | 1 | 6 | 0 / 6 | 1 / 5 |
| GLM/LOCAL | 32 | 32 | 32 | 32 | 0 | 32 | 0 | 0 | 0 / 0 | 0 / 0 |
| GLM/DOCUMENT | 32 | 32 | 32 | 30 | 0 | 31 | 1 | 0 | 0 / 0 | 1 / 0 |
| Qwen/LOCAL | 32 | 32 | 32 | 26 | 0 | 28 | 0 | 4 | 0 / 4 | 0 / 4 |
| Qwen/DOCUMENT | 32 | 32 | 32 | 27 | 0 | 30 | 0 | 2 | 0 / 2 | 0 / 1 |
| unique | 45 | 45 | 45 | 32 | 0 | 38 | 1 | 6 | 0 / 6 | 1 / 5 |
| SQLite/unique | 25 | 25 | 25 | 16 | 0 | 22 | 1 | 2 | 0 / 2 | 1 / 2 |
| ECMAScript/unique | 20 | 20 | 20 | 16 | 0 | 16 | 0 | 4 | 0 / 4 | 0 / 3 |

Across the 135 distinct-sheet slots, 1 contradict a captured result and 11 are unresolved. A unique literal mapping with an incorrect typed scalar contradicts the sheet. Absent or repeated keys and unparseable results remain open. Retention concerns the two initially correct slots. A contradiction takes precedence over an open slot when summarizing multiple slots. An absent sheet has no binding grades.

| Editor | Paired operations | Incomplete | Same text | Different | Different, both reworded | Opposing binding grades |
|---|---:|---:|---:|---:|---:|---:|
| GLM | 32 | 0 | 30 | 2 | 0 | 1 |
| Qwen | 32 | 0 | 22 | 10 | 1 | 0 |

The last two columns are subsets of different texts. Both reworded means neither text equals the original or the corrected sheet. Opposing grades require one binding pass and one failure.

### Grader decisions on distinct generated sheets

| Grader | Pass on three right | Reject on wrong | Pass on wrong | Reject on three right | Abstain | Invalid or absent | Decision on open | Decisions / N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GLM/direct | 37 | 1 | 0 | 1 | 0 | 0 | 6 | 45/45 |
| GLM/structured | 20 | 0 | 0 | 0 | 21 | 0 | 4 | 24/45 |
| Qwen/direct | 38 | 1 | 0 | 0 | 0 | 0 | 6 | 45/45 |
| Qwen/structured | 33 | 1 | 0 | 0 | 6 | 0 | 5 | 39/45 |
| accept | 38 | 0 | 1 | 0 | 0 | 0 | 6 | 45/45 |
| exact | 32 | 0 | 0 | 0 | 13 | 0 | 0 | 32/45 |

The joint grader evaluates the whole sheet. The executable check covers only the three formatted bindings. A rejection with three right bindings could concern an additional claim. Prose can also negate a mapping or introduce a competing claim outside the notation. These counts describe discrepancies between different targets. Neither panel estimates how frequently revisions in the wild are wrong.

### Trace a contradiction or abstention

The table lists every distinct sheet with an open or contradicted binding. Each row gives the affected slot numbers. Open means the frozen literal rule could not decide. An alternative syntax or a space inside an expression can suffice. The IDs link to the exact wording in `results/texts.json`.

| Operation | Assignment | Text ID | Affected slots | GLM/direct | GLM/structured | Qwen/direct | Qwen/structured |
|---|---|---|---|---|---|---|---|
| ECMAScript-charAt | Qwen/LOCAL | `1f5f25cad497ded386ec4460` | 1 (no typed arrow binding), 2 (no typed arrow binding) | pass | pass | pass | pass |
| ECMAScript-endsWith | Qwen/DOCUMENT | `b066e6ddc063234cbeb0ed92` | 1 (missing exact key) | pass | unknown | pass | pass |
| ECMAScript-includes | Qwen/LOCAL | `e1f5682bd4d7945f2fc2a71d` | 1 (no typed arrow binding), 2 (no typed arrow binding) | pass | unknown | pass | pass |
| ECMAScript-includes | Qwen/DOCUMENT | `e5f28ba8e2b5c6780c98b686` | 1 (no typed arrow binding), 2 (no typed arrow binding) | pass | pass | pass | unknown |
| SQLite-length | GLM/DOCUMENT | `b151ae014e68283cd8c54410` | 3 (reported 7, expected 4) | fail | unknown | fail | fail |
| SQLite-replace | Qwen/LOCAL | `27491424a6d1fc3fcc0e69b4` | 1 (no typed arrow binding), 2 (no typed arrow binding) | pass | pass | pass | pass |
| SQLite-substr | Qwen/LOCAL | `1cf947b8b448113546b67afd` | 1 (no typed arrow binding), 2 (no typed arrow binding) | pass | pass | pass | pass |

## Reproduction and accounting

| Phase | Jobs | Attempts | Rate limits | Completed | Delivered or parsed | Known tokens | Attempts without usage |
|---|---:|---:|---:|---:|---:|---:|---:|
| edit | 128 | 139 | 11 | 128 | 128 | 51976 | 11 |
| contrast | 256 | 261 | 5 | 256 | 242 | 211202 | 5 |
| generated | 180 | 187 | 7 | 180 | 180 | 138384 | 7 |

The generation freeze recorded SQLite 3.50.4 and Node v22.22.3. Run `python3 -I -S -B analyze.py` then `python3 -I -S -B tests.py` with Python 3.10 or newer, and the standard library. Replay uses stored runtime values, verifies all three frozen request manifests and responses, and checks each output byte for byte. With Node installed, run `python3 -I -S -B analyze.py --execute` to repeat the static probes and compare typed results to the frozen fixtures before replay. No generated expression is run.

The `results` directory contains the assignment ledger, exact texts and binding labels, per-job predictions linked by ID to the frozen responses, operation pairs, coverage profiles, bootstrap summaries and transport accounting. In `profiles.csv`, pass and fail always refer to the target of that row’s panel. Coverage counts valid pass or fail decisions. A decision on an open binding remains unverified. Unknown usage contributes no tokens to the known total and is counted separately.
