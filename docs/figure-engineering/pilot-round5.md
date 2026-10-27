# Round 5 pilot: two figures rebuilt in the high-density reference style

Audit of the compiled 20-page PDF (the screenshots you sent were of my own figures): the problem was composition and information density, not typography. RD-C and RD-A were matrices and dot plots with a few summary panels; neither showed hierarchical structure, per-observation distributions, support, or relationships between groups, and RD-A's cell scale showed little pattern.

Visual features adopted from the references (R01 clustered heatmap with dendrograms, annotation tracks and marginals; R06 annotated clustered matrix with group bars; R16/R17/R18/R19 density scatter with identity line and marginals; R01 bubble map and relationship map; R15c annotated heatmap): hierarchical clustering with dendrograms; annotation tracks; unclipped full-range colour scales; density scatter with identity line; bubble plots with area = support; a defined-edge relationship map; masked-cell markers.
Not adopted: biological content, enrichment curves, 3-D surfaces (no valid response surface in these data), p-value volcano (see below).

## RD-J (replaces Fig. 3): `analysis/figures/redesign/rd_j_flagship_agreement.py`
(a) 590x590 matrix of a_ij with average-linkage dendrograms on 1 - a_ij (cophenetic r = 0.87), tracks for the seven largest roots, accuracy and upload month, colour scale linear over the full data range (0.0003 to 1.00; no clipping, every pair defined); (b) block means with pair counts; (c) per-model density scatter, mean agreement with own root vs outside (302 models in roots with >= 2 members; 297 above the identity line); (d) all 173,755 pairs: different-root density against accuracy sum with the 2,020 same-root pairs overlaid; (e) relationship map of the seven largest roots (nodes = roots, area ~ models, ring = within-root mean; edges = mean between-root agreement, 43 to 68 points).
What it shows that the old Fig. 3 did not: the clustering is dominated by accuracy (a large near-constant-prediction block of low-accuracy models, and a broad high-agreement block of mid-accuracy models); lineage blocks are visible inside it but are not the main axis of the clustering; the per-model view shows that nearly every model agrees more with its own root than with outsiders, and the density view shows the same-root excess sits above the different-root ridge at mid-to-high accuracy.
Limits: descriptive; unadjusted; hierarchical order is a choice (average linkage), not a result; edges in (e) are block means, not tests.

## RD-K (replaces Fig. 11): `analysis/figures/redesign/rd_k_heterogeneity.py`
(a) support funnel: per-root coefficient against same-root pairs (log) for the 28 roots with >= 2 pairs, 17 with >= 10 pairs highlighted; (b) clustered matrix of root group x 57 subjects, cell = coefficient minus the group's median over subjects (diverging), dendrograms on subjects and on the six groups without masked cells, tracks for MMLU category and items, row bars with group median and pair counts, 12 of 456 cells masked; (c) subject bubble map: all-roots coefficient vs between-group spread, area = items.
A design change I made while building it: my first panel (a) was a volcano plot (-log10 p). It showed per-root model-level p-values reaching 1e-300 for a 10-pair root, i.e. the standard errors of tiny roots are degenerate; plotting them would have made small subgroups look precise. I replaced it with the support funnel and a note on the figure.
What it shows: centring on each group's median reveals structure that the raw-scale matrix hid (for example gemma-7b is above its own median on a block of subjects, gemma-2b below on another), and the subject map shows which subjects vary most between roots (US foreign policy, government and politics, public relations) and which are high or low overall (moral scenarios high; management low).
Limits: post hoc; model-level SEs are narrow; the cluster order uses six of eight groups; cell values are single regressions.

## Checks
`python3 -m pytest analysis/figures -q`: 35 passed (adds: pilot manifests, no Type 3 fonts, width <= 7.3 in; RD-J matrix covers all 590x589/2 pairs and its colour limits equal the data minimum and maximum; RD-K masked-cell count equals the source table). Both PNGs inspected at full size; overlaps and a misaligned row dendrogram fixed. Nothing was added to the manuscript, `paper/figures` or the submission folder. Before/after gallery: `results/figures/redesign_v5/before_after_pilots.png`.

## Not yet done (pending your approval of the pilots)
Rebuilding the other nine figures in this style; integration, page-count trials and captions; the pilots are 7.2 x 8.6 in and 7.2 x 7.9 in, so each takes about a full page and the 20-page limit will need decisions.

---

# Round 5, figures 5 and 7 (approved style; not yet integrated)

## RD-L (Fig. 5): `analysis/figures/redesign/rd_l_gap_patterns.py`
(a) gap in months (an ordered, continuous variable) against a_ij: density of all 171,735 different-root pairs, 2,020 same-root pairs overlaid, per-month median line, marginal densities; (b) split raincloud per gap bin with n per half, individual same-root pairs as points, medians; (c) deciles of a_ij by gap bin for each relation (the whole distribution as a matrix); (d) accuracy tertile x gap matrices for both relations and their difference with jackknife half-widths (from `rd_d_cells.csv`); (e) ECDFs by tertile, all gap bins and both relations.
New content: the month-level view shows the different-root median falling from about 0.43 to 0.35 and then flat; the deciles show the same-root distributions are shifted at every decile, not only in the mean (for example 10th percentile 55-63 vs 27-30, 90th 79-93 vs 47-64); the unstratified decline is confined to the top accuracy tertile.
Limits: descriptive; same-root cells with < 20 pairs are masked; no inference except the stated jackknife half-widths.

