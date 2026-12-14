# Fixed-budget audit replay

The two archived panels already had results when these policies were specified. This is a retrospective simulation of information access. It evaluates what checking a particular text could reveal against the same frozen joint reference. It cannot establish the quality, cost in minutes or independence of a new adjudicator.

## Reproduce or reuse

Python 3.9 or newer, standard library only. From this directory, run

```sh
python3 -I -S -B budget.py verify
python3 -I -S -B budget.py run --input RECORDS.jsonl --output /tmp/strata.json
```

The first command hashes both ledgers, verifies recovered ranges and counts, checks duplicate and missing records, independently enumerates 210 pivotal subsets, and regenerates the published artifacts in memory for byte comparison. The second writes the per-panel and per-editor results alone. Importers may call `budget.analyze(rows)[panel][editor]["percent"]["20"]["weight"]` on a sequence of dictionaries. `budget.py write` regenerates RESULTS.json, REPORT.md and table.tex from the two ledgers. The optional full source tree includes `prepare.py verify` for checking the original data hashes and the extraction. Portable verification requires neither the full tree nor a network connection.

## Assignment records

Each JSON line contains exactly nine fields.

| Field | Meaning |
|---|---|
| panel, editor | Strings defining independent analysis strata, each with its own audit budget |
| event | Source event ID within the stratum |
| replicate | Positive integer identifying a matched pair within that event |
| arm | DOCUMENT or LOCAL, exactly once each for every pair |
| id | Stable opaque ID shared by identical text from the same event, or null for no delivery |
| direct, structured | Each is pass, fail, unknown for a valid abstention, or null for a technical failure or unavailable judge |
| reference | Frozen joint pass, fail or unknown. A delivered text always has one of these values |

An undelivered row must have all three grades null. Its task score is fixed at zero, and it remains in the denominator. A missing judge response on a delivered text remains open. Reuse the same ID for repeated text within the event and require consistent grades. Distinct IDs are separate checks, including IDs whose signed weight cancels. Each editor and panel is replayed separately. Unavailable second judges cause the opposite-grade policy to reduce to random and the combined policy to reduce to weight alone.

RECORDS.jsonl contains 42 distinct texts from the six original sources and 52 from the five-project subset, each restricted to pairs where both permissions produced rewrites. ALL_ASSIGNED.jsonl restores all 96 assignments from 48 five-project pairs for event omission tests, including repeated text. It overlaps the second panel. The ledgers use the first valid grade for each judge and text. Only initially missing slots receive replacements. The twelve paced repeat controls supply no primary grades.

## Budget and priorities

Each delivered text can be inspected once. For N distinct texts and percentage p in {5, 10, 20, 30, 50, 100}, spend ceil(Np/100) checks. An inconclusive reference costs one check. No top-ups or adaptive changes follow a reveal. The lower budget is a prefix of the same priority ordering with uniform random ordering inside each score tie. Each budget is averaged over its own induced marginal distribution.

For E retained events, let an event have R matched pairs. A document-wide assignment contributes +1/(ER) to its text coefficient c and a local assignment contributes −1/(ER). Sum these coefficients for repeated text in that event. Define O as one for an explicit pass/fail conflict in either direction and zero otherwise. Define A as one when at least one valid grade is unknown. Technical failures alone never set A. Higher scores are inspected first.

| Policy | Score |
|---|---|
| random | 0 |
| opposite | O |
| abstain | A |
| weight | abs(c) |
| combined | abs(c) × (1 + O) |
| ceiling | abs(c) if the reference is settled, 0 otherwise |

The first five functions receive only the absolute coefficient and the two returned judge grades. They never see a reference grade, a reference-availability flag, a source name, an arm or an ID. The last policy knows in hindsight which checks settle labels. It maximizes width reduction by additivity. Its error counts and withdrawal rates are incidental, with no optimality guarantee.

## Outcomes

The estimand is the equal-event average of document-wide minus local joint pass rates. Each checked pass adds c to both endpoints and a checked fail adds zero. For the primary **supported** bound, every unchecked or unresolved delivered text adds [min(0,c), max(0,c)]. There is one contribution per distinct text. Endpoints and widths use percentage points. The reduction equals 100 times the sum of absolute coefficients of settled checks. The mean endpoints across tied selections describe an expectation, not a realized interval. The zero-check width can differ across new inputs. A zero starting width has no defined proportional reduction.

A confirmed FP is a direct pass with a checked reference fail. A confirmed FN is the reverse. Neither abstentions nor decisions on unresolved references count as confirmed mistakes. Recall is null when there is no such mistake. Rates and widths are averaged equally over the four historical strata. Expected counts are totals. The archived 20% example spends 21 checks because each stratum rounds up separately.

A separate **hybrid** diagnostic provisionally retains unchecked direct decisions. Every checked text replaces that grade by its reference, reopening the decision if necessary. This diagnostic can exclude a valid reference value. A strict document-wide lead requires the lower endpoint to exceed zero. A strict local lead requires a negative upper endpoint. A point tie requires both endpoints to equal zero. All other sign-indeterminate intervals are open. A lead is excluded by the full reference if the latter allows no value with that strict sign. Withdrawal means the initial excluded strict lead is absent after the checks, and is null for all other starting states. It does not require the opposite sign or a confirmed error. A disjoint interval has no overlap with the reference, which also covers missed leads reported as ties. These are descriptive comparisons to the frozen partial reference.

The only randomness is which texts are drawn from the score group crossing the budget boundary. The code groups tied items by their integer endpoint changes, uses binomial coefficients to count every subset with each possible joint endpoint pair, then computes probabilities before averaging. This preserves the dependence between endpoints and uses sampling without replacement. Results are rounded to nine decimals. The probabilities describe this finite set of choices. They imply neither sampling confidence nor generalization to new sources. Every leave-event-out check drops all assignments for that event and reweights all remaining events equally.
