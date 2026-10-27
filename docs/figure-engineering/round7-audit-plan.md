# Round 7: figure audit and redesign plan (27 Oct 2026)

Scope: the 24 main-text figure floats of the current 20-page build (`paper/build/ieee_access_manuscript.pdf`). Read-only audit: no data, script or manuscript changes were made. Sources were read directly (scripts in `analysis/figures/redesign/rd6_*.py` and `scripts/make_exp04_figures.py`; result tables in `results/`).

## 1. The main finding of the audit

The paper's two central claims are (1) a 13.3-point shared-root association that is stable and graded by closeness of descent, and (2) no stable evidence for release timing. The main-text figures do not show the evidence for either claim as estimates with intervals:

- Figs. 2, 3 and 4 (13 panels) are descriptive (raw agreement, composition).
- The primary estimate, the 12 pre-specified analyses, the robustness checks, the dose-response and the root and subject heterogeneity appear only in tables (III-V) and in supplementary figures (RD_K, RD_S, RD_T, RD_Q, exp04_forest). The Results sections "Robustness", "Lineage Dose-Response" and "Where the Lineage Association Comes From" cite no main-text figure.
- Fig. 5 (timing) shows the specification results as a number-filled heatmap (5d) and two bars (5f); Fig. 6 shows coefficients as bars (6a, 6d). Bars imply a zero baseline and hide the interval; for regression coefficients a point with an interval is the correct encoding. (The bars were introduced in round 6 to match the style references; that choice should be reversed for coefficients.)
- Several descriptive panels now repeat each other (Section 4).
- At the current 20-page layout the smallest panel text is about 4.5 pt, below what is comfortable in print. Any new content must be paid for by removing redundant panels, not by shrinking further.

## 2. Figure inventory

Status: P = pre-specified, X = exploratory (run with the main results), H = post hoc. "Data" lists the committed file or the pair loader (`analysis/figures/data.pairs`, which reads the frozen samples through `scripts/run_exp04_final.py`).

