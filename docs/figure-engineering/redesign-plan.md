# Figure audit and redesign plan (round 3)

The figures from round 2 (`results/figures/FE*.pdf`) were reviewed against the new brief and judged still too sparse in places: FE5 and FE8 are single-purpose forest plots, FE3 and FE4 show means with few cells, none shows a matrix or distribution view of how effects vary across roots x subjects or across the accuracy support of the timing contrast. This plan keeps the round-2 pipeline and tests, adds two denser redesigns, and does not touch the manuscript until they are reviewed.

Reference folder re-read: the author's reference-figure folder (kept outside the repository; 26 images, unchanged since the first analysis; no new pages found). Techniques adopted: row/column grids with shared scales (R03, R07), annotated matrices with tracks and margins (R01, R06, R15c), confidence-curve and distribution views (R22, R25, R26), density-coloured scatter with reference lines (R18-R21). Not adopted: radar, 3-D, rainbow maps, networks, UI screenshots.

## Inventory: each manuscript figure -> question, source, estimand, uncertainty, encoding, justified extra analysis, redesign

| Fig. | Question | Source data / script | Estimand displayed | Uncertainty | Current encoding | Justified additional analysis (data support) | Redesign decision | Limits |
|---|---|---|---|---|---|---|---|---|
| 1 | Study workflow | `model_flow.csv`; generator missing | counts | none | boxes | none needed | Keep schematic; regenerate from script only if generator found | P-01 |
| 2 | Sample structure | `prepared('primary')`; `advanced_figure_redesign.fig_dataset_composition` | accuracy, upload month, roots | none | KDE, scatter, matrix | root-level coverage panel (FE1 exists) | Keep; FE1 as optional replacement | descriptive |
| 3 | Raw agreement landscape | pair outcome a_ij; `fig_agreement` | a_ij | none | two matrices, marginal | ordering by root already; add per-root block means | Keep | descriptive; pairs not independent |
| 4 | Definition of predictors | toy | none | none | schematic | none | Keep | n/a |
| 5 | Raw agreement by gap | a_ij; FE3 | mean same - diff root | root jackknife | ECDF + mean difference | accuracy-stratified ECDFs (data support: A) | FE3 retained; stratified version possible | adjusted result lives in Fig. 6/7 |
| 6 | Specification space | `prereg_12.csv`, `R7.csv`, `R12.csv`; FE7 | shared-root and same-month coefficients | model/jackknife CIs | dot + CI + matrix | none (space fixed by earlier analyses) | FE7 retained | union space, not a grid |
| 7 | Timing | `prereg_12`, `revision2`, Stage E; FE5 | same-month coefficient | jackknife CI | counts, quantile bars, forest | support maps; leave-one-root-out for the timing coefficient; bootstrap distribution (all A/B) | **Redesign B (this round)** | S2 reference group small |
| 8 | Dependence units | `inference_audit.csv`; FE2 | shared-root coefficient | 5 methods | confidence curves, Lorenz, leave-k | none | FE2 retained | few clusters |
| 9 | Dose-response | `R8.csv` | within-root contrasts | jackknife | points + line | per-root distance contrast needs per-root fits (B, small cells) | Keep; remove connecting line | post hoc |
| 10 | Influence | `delete_one_root.csv`, `followup.csv`, `R12`; FE8 | shared-root coefficient | jackknife | ranked points, forest | influence on the timing coefficient (in B) | FE8 retained | sparse by nature |
| 11 | Heterogeneity | `heterogeneity.csv`, `per_subject.csv`; FE6 | shared-root coefficient | model-level CI | forest, forest, ranked dots | root x subject interaction (needs per-subject per-root regressions: B, computable from frozen predictions) and prediction interval | **Redesign A (this round)** | small cells; model-level SEs narrow |

## Redesign A: lineage heterogeneity matrix (replaces Fig. 11; extends Fig. 10)

Question: is the lineage association a property of every root and every subject, or is it concentrated in particular root-subject combinations?
Panels: (a) per-root forest for the 7 largest roots, a pooled "other multi-model roots" group and the pair-weighted overall estimate, with pair counts and the random-effects pool with its 95% prediction interval; (b) matrix of root-group x 57 MMLU subjects (shared-root coefficient by joint regression with one indicator per root group, pre-specified controls, subject-specific outcome), columns ordered by the pooled subject estimate with category track, cells with fewer than 20 same-root pairs masked, cells whose model-level 95% interval excludes zero marked; (c) bottom row: pooled estimate per subject (reproduces `per_subject.csv`) and (d) a distribution panel of the cell estimates per root (strip plot) so cell noise can be compared with between-root differences.
Why it is more informative: shows interaction, not just margins; separates noise (small cells) from structure; exposes whether any root drives a subject pattern.
Statistical notes: post hoc; model-level dyadic SEs (known to be too narrow); per-cell n shown; no multiple-testing adjustment, the outlines are descriptive.

