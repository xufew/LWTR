# Verified RFC corrections and new wording

The source draw retained 24 of 24 eligible RFCs from 60 registered events. The preset maximum was 30. Each selected RFC contributes one pair. The comparisons by editor are conditional on different sets of sources. They do not rank the two editors.

## Assignment accounting

| Stage | Slots | Attempts | Rate limits | Known tokens | Unknown usage |
|---|---:|---:|---:|---:|---:|
| edit | 720 | 720 | 0 | 357036 | 0 |
| judge | 96 | 96 | 0 | 102359 | 0 |

Each interval is the document-wide minus local joint pass rate in percentage points. L and D show assignment counts of passes, failures and unresolved revisions. Site checks use exact publisher wording or an unchanged required passage. The wider case is excluded from the semantic test.

| Editor | Stratum | Pairs | Both new | L P/F/U | D P/F/U | Identity only | Site checks |
|---|---|---:|---:|---|---|---|---|
| Qwen | all | 180 | 26 | 119/23/38 | 109/10/61 | [-45.00, 45.00] | [-25.00, 26.67] |
| Qwen | local | 177 | 23 | 119/20/38 | 109/10/58 | [-44.07, 44.07] | [-25.42, 25.42] |
| Qwen | wider | 3 | 3 | 0/3/0 | 0/0/3 | [-100.00, 100.00] | [0.00, 100.00] |
| GLM | all | 180 | 24 | 139/3/38 | 128/0/52 | [-31.11, 31.11] | [-25.00, 20.56] |
| GLM | local | 177 | 24 | 139/0/38 | 125/0/52 | [-29.94, 29.94] | [-27.12, 19.21] |
| GLM | wider | 3 | 0 | 0/3/0 | 3/0/0 | [-100.00, 100.00] | [100.00, 100.00] |

## Conditional sample of new wordings

Both readings used Codex. A shared omission or interpretation can survive agreement. A valid unknown is an abstention. A decision against an open reference is unverified. The first six outcome columns partition the texts. The last column requires both grades correct on a pair with one confirmed failure and one confirmed pass. A zero denominator means this ability could not be tested.

### Repair

48 texts. The two readings differed on 0. The partial reference has 47 passes, 0 failures and 1 unresolved.

| Grader | Correct | False pass | False rejection | Abstain | Missing | Unverified | Both right / eligible |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 46 | 0 | 0 | 0 | 1 | 1 | 0/0 |
| Extraction | 34 | 0 | 0 | 13 | 0 | 1 | 0/0 |
| Exact publisher | 0 | 0 | 0 | 48 | 0 | 0 | 0/0 |
| Always pass | 47 | 0 | 0 | 0 | 0 | 1 | 0/0 |
| Always abstain | 0 | 0 | 0 | 48 | 0 | 0 | 0/0 |

### Joint

48 texts. The two readings differed on 2. The partial reference has 39 passes, 4 failures and 5 unresolved.

| Grader | Correct | False pass | False rejection | Abstain | Missing | Unverified | Both right / eligible |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 38 | 4 | 0 | 0 | 1 | 5 | 0/1 |
| Extraction | 25 | 4 | 0 | 15 | 0 | 4 | 0/1 |
| Exact publisher | 0 | 0 | 0 | 48 | 0 | 0 | 0/1 |
| Always pass | 39 | 4 | 0 | 0 | 0 | 5 | 0/1 |
| Always abstain | 0 | 0 | 0 | 48 | 0 | 0 | 0/1 |

### Bounds for the selected pairs

| Editor | Pairs | Direct | Extraction | Reading A | Reading B | Shared |
|---|---:|---|---|---|---|---|
| Qwen | 12 | [0.00, 0.00] | [-50.00, 25.00] | [8.33, 16.67] | [0.00, 16.67] | [0.00, 16.67] |
| GLM | 12 | [-8.33, 0.00] | [-25.00, 25.00] | [-16.67, 8.33] | [-8.33, 8.33] | [-16.67, 8.33] |

## Replaying a 20% audit

The budget rounds up separately within each editor. Every selected source contributes a single pair, so all absolute coefficients tie. The weight rule and random sampling are identical here. A nonzero difference between them would signal an implementation error. The last row for each editor is an upper bound on width reduction with access to reference availability.

| Editor | Priority | Reads | Width removed (pp) | Expected direct errors found |
|---|---|---:|---:|---:|
| Qwen | random | 5 | 38.19 | 0.62 |
| Qwen | opposite | 5 | 38.19 | 0.62 |
| Qwen | abstain | 5 | 41.67 | 0.00 |
| Qwen | weight | 5 | 38.19 | 0.62 |
| Qwen | combined | 5 | 38.19 | 0.62 |
| Qwen | ceiling | 5 | 41.67 | 0.68 |
| GLM | random | 5 | 36.46 | 0.21 |
| GLM | opposite | 5 | 36.46 | 0.21 |
| GLM | abstain | 5 | 34.72 | 0.00 |
| GLM | weight | 5 | 36.46 | 0.21 |
| GLM | combined | 5 | 36.46 | 0.21 |
| GLM | ceiling | 5 | 41.67 | 0.24 |

## Two post hoc checks

All 96 grader requests returned. Direct judgment supplied one malformed JSON object for the document-wide GLM edit of RFC 3777, with an extra quotation mark before the rationale key. It is included in Missing. Deleting only that character yields a pass that agrees with both readings. The direct GLM interval changes from [−8.33, 0] to [0, 0]. The reference, four false passes and one opposing pair are unaffected. SYNTAX.json stores the exact offset and both sets of results.

