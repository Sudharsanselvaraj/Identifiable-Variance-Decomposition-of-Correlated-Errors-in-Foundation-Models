# Repository cleanup plan and release-readiness review (27 Oct 2026)

Status: **read-only inventory complete; nothing moved, deleted, committed, tagged or published.** Implementation of Stages 3-9 waits for the author decisions in `audit/2026-10-27_repository-cleanup/author_blockers.md`.

Inputs: the structure audit of the GitHub ZIP (`~/Downloads/repository_structure_audit.md`), the cleanup brief, and the working repository (branch `feat/figure-engineering`, HEAD `3f028a3`).
Outputs of this pass: `audit/2026-10-27_repository-cleanup/file_release_classification.csv` (1,403 tracked files: path, size, SHA-256, family, status, release class), `audit/2026-10-27_repository-cleanup/figure_asset_map.csv`, `audit/2026-10-27_repository-cleanup/inventory_summary.json`, `audit/2026-10-27_repository-cleanup/release_manifest.json` (draft), `datasets/DATA_SOURCES.csv`, `audit/2026-10-27_repository-cleanup/author_blockers.md`, `audit/2026-10-27_repository-cleanup/migration_log.md`. Generators: `audit/2026-10-27_repository-cleanup/build_inventory.py`, `build_manifest.py` (re-runnable).

## 1. Stage 0: source of truth