## Redesign B: release-timing identification and robustness (replaces Fig. 7)

Question: is the same-month coefficient identified, how stable is it to single roots and resampling, and how does it vary across specifications?
Panels: (a) support maps: for each gap bin, the joint distribution of pair accuracy sum and absolute accuracy difference, as shares of the bin's pairs, with the >= 12-month reference group's 5-95% box drawn on every map; two rows (primary, accuracy >= 0.30); (b) same-month coefficient under seven specifications (as FE5c, compact); (c) leave-one-root-out of the same-month coefficient for primary and S2 (all roots; influential roots labelled); (d) root-bootstrap distribution of the same-month coefficient (999 draws, fixed seed) for primary and S2 with the jackknife interval.
Why it is more informative: the support maps show directly where the reference group is absent; leave-one-out and bootstrap show whether the sign flip is root-driven or sampling noise.
Statistical notes: post hoc; unit = model pairs with root clusters; the bootstrap is the pigeonhole root bootstrap already in `lineage_era.ollb.pair_gate`.

## Not done / cannot be done

Per-root-per-subject cells for roots with few same-root pairs (masked); an item-level concentration analysis (class B, deferred); ensemble, calibration or error-category views (no such data); a root-cluster-robust version of the per-subject intervals (the repository has no per-subject jackknife); anything about Fig. 1's generator.

## Process

Two figures only this round, written to `results/figures/redesign_v3/` (separate directory, not copied to `paper/figures/`), with tests in `analysis/figures/test_redesign.py` and a contact sheet `results/figures/redesign_v3/contact_sheet.png` for review. Manuscript source and submission folder are not changed until you approve.

---

# Round 3 results (2026-10-26): two redesigns implemented, awaiting review

Files (separate from the manuscript): `results/figures/redesign_v3/` (PDF, PNG, manifest, `contact_sheet.png`, `data/`); code `analysis/figures/redesign/`; tests `analysis/figures/test_redesign.py`. Nothing was copied to `paper/figures/` or the manuscript; the submission folder is unchanged since the previous rebuild.

## RD-A lineage heterogeneity matrix (proposed replacement for Fig. 11)

New analysis (post hoc, exploratory): the pre-specified pair model refitted on each of the 57 MMLU subjects with the shared-root indicator split into eight root groups (the 7 roots with most same-root pairs; the other 56 multi-model roots pooled), model-level dyadic SEs as in the source analysis.
What it shows that Fig. 11 did not:
- Of 456 root-group x subject cells, 12 are masked (< 20 same-root pairs), 444 are shown, and 39 of those have a 95% interval that includes zero. The association is positive in nearly every shown cell, but its size differs by root: median cell estimate 10.9 (Llama-3-8B), 11.4 (Mistral-7B-v0.1), 16.3 (gemma-2b), 8.1 (gemma-7b), 9.2 (Mixtral-8x7B), 10.7 (Mistral-7B-v0.2), 10.6 (Llama-3-70B), 21.8 (the 56 smaller roots pooled).
- The two roots with most pairs have narrow, uniform rows; the small-pair rows (Llama-3-70B: 28 pairs, cell range -17 to +35 points) are dominated by noise, which the matrix shows instead of hiding behind a summary.
- The subject margin reproduces the committed per-subject results exactly (57 subjects, same coefficients and SEs) and the group estimates reproduce `heterogeneity.csv` for all eight rows.
Limits: small cells; model-level SEs are too narrow (no per-subject jackknife exists in the repository); no multiplicity adjustment (the open circles are descriptive); subject order is by the pooled estimate, not a clustering, because masked cells prevent a clean distance metric.

## RD-B release-timing identification and robustness (proposed replacement for Fig. 7)

