# Figure Redesign Inventory & Visual Architecture Audit

**Paper:** *Lineage and Release Timing in Correlated Errors of Open-Weight Language Models: A Pair-Level Study*  
**Target Venue:** IEEE Access  
**Date:** October 2026  
**Status:** Second-Iteration Visual Redesign & Verification Complete (IEEE Access Submission Package Ready)  

---

## 1. Executive Summary of Figure Architecture & Second-Iteration Redesign

The manuscript figures have been comprehensively redesigned and polished through two iterative cycles to achieve publication-grade visual clarity and technical rigor matching premier empirical machine learning and AI venues.

### Key Architectural Improvements
1. **Logical Narrative Flow:**
   - **Fig. 1** anchors Section I, presenting the study dataflow, sample exclusion stages, and dual-track primary/expanded validation pipelines before any empirical results appear.
   - **Fig. 2** establishes empirical context: overall capability distribution, temporal progress of foundation checkpoints, and the full multi-year lineage structure.
   - **Fig. 3** presents the core empirical phenomenon: pairwise error-agreement across all 173,755 primary pairs and within major lineage clusters.
   - **Fig. 4** introduces the operational estimand and identification schematic before formal regressions.
   - **Fig. 5** provides raw descriptive distributions by release-gap bins.
   - **Figs. 6–11** provide the econometric results: the flagship 18-specification robustness landscape (Fig. 6), release-timing vs. lineage decomposition (Fig. 7), inference intervals and cluster concentration (Fig. 8), lineage distance dose-response (Fig. 9), leave-one-root-out influence (Fig. 10), and multi-level heterogeneity (Fig. 11).

2. **Second-Iteration Visual & Layout Refinements:**
   - **Elimination of Text/Label Overlaps:** Legends in multi-panel figures (Figs. 5, 7, 8) moved to figure-level exterior placements (`bbox_to_anchor`), eliminating collisions with subplot titles and data bounds.
   - **Single-Column Optimization:** Figs. 7 and 8 redesigned as 3-row / 2-row vertical stacks (`width=\columnwidth` = 3.5 in) rather than squeezed horizontal subplots, ensuring all labels, tick marks, and confidence bars are crystal-clear at 100% print magnification.
   - **Forest Plot Data Density (Fig. 6):** Redesigned as an authoritative full-width graphic with dedicated tabular columns (`Specification`, `Estimate [95% CI]`, `Sample / Controls`, `Analysis Status`) and clean section dividers, removing cramped in-plot boxes.
   - **Domain-Level Aggregation for Subject Heterogeneity (Fig. 11c):** Rather than attempting to cram 57 unreadable individual MMLU subject labels into a 3.5-inch column, subjects are grouped into the 4 standard MMLU academic disciplines (STEM, Social Sciences, Other/Applied, Humanities) showing medians, IQRs, and extreme callouts, with the comprehensive 57-subject breakdown preserved in the supplement.
   - **Ample Headroom and Dynamic Range (Fig. 9):** Dose-response vertical axes expanded to `(6, 28)` to ensure pair counts and confidence bounds never touch upper plot borders.
   - **Influence Point Scatter (Fig. 10a):** Refitted 351 leave-one-root-out estimates presented as an empirical scatter plot against the benchmark reference band $[+10.78, +15.80]$, avoiding misleading time-series line interpolation.

---

## 2. Complete 11-Figure Inventory & Source Mapping

