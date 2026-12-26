# Phase 0 — Repository and Evidence Inventory
**Audit started:** $(date -Iseconds)
**Branch:** feat/figure-engineering
**Working tree:** 51 staged + 29 unstaged changes (figure engineering work in progress)
**Main manuscript (source):** `paper/src/ieee_access_manuscript.tex`
**Submission copy:** `paper/submission_package/ieee_access_manuscript.tex`
**Compiled PDF:** `paper/build/ieee_access_manuscript.pdf` (20 pages)
**Supplement:** `paper/src/supplement.tex` (referenced in manuscript)

## Key evidence directories
- `results/` — contains exp04_*, phase2_*, precision_gate/, etc.
- `datasets/` — frozen lists, coverage, eval_samples (16), phase2_eval_results.csv
- `scripts/make_exp04_figures.py`, `scripts/make_exp04_tables.py`
- `analysis/figures/redesign/` (new rd_*.py files staged/unstaged)
- `figures/data/`, `redesign_v3/data/` — figure data CSVs
- `audit/` — contains prior audits (RunPod_Phase2_Audit_2026-10-10.md, etc.)

## Traceability notes
- Main text focuses on pair-level dyadic regression (977 models, 590 primary / 928 expanded)
- Per-model variance decomposition quarantined to supplement S1–S7 (withdrawn)
- S2 used heavily as accuracy cutoff; S7 documents failed RunPod attempt

