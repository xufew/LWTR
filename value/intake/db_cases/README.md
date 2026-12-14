# Database documentation corrections

This intake contains 30 historical corrections from 30 distinct upstream commits, with zero constructed controls. The 11 PostgreSQL, 8 StarRocks and 11 TiDB cases refer to specific revisions. They describe the selected versions only. The 30 old and new claims are short English paraphrases of the changed facts. The questions and checks were written for this intake. The StarRocks source for `db_sr01` is Chinese and the other 29 sources are English.

## Selection and accounting

On 2026-12-14 UTC we searched public upstream GitHub histories for fixes to defaults, types, parameters and example outputs. The GitHub connector supplied ranked commit searches and per-file diffs. [Search records](search.jsonl) preserve query strings, returned SHAs and fetched diff SHAs. Across 27 searches with a 30-result cap, we received 284 hits, 252 distinct commits and 72 distinct fetched diffs. We inspected candidate subjects and selected diffs by hand. The 180 search hits without a fetched diff and the 42 fetched but unused commits are unselected. They have no systematic rejection labels.

| Repository | Distinct hits | Fetched diffs | Included |
| --- | ---: | ---: | ---: |
| [postgres/postgres](https://github.com/postgres/postgres) | 67 | 24 | 11 |
| [StarRocks/starrocks](https://github.com/StarRocks/starrocks) | 24 | 10 | 8 |
| [pingcap/docs](https://github.com/pingcap/docs) | 29 | 24 | 11 |
| apache/doris-website | 35 | 5 | 0 |
| duckdb/duckdb-web | 36 | 9 | 0 |
| ClickHouse/ClickHouse | 30 | 0 | 0 |
| redis/redis-doc | 30 | 0 | 0 |
| trinodb/trino | 1 | 0 | 0 |

We retained one scalar fact per commit with a visible change in upstream documentation and separate implementation or regression evidence for the corrected value. We prioritized projects with enough eligible examples, exact independent evidence and explicit version scope. We avoided stylistic changes, vague statements and environment-dependent outputs. This purposive sample supports no estimate of error prevalence. No model outputs, scores or grader decisions were used to choose cases.

## Provenance and verification

[Corrections](corrections.jsonl) records both the parent and corrected raw file for every case. The suffix `^` selects the first parent of the pinned commit. Both line numbers and character columns start at one. We matched the changed lines in the GitHub patch to the two independently downloaded raw files. Per-file SHA-256 and Git blob hashes cover the original bytes. Per-line hashes omit the terminal newline. UTC download times are included.

[Evidence](evidence.jsonl) contains line-numbered excerpts from 45 unique implementation or regression files. Each excerpt joins the selected unmodified UTF-8 lines with LF, omitting the final line terminator. PostgreSQL and StarRocks use the same commit as the documentation fix with a distinct implementation path. TiDB uses an explicit release of [pingcap/tidb](https://github.com/pingcap/tidb) and the corresponding source commit. These releases establish the fact for the named version only and may have been tagged after the documentation edit. For `db_td11`, the release's go.mod also determines the [TiKV client](https://github.com/tikv/client-go) revision.

Run `python3 -I verify.py` from this directory to produce an ID-to-string JSON object offline. It reads only the evidence file. It statically parses declarations, constructors, function registries and a published test result. The Routine Load check multiplies the configured batch size by the implementation's coefficient. The PostgreSQL checks expand standard SQL aliases where requested. The TiDB checks distinguish fresh-cluster bootstrap values from generic variable defaults. These checks do not execute upstream code or launch databases.

Run `python3 -I audit_sources.py` to compare the recovered values against all rows, check IDs and verify license files. The optional `--online` flag fetches pinned raw files again, including the documentation before and after, and checks file hashes, changed scalars and code excerpts. At intake, the same byte and line checks ran against the locally downloaded upstream originals. [Checksums](SHA256SUMS) cover the delivered files except the checksum list itself.

## Attribution and licenses

The [license inventory](licenses/sources.jsonl) records source URLs and hashes. Excerpts retain their upstream terms. [PostgreSQL](licenses/POSTGRESQL.txt) is credited to the PostgreSQL Global Development Group and the Regents of the University of California. The Apache-2.0 excerpts include [StarRocks](licenses/STARROCKS.txt), copyright 2021-present StarRocks, Inc., including the [NOTICE](licenses/STARROCKS-NOTICE.txt) for code derived from Apache Doris, [TiDB](licenses/TIDB.txt), copyright 2015, 2017, 2019 and 2021 PingCAP, Inc., and [client-go](licenses/TIKV-CLIENT-GO.txt), copyright 2021 TiKV Authors and PingCAP, Inc. TiDB bootstrap files also credit the ql Authors, copyright 2013, with their [BSD-style terms](licenses/TIDB-QL.txt).

The PingCAP documentation repository used [Apache-2.0](licenses/PINGCAP-DOCS-APACHE.txt) at seven selected revisions and [CC BY-SA 3.0](licenses/PINGCAP-DOCS-CC.txt) at four. For `db_td01`, `db_td02`, `db_td03` and `db_td10`, the source is credited to PingCAP and the original contributors through the per-row commit URLs. Any adaptations of those four documentation claims are provided under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The original wording was condensed to a single factual claim in each case.
