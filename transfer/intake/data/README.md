# Configuration and API corrections in data systems and JVM projects

[Cases](cases.jsonl) contains 78 historical documentation corrections from 78 distinct upstream commits in 17 projects. The source dates span 2008–2026. All selected documentation is in English, including reference tables, configuration pages and API comments. Each row isolates one changed fact. The old and new sentences paraphrase the affected claim. We wrote the question, subject identifier and check for this study. No constructed controls enter this intake.

| Project | Corrections | Upstream |
| --- | ---: | --- |
| Doris | 10 | [Implementation and earlier docs](https://github.com/apache/doris), [website](https://github.com/apache/doris-website) |
| ClickHouse | 9 | [ClickHouse/ClickHouse](https://github.com/ClickHouse/ClickHouse) |
| Druid | 9 | [apache/druid](https://github.com/apache/druid) |
| Elasticsearch | 9 | [elastic/elasticsearch](https://github.com/elastic/elasticsearch) |
| Spark | 8 | [apache/spark](https://github.com/apache/spark) |
| Flink | 6 | [apache/flink](https://github.com/apache/flink) |
| Iceberg | 6 | [apache/iceberg](https://github.com/apache/iceberg) |
| Pulsar | 4 | [apache/pulsar](https://github.com/apache/pulsar) |
| Spring Boot | 4 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot) |
| Tomcat | 4 | [apache/tomcat](https://github.com/apache/tomcat) |
| Trino | 3 | [trinodb/trino](https://github.com/trinodb/trino) |
| Cassandra | 1 | [apache/cassandra](https://github.com/apache/cassandra) |
| Hadoop | 1 | [apache/hadoop](https://github.com/apache/hadoop) |
| Kafka | 1 | [apache/kafka](https://github.com/apache/kafka) |
| pgJDBC | 1 | [pgjdbc/pgjdbc](https://github.com/pgjdbc/pgjdbc) |
| RocketMQ | 1 | [apache/rocketmq](https://github.com/apache/rocketmq) |
| ShardingSphere | 1 | [apache/shardingsphere](https://github.com/apache/shardingsphere) |

## Selection and scope

We searched public upstream GitHub commit messages on 2026-12-14 UTC, prioritizing corrections to defaults with short, independently verifiable answers. The [search log](search.jsonl) records 126 completed searches over 47 repository names with up to 30 hits per query. These returned 1,373 hits and 1,022 distinct commit hashes. We retrieved 161 distinct candidate patches for screening. An exploratory search, failed requests and file lookups used to locate implementation paths are outside those search counts. Each included commit appears in the log.

Selection was purposive. We checked patches for changed scalar claims and looked for distinct implementation paths supporting the revised value. We excluded unclear changes, unsupported values, equivalent unit conversions and examples that could be mistaken for a program default. Unselected hits have no exhaustive rejection labels. Some corrections fix a single incorrect cell or sentence even though another passage gave the right value. These include db_dd07, db_jp01 and db_ss01. No editor output or grade informed selection. This default-heavy sample cannot establish how frequently documentation errors occur.

Doris contributes four corrections from its code repository and six from its website. We count these together. The pgJDBC Java driver and the earlier PostgreSQL database server belong to the same ecosystem but are separate products with independent repositories and documentation. All facts concern the versions indicated. Absolute paths, model outputs and service credentials are unnecessary for verification.

## Evidence and checks

Run these commands from this directory with Python 3.10 or later.

```sh
python3 -I verify.py
python3 -I audit_sources.py
shasum -a 256 -c SHA256SUMS
```

The first command reads only [implementation evidence](evidence.jsonl) and returns an ID-to-string JSON object. It checks excerpt hashes and statically extracts scalars from initializers, constants, registrations, constructor arguments or fallback expressions. Explicit conversions handle units, arithmetic, enum names and formatting. These checks rely on the selected code paths and do not execute upstream software or measure live deployments.

The second command compares the independent observations to all rows, checks the search and source links, audits implementation continuity and validates license bytes. With the optional `--online` flag it also re-downloads the pinned raw files and checks their hashes, source locations, scalars and excerpts. At collection we ran the same byte checks on two downloads of all 378 distinct source URLs. [Checksums](SHA256SUMS) cover the delivered files except the list itself.

[Correction records](corrections.jsonl) identify the upstream patch by commit and SHA-256. We matched the replaced and replacement lines to the patch and verified both Git blob prefixes against the independently retrieved raw files. A caret after a commit selects its first parent. Source ranges and scalar columns are one-based, with inclusive endpoints. Full-file SHA-256 and Git blob hashes cover the original bytes. Line hashes omit terminators. Excerpts join unmodified lines with LF and omit the final terminator.

For 72 corrections the documentation and implementation share a repository. [Parent comparisons](continuity.jsonl) cover 89 implementation files at those corrections. In 87 pairs the files are byte-identical. Spark changed other text in SQLConf.scala while preserving the relevant declarations for db_sp05. Pulsar rewrote the equivalent 60,000 millisecond expression as one minute for db_pu01. The Flink startup script for db_fl03 already used the revised default before the configuration metadata changed. The ClickHouse fallback for db_ch04 applies when the XML setting is absent.

For the six website corrections we verified the corresponding Doris release candidate tags [4.0.2-rc02](https://github.com/apache/doris/tree/4.0.2-rc02) and [2.1.10-rc01](https://github.com/apache/doris/tree/2.1.10-rc01) using the full source commits in the evidence. These checks establish the selected versions only.

## Attribution

The [license and notice inventory](licenses/sources.jsonl) gives representative pinned upstream texts and hashes. Each evidence record identifies its applicable terms. Source snippets retain their upstream licenses. The package includes 72 Apache-2.0 records, five Elasticsearch records under the [Elastic License 2.0](licenses/Elasticsearch-Elastic-2.0.txt) including three also offered under SSPL-1.0, and one [BSD-2-Clause](licenses/pgJDBC-LICENSE.txt) record.

Credit belongs to the original contributors, including the Apache Software Foundation, Metamarkets Group Inc. (2012–2015), ClickHouse, Inc., Elasticsearch B.V., the original Spring Boot authors (2012–2015, 2012–2016 and 2012–2022), the Trino contributors and the PostgreSQL Global Development Group (1997 license and 2004 PGProperty.java). XMoreLikeThis also credits the Apache Software Foundation, copyright 2004–2005. See the included notices for additional credits.