| Question | Finding |
|---|---|
| Which revision did the ZIP audit read? | An older GitHub snapshot: 18-page paper, 40 references, 11 combined figure floats, 16 figure-test failures. |
| Which revision is the intended final? | The 20-page, 45-reference, split-panel revision in the local commits on `feat/figure-engineering` (HEAD `3f028a3`). The author has not yet named it as the release revision or chosen a tag. |
| Where is it? | **Only local.** By the author's decision the new paper is not on GitHub: `origin/main` carries the older paper, and the remote feature branches were rewritten without paper changes. |
| Existing tags | `submission-candidate` points at `0ae08ee` (older), not at HEAD. No tag is intended yet (`release_manifest.json: intended_submission_tag = null`). |
| Uncommitted | `README.md` (same text as merged PR #11); 43 untracked files (41 TIFF copies, two third-party reference files). |

**Conflict to resolve first:** a public release tag must contain the paper, but the author asked not to push it. Decide whether the release waits until after acceptance, or ships without the paper (code, results and docs only) with the paper added later.

## 2. How the ZIP audit's findings stand now

| Finding in the ZIP audit | Status on the local HEAD | Evidence |
|---|---|---|
| Paper 18 pages, 40 references, combined figures | **Resolved locally** (20 pages, 45 references, 25 figure floats, 5 tables); the old version remains on `main` | `release_manifest.json` |
| Figure tests: 16 failing | **Resolved locally**: 64 pass in `analysis/figures`, 81 pass in the package tests | pytest on 27 Oct |
| Test/TeX version skew | **Resolved locally**; reappears for anyone testing `main` (old paper) | |
| Source ZIP absent from the upload package | **Open**: the build script writes it, but `*.zip` is git-ignored, so a clone never has it | `.gitignore` |
| README outdated | **Resolved** (rewritten; PR #11 merged) | |
| `RESEARCH_STATUS.md` dated 10 Oct, points at deleted `master/` | **Open** (new: `master/` was deleted on 27 Oct) | |
| 61 figure assets vs referenced ones | **Open, larger**: 177 tracked assets in `paper/figures` (PDF, PNG and others), 47 referenced, 124 unreferenced | `figure_asset_map.csv` |
| Competing figure pipelines | **Open**: `scripts/make_exp04_figures.py`, `scripts/make_advanced_figures_v2.py`, `analysis/figures/fe*.py`, `rd_*.py`, rounds `rd6`-`rd9` all present; `make -C paper figures` runs only the first | |
| Invalid escape sequences in `scripts/make_advanced_figures_v2.py` | **Open** (confirmed: `SyntaxError` under `-W error`) | |
| No root license; MIT draft not in effect | **Open**, author-only | `docs/release/LICENSING_NOTES.md` |
| IEEE class, fonts, logos, vendored templates | **Open**: 47 template-asset files, 152 `.claude/` files, root `IEEEtran.cls` | classification CSV |
| Unlicensed per-item or withdrawn-study data | **Open**: `datasets/eval_samples` (17 files, about 153 MB) and `eval_samples.sim` (47 files, about 33 MB), already labeled invalid; `datasets/kim` (4 MB, license unknown); leaderboard metadata caches | `DATA_SOURCES.csv` |
| No CI, `CITATION.cff`, contribution files | **Open** | no `.github/` |
| `requirements.txt` vs `pyproject.toml` | **Open, minor**: no version conflicts; `requirements.txt` adds `huggingface_hub`, `pyarrow`, `pytest` | |
| Absolute `/Users/...` paths in Markdown | **Open**: 6 tracked files (list below) | `git grep` |
| Secrets | No token patterns found at HEAD (values not printed); **Git-history scan not done** (needs a dedicated scanner) | |

New finding from this review (my doing, to fix first): **extracted full text of other authors' papers is on `origin/main`.** `audit/2026-10-26_full-manuscript-repair/refs/{bradley,hossain,jo,kim2025,kuai,li2025,lihai,paquin}.txt` were included in the push of 27 Oct; I excluded only `kim2025.pdf` and `arxiv_batch.xml`. They should be removed on a branch and merged by PR; they remain in history until GitHub cleans it up (removing them completely would need a history rewrite, which your rules forbid, or a GitHub support request).

## 3. Proposed actions, by gate (nothing below is done)

**Gate A: safe, reversible, awaiting only a yes**
1. Remove the eight third-party `refs/*.txt` files from the tracked tree (new branch, PR).
2. Refresh `RESEARCH_STATUS.md` (date, remove `master/`, point at the current build) and add `docs/README.md` (status index: current / historical / internal).
3. Add `results/README.md` and `datasets/README.md` (status labels per folder; `DATA_SOURCES.csv` is the data table).
4. Replace the 6 absolute-path mentions with repository-relative text: `audit/2026-10-17_runpod-verification/RUNPOD_AUDIT_VERIFICATION_REPORT.md`, `audit/2026-10-26_full-manuscript-repair/repository_inventory.md`, `audit/2026-10-27_paperpal-review/15_paperpal_language_review.md`, `docs/figure-engineering/redesign-plan.md`, `docs/figure-engineering/reference-image-analysis.md`, `submission/SUBMISSION_CHECKLIST.md`.
5. Fix the escape-sequence warnings in `scripts/make_advanced_figures_v2.py` with raw strings (no behavior change; verify by diffing its output).
6. Add a top-level `Makefile` (`quick-check`, `test`, `paper`, `reproduce-full` calling the documented script chain; the full chain needs the network and about 11 GB).
7. Add CI (`.github/workflows/ci.yml`): install, `pytest -m "not slow"`, `compileall`, `analysis/figures` tests where data allow, LaTeX build. Full data retrieval stays manual.

**Gate B: needs the author's decision (see blockers)**
8. Source-of-truth revision, tag, and whether the paper ships with the release.
9. License text and copyright holder, then `LICENSE` and `CITATION.cff`.
10. Third-party assets: keep IEEE class/fonts/logos only if redistribution is verified; otherwise document how to obtain them.
11. Dataset scope: drop `eval_samples*` (about 185 MB) and `datasets/kim` from the public tree, or keep with the rights verified.
12. Move `.claude/` (152 files, includes vendored conference templates) to `tools/claude-code/` or a separate repository.

**Gate C: structural moves, only after Gates A and B and a dependency trace**
13. Move unreferenced figure assets (124) to `paper/figures/_archive/` after `figure_asset_map.csv` shows no script or test reads them; keep one canonical generator per referenced figure and document the rest as history.
14. Move legacy per-model code and docs under `legacy/` or `docs/history/withdrawn-per-model-study/archive/withdrawn-study/` with a banner; keep `INVALID_DO_NOT_USE` notices.
15. Make `scripts/build_submission_folder.py` produce and track the source ZIP and checksums together (decide on removing `*.zip` from `.gitignore` for that one file).
16. Curate `audit/` into a public summary and keep the rest internal (125 files classified internal-only).

Existing paths are kept wherever possible. The target tree in the brief is a goal, not a mandate to rename.

## 4. What I will not do without approval
Commit, push, tag, rename the repository, create a release, add a license or fill an author field.

## 5. Release table (this pass)

| Issue | Severity | Status | Evidence | Author action |
|---|---|---|---|---|
| Source of truth and tag | P0 | Open | `release_manifest.json` (draft) | Name the revision and tag; decide paper-in-release |
| License | P0 | Open | no `LICENSE`; licensing notes | Approve text and holder |
| Third-party full text in repo | P0 | Open (new) | `refs/*.txt` on `origin/main` | OK to remove by PR |
| IEEE and vendor template assets | P0 | Open | 47 + 152 files | Verify rights or remove |
| Unlicensed or withdrawn data | P0 | Open | `DATA_SOURCES.csv` | Choose release scope |
| Author-only fields | P0 | Open | `author_blockers.md` | Provide |
| Figure pipeline and unreferenced assets | P1 | Open | `figure_asset_map.csv` | Approve Gate C 13 |
| Status docs and indexes | P1 | Open | `RESEARCH_STATUS.md` stale | Approve Gate A 2-3 |
| CI, top-level Makefile | P1 | Open | no `.github/` | Approve Gate A 6-7 |
| Source ZIP not tracked | P1 | Open | `.gitignore` | Decide |
| Escape sequences | P2 | Open | `-W error` fails | Approve Gate A 5 |
| Version skew and test failures | P0 (ZIP) | Resolved locally | 64 + 81 tests pass | Confirm revision |
| Git-history secret scan | P1 | Not done | HEAD scan only | Approve running a scanner |