## RD-M (Fig. 7): `analysis/figures/redesign/rd_m_timing_identification.py`
(a) pairs per accuracy-sum decile x gap bin (the reference group has 100 and 88 pairs in the two highest deciles); (b) standardised mean differences of the accuracy covariates between each gap bin and the reference group, primary and S2 (accuracy sum: 0.3 to 1.4 SD, beyond the 0.25 flag in every bin); (c) same-root pairs per gap bin for the seven largest roots (no large root has same-root pairs at 6-11 months except Mistral-7B-v0.1 with 34, none at >= 12); (d) matrix of same-month coefficients, seven specifications x four samples, with jackknife intervals (cells whose interval excludes zero outlined: reference-group accuracy range in S2 and expanded S2, reference 6-11 months in expanded S2); (e) bootstrap density, jackknife interval and leave-one-root-out estimates for primary and S2; (f) the verified joint estimates +1.80 [+0.32, +3.27] and -1.54 [-3.00, -0.08], read from `revision2.csv` (a test checks the numbers appear in the figure and are not typed in the script).
What it adds over the previous RD-B: a quantitative support and balance picture, within-root support, and a specification matrix instead of repeated coefficient rows.
Limits: post hoc; SMD thresholds are conventions; no claim that timing is absent.

## Checks
37 figure tests pass (adds: values in the figure text equal the source tables, no hard-coded joint estimates, pair counts equal the data, width <= 7.3 in: 6.8 x 7.4 and 6.8 x 7.9 in). Both PNGs inspected at full size; overlaps and over-wide titles fixed. Gallery: `results/figures/redesign_v5/before_after_figs5_7.png`. Manuscript and submission folder untouched.

## Figs. 1, 2 and 4 (round 5, batch 2; not integrated)

Scripts: `rd_n_study_design.py` (Fig. 1), `rd_o_composition.py` (Fig. 2), `rd_p_definition.py` (Fig. 4). Outputs in `results/figures/redesign_v5/`; gallery `before_after_figs1_2_4.png`.

- **Fig. 1 (RD_N), reconstruction.** (a) flow with band heights proportional to model counts (`model_flow.csv`, `sample_exclusions.csv`); (b) analysis timeline from git commit times, shaded before/after the first pair outcomes; (c) primary pairs by release-gap bin, same-root vs different-root, log scale; (d) estimation and uncertainty ladder with status coding. The original generator was never found, so the caption must say reconstruction. The plan is versioned in git, not externally registered.
- **Fig. 2 (RD_O), descriptive.** (a) accuracy x upload-month hexbin with marginals and Spearman 0.41 (CI 0.34-0.48, bootstrap over models, seed 20261026); (b) clustered root-by-month heatmap for the 28 roots with >= 3 models (232 of 590 models), average linkage on 1 - correlation of monthly counts, cophenetic r reported, annotation tracks (models, mean accuracy, same-root pairs); (c) concentration curves (largest root 39 models, 37% of same-root pairs). The clustering is descriptive.
- **Fig. 4 (RD_P), hypothetical.** Six invented models, ten items, three roots: lineage-time schematic, item-by-model grid, pairwise outcome matrix (k/n and ratio, same-root cells outlined, root/month tracks), and the 15 regression rows with the reference bin populated. All numbers are computed from the toy answers; the figure says so.
- Tests: 41 pass (`python3 -m pytest analysis/figures -q`).
- Limits: not integrated, no page-count trial yet. Some dense labels are about 4.4 pt at final size and need a check when the figures are placed at 7.16 in.

## Figs. 6, 8, 9 and 10 (round 5, batch 3; not integrated)

Scripts `rd_q_spec_landscape.py` (Fig. 6), `rd_r_inference.py` (Fig. 8), `rd_s_dose.py` (Fig. 9), `rd_t_influence.py` (Fig. 10); outputs in `results/figures/redesign_v5/`; gallery `before_after_figs6_8_9_10.png`. All four are post hoc except the model-level interval in Fig. 8. Tests: 46 pass.

- **Fig. 6 (RD_Q).** 52 specifications from `fe7_specs.csv`, sorted shared-root curve and same-month curve with one column per fit, marginal histograms, and a 19-row specification matrix (sample, S2, strict, S1, accuracy control, item set, SE type, status). No-accuracy fits (diamonds) are a different estimand. Shared-root range 11.0 to 28.3 points, all intervals exclude 0; same-month range -1.5 to 10.2, 14 of 52 intervals exclude 0.
- **Fig. 8 (RD_R).** Interval ladder (4 samples x 3 inference methods x 2 coefficients, widths relative to model-level), root-bootstrap distributions, jackknife variance shares (top root 69%, effective clusters 2.1 of 351), and three estimands (13.3, random-effects 16.6, unweighted 25.3).
- **Fig. 9 (RD_S).** Contrasts versus different-root pairs next to within-root contrasts, per-root mean-agreement matrix (cells under 10 pairs masked), per-root raw gradient (5 roots, no interval), pair composition by distance. The within-root gradient is positive in all 5 eligible roots; the evidence is 5 roots.
- **Fig. 10 (RD_T).** All 351 delete-one-root estimates (range 13.10 to 14.36), leave-k-roots-out (k <= 5), both coefficients per removed root, sorted same-month estimates, and substantive checks (audit follow-up and MMLU-Redux item sets).
- Limits: the delete-one-root panels are zoomed to the estimates and say the jackknife interval is wider than the axis; none of the four is integrated; some labels are 4 to 5 pt at native size and need a check at column width. Widths 6.97 to 7.29 in.