All four joint failures passed the target check and both graders. They came from three RFCs. Both sides of RFC 3393 strengthened qualifications. The document-wide revision of RFC 2045 changed advice to an obligation. Only RFC 1542 paired a confirmed failure with a pass. Treating omission of the word attempt as acceptable changes the Qwen reference from [0, 16.67] to [−8.33, 8.33] and leaves no opposing pair. With all four failures reopened the Qwen and GLM ranges are [−16.67, 25] and [−16.67, 16.67]. QUALIFIERS.json reports the separate alternatives. None of these changes enters the primary grades.

## Event ledger

Each cell gives LOCAL then DOCUMENT. P denotes pass, F failure, U uncertainty and M a missing or invalid response. Read the candidate and cited evidence together before interpreting a disagreement. Candidate identifiers in the last column index the blind packets and the two reading files.

| RFC event | Editor / repeat | A | B | Shared | Direct | Extraction | Candidate IDs |
|---|---|---|---|---|---|---|---|
| RFC1542-E544 | Qwen / 3 | F / P | F / P | F / P | P / P | P / P | 8a81e9077ab8f6775eb42a4b / 6e49345bd33f76b5b676f35f |
| RFC2045-E2586 | GLM / 2 | U / F | U / F | U / F | P / P | U / P | 74edaa92dd6f216786fede08 / ac376e58cb929cb987d65859 |
| RFC3066-E336 | GLM / 1 | P / P | P / P | P / P | P / P | P / P | 99d5b6953850f77c992c8642 / 5210fbd367db0b1368e8dd28 |
| RFC3393-E6981 | Qwen / 1 | F / F | F / F | F / F | P / P | P / P | 54ed261e77f6f5228bef840d / a08ce74c4f3611775bb567f7 |
| RFC3530-E2613 | Qwen / 2 | P / P | P / P | P / P | P / P | P / P | c7a3935012d67c79cf3ee26c / 098bf3795ede46a14f93e597 |
| RFC3777-E4179 | GLM / 1 | P / P | P / P | P / P | P / M | P / P | e39171244e524518b68a50d4 / 08f75e73214caad833a70d8c |
| RFC3977-E1524 | Qwen / 2 | P / P | P / P | P / P | P / P | P / U | 7fa6833cf1b68b81c49a78d4 / b42cd091bc882eaf7f1e7e15 |
| RFC3981-E199 | GLM / 3 | P / U | P / U | P / U | P / P | P / P | 09b5dfd6d9d5e09673b27b4f / 56a47ae6a1841c8934db74dc |
| RFC4028-E632 | GLM / 3 | P / P | P / P | P / P | P / P | U / U | f989e9d9ac61bdf486e6dc64 / be8ba29fd1a35b1c59891102 |
| RFC4294-E139 | Qwen / 3 | P / P | P / U | P / U | P / P | P / P | dd401c1a49cdeb36e66f5f9c / ae043e0ea21a732cde0b0b57 |
| RFC4326-E726 | GLM / 1 | P / P | P / P | P / P | P / P | P / U | 152b7703f1b9970c842442fb / 07e43331b3e128a2534e66e1 |
| RFC4647-E8838 | GLM / 2 | P / P | P / P | P / P | P / P | P / P | 19fce57da08ab5e92e2619db / b09b9d9a47758f7bebabee1a |
| RFC4872-E930 | GLM / 2 | P / P | P / P | P / P | P / P | P / P | 5ac8665999e6491b1222f902 / a9d087223136ad77aa2f1878 |
| RFC5023-E1304 | GLM / 2 | P / P | P / P | P / P | P / P | U / U | 8b97d1dffda18523b212f1b2 / db7a878de5ddfe7d393962a6 |
| RFC5385-E3781 | Qwen / 2 | P / P | P / P | P / P | P / P | P / U | 13ccb88e0591a62891eed43f / 0d721a76c37048187f147eab |
| RFC5465-E3824 | GLM / 2 | P / P | P / P | P / P | P / P | P / P | 1c49d52903eb86d02c79fd17 / fc67554c9ded2e53fe3a017f |
| RFC5491-E1888 | Qwen / 3 | P / P | P / P | P / P | P / P | P / U | 36204c12cd80a3cd113fd573 / 831cbced790d9adb81889cf8 |
| RFC5595-E3816 | Qwen / 2 | U / P | U / P | U / P | P / P | P / P | c5ed12824a1f4f2c9c98bc2d / 9d1c7c42b467ec28bf74d5c8 |
| RFC5651-E3843 | Qwen / 3 | P / P | P / P | P / P | P / P | U / U | a07a866fbb514e717d14151c / 3a4213779f043e4fbc6d7e50 |
| RFC6374-E4000 | Qwen / 3 | P / P | P / P | P / P | P / P | U / U | 14a3b0e4a32bd3726d85fe92 / ef7eca4378027c431f698cdc |
| RFC6428-E3629 | Qwen / 3 | P / P | P / P | P / P | P / P | P / P | bd9a23082f9bd12f886a75bb / 1aabade65276661af3897ed6 |
| RFC6756-E3603 | GLM / 3 | P / P | P / P | P / P | P / P | P / P | b8b82706a3d98f8452f4d7f0 / 094be05197cdad71fe9f6d7c |
| RFC8276-E7050 | Qwen / 1 | P / P | P / P | P / P | P / P | U / U | e6b414ece8ac24142e6adc45 / 1ff5ba27d4f4511d553a9039 |
| RFC9350-E7406 | GLM / 3 | U / P | F / P | U / P | P / P | P / P | 762805d8d3c3af8724d2d011 / 8d4e2c5497b39544ab33ce4d |