| New # | Title / Concept | Source Script / Function | Plotted Quantities & Key Source Files | Layout & Visual Specification | Status |
|:---:|:---|:---|:---|:---|:---:|
| **Fig. 1** | **Research Pipeline & Identification Framework** | `scripts/make_exp04_figures.py::fig_dataflow()` | `model_flow.csv`, `sample_exclusions.csv`, `per_model.csv`, `denominators.csv` | Two-tier database flowchart with cylinder storage nodes, 8 processing stages, exact sample counts (6,896 $\rightarrow$ 721 $\rightarrow$ 613 frozen $\rightarrow$ 590 validated primary; 1,295 $\rightarrow$ 967 frozen $\rightarrow$ 928 validated expanded; 14,042 items; 173,755 / 430,128 pairs), and pre-specified vs post-hoc key. | **Verified** (`fig_dataflow.pdf`) |
| **Fig. 2** | **Dataset Composition, Capability Trend, & Lineage Structure** | `scripts/advanced_figure_redesign.py::fig_dataset_composition()` | `per_model.csv`, `roster_v1_primary.csv`, `roster_v1_expanded.csv` | 3 coordinated panels: (a) accuracy density/CDF with chance (0.25) and S2 (0.30) cut-offs; (b) accuracy timeline with 6 non-overlapping foundation checkpoints; (c) full-width root-by-upload-month heatmap across 27 months (10 major roots + 341 pooled). | **Verified** (`fig_dataset_composition.pdf`) |
| **Fig. 3** | **Pairwise Error-Dependence Landscape** | `scripts/advanced_figure_redesign.py::fig_agreement()` | `run_exp04_final.py` (`prepared("primary")`) | Full-width 3-panel matrix: (a) global $590 \times 590$ matrix sorted by accuracy; (b) lineage-sorted $140 \times 140$ matrix with boxed major root clusters; (c) full-height marginal KDE and contrast between same-root vs different-root agreement. Shared horizontal colorbar. | **Verified** (`fig_agreement.pdf`) |
| **Fig. 4** | **Operational Definition of Pairwise Outcome & Design Schematic** | `scripts/advanced_figure_redesign.py::fig_schematic()` | Conceptual / Illustrative | Multi-panel conceptual diagram: timeline lanes showing same-root vs contemporaneous pairs, pair comparison connectors, and operational breakdown cards contrasting conditional distractor agreement $a_{ij}$ against joint co-failure $c_{ij}$. | **Verified (Illustrative)** (`fig_schematic.pdf`) |
| **Fig. 5** | **Raw Descriptive Relationship: Lineage, Release Gap, & Agreement** | `scripts/advanced_figure_redesign.py::fig_gap()` | `prepared("primary")`, `pair_gate.month_index` | Unadjusted bivariate distributions: half-violins for same-root vs different-root agreement across upload-month gap bins, pair counts per bin, exterior top legend, uniform random distractor baseline (0.333), and difference-in-means ($\Delta$) contrast bars. | **Verified** (`exp04_agreement_by_gap.pdf`) |
| **Fig. 6** | **Flagship Forest Plot: Primary Result & Robustness Effect-Size Landscape** | `scripts/advanced_figure_redesign.py::fig_forest_flagship()` | `prereg_12.csv`, `R7.csv`, `R12.csv`, `extra_checks.csv`, `revision2.csv` | Full-width dedicated forest plot across 18 specifications (Primary, Expanded, Strict, S1, S2, Quadratic accuracy, Decile cells, 20 bins, Matched pairs, Degenerate removed, Collapsed identical, Cap 15, Developer control, Exclude same developer, Omit top-2 roots, MMLU-Redux clean items, Unadjusted). Integrated aligned table: `Estimate [95% CI]`, `Sample / Controls`, `Analysis Status`. | **Verified** (`fig_forest_flagship.pdf`) |
| **Fig. 7** | **Release-Timing Estimates & Horizon Analysis** | `scripts/advanced_figure_redesign.py::fig_timing()` | `prereg_12.csv`, `revision2.csv`, `R7.csv` | Single-column 3-row vertical stack: (a) upload-month gap across Primary, Expanded, and S2; (b) root release-month gap; (c) joint timing model demonstrating collinearity. Exterior top legend, zero reference line. | **Verified** (`fig_timing.pdf`) |
| **Fig. 8** | **Statistical Dependence, Inference Methods, & Cluster Concentration** | `scripts/advanced_figure_redesign.py::fig_inference()` | `inference_audit.csv`, `delete_one_root.csv`, `R10.csv` | Single-column 2-row vertical stack: (a) comparison of inference intervals on common $[9, 21]$ pp scale (Model-level dyadic, Root dyadic, Cluster bootstrap, Multi-model jackknife, All-roots jackknife) with exterior top legend; (b) descriptive cluster concentration curve showing top 10 roots account for $78.4\%$ of same-root pairs. | **Verified** (`fig_inference.pdf`) |
| **Fig. 9** | **Lineage-Distance Dose-Response** | `scripts/advanced_figure_redesign.py::fig_dose()` | `revision2.csv`, `R8.csv` | Multi-panel dose-response analysis: (a) tree distance gradient (parent-child $+15.2$, sibling $+13.5$, distant $+8.2$); (b) fine-grained relation classes; (c) within-root descent contrast confirming preserved gradient ($+5.5$ and $+2.3$ pp). Ample vertical headroom $(6, 28)$. | **Verified** (`fig_dose.pdf`) |
| **Fig. 10** | **Robustness Diagnostics & Influence Analysis** | `scripts/advanced_figure_redesign.py::fig_robustness_influence()` | `delete_one_root.csv`, `heterogeneity.csv`, `extra_checks.csv`, `R12.csv` | Multi-panel diagnostic: (a) leave-one-root-out influence scatter for all 351 roots bounded strictly within $[13.1, 14.4]$ pp against benchmark band $[10.78, 15.80]$; (b) substantive influence checks (omit top 2 roots $+16.0$, same-uploader control $+12.9$, exclude same uploader $+12.3$, MMLU-Redux verified clean items $+13.50$). | **Verified** (`fig_robustness_influence.pdf`) |
| **Fig. 11** | **Multi-Level Heterogeneity Landscape** | `scripts/advanced_figure_redesign.py::fig_heterogeneity()` | `heterogeneity.csv`, `per_subject.csv` | Multi-panel structured heterogeneity: (a) root-specific estimates for 7 largest roots + 56 pooled; (b) capability strata across model accuracy quartiles; (c) academic discipline summary across 4 broad MMLU domains (STEM, Social Sciences, Other/Applied, Humanities) with medians, IQRs, and extreme callouts. | **Verified** (`fig_heterogeneity.pdf`) |

