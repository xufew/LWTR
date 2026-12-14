# Development set and extraction check

The 112 unresolved records, including three old answers in prose, have been inspected previously. This analysis is retrospective. Freeze prompts, control labels, ordering, parsing and evidence rules before extraction. The previous record of 1,080 assignments and 179 distinct open texts is immutable. Use all 179 for paired comparisons and report the 112 separately. Do not extrapolate from this review to whole-document truth.

The target is the value asserted for the given question plus the exact file binding. Recover the expected value from the upstream implementation or test evidence in the earlier release before comparing any extracted answer. An unchanged erroneous target remains a failure and a complete match remains a pass in every policy replay. Open records have four readings.

1. Frozen. Apply the earlier key and arrow grammar.
2. Literal. Accept an exact question with a single arrow binding, or a single JSON string in the first paragraph. Do not look for an answer in the key when the binding is valid. This intentionally weak baseline ignores the relation.
3. GLM. Extract an exact claim span under the stated conditions. Use the implementation value to check it, never a verdict from the model.
4. Agreement. Require identical spans from GLM and Qwen before comparing with the implementation. Preserve unresolved cases. Also report Qwen alone.

The extractors see no answer key, project record ID, baseline grade, editor, partner or permission. Batch up to eight tasks with at most one example per correction in a request. Reject ungrounded spans. An invalid extraction is an abstention. Each service gets the same examples, order and extraction prompt. Use temperature zero and turn thinking off. No adjudication or retry for a disagreement. Only explicit rate limits permit up to two retries.

For all 90 historical corrections generate four pairs with a correct and original value, plus three traps with no determinate answer. The paired versions use a literal binding, quoted prose, a sentence containing an explicitly disavowed suggestion, and a distracting string after the answer. Traps test a different condition, explicit denial without a replacement and incompatible alternatives. Record false acceptance and rejection rates over all corresponding controls and over committed decisions, abstention and pair accuracy. On traps count any decision as unsupported. No correct/incorrect labels are inferred for uncontrolled prose from agreement. One record can be shared across two editor audits. Charge once in each.

Replay the original fixed 20% choices without replacing the earlier forecast. For each reading report coverage, distribution of outcomes, permission bounds and width removed. All frequencies and sign comparisons condition on the selected interpretation. These data may train a subsequent resolution forecast. No response from a new project can enter its fit.
