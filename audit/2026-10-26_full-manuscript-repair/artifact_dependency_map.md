# Artifact dependency map (partial)

raw leaderboard logs (`datasets/ollb/v1/*.npz`, frozen lists) -> `scripts/run_exp04_final.py` (via `lineage_era.ollb.analysis.prepared`) -> `results/exp04_final/{prereg_12,inference_audit,model_flow,...}.csv` -> `scripts/make_exp04_tables.py` -> `paper/tables`/tex rows; and -> figure generators -> `paper/figures/*.pdf` -> manuscript.

Later analyses: `run_exp04_item_null.py`, `run_exp04_revision2.py` (`results/exp04_revision2/revision2.csv`: timing, joint model, root release), `run_exp04_heterogeneity.py`, `run_exp04_revision3.py` (R7-R13), `run_pair_gate_audit.py` (simulation).

Traced so far:
- Fig. 7 (`fig_timing.pdf`): data `results/exp04_final/prereg_12.csv`, `results/exp04_revision2/revision2.csv`; generator in repo = `advanced_figure_redesign.py:fig_timing`, but it does not reproduce the working-tree figure (P-01).
- Fig. 10b: `results/exp04_revision3/R12.csv` plus hard-coded rows (13.29, 16.00, 12.90, 12.30 typed in the script; not yet traced to files).
- Fig. 6: `prereg_12.csv`, `R7.csv` (per `audit/2026-10-17_figure-redesign/figure_v2_provenance.csv`).

Not yet traced: every other table cell and figure number.