New analyses (post hoc): support maps of (accuracy sum, absolute accuracy difference) per gap bin; leave-one-root-out and root-bootstrap (999 draws, seed 20261026) of the same-month coefficient for the primary sample and for models above 0.30 accuracy (S2).
What it shows:
- The >= 12-month reference group occupies a different region of the accuracy plane from the shorter gaps, most clearly in S2 where it holds 1,470 pairs along a narrow diagonal ridge (the dashed box is its own 5-95% range, [0.69, 1.27] by [0.02, 0.46]).
- Primary: estimate +0.39 (jackknife SE 0.44); leaving out any single root keeps it within 0.29 to 0.51; bootstrap 95% interval -0.30 to +1.38.
- S2: estimate -1.45 (SE 0.81); leaving out any single root keeps it between -1.86 and -1.06, so the negative sign is not caused by one root; the bootstrap 95% interval is -3.07 to +0.35, which includes zero.
- Together with the seven specifications (panel b) this supports the calibrated wording already in the text: no stable evidence of a timing association; the S2 sign depends on specification and on a thin reference group, not on a single root.
Limits: bootstrap and leave-one-out use the project's pair model (linear accuracy control); overlap-weighted intervals are clipped for display (stated on the figure).

## Validation (actual)

`python3 -m pytest analysis/figures -q`: 23 passed (19 round-2 tests plus 4 for these figures: manifests and input hashes, no Type 3 fonts and width <= 7.3 in, RD-A reproduces `per_subject.csv` and `heterogeneity.csv`, cell counts reconcile (444 shown cells), RD-B bin counts sum to 173,755 and 58,653, estimates and jackknife SEs equal `inference_audit.csv`, 999 bootstrap replicates). The width test caught RD-B at 8.1 in; fixed to 7.19 in. Visual inspection of both exported PNGs at full size caught and fixed: missing row labels and style leakage from an imported plotting module (RD-A), a legend over the x-labels, a broken y-axis in the leave-one-out panel, and an off-page label (RD-B). No print proof was made.

## Analyses that could not be done with the available data

Per-subject jackknife intervals (repository has none); root-by-subject cells for roots with fewer than 20 same-root pairs in a subject (masked); a hierarchical clustering of subjects (masked cells make the distance undefined); item-level concentration of agreement (needs a new item-level analysis; deferred); ensemble, calibration and error-category views (no such outputs); regeneration of Fig. 1 (generator missing).

## Change log (this round)

| Item | Change | Reason |
|---|---|---|
| `docs/figure-engineering/redesign-plan.md` | created | audit, mapping, plan |
| `analysis/figures/redesign/rd_a_matrix.py`, `rd_b_timing.py`, `contact_sheet.py` | created | two redesigns and gallery |
| `analysis/figures/test_redesign.py` | created | invariants for the new figures |
| `results/figures/redesign_v3/*` | created | outputs, manifests, cached bootstrap and cell tables |
| `paper/`, `submission/`, round-2 `FE*` files | not changed | review first |

## Proposed next step after review

If RD-A and RD-B are approved: apply the same principles to Fig. 3 (add per-root block means), Fig. 9 (drop the connecting line, mark post hoc), Fig. 5 (accuracy-stratified ECDFs), and decide whether FE2/FE7/FE8 stay as they are; then update captions and rebuild the manuscript and submission folder. Fig. 6 or Fig. 10 could move to the supplement to bring the manuscript under 20 pages.

---

# Round 3b (approved RD-A/RD-B; Fig. 3 and Fig. 5 redesigned, awaiting review)

## RD-C agreement landscape (proposed replacement for Fig. 3)
Code `analysis/figures/redesign/rd_c_landscape.py`. Panels: (a) 590x590 matrix of a_ij sorted by accuracy with a root track; (b) block means for the seven largest roots and all others; (c) within-root mean vs mean with models outside the root, with delete-one-model jackknife 95% intervals of the difference; (d) ECDFs of within-root a_ij per large root against all different-root pairs.
New content vs Fig. 3: the block structure is quantified, and the within-root excess is shown per root with an interval (Llama-3-8B +30 [26, 33], Mistral-7B-v0.1 +25 [22, 29], gemma-2b +20 [14, 26], gemma-7b +22 [18, 26], Mixtral +29 [23, 36], Mistral-7B v0.2 +20 [5, 36], Llama-3-70B +43 [36, 49] points); cross-root blocks differ (e.g. Mistral-7B v0.1 with Mistral-7B v0.2 is 68, with gemma-2b 46), a descriptive hint that related-looking families agree more, not tested.
Limits: descriptive, unadjusted for accuracy (the accuracy-sorted matrix shows the accuracy gradient); jackknife over models, not roots; the matrix is drawn with a non-square aspect because of the layout.

