# Python API default corrections

This intake contains 70 restated documentation corrections from 70 distinct single-parent GitHub commits and 64 repository names. IDs run from `transfer_py01` to `transfer_py70`. Each item asks about a default declared in Python code at the cited revision. The `anchor` is the exact case-sensitive parameter or field name. The question and both English statements are short restatements of the target fact. The original disagreement comes from the upstream diff. No errors were introduced for this collection.

## Selection

On 2026-12-14 we searched GitHub commit messages in named Python projects and across public repositories, combining terms including *default*, *docstring*, *wrong*, *incorrect*, *fix*, *match* and *stale*, sometimes in date ranges. We retrieved candidate diffs and used changed documentation lines, enclosing docstrings and Python AST declarations to identify possible discrepancies. `screen.jsonl` inventories 625 distinct downloaded commits with Git diff headers. The 555 marked `not_selected` include duplicates across forks, unrelated changes, changes in the implementation, clarifications and candidates we did not pursue. Search limits and availability affected retrieval. This convenience sample does not estimate error prevalence.

We checked that each retained old and revised line actually changed, that both appear in a docstring of the named API or the class documenting its constructor, and that the named declaration resolves to the same scalar on both revisions. Where several discrepancies qualified, we selected one simple scalar per commit. We excluded repositories in the previous prospective intake and the specified reference projects. No model runs or generated candidate answers participated in selection.

There are three observations for sktime, two each for TRL, Diffusers, MONAI and pyxem, and one each for the other 59 repository names. Counts use repositories as groups. Related repositories such as pymatgen-core and pymatgen (distinct targets in `transfer_py64` and `transfer_py65`) can share history and contributors.

## Verification

Run `python3 -B verify.py` with Python 3.12 or later. It reads only `evidence.jsonl` and emits an ID-to-string JSON object. The verifier parses the pinned implementation fragments and checks that the parent and fix agree. The set contains 62 ordinary argument defaults, four defaults referencing constants, two dataclass field defaults and two direct class field defaults. Python's scalar string representation determines the output.

The questions concern declared values, even when an omitted argument can trigger further processing. For example, `transfer_py34` asks about the Python loader argument, whose declared value is `None`. The underlying engine has its own fallback. Likewise `transfer_py43` concerns the signature of `dataset_module_factory`. A correction can accompany changes to other parameters, examples or code. The check addresses only the named default. It does not establish general semantic correctness or independence of authorship.

Run `python3 -B verify.py --online` to retrieve the parent and fix versions of each file from raw.githubusercontent.com, verify file SHA-256, Git blob SHA-1, documentation line SHA-256 and docstring location, and repeat the implementation extraction. No upstream code is executed or imported. Network availability and the local Python certificate store affect this optional check.

`cases.jsonl` links each upstream commit. `evidence.jsonl` identifies the repository, file, revisions, 1-based documentation lines, implementation line numbers and exact implementation fragments. Source hashes use unmodified file bytes. Line hashes omit line terminators. At collection we compared all 140 Git blob hashes to the corresponding abbreviated file identifiers in the diffs. The diff hashes describe the retrieved GitHub rendering, which can change independently of the pinned source.

## Attribution

`licenses.jsonl` links the root license file at each fix revision and records its SHA-256. `NOTICES.txt` preserves the corresponding file contents, grouping identical files by ID. The labels describe the retrieved root text. Follow the source links for any local notices, additional attribution or file-specific terms. The retained upstream code consists of short declaration fragments.
