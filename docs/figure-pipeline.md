# Figure pipeline

Generators of the figure assets used by the current manuscript and supplement (the manuscript itself is not in this repository; see `paper/README.md`). A generator is listed when a panel manifest names it or when a script mentions the output's file name. **There is no single driver:** the figures come from several rounds of scripts, and `make -C paper figures` runs only `scripts/make_exp04_figures.py`. Generators are matched by name and were not re-run for this table (the figure tests and manifests are the evidence); `fig_pipeline.pdf` is the original pipeline diagram kept as is, and a name match does not mean a script reproduces it. Consolidation is pending (`audit/2026-10-27_repository-cleanup/repository-cleanup-plan.md`).

| Asset (`paper/figures/`) | Used in | Generator |
|---|---|---|
| `FE4_accuracy.pdf` | supplement | `analysis/figures/fe4_accuracy.py` |
| `RD_K_heterogeneity.pdf` | supplement | `analysis/figures/redesign/rd_k_heterogeneity.py` |
| `RD_P_definition.pdf` | supplement | `analysis/figures/redesign/rd_p_definition.py` |
| `RD_Q_spec_landscape.pdf` | supplement | `analysis/figures/redesign/rd_q_spec_landscape.py` |
| `RD_S_dose.pdf` | supplement | `analysis/figures/redesign/rd_s_dose.py` |
| `RD_T_influence.pdf` | supplement | `analysis/figures/redesign/rd_t_influence.py` |
| `exp04_forest.pdf` | supplement | `scripts/advanced_figure_redesign.py`, `scripts/make_exp04_figures.py` |
| `fig2a.pdf` | main paper | `analysis/figures/redesign/rd6_composition.py` |
| `fig2b.pdf` | main paper | `analysis/figures/redesign/rd6_composition.py` |
| `fig2c.pdf` | main paper | `analysis/figures/redesign/rd6_composition.py` |
| `fig3a.pdf` | main paper | `analysis/figures/redesign/rd6_agreement.py` |
| `fig3b.pdf` | main paper | `analysis/figures/redesign/rd6_agreement.py` |
| `fig3c.pdf` | main paper | `analysis/figures/redesign/rd6_agreement.py` |
| `fig3d.pdf` | main paper | `analysis/figures/redesign/rd6_agreement.py` |
| `fig3e.pdf` | main paper | `analysis/figures/redesign/rd6_agreement.py` |
| `fig4a.pdf` | main paper | `analysis/figures/redesign/rd6_gap_patterns.py` |
| `fig4b.pdf` | main paper | `analysis/figures/redesign/rd6_gap_patterns.py` |
| `fig5a.pdf` | main paper | `analysis/figures/redesign/rd6_timing.py` |
| `fig5c.pdf` | main paper | `analysis/figures/redesign/rd6_timing.py` |
| `fig_controls.pdf` | supplement | `scripts/make_exp04_figures.py` |
| `fig_detection.pdf` | supplement | `scripts/make_exp04_figures.py` |
| `fig_gate_audit.pdf` | supplement | `scripts/make_exp04_figures.py` |
| `fig_outcomes.pdf` | supplement | `scripts/make_exp04_figures.py` |
| `fig_pipeline.pdf` | main paper | `scripts/advanced_figure_redesign.py`, `scripts/make_exp04_figures.py` |
| `fig_v2_agreement_surface.pdf` | supplement | `scripts/make_advanced_figures_v2.py` |
| `fig_v2_clustered_agreement.pdf` | supplement | `scripts/make_advanced_figures_v2.py` |
| `fig_v2_influence_inference.pdf` | supplement | `scripts/make_advanced_figures_v2.py` |
| `fig_v2_item_null.pdf` | supplement | `scripts/make_advanced_figures_v2.py` |
| `fig_v2_lineage_time_tree.pdf` | supplement | `scripts/make_advanced_figures_v2.py` |
| `fig_v2_sample_flow.pdf` | supplement | `scripts/make_advanced_figures_v2.py` |
| `fig_v2_subject_root_heatmap.pdf` | supplement | `scripts/make_advanced_figures_v2.py` |
| `precision_scaling.pdf` | supplement | `scripts/make_exp04_figures.py` |
| `runpod_design.pdf` | supplement | `scripts/make_runpod_audit.py` |
| `runpod_flow.pdf` | supplement | `scripts/make_runpod_audit.py` |
| `runpod_integrity.pdf` | supplement | `scripts/make_runpod_audit.py` |
| `v7_fig4c.pdf` | main paper | `analysis/figures/redesign/rd7_descriptive.py` |
| `v7_fig4d.pdf` | main paper | `analysis/figures/redesign/rd7_descriptive.py` |
| `v7_fig5b.pdf` | main paper | `analysis/figures/redesign/rd7_timing.py` |
| `v7_fig6b.pdf` | main paper | `analysis/figures/redesign/rd7_lineage.py` |
| `v7_fig6c.pdf` | main paper | `analysis/figures/redesign/rd7_lineage.py` |
| `v7_fig6d.pdf` | main paper | `analysis/figures/redesign/rd7_lineage.py` |
| `v7_fig6e.pdf` | main paper | `analysis/figures/redesign/rd7_lineage.py` |
| `v7_fig6g.pdf` | main paper | `analysis/figures/redesign/rd7_lineage.py` |
| `v8_fig6a.pdf` | main paper | `analysis/figures/redesign/rd8_lineage_forest.py` |
| `v9_fig5d.pdf` | main paper | `analysis/figures/redesign/rd9_remediation.py` |
| `v9_fig5e.pdf` | main paper | `analysis/figures/redesign/rd9_remediation.py` |
| `v9_fig6f.pdf` | main paper | `analysis/figures/redesign/rd9_remediation.py` |

Panel outputs of the redesign rounds are written with a manifest (script, input hashes, seed, size and font checks) under `results/figures/`. Older figures of superseded rounds are in `paper/figures/_archive/` or are still produced by the legacy scripts named in `audit/2026-10-27_repository-cleanup/proposed_figure_moves.csv`.