## RD-D gap profile stratified by accuracy (proposed replacement for Fig. 5)
Code `analysis/figures/redesign/rd_d_gap_by_accuracy.py`. Pairs split into tertiles of the accuracy sum (cuts 0.79 and 0.97); heatmaps of mean a_ij for different-root and same-root pairs by gap x tertile with counts, per-cell same-minus-different difference with delete-one-root jackknife intervals (cells with >= 20 same-root pairs), and ECDFs for the top tertile.
New content vs Fig. 5: the unstratified gap profile is largely a composition effect. Among different-root pairs, mean agreement is flat across gaps in the two lower tertiles (36-39) and falls only in the top tertile (55, 55, 54, 50, 38 for gaps 0, 1-2, 3-5, 6-11, >= 12), where the >= 12-month cell is small (2,471 pairs) and its ECDF sits to the left. Same-root minus different-root differences per cell are 17-30 points across all supported cells with wide intervals where cells are small; there is no clear gradient with gap.
Limits: descriptive; accuracy tertiles are coarse; same-root cells with < 20 pairs are not shown; the top-tertile >= 12 cell has no same-root pairs.

## Validation
`python3 -m pytest analysis/figures -q`: 25 passed (adds RD-C within-root and outside means equal to independent float64 computation, different-root mean equals `descriptives.csv`, diagonal pair counts; RD-D cells partition 173,755 pairs, same-root counts per gap equal 711/1,004/259/45/1, cell means equal independent computation, tertile cut points equal the quantiles). Existing project tests: 81 passed. Widths 6.6 in (RD-C) and 7.2 in (RD-D); no Type 3 fonts. Both PNGs inspected at full size; overlaps of legends with data, a distorted matrix/track alignment and a colour bar over a panel were fixed.

## Change log (round 3b)
Created: `rd_c_landscape.py`, `rd_d_gap_by_accuracy.py`; extended `contact_sheet.py` (now four redesigns plus the eight round-2 figures) and `test_redesign.py`; outputs in `results/figures/redesign_v3/`. Not changed: manuscript, `paper/figures`, submission folder.

## Remaining figures (not yet redesigned)
Fig. 9 (drop connecting line, mark post hoc), Fig. 6/8/10 (round-2 FE7/FE2/FE8, keep unless you want changes), Fig. 2 and Fig. 4 (keep), Fig. 1 (generator missing).

---

# Round 3c: Fig. 9 redesigned as RD-E (awaiting review)

Code `analysis/figures/redesign/rd_e_dose.py`; output `results/figures/redesign_v3/RD_E_lineage_distance.{pdf,png}`; contact sheet updated.
Panels: (a) contrasts against different-root pairs by tree distance and by relation class, points with jackknife 95% CIs (committed `revision2.csv`), no connecting line; (b) composition: share of each root's same-root pairs at distance 1, 2, 3+; (c) within-root contrasts (distance 1 and 2 vs 3+) for the five roots with >= 10 pairs per class, plus the pooled root-fixed-effects estimate from R8; (d) raw mean agreement by distance in those roots.
Findings (all post hoc): across roots the gradient is distance 1 +18.5, distance 2 +13.6, distance 3+ +11.5 points over different-root pairs. Composition shows why a within-root check is needed: Llama-3-8B and Mistral-7B-v0.1 supply 91% of distance 3+ pairs, while the 57 smaller roots supply 89 of 177 distance-1 pairs. Within roots, distance 1 minus 3+ is positive in all five roots (+4.6 Llama-3-8B, +5.5 Mistral-7B-v0.1, +6.2 gemma-2b, +6.5 gemma-7b, +11.8 Mixtral-8x7B points; raw means); distance 2 minus 3+ is positive in four and negative in gemma-2b (-3.2), so the within-root gradient is clear for parent-child pairs and not monotone at distance 2. The pooled FE estimates are +5.5 (distance 1) and +2.3 (distance 2) (R8, jackknife 95% CIs [4.1, 6.8] and [0.3, 4.2]).
Limits and a correction I made: per-root regressions with the pre-specified accuracy controls were ill-conditioned (coefficients in the thousands), and with distance dummies only the model-level dyadic SE came out as exactly 0 for one root, so per-root intervals are not shown; per-root points are raw-mean differences with no uncertainty. A bootstrap over models within a root is the natural next step but was not run. Cells have 12-22 distance-1 pairs per root.
Tests: `python3 -m pytest analysis/figures -q` 26 passed (adds: distance-class counts equal the committed 177/699/1,112, five roots qualify, per-root points equal raw mean differences). Width 7.14 in.

---

# Round 4 (re-brief): Figs. 1, 2, 4, 8 redesigned; Fig. 7 gains the verified joint estimates (awaiting review)

