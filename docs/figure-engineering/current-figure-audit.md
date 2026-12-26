# Current figure audit (main manuscript, 11 figures)

Source: `paper/src/ieee_access_manuscript.tex` and the working-tree PDFs in `paper/figures/` (rendered and inspected 2026-10-26). Provenance of each figure was tested by regenerating it from the repository scripts into a scratch directory and comparing the extracted text with the working-tree PDF (`audit/2026-10-26_full-manuscript-repair/figure_regeneration_check.csv`). Unit of analysis everywhere: model pairs (primary sample 173,755 pairs from 590 entries and 351 roots; expanded 430,128 pairs from 928 entries and 422 roots). Dependence handling: jackknife over roots unless stated.

## Summary

- 5 of 11 figures regenerate from repository scripts with identical text: Figs. 2, 3, 4, 5, 9.
- 5 do not: Figs. 6, 7, 8, 10, 11. Fig. 1 has no identified generator. The working-tree versions of these were produced by a process that is not in the repository (issue P-01). They are not reproducible as published.
- Fig. 11 panel (c) is a radar chart over 57 subjects; this is the weakest design in the paper.
- Several figures state intervals without naming the method (Fig. 5b) or report tiny pair-level intervals that treat pairs as independent.

## Per-figure audit

| Fig. | Claim | Data | Generator | Method / unit | Uncertainty | Readability (inspected) | Redundant or missing | Decision |
|---|---|---|---|---|---|---|---|---|
| 1 pipeline | Workflow and counts (6,896 -> 721/1,295 -> 613/967 -> 1,018 -> 977) | `results/exp04_final/model_flow.csv` | none found | schematic | none | Legible; 6-7 pt text in boxes; "S1, S2 planned" mislabels Amendment 3; counts 613/967 vs 590/928 are different stages (fine) | Mixes pre-specified and later items in dashed boxes | Revise: regenerate from a script, fix status labels, add amendment markers |
| 2 composition | Accuracy distribution, capability trend, root-by-month structure | `prepared('primary')`: accuracy, created_month, root | `advanced_figure_redesign.fig_dataset_composition` (reproduces) | descriptive; n = 590 models | none (descriptive) | Good; KDE with rug; panel (c) pools 341 roots in one row, hiding 53 multi-model roots | Missing: per-root identification summary | Retain; extend (c) with marginal bar and unpooled multi-model roots |
| 3 agreement landscape | Related models agree more on wrong options | pair outcome a_ij (`prepared`) | `advanced_figure_redesign.fig_agreement` (reproduces) | descriptive; unclipped distribution shown only in (c) | none | (a),(b) clear; colour clipped at 2nd-98th percentiles; (c) legend overlaps nothing | Missing n for same-root density; not independent pairs | Retain with n annotations; clipping stated |
| 4 schematic | Definition of predictors and outcome | toy example | `advanced_figure_redesign.fig_schematic` (reproduces) | hypothetical | none | Clear; caption said "one month apart" (now corrected) | Duplicates Eq. 1 | Retain (small) or fold into Fig. 1 |
| 5 gap distributions | Raw agreement by release gap; unadjusted contrast | `prepared('primary')` y by gap bin | `make_advanced_figures_v2.fig_v2_ridgeline_gap` (reproduces) | ridgeline of a_ij; contrast = mean same - mean different root | (b) CI method not stated; error bars look pair-independent | Ridgeline for n = 1 same-root pair; the 6-11 bin has 45 pairs from few roots | Not adjusted; omitted >=12-month contrast | Revise: replace smoothing with dots or ECDF for small groups; root-cluster intervals |
| 6 specification curve | 39 specifications of the shared-root and same-month coefficients | `prereg_12.csv`, `R7.csv`, revision files | `make_advanced_figures_v2.fig_v2_spec_curve` (does not reproduce the working-tree PDF) | OLS coefficients; mixed SE types | 95% CI, SE type per point not shown | Good structure: sorted, status-coloured, dot matrix; points near the end are no-accuracy specs that answer a different estimand | Missing: shared ordering across (a)/(b) by spec ID, SE-type track | Revise from a reproducible script; add SE-type row and separate no-accuracy specs |
| 7 timing | Release-gap coefficients | `prereg_12.csv`, `revision2.csv` | `advanced_figure_redesign.fig_timing` (differs from the working-tree PDF) | OLS coefficients, jackknife or model CI | 95% CI; type not labelled per panel | Clear two-panel; matrix row for S2 shows support problem only through numbers | Missing: per-bin pair counts and support diagnostics | Revise: add support panel from Stage E diagnostics |
| 8 inference | Intervals under different dependence units; concentration | `inference_audit.csv`, `delete_one_root.csv` | `advanced_figure_redesign.fig_inference` (regeneration differs) | normal intervals; bootstrap percentile; Lorenz of jackknife variance | 4 interval types | Clear; "Delta" defined in caption now | Missing: the t-reference and the effective cluster count | Retain concept; extend with confidence curves (new F2) |
| 9 dose-response | Closer relatives agree more | `R8.csv` | `advanced_figure_redesign.fig_dose` (reproduces) | contrasts relative to different-root pairs; within-root FE | jackknife 95% CI | Clear; connecting line between categorical points is not needed | Post hoc status not on figure | Retain; mark post hoc; remove connecting line between unordered categories |
| 10 influence | Leave-one-root-out and substantive checks | `delete_one_root.csv`, hard-coded rows (13.29, 16.00, 12.90, 12.30) plus `R12.csv` | `advanced_figure_redesign.fig_robustness_influence` (differs) | jackknife refits | 95% CI | Legible; (b) label "clean items only" mislabels the flagged-items-removed analysis; typed-in values | Hard-coded values not read from files | Revise: read all rows from result files; fix label |
| 11 heterogeneity | Lineage association across roots, capability, subject | `heterogeneity.csv`, `per_subject.csv` | `advanced_figure_redesign.fig_heterogeneity` (differs) | per-root regressions; per-subject regressions with model-level CIs | CI types differ by panel | (a) good; (b) good; (c) radar chart of 57 subjects hides magnitudes | Source of the STEM/Humanities grouping not cited | Revise: replace (c) with a sorted dot plot or annotated heatmap; cite grouping |

## Supplement figures (16, not audited individually here)

`precision_scaling`, `fig_gate_audit`, `exp04_forest`, `fig_outcomes`, `fig_v2_item_null`, `fig_controls`, `fig_v2_agreement_surface`, `fig_detection`, `fig_v2_clustered_agreement`, `fig_v2_lineage_time_tree`, `fig_v2_influence_inference`, `fig_v2_subject_root_heatmap`, `runpod_flow`, `runpod_integrity`, `runpod_design`, `fig_v2_sample_flow`. Regeneration was not tested for these. `fig_v2_lineage_time_tree` and `fig_v2_agreement_surface` use a 3-D or tree layout and should be checked against the design rules before reuse.

## Criteria scorecard (main figures)

| Criterion | Assessment |
|---|---|
| Scientific validity | Figs. 2-5, 9 match source; Figs. 1, 6-8, 10, 11 cannot be tied to a script that produced them |
| Analytical depth | Strong on lineage; thin on timing support and on uncertainty reconciliation |
| Statistical transparency | Interval type missing in Fig. 5b and per-panel in Figs. 6-7 |
| Readability at column width | Mostly acceptable at 7-8 pt; Fig. 1 and Fig. 11c are small |
| Consistency | Colours differ across figures; same-root colour not fixed |
| Reproducibility | 5 of 11 pass the regeneration check |
| IEEE Access fit | Page count 18; figures use PDF; fonts embedded unverified |
