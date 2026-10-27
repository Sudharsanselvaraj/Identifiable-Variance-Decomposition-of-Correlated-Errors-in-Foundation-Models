# `lineage_era` package map

**Current study (supported):** [`ollb/`](ollb): Open LLM Leaderboard pipeline (Hub metadata, lineage resolution, extraction and validation, simulation check, pair analysis). The scripts `scripts/*exp04*`, `scripts/validation_report.py` and `scripts/download_ollb_v1.py` call it.

**Legacy: the withdrawn per-model study (NOT USED FOR CURRENT INFERENCE):** [`analysis/`](analysis), `phase0_audit.py`, `phase1_simulation.py`, `phase2_*.py`, `audit_16model*.py`, `dgp.py`, `estimator.py`, `metrics.py`, `occupancy.py`, and the older figure generators (`gen_all_figures.py`, `gen_manuscript_figures.py`, `generate_figures.py`, `make_paper_figures.py`). The earlier study's item-level predictions were invalid (the extraction read only option A's log-likelihood). The code is kept as research history, and its tests document the extraction bug and the identifiability analysis (see `RESEARCH_STATUS.md` and Supplementary Sections S1, S2 and S7).

Nothing in `ollb/` depends on the legacy modules for the paper's results; do not cite their outputs.