| Fig. | Question | Data / script | Quantity shown | Method, uncertainty | Encoding now | Assessment |
|---|---|---|---|---|---|---|
| 1 | How were samples built and what was fixed in advance? | `model_flow.csv`, `per_model.csv`, `denominators.csv`, `prereg_12.csv`; `scripts/make_exp04_figures.py::fig_dataflow` | counts per stage | counts | flow diagram | Keep. Text cites "Fig. 1c", which does not exist (open). |
| 2a | Does capability change over time? | pair loader; `rd6_composition.py` | accuracy by upload month | Spearman 0.41, bootstrap over models (seed 20261026) | density scatter + marginals | Keep. |
| 2b | Which roots are released when? | pair loader | models per root x month | average-linkage clustering (descriptive) | clustered heatmap + tracks | Keep; dense but readable. |
| 2c | How concentrated is lineage? | pair loader | cumulative share of models and same-root pairs | none | curves | Keep. |
| 3a | What does the raw agreement structure look like? | `outcome_audit.csv`, pair loader; `rd6_agreement.py` | 590 x 590 a_ij | clustering (cophenetic 0.87), descriptive | clustered matrix | Keep (flagship descriptive view). |
| 3b | Agreement within/between the largest roots | as 3a | block means, pair counts | none | annotated heatmap | Keep. |
| 3c | Does each model agree more with its own root? | as 3a | per-model within vs outside means | none (302 models) | scatter + identity | Keep. |
| 3d | How does agreement depend on capability? | as 3a | a_ij vs accuracy sum | binned median, IQR | density scatter | Keep. |
| 3e | Relationships among the 7 largest roots | as 3a | model and root network, between-root pairs a_ij >= 0.74 | threshold = top 2% (display rule) | network | **Weak**: encodes the same block structure as 3b, positions inside clusters carry no meaning, threshold is a display choice. Candidate for removal (author requested this style, so author decision). |
| 4a | Agreement vs release gap in months | pair loader; `rd6_gap_patterns.py` | a_ij vs gap | monthly median, IQR | density scatter | Keep. |
| 4b | Distribution by gap bin | as 4a | a_ij by bin and relation | box (IQR) | split violins | Keep. |
| 4c | Whole distribution by bin | as 4a | deciles | none | annotated heatmap | **Redundant** with 4e (i)-(ii) (percentiles by bin) and 4b. Remove. |
| 4d | Gap x capability, with the lineage difference | `redesign_v3/data/rd_d_cells.csv` | means by tertile x bin, difference +- jackknife half-width | delete-one-root jackknife (H) | 3 annotated heatmaps | Partly redundant with 4e (iv) (medians, no interval). Keep 4d's difference with interval (it has the uncertainty); drop 4e (iv). |
| 4e | Gap within tertile | pair loader | P10-P90, counts, share, median difference | none | 3 x 4 grid | Keep (i)-(iii); (iv) duplicates 4d without the interval. |
| 5a | Is the gap comparison supported across capability? | pair loader; `rd6_timing.py` | pairs per decile x bin | counts | heatmap | Keep (support). |
| 5b | Are gap bins balanced on accuracy? | pair loader, S2 | standardized mean differences | SMD, 0.25 flag | grouped bars | Change to dot plot (SMD is a signed difference, not a quantity from zero). |
| 5c | Within-root support for timing | pair loader | same-root pairs per bin, 7 roots | counts | heatmap | Keep. |
| 5d | Is the same-month coefficient stable? | `figures/data/fe5_gap0_specs.csv` (32 rows) | coefficient, jackknife 95% CI, 7 specs x 4 samples | jackknife (H) | heatmap with numbers in cells | **Weak encoding**: the interval is only readable as text. Redesign as forest. |
| 5e | Resampling and influence for the same-month coefficient | `redesign_v3/data/rd_b_bootstrap_*.csv`, pair loader | bootstrap draws, leave-one-root-out, jackknife CI | root bootstrap B = 999 (H) | violins | Keep, fold into the timing forest's companion panel. |
| 5f | Upload vs root-release timing together | `exp04_revision2/revision2.csv` | two coefficients, 95% CI | jackknife (H) | 2 bars | **Sparse**, bars for coefficients. Move into the timing forest as two rows. |
| 6a | Does inference depend on the dependence unit? | `exp04_final/inference_audit.csv` | 2 coefficients x 4 samples x 3 SE types | model dyadic (P), root dyadic (X), jackknife (X) | grouped bars + error bars | Bars wrong for coefficients; return to an interval ladder (point + interval, width ratio). |
| 6b | Root bootstrap of the shared-root coefficient | `figures/data/fe2_bootstrap_*.csv` | 999 draws | percentile interval (H) | histogram + density | Keep. |
| 6c | Which roots drive the jackknife variance? | `exp04_heterogeneity/delete_one_root.csv` (351 refits) | variance share by root | effective clusters 2.1 (H) | bars + cumulative | Keep. |
| 6d | Three estimands of the lineage association | `exp04_final/inference_audit.csv`, `exp04_revision3/R8.csv` | pair-weighted 13.3, random effects 16.6, unweighted 25.3 | jackknife; DerSimonian-Laird | horizontal bars | Change to points + intervals; fold into the lineage-evidence figure. |

## 3. Analyses the data support but no main-text figure shows

All values below exist in committed files; nothing needs to be re-estimated.

| Evidence | File | Rows | Status |
|---|---|---|---|
| 12 pre-specified analyses (shared-root and gap coefficients, model-level CIs) | `exp04_final/prereg_12.csv` | 12 analyses x 5 terms | P |
| Robustness checks: omit two largest roots, uploader, MMLU-Redux item sets, item fixed effects, accuracy specifications, matched pairs, nulls | `figures/data/fe8_checks.csv`, `exp04_revision3/R7.csv`, `R9.csv`, `R12.csv`, `R13.csv`, `exp04_item_null/item_null.csv` | about 40 estimates | H |
| Specification curve, 52 fits | `figures/data/fe7_specs.csv` | 52 | P/X/H labelled per row |
| Per-root coefficients with pair counts | `figures/data/fe6_per_root.csv`, `exp04_heterogeneity/heterogeneity.csv` | 63 roots (17 with >= 10 pairs) | H |
| Per-subject coefficients (57 MMLU subjects) | `exp04_heterogeneity/per_subject.csv` | 57 | H |
| Dose-response: tree distance across roots and within roots; per-root raw gradient | `redesign_v3/data/rd_e_per_root.csv`, Table V rows | 63 roots; 5 roots eligible within | H (secondary in plan, run after review) |
| Influence: delete-one-root (351) and leave-k-roots-out (k <= 5) | `exp04_heterogeneity/delete_one_root.csv`, `figures/data/fe2_leave_k.csv` | 351; 13 | H |
| Raw vs accuracy-adjusted coefficients | `exp04_final/raw_vs_adjusted.csv` | 20 | X |
| Design simulation: false rejection, leakage, power | `exp04_revision3/R11.csv` (+ Supplementary S3) | 48 | P design, H re-run |

