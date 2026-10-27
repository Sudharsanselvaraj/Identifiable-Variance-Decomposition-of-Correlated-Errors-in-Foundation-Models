# Repository inventory (Stage A)

Recorded 2026-10-26. Path `/Users/sudharsan/Downloads/sudharsan2ndpaper`. Working branch `fix/manuscript-full-repair` (from `feat/scholar-research-workflow` at 9c57d98 plus uncommitted work; nothing committed). Pre-existing uncommitted changes (modified PDFs and figures, untracked v2 figures) were preserved.

| Area | Location | Notes |
|---|---|---|
| Manuscript source | `paper/src/ieee_access_manuscript.tex`; bibliography is embedded (no `.bib`) | builds with `pdflatex` via `paper/Makefile` (TEXINPUTS=../support) |
| Supplement | `paper/src/supplement.tex` (S1-S8 sections present) | |
| Class/support | `paper/support/` (IEEEtran, ieeeaccess.cls, fonts) | |
| Figures | `paper/figures/` (11 used: fig_pipeline, fig_dataset_composition, fig_agreement, fig_schematic, fig_v2_ridgeline_gap, fig_v2_spec_curve, fig_timing, fig_inference, fig_dose, fig_robustness_influence, fig_heterogeneity) | generators: `scripts/advanced_figure_redesign.py`, `scripts/make_exp04_figures.py`, `scripts/make_advanced_figures_v2.py`; **working-tree figures were not produced by any script in the repo (issue P-01)** |
| Analysis code | `src/lineage_era/ollb/`, `scripts/run_exp04_*.py`, `scripts/run_pair_gate*.py` | tests: 81 pass (`pytest -m "not slow"`) |
| Frozen inputs | `datasets/ollb/frozen*`, `datasets/ollb/v1/*.npz` (973 files, 103 MB), `datasets/mmlu_redux` | present locally |
| Committed results | `results/exp04_*`, `results/pair_gate*` | |
| Reproduction runbook | `docs/REPRODUCIBILITY_CHECKLIST.md` | |
| Prior audits | `audit/` (master audit, ledgers, figure provenance) | |
| Git history | tags `submission-candidate`, `manuscript-v1-16model` (per checklist); see `git log` | not yet used as evidence for plan status (C5) |
| Environment | Python 3.11, numpy 2.1.3, pandas 3.0.5, scipy 1.17.1, statsmodels 0.14.6, matplotlib 3.9.2; pdflatex, tectonic, 10 CPUs, 16 GB | |

Authoritative vs generated: result CSVs under `results/` are authoritative for numbers; PDFs in `paper/figures` and `paper/build` are generated; `paper/build/*.pdf` is tracked.
