# Tool and infrastructure corrections

This collection contains 71 documentation fixes in 71 unique upstream commits from 21 projects. The commit dates range from 2015-04-11 through 2026-10-26. We selected the records on 2026-12-14 before collecting editor or reader output. There are no authored controls.

## Selection

We searched public Git histories and GitHub commit metadata for documentation, help, examples, options, value, defaults, incorrect, fix and related terms. We also compared adjacent replacement lines in documentation patches. The search was exploratory, with no fixed denominator. Selection favored changes with a short scalar answer and a checkable implementation, test or configuration declaration. We excluded prior-study projects, repeated commits, purely stylistic edits, unverified changes and cases in which an implementation change was needed to support the correction. The sample cannot estimate how often upstream documentation is wrong.

| Upstream project | Corrections |
| --- | ---: |
| [alacritty/alacritty](https://github.com/alacritty/alacritty) | 4 |
| [containers/buildah](https://github.com/containers/buildah) | 1 |
| [clap-rs/clap](https://github.com/clap-rs/clap) | 7 |
| [docker/cli](https://github.com/docker/cli) | 5 |
| [bootandy/dust](https://github.com/bootandy/dust) | 1 |
| [eza-community/eza](https://github.com/eza-community/eza) | 3 |
| [fish-shell/fish-shell](https://github.com/fish-shell/fish-shell) | 6 |
| [junegunn/fzf](https://github.com/junegunn/fzf) | 4 |
| [cli/cli](https://github.com/cli/cli) | 4 |
| [helm/helm](https://github.com/helm/helm) | 8 |
| [gohugoio/hugo](https://github.com/gohugoio/hugo) | 3 |
| [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) | 1 |
| [grafana/loki](https://github.com/grafana/loki) | 1 |
| [lsd-rs/lsd](https://github.com/lsd-rs/lsd) | 6 |
| [neovim/neovim](https://github.com/neovim/neovim) | 1 |
| [containers/podman](https://github.com/containers/podman) | 1 |
| [dalance/procs](https://github.com/dalance/procs) | 1 |
| [restic/restic](https://github.com/restic/restic) | 3 |
| [chmln/sd](https://github.com/chmln/sd) | 1 |
| [starship/starship](https://github.com/starship/starship) | 8 |
| [traefik/traefik](https://github.com/traefik/traefik) | 2 |

## What was checked

* **cases.jsonl** contains adapted English claims, questions, subject identifiers and scalar reductions. Each question refers to its pinned revision, including historical spellings and defaults. Some questions apply the change to a particular input. The fish loop uses seven as the failing condition's status. The sd example counts positional arguments, including the empty replacement. The fzf popup example asks which dimension receives the first percentage. The procs example counts columns with numeric search enabled. The Traefik question distinguishes the integer copied from a Kubernetes spec from later transport defaults.
* **sources.jsonl** identifies the author, repository, parent, revision, file, selected removed and added lines, and patch SHA-256. Both documentation lines were checked against the exact upstream files at the indicated positions. Their full-file hashes and line links are included. Twenty patches were rendered by local Git using the recorded command. The other 51 were downloaded as GitHub commit patches with matching commit headers. Patch rendering can vary. Use the linked file revisions to check the actual lines.
* The same records store 128 verbatim implementation, test, or configuration excerpts from 82 files counted by revision and path. Every excerpt was checked byte for byte in both the parent and the corrected revision. This includes ten cases with a help or comment change in the same file as the implementation evidence. To audit an excerpt, fetch either linked full file, confirm its SHA-256, and slice the inclusive one-based line interval for that revision, preserving line endings. The excerpt hash applies to both versions.
* **rules.jsonl** supplies one extraction pattern per case and any additional source requirements and operation. The verifier reads only the implementation excerpts from the evidence records. It never reads the question file or uses the changed documentation lines as inputs. No upstream code was run. Static checks verify narrow properties of cited code without building historical releases. For example, the arithmetic check applies the source format to the specified input, and the Podman check resolves a standard HTTP status name.

## Offline replay

Run these commands from this directory with Python 3.9 or newer.

~~~sh
shasum -a 256 -c SHA256SUMS
python3 -B verify.py
~~~

The verifier checks excerpt hashes and emits one JSON object mapping each case ID to its derived string. It requires only the standard library.

## Attribution

The selected upstream documentation lines and source excerpts are reproduced verbatim. The English prompts, claim adaptations, scalar reductions and extraction rules were prepared for this study. **licenses.jsonl** maps each case to source URLs, local notice files and hashes. The licenses directory includes 43 project notices, license texts and attribution records, deduplicated within projects. Docker entries include the vendored Docker code notices where applicable. The eza excerpts include material credited to Christina Sørensen (2024), Christina Sørensen and eza contributors (2023–2024), and Benjamin Sago (2014). The corresponding source headers and REUSE files identify the applicable terms. Preserve upstream notices with the excerpts.
