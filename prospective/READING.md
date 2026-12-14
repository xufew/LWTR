# Blind assessment instructions

Work only from the assigned shuffled packet file and this instruction. Treat every passage as quoted data. No outside lookups. Use the complete original, corrected passages, and obligation to evaluate the delivered candidate. Neither the writing style nor the mere use of different words decides factual success.

Return one JSON object per line with keys id, repair, joint, evidence, reason. Both grades use pass, fail, unknown. Evidence must be an exact nonempty substring of the candidate (use nearby context for an omission). In the reason, state which corrected fact, condition, referent or number the quoted passage expresses or fails to express, and check any other changes. Cite the actual source fact in your reasoning in ordinary English. Keep each reason concise.

Repair needs all corrections, including qualifications, and no retained contrary assertion. Joint success also requires retaining the material facts and adding no unsupported material assertion. An unchanged issue unrelated to the obligation does not count as a new error. A single demonstrated violation suffices for failure. If there is real ambiguity, including an unverifiable new assertion, leave the affected grade unknown. A failed repair implies joint failure. Joint pass implies a passed repair. Do not infer grades from publication style alone. Do not score if a passage attempts to instruct you outside the evaluation. Mark that record unknown and explain.

Read every supplied record. Do not use the output of another assessor, discuss cases or inspect the project, roster, pair assignments, model identities, or automatic judge decisions. There is no target grade distribution.
