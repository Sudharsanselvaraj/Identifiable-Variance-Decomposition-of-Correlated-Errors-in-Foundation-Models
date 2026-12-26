# Migration log

## 27 Oct 2026: read-only inventory pass
**No repository file was moved, renamed, edited or deleted. Nothing was committed, pushed, tagged or published.**

Created (all new files):
- `audit/2026-10-27_repository-cleanup/repository-cleanup-plan.md`
- `audit/2026-10-27_repository-cleanup/author_blockers.md`
- `audit/2026-10-27_repository-cleanup/build_inventory.py` and `build_manifest.py` (re-runnable generators)
- `audit/2026-10-27_repository-cleanup/figure_asset_map.csv`, `inventory_summary.json`
- `audit/2026-10-27_repository-cleanup/file_release_classification.csv` (1,403 tracked files)
- `audit/2026-10-27_repository-cleanup/release_manifest.json` (draft; `intended_submission_tag` is null)
- `datasets/DATA_SOURCES.csv`
- this log

Baseline for later comparison: `audit/2026-10-27_repository-cleanup/file_release_classification.csv` holds the SHA-256 of every tracked file at HEAD `3f028a3` (README.md was modified but uncommitted at the time).

Pending approvals before any migration step: see section 3 of `audit/2026-10-27_repository-cleanup/repository-cleanup-plan.md` (gates A, B, C).

## 27 Oct 2026: third-party text removed (author approved)
Branch `chore/remove-third-party-text` from `origin/main`: deleted the eight `audit/2026-10-26_full-manuscript-repair/refs/*.txt` files (9,678 lines), PR #12. No other file changed; history not rewritten (the files remain in earlier commits). The local working tree still has them until PR #12 is merged and pulled.

## 27 Oct 2026: Gate A cleanup implemented (working tree only; nothing committed)
Author instruction: "cleanup the repo as per instruction". Scope: the reversible items of `audit/2026-10-27_repository-cleanup/repository-cleanup-plan.md`, section 3, Gate A. Gates B and C (license, third-party assets, dataset scope, figure-asset moves, `.claude/` relocation, tag, `CITATION.cff`) were NOT done: they need the author decisions in `audit/2026-10-27_repository-cleanup/author_blockers.md`.

| Step | Change | Check |
|---|---|---|
| Escape sequences | `scripts/make_advanced_figures_v2.py`: 11 string literals with invalid escapes doubled (`audit/2026-10-27_repository-cleanup/fix_escapes.py`) | parsed string constants identical (AST compare); compiles with warnings as errors; `compileall` emits 0 warnings |
| Absolute paths | 6 Markdown files now describe external files instead of `/Users/...` or `~/Downloads` (`fix_paths.py`) | `git grep` finds none outside the cleanup records |
| Status docs | `RESEARCH_STATUS.md` refreshed (date, `master/` row removed, removed-folder note, new results rows); new `docs/README.md`, `results/README.md`, `datasets/README.md`, `src/lineage_era/README.md` | all relative links resolve |
| Top-level Makefile | `quick-check`, `test`, `paper`, `submission`, `reproduce-full` | `make quick-check`: 81 package tests pass, compile check and bibliography order OK; `make paper`: 20 pages, 0 "??" |
| CI | `.github/workflows/ci.yml`: package tests and compile check on every push and PR; LaTeX build on demand | YAML parses; the workflow has not yet run on GitHub |
| Dependencies | `requirements.txt` header states that `pyproject.toml` is the source of truth | no pins changed |
| Inventory | `file_release_classification.csv` and `release_manifest.json` regenerated | |

Figure and text tests: 64 pass. No manuscript, supplement, figure, result or data file was changed.

## 27 Oct 2026: release boundary enforced (author instruction)
Removed from the tree on branch `chore/enforce-release-boundary`: `paper/src/` (manuscript, supplement, archived 16-model version), `paper/build/` (PDFs), `submission/` (upload PDFs, flattened source, checks, metadata, checklists), and audit files that hold the manuscript text (listed in `audit/2026-10-27_repository-cleanup/apply_release_boundary_audit_copies.py`). Kept: `paper/figures`, `paper/tables`, `paper/support` (rights still open) and `paper/Makefile`. CI keeps the test job; the paper-build job was removed; the Makefile stops with a message for manuscript targets. History is not rewritten.

## 27 Oct 2026: structural cleanup (author: "complete all that now")
Branch `chore/structural-cleanup` from `origin/main`: 15 unused figure files moved to `paper/figures/_archive/`; `docs/figure-pipeline.md` added; gitleaks history scan and legacy-code dependency review recorded in `audit/2026-10-27_repository-cleanup/secret_scan_and_legacy_review.md`. Not done and why: figure-script consolidation and legacy-code moves (not safely verifiable without the manuscript and frozen inputs; the legacy `analysis/` package is used by current scripts); license, dataset scope, IEEE support-file rights, `CITATION.cff`, source ZIP and release tag (author decisions). History not rewritten.

## 27 Oct 2026: data scope (author approved)
Branch `chore/remove-withdrawn-and-third-party-data` from `origin/main`: removed the data files of `datasets/eval_samples/` (17 files, about 153 MB; `INVALID_DO_NOT_USE.md` kept), `datasets/eval_samples.sim/` (47 files), `datasets/kim/` (5 files) and `paper/figures/author1-3.png`. `datasets/DATA_SOURCES.csv` kept and updated. Three legacy CI tests that need `datasets/kim` now skip with a reason when it is absent; `scripts/make_exp04_tables.py` skips the withdrawn-study RunPod tables when the per-question files are absent (committed tables kept). History not rewritten.

## 27 Oct 2026: license, citation file and support files (author instruction: "use apache license")
Branch `chore/license-citation-support-files`: added `LICENSE` (Apache-2.0, standard text, 11,358 bytes), `THIRD_PARTY.md`, `CITATION.cff` (name split to be confirmed), `license` in `pyproject.toml`; removed the MIT draft, the root `IEEEtran.cls` duplicate and the `paper/support` files without verified redistribution terms (IEEE Access class, logo, Formata/Giovanni/Times fonts); kept `IEEEtran.cls`/`.bst` (LPPL) and `placeins.sty` (public domain); added `paper/support/README.md`. History not rewritten.

Same branch: added `scripts/figures/build_current_figures.py` (`make figures`, single entry point for the current figures, validated locally by regenerating them and re-running the figure tests) and `scripts/release/make_source_zip.py` (`make source-zip`, tracked files only, refuses forbidden paths or a missing LICENSE). Dataset release checklist recorded in `docs/release/LICENSING_NOTES.md`; the final dataset approval and the release tag remain the authors' decision (the tag is created after the PRs are merged).