Output `results/figures/redesign_v4/` (RD-F, RD-G, RD-H, RD-I), RD-B updated in `redesign_v3/`; code `analysis/figures/redesign/rd_[f-i]_*.py`; contact sheet updated. Manuscript, `paper/figures` and the submission folder are unchanged since the last commit.

| Fig. | New design | What it adds over the current figure | Evidence source / limits |
|---|---|---|---|
| 1 | RD-F four-stage design (source/validation, samples, pairs/outcome, model/uncertainty) plus three evidence lanes with a chip per analysis, commit times from `git log` | every count (6,896; 721/1,295; 613/967; 590/928; 173,755/430,128; 2,020; 63 roots) read from files; pre-specified, run-with-results and post hoc analyses visually separated; Amendment 3 flagged | **reconstruction**: the original generator was never found; times are commit times, not an external registration |
| 2 | RD-G accuracy histogram with expanded outline and rug; accuracy by upload month with IQR bars and Spearman 0.41 (95% bootstrap CI 0.34-0.48, 2,000 draws, seed 20261026); root-by-month matrix with monthly marginal and same-root-pair bars | uncertainty on the accuracy-time association; individual models shown; all multi-model roots visible with identification (pairs) beside them | descriptive; root rows pooled as labelled |
| 3 | RD-C (previous round) | block structure, per-root excess with intervals, ECDFs | unadjusted; jackknife over models |
| 4 | RD-H timeline, worked eight-item example with numerator/denominator, table of all six toy pairs computed from the toy answers | s_ij, gap bin, jointly wrong items, same-wrong-option count and a_ij computed, not typed | hypothetical models; no empirical claim |
| 5 | RD-D (previous round) | accuracy-stratified gap profile | descriptive |
| 6 | FE7 retained (specification curve with status colours, SE-type markers, one ordering, attribute matrix; now supplementary) | already meets the brief; 52 recorded specifications, none omitted | union of recorded analyses, not a grid |
| 7 | RD-B plus panel (e): joint upload and root-release model read from `revision2.csv`: +1.80 [+0.32, +3.27] and -1.54 [-3.00, -0.08] | support maps, specifications, leave-one-out, bootstrap, joint model | test checks the values equal the source table and are not typed in the script; collinearity noted; no claim that timing is absent |
| 8 | RD-I: bootstrap distribution with five interval methods per sample, variance shares vs pair shares for the top 10 roots, Lorenz curve with effective clusters (2.1 / 5.2), leave-k-roots-out, three estimands (13.3 pair-weighted, 16.6 random-effects over 16 roots, 25.3 unweighted over 63 roots) | formal intervals and sensitivity to roots shown separately; estimands labelled as different | post hoc except model-level interval |
| 9 | RD-E (previous round) | across/within-root distance contrasts, composition | per-root points have no intervals |
| 10 | FE8 retained (leave-one-out for all 351 roots, checks read from files) | unchanged; its design matrix is the attribute rows of FE7 | the old typed values were replaced earlier |
| 11 | RD-A (previous round) | root-group by subject matrix | model-level SEs narrow |

Validation: `python3 -m pytest analysis/figures -q` 32 passed (adds: joint-model values equal source and absent from the script; round-4 manifests, fonts, width <= 7.3 in; Fig. 1 text contains the verified counts and 13.3; Fig. 2 summary equals recomputed n, same-root pairs and Spearman; toy example arithmetic (5 jointly wrong, 4 same, a = 0.80; A3-B2 a = 0.40); estimands equal R8 and FE2). Project tests 81 passed; workflow tests 19 passed. Widths: 7.15, 7.12, 7.03, 7.06 in. Every PNG was inspected at full size; fixes made: connector clutter and overflowing text in Fig. 1, tick labels over the legend and an overlapping title in Fig. 2, panel-letter collisions in Fig. 4, interval labels colliding with a histogram in Fig. 8.

Not done / unchanged: Figs. 6 and 10 were not redrawn (FE7 and FE8 already carry the requested structure); no hierarchical clustering or network (the lineage-block matrix of RD-C is ordered by accuracy, and no defensible similarity graph is defined); Figs. 3, 5, 9, 11 stay as RD-C, RD-D, RD-E, RD-A.
Next: decide which round-4 figures to integrate (Fig. 1, 2, 4 and 8 would replace the current ones; Fig. 8 and Fig. 2 are the same width but Fig. 2 is 0.3 in taller, so a page-count trial is needed before editing).
