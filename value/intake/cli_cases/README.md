# CLI correction intake

On 2026-12-14 we selected 30 documentation corrections from 30 different upstream commits. Each of fd, ripgrep, jq, rclone and curl contributes six cases. The curl group includes three libcurl API cases. The commits span 2011-12-15 to 2026-12-05 by committer date. There are no authored negative controls. This is a purposive sample. Its size cannot be used to estimate the frequency of documentation errors in these projects.

## Selection and provenance

We searched public default-branch Git histories for documentation, manual, help, default, example and correction terms, then inspected relevant diffs. Repository heads at retrieval are listed below. The search was exploratory, with no fixed count of screened candidates. We retained cases where a change replaced a factual assertion, example result, flag, parameter, or overbroad rule and separate implementation or test evidence could resolve a single scalar. We excluded cosmetic edits, new features, unverified changes and repeat URLs. We did not solicit or grade any model answers.

| Upstream | Head at retrieval |
| --- | --- |
| [sharkdp/fd](https://github.com/sharkdp/fd) | d5e53849ce96ee1dd8a9a8daa50942bc820d7811 |
| [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep) | 3e85c6c148fdce38a99ceeb9d2780dc7b03b4a4f |
| [jqlang/jq](https://github.com/jqlang/jq) | 0ae0618cff9e563f53e8f8da7e8a0faddd82e2bf |
| [rclone/rclone](https://github.com/rclone/rclone) | ef60470c51e7256375de14f0cf7276f2b32e230a |
| [curl/curl](https://github.com/curl/curl) | b7510ab5051a901ee2797db102a230d8955ba19b |

* `cases.jsonl` contains normalized English claims and prompts. The error and answer are consequences of the documented change, sometimes instantiated on a concrete input. For example, the older fd thread rule is applied to 128 available cores. The jq arithmetic update uses an object of length two and an old field of five. Evaluating the former documented expansion gives ten, whereas running the actual update gives seven. The jq suffix case compares array lengths and the stream case compares a path index. These scalar projections are author adaptations.
* `sources.jsonl` identifies the commit and parent, affected path, selected removed and added lines, patch source and SHA-256. It also stores 43 exact implementation or test excerpts from 36 pinned file revisions, their line ranges and SHA-256 digests of both the excerpts and full files. For fd, ripgrep and jq the diff is a local Git diff and the source is a Git blob. For curl and rclone the patch is GitHub’s commit patch and the raw file comes from the same revision. In two cases the relevant implementation is in a different part of the file containing the help edit. These are fd’s thread limit and rclone’s S3 cutoff validator.
* `patches.jsonl` lists commit authors, public patch links and SHA-256 for all 30 GitHub patch responses. Each patch header was checked for its commit ID, then its file diff was checked for both selected lines. A future GitHub patch rendering may differ in formatting. To check a source snippet, retrieve the full raw file at the given commit and path, compare its digest and then slice the inclusive one-based range retaining line endings.
* `jq_runs.jsonl` records literal arguments, standard input and output, and checksums of the executable and standard output for five local runs. They used jq 1.7.1-apple. They establish results on this independent build. We did not build individual historical jq revisions. The sixth jq case reads the builtin definition at its upstream commit.

## Replay

From this directory, run `python3 verify.py` with Python 3.9 or newer. It emits the 30 ID-to-string answers as a JSON object. The verifier never reads `cases.jsonl` or derives answers from documentation text. It uses static source or fixture extraction for 25 cases and parses the five recorded jq outputs. Static checks depend on the indicated source semantics and are narrower than executing a complete historical build. No network access is required. Run `python3 verify.py --live-jq` to additionally execute five fixed literal probes with jq on PATH and compare stdout byte for byte. Both modes reproduced all 30 answers during curation. Check package integrity with `shasum -a 256 -c SHA256SUMS`.

## Attribution

Only selected source and documentation excerpts are included. Individual upstream authors, titles and source URLs appear in the provenance files. The statements, questions and scalar reductions are adapted here. The following notices are preserved in `licenses/`.

* fd uses the MIT terms. Notices are taken from `LICENSE` at c38ef0e, `LICENSE-MIT` at e30bc16 and the retrieval head.
* ripgrep uses the MIT option in `LICENSE-MIT` at its retrieval head.
* jq code uses MIT terms. The jq manual excerpts are licensed under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The relevant sections of `COPYING` at the retrieval head are included. No bundled third-party implementation is used.
* rclone uses the MIT terms in `COPYING` at 060195ce5461f9ffbea9d00897d51f1b96ab51a7.
* curl and libcurl use the curl license in `COPYING` at fb33362e42407edc50bc7d0c9a03e81499cb1763.
