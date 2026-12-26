# Secret scan, legacy-code review and structural cleanup (27 Oct 2026)

## 1. Dedicated history scan
Tool: gitleaks 8.30.1 (installed with Homebrew), `gitleaks git --redact --log-opts="--all"`: 203 commits, about 347 MB scanned in 5 min 24 s across all refs, including the authors' local branches.
Result: **8 findings, all false positives.** Every one is rule `generic-api-key` on a line of `.claude/research-workflow/VENDOR.lock.json` where a file path containing the word "api" is followed by a SHA-256 hash of that file (4 lines, seen in 2 commits). No credential, token or key was found. The earlier pattern scan and `detect-secrets` agree. Not proof for secrets in unusual formats; run gitleaks again before any public release.

## 2. Figure assets
- 61 assets in `paper/figures/` on `main`. 21 are used by the current manuscript, 25 are named by code or documents; **15** are named by nothing and were moved to `paper/figures/_archive/` (earlier workflow and simulation figures: `fig1`, `fig2a/b/c`, `fig2`-`fig12` style files).
- The earlier proposal listed 26 assets because it was computed on the authors' local tree (177 assets); most of those do not exist on `main`. The three `author*.png` images were **not** moved: they look like template placeholder photos and belong to the rights decision.
- Nothing was deleted; the files are also in git history.
- `docs/figure-pipeline.md` lists the generator of every figure the current manuscript uses.

## 3. Figure-script consolidation: not done
The figures come from five script families (`make_exp04_figures.py`, `make_advanced_figures_v2.py`, `advanced_figure_redesign.py`, `analysis/figures/fe*.py`, and the `redesign/rd6`-`rd9` rounds). Merging them cannot be validated without the manuscript and the frozen inputs, and the figure tests are tied to the manuscript. Consolidation should be done on the authors' local tree with those in place. `docs/figure-pipeline.md` is the interim map.

## 4. Legacy (withdrawn-study) code: reviewed, not moved
`audit/2026-10-27_repository-cleanup/legacy_dependency_review.py` (output: `legacy_dependencies.csv`):
- `src/lineage_era/ollb/` (current pipeline) imports **no** legacy module.
- But `scripts/compare_rosters.py` (current) and `scripts/run_precision_gate.py` / `run_precision_scaling.py` (supplement S1) import `lineage_era.analysis` and `occupancy`, and the audit tools `independent_reml_*.py` import `analysis`. So `analysis/` and `occupancy` are **not** legacy-only and must stay.
- The `phase2_*`, `audit_16model*`, `dgp`, `estimator` and `metrics` modules are used only by legacy code and by 9 tests in `src/lineage_era/` that run in CI. Moving them means moving those tests and updating imports, which changes what CI runs.
Recommendation: keep the code in place (it is labeled in `src/lineage_era/README.md`) until the authors want a `legacy/` package; do it as a separate change with the tests moved together.
