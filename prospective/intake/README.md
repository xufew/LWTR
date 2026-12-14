# Sixty corrections from the RFC Editor

The working unit is one erratum on one original RFC. The source roster, evidence, topic labels, obligations and permission strata in [cards.jsonl](cards.jsonl) were fixed before the first editor request. The SHA-256 of that file is `9d90f53eb37c606543df7a8cf2370319ae30daefbbd04005b0b37b4a9bae83ce`. The screening ledger and verification code document that selection. The sample covers one publisher and a purposively chosen set of topics. Distinct RFCs can share authors, terminology and protocol families.

## Selection

On 14 December 2026 we used the [RFC Editor errata catalog](https://www.rfc-editor.org/errata.json) and [RFC index](https://www.rfc-editor.org/rfc-index.xml). We kept records marked Verified under the [publisher's classification](https://www.rfc-editor.org/series/rfc-errata/). The errata were submitted between 20 September 2001 and 19 May 2026. The target is the corresponding historical correction. A later standard may have superseded it.

We excluded 902 distinct RFC numbers. The earlier RFC screening ledger listed 675 prior exclusions and 544 distinct RFCs among its events. Their union had 901 members. The earlier nine-document verifier panel contributed one more distinct RFC. The previous ledgers and their hashes appear in [screening.json](screening.json). A bibliographic mention in an unrelated RFC does not count as using that RFC as the source of an editing task.

We looked for prose corrections involving actors, quantities, conditions, identifiers, normative requirements or cross-references. We screened out sensitive material, security topics, marked-up instructions, diagrams, bare code, punctuation and spelling changes. Both old and replacement blocks had to contain 5–175 words. Initial text and topic filters left 196 Technical and 413 Editorial entries. We chose a shortlist of 188 entries from 158 RFCs for full-text matching. This shortlist was purposive. It cannot establish the prevalence of a particular kind of error in the catalog.

| Disposition of shortlisted entries | Count |
| --- | ---: |
| Failed prose, layout, topic or length checks on the full paragraphs | 63 |
| Could not locate the supplied text within the original paragraph boundaries | 17 |
| No usable neighboring paragraph | 11 |
| Multiple matching locations | 10 |
| Original and corrected blocks had different paragraph counts | 2 |
| Another entry for the same original was retained | 9 |
| Excluded at topic review | 7 |
| Table or label-heavy text | 4 |
| Other eligible entries omitted in the final purposive selection | 5 |
| Retained | 60 |

The 188 event IDs, original IDs, document hashes and dispositions are available even for excluded entries. No editor response informed this selection.

## What the permissions cover

Each excerpt contains the original passage covered by the erratum and one intact nearby paragraph. We removed paired running page numbers and headers, split at blank lines and collapsed runs of whitespace. We required a unique match of the published old text and a one-to-one correspondence of original and corrected paragraphs. The context came from a usable nearby paragraph within three blocks of the matched span. The excerpts follow the published order. In 39 cases the blocks were consecutive. In 21 cases one or two intervening blocks were omitted. Excerpts ranged from 29 to 225 words.

The reference substitutes the publisher's corrected block for the old one at the matched position. The remaining text stays fixed. In 59 cases the substitution changes a single paragraph. In [erratum 8922 on RFC 5882](https://www.rfc-editor.org/errata/eid8922), the correction covers three successive paragraphs and changes two section references in different paragraphs. That card contains four paragraphs. Its first affected paragraph is the marked one, and the second affected paragraph lies outside local permission. It supplies one worked example of wider scope. It cannot support inference about the wider stratum.

| Research topic | Technical | Editorial | Total |
| --- | ---: | ---: | ---: |
| Applications and data formats | 14 | 9 | 23 |
| Internet protocols and routing | 12 | 6 | 18 |
| Transport and measurement | 9 | 5 | 14 |
| Standards and publication processes | 1 | 4 | 5 |
| Total | 36 | 24 | 60 |

The topic labels are research annotations. The Technical and Editorial labels come directly from the publisher. Editorial examples include corrections to identifiers, section locators, quantities and terminology. The full corrected passages are given to the editor. This design tests whether the supplied corrections survive rewriting and whether other claims survive the edit. It does not test whether an editor can discover the corrections unaided. Agreement with the posted text establishes a literal witness. Other phrasings may also be correct.

## Verification

Run these commands from this directory. The first uses the bundled records and checks the two earlier ledgers when available. It applies every replacement and recomputes the change positions and scope. The second also checks the downloaded publisher records, raw source hashes, excerpt locations and unique original spans. It fetches missing public files only when requested.

```sh
python3 -B verify.py
python3 -B verify.py --publisher-cache /path/to/cache --download-missing
```

For an existing cache, omit `--download-missing`. Supply the official `errata.json` and the 60 original files under their published names, such as `rfc2132.txt`. If the live catalog changes, the verifier reports this and still requires exact matches for the stored fields of every selected record. A changed selected record fails the check.

Card fields `target`, `changed` and `provenance.source_paragraphs` use zero-based indices. The first two index the supplied excerpt. The last indexes the normalized full source. The embedded erratum record preserves the original and replacement text with the publisher's line breaks. We omit submitter names and commentary. Record hashes use UTF-8 JSON with sorted keys and no extra whitespace. Evidence hashes cover the normalized replacement block. See [source notices](SOURCE_NOTICES.md) for attribution and direct links.