## 4. Redesign plan

The page budget (20 pages) is fixed, so the plan removes about the same area as it adds.

**Remove or merge (frees about one page of floats):** 3e (repeats 3b; author's call), 4c (repeats 4e), 4e column (iv) (repeats 4d without interval), 5f (into the timing forest), 6d (into the lineage-evidence figure), 6a bars (replaced by a compact interval ladder).

**Redesign 1 (first): lineage evidence, a new coordinated figure replacing Fig. 6.** Question: is the 13-point association real, stable and graded? Panels:
- (a) Forest of the shared-root coefficient: the pre-specified primary estimate and the 12 pre-specified analyses (points with model-level and jackknife intervals, pair counts at right), then the post hoc robustness checks (omit two largest roots, uploader, MMLU-Redux item sets, item fixed effects, flexible accuracy controls, matched pairs, item-difficulty nulls), visibly separated and labelled P/X/H, with the 13.3 reference line and the no-accuracy-control estimate (28.3) shown as a different estimand.
- (b) Per-root coefficients ranked, marker area by same-root pairs, the 17 roots with >= 10 pairs emphasised, with the pair-weighted, random-effects and unweighted estimands as reference lines (replaces 6d). No per-root p-values: tiny roots have degenerate model-level SEs (found in round 5).
- (c) Per-subject coefficients for the 57 MMLU subjects, ranked, coloured by MMLU category, with model-level intervals; shows "present in every subject".
- (d) Dose-response: coefficient by tree distance across roots, beside the within-root contrasts (5.5 and 2.3 points with jackknife CIs) and the raw gradient in the 5 eligible roots.
- (e) Influence: all 351 delete-one-root estimates and leave-k-roots-out (k <= 5), with the jackknife interval.
- Keep 6b (bootstrap) and 6c (variance shares) as the inference part, with an interval ladder replacing 6a.
- Why better: the main claim, its uncertainty, its sensitivity and its heterogeneity become visible in one place instead of being spread over three tables and four supplementary figures.

**Redesign 2 (second): release timing (Fig. 5).** Question: is there any stable timing association, and is the comparison supported?
- (a) Forest of the same-month coefficient: 7 specifications x 4 samples (`fe5_gap0_specs.csv`), the joint upload/root-release model (from 5f), accuracy-matched pairs (R13), item fixed effects (R9) and the outcome variants, with jackknife intervals, the pre-specified row marked, and the 90% equivalence bounds of the text (1.1 / 1.3 / 2.0-2.8 points) drawn as a band. This replaces 5d and 5f.
- (b) Support and balance kept (5a, 5c), 5b as a dot plot.
- (c) Resampling (5e) kept.
- Why better: the reader can see in one panel that most intervals cover zero and that the sign changes with the specification, which is the paper's claim, instead of reading 28 numbers in heatmap cells.

**Then (after review of 1 and 2):** apply the same encoding rules (points + intervals for coefficients; counts as heatmaps; distributions as violins or ECDFs) to Figs. 3-4 and drop the redundant panels above.

**Process for each redesign:** new scripts in `analysis/figures/redesign/rd7_*.py`, output to `results/figures/redesign_v7/` (originals untouched); every plotted value read from the files above; tests that plotted values equal the source rows and that pre-specified rows are labelled as such; render at final size and check the smallest text (target >= 5.5 pt at placed size); contact sheet `results/figures/redesign_v7/contact_sheet.png`; captions updated only for redesigned figures; manuscript integration only after your review.

## 5. Analyses that cannot be done with the available data

- Timing within roots at long gaps: there is 1 same-root pair at >= 12 months (primary), so release timing cannot be estimated within lineage.
- Lineage verified from weights: not available; configuration-file links (191 models, 74% agreement) are the only independent check.
- Other benchmarks or generative tasks: the data are MMLU log-likelihood choices only.
- Per-root inference for small roots: model-level SEs are degenerate for roots with few pairs; per-root estimates can be shown, not tested.
- Dose-response within roots: only 5 roots have >= 10 pairs in every distance class.
- Exact release dates: only Hub creation months exist, so gaps finer than a month are not available.
- Calibration or residual diagnostics of the pair model per item are possible only through the pair x item model (R9) outputs already saved; new residual plots would need re-running the item-level fit, which requires the frozen answer files (present locally, but a re-run is a new computation and would be marked post hoc).

## 6. Known issues found during the audit

- Text cites "Fig. 1c"; Fig. 1 has no panels.
- Panel text at placed size is about 4.5 pt (Figs. 2-6), 4.6 pt in 3e.
- Coefficients drawn as bars in 5f, 6a, 6d (encoding error for estimates with intervals).

## 7. Implementation record (27 Oct 2026)

New scripts (originals untouched): `analysis/figures/redesign/rd7_lineage.py`, `rd7_timing.py`, `rd7_descriptive.py`; outputs and per-panel manifests in `results/figures/redesign_v7/` (plotted rows in `data/`, contact sheet `contact_sheet.png`); copies used by the manuscript: `paper/figures/v7_*.pdf`.

| Fig. | Change | Why |
|---|---|---|
| 6a (new) | forest: 12 pre-specified analyses (model-level CI as planned, jackknife CI shaded) + post hoc checks + no-accuracy estimand apart | the primary claim and its robustness were only in tables |
| 6b (new) | per-root coefficients ranked, area ~ pairs, CI only for 17 roots with >= 10 pairs, three estimands as lines | replaces 6d bars; shows heterogeneity |
| 6c (new) | 57 per-subject coefficients with model-level CIs, by MMLU category | "present in every subject" had no figure |
| 6d (new) | dose-response across and within roots, jackknife CIs | section had no figure |
| 6e (new) | ECDF of 351 delete-one-root estimates; leave-k-roots-out | influence had no main-text figure |
| 6f (new) | interval ladder (points + intervals, width ratios) incl. bootstrap | replaces 6a bars and 6b histogram |
| 6g | round-6 variance-share panel, relettered | kept |
| 5b | SMD dot plot | bars wrong for signed differences |
| 5d | forest, 4 samples x 11 rows, equivalence bands | replaces number-filled heatmap and 5f bars |
| 5f | removed (in 5d) | |
| 4c (old) | removed | repeated by 4d percentiles |
| 4c/4d (new) | round-6 4d and 4e relettered; 4e column (iv) removed | (iv) repeated 4c without interval |
| text | "Fig. 1c" -> Fig. 4d (pairs per gap bin by relation); citations to Fig. 6a-g added; numbers now drawn in Figs. 5d and 6 trimmed from the Results text (about 450 words; no claim removed) | page budget |

Excluded source row: R13 "accuracy-matched pairs + decile cells + S1", expanded_S2, jackknife CI -224 to +224 (degenerate); the matched rows use the R7 variant without S1.
Validation: `python3 -m pytest analysis/figures -q` 57 passed (`test_round7.py`: plotted rows equal prereg_12, inference_audit, fe8_checks, fe5_gap0_specs, revision2; per-subject and influence annotations recomputed; all panels >= 6.5 pt at native size, inside canvas, no Type 3 fonts; manuscript uses exactly the v7 files). Manuscript: 20 pages, no undefined references; new panels placed at 0.75 width (smallest text about 4.9 pt), round-6 panels unchanged at 0.70; Fig. 3e kept at the author's request.

## 8. Round 8: coefficient figures in the author's box-plot reference style (27 Oct 2026)
`analysis/figures/redesign/rd8_coefplots.py` -> `results/figures/redesign_v8/v8_fig5d`, `v8_fig6f` (replacing v7_fig5d, v7_fig6f in the manuscript; v7 files kept).
Style: grouped, category-coloured hatched boxes (green ////, blue xxxx, red dotted, orange/purple \\\\), yellow highlight band on the pre-specified analysis, bold coloured category labels, asterisks.
Encoding is not a box plot: most coefficients have only an estimate and a 95% interval, so each box spans the interval and its line marks the estimate (stated on the panels and in the captions). Real distributions are drawn only where draws are saved: root-bootstrap draws (shared-root primary/expanded; same-month primary/primary S2) as violins and the 351 delete-one-root estimates (primary) in grey. The primary-S2 same-month bootstrap box uses the 2.5/97.5 percentiles of the 999 saved draws (-3.07, +0.35; equals the text). Asterisks mark intervals that exclude zero; no pairwise significance brackets were added, because no such tests exist. Same values as round 7; 58 tests pass; 20 pages.