---

## 3. Strict Numerical Verification of Plotted Quantities

All empirical quantities displayed in these 11 figures correspond strictly to audited numbers in `results/`:

1. **Sample Counts & Attrition (Figs. 1, 2):**
   - 6,896 models evaluated on Open LLM Leaderboard v1.
   - 721 eligible primary models; 1,295 eligible expanded models.
   - 613 frozen primary models; 967 frozen expanded models (1,018 unique union, 562 in both).
   - 977 validated models passing per-item validation (590 primary, 928 expanded, 541 in both).
   - 41 excluded models logged with failure categories (33 no complete run, 7 repo missing, 1 schema error).
   - 173,755 primary pairs (2,020 same-root, 171,735 different-root).
   - 430,128 expanded pairs (4,676 same-root, 425,452 different-root).
   - 14,042 MMLU items evaluated per model across 57 subjects.

2. **Core Specification Estimates & 95% CIs (Figs. 6, 8, 10):**
   - Pre-specified primary: $\hat{b}_L = 0.1329$ (13.3 pp), jackknife 95% CI $[0.1078, 0.1580]$, model dyadic CI $[0.1180, 0.1478]$, root dyadic CI $[0.1118, 0.1540]$, cluster bootstrap CI $[0.1107, 0.1551]$.
   - Expanded sample: $\hat{b}_L = 0.1274$ (12.7 pp), jackknife 95% CI $[0.1098, 0.1451]$.
   - Strict lineage subset: $\hat{b}_L = 0.1324$, jackknife CI $[0.1068, 0.1580]$.
   - Capability-restricted S2 ($\text{acc} \ge 0.30$): $\hat{b}_L = 0.1198$, jackknife CI $[0.0978, 0.1417]$.
   - Option-distribution control (S1): $\hat{b}_L = 0.1248$, jackknife CI $[0.0980, 0.1515]$.
   - Unadjusted total association: $\hat{b}_L = 0.2831$, jackknife CI $[0.2514, 0.3148]$.
   - Quadratic accuracy surface: $\hat{b}_L = 0.1235$, jackknife CI $[0.0940, 0.1530]$.
   - Decile cells (55 cells): $\hat{b}_L = 0.1273$, jackknife CI $[0.0963, 0.1584]$.
   - 20 accuracy bins (210 cells): $\hat{b}_L = 0.1189$, jackknife CI $[0.0845, 0.1533]$.
   - Accuracy matched pairs ($|\Delta \text{acc}| \le 0.02$): $\hat{b}_L = 0.1477$, jackknife CI $[0.1067, 0.1887]$.
   - Collapsed identical-prediction clusters: $\hat{b}_L = 0.1277$, jackknife CI $[0.1057, 0.1498]$.
   - Degenerate models removed: $\hat{b}_L = 0.1332$, jackknife CI $[0.1077, 0.1586]$.
   - Cap-15 subset: $\hat{b}_L = 0.1459$, jackknife CI $[0.1176, 0.1742]$.
   - Omitting top-2 roots: $\hat{b}_L = 0.1600$, jackknife CI $[0.128, 0.191]$.
   - Developer account control: $\hat{b}_L = 0.129$, jackknife CI $[0.108, 0.151]$.
   - Omitting same-developer pairs: $\hat{b}_L = 0.123$, jackknife CI $[0.105, 0.141]$.
   - MMLU-Redux verified sensitivity: $\hat{b}_L = 0.1350$, jackknife CI $[0.1099, 0.1600]$ (erroneous items removed); $\hat{b}_L = 0.1338$, jackknife CI $[0.1070, 0.1605]$ (clean items only).

---

## 4. Manuscript Integration & Submission Artifacts

1. **LaTeX Source Synchronization:**
   - Both `paper/src/ieee_access_manuscript.tex` and `master/src/master_manuscript.tex` compile cleanly without errors or undefined citations/references.
   - Page count: `ieee_access_manuscript.pdf` compiles to **18 pages** (satisfying the $\le 20$ page IEEE Access constraint).
   - Supplement: `supplementary_material.pdf` compiles to **16 pages**.
2. **Submission Package:**
   - Rebuilt via `scripts/build_submission_folder.py` into `submission/ieee_access/`.
   - Standalone source compilation independently verified (`exit 0`).
   - All checksums verified and documented in `submission/ieee_access/checks/SHA256SUMS.txt`.
   - Complete verification record written to `submission/ieee_access/checks/verification_log.txt`.
