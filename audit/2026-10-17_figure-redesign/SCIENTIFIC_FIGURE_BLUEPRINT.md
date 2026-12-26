# Scientific Figure Blueprint: Advanced Visual Redesign for IEEE Access

**Manuscript:** *Lineage and Release Timing in Correlated Errors of Open-Weight Language Models: A Pair-Level Study*  
**Target Venue:** IEEE Access  
**Date:** October 2026  
**Status:** Approved Architecture Blueprint  

---

## 1. Architectural Strategy & Design Principles

The objective of this comprehensive redesign is to elevate the manuscript's visual presentation to the standard of premier empirical machine learning and AI systems research articles (e.g., *NeurIPS, ICML, Nature Machine Intelligence*).

### Core Critique Addressed
The previous figure system over-relied on repetitive horizontal point-and-whisker / forest plots across Figures 6–11, compressed heterogeneous data into illegible two-column subplots, and lacked the visual diversity seen in top empirical literature.

### Mandatory Visual Hierarchy
1. **Diverse, Purpose-Built Visual Grammars:**
   - **Architectural Flowcharts** for pipeline attrition and identification design (Fig. 1).
   - **Longitudinal Capability Frontiers & Sparse Heatmaps** for population demographics (Fig. 2).
   - **High-Density Block-Diagonal Matrix Heatmaps** for global error agreement (Fig. 3).
   - **Conceptual Identification Diagrams** for the operational outcome and contrast lanes (Fig. 4).
   - **Stratified Distribution Matrices (Split Half-Violins)** for raw bivariate patterns (Fig. 5).
   - **Specification Indicator Matrix & Forest Plot** for the flagship 18-model robustness landscape (Fig. 6).
   - **Continuous Response Curves & Small-Multiples Coefficient Matrix** for release timing (Fig. 7).
   - **Pareto / Lorenz Concentration Curves & Precision Diagnostics** for dyadic dependence (Fig. 8).
   - **Genealogical Dose-Response Curves** with confidence bands for tree distance decay (Fig. 9).
   - **Ranked Influence Scatter Plots** with benchmark envelopes for leave-one-out sensitivity (Fig. 10).
   - **Disciplinary Domain Swarm & Stratification Panels** for multi-level heterogeneity (Fig. 11).

2. **IEEE Access Publication Standards:**
   - Pure white background, restrained color palettes (colorblind-accessible `mako`, `viridis`, and curated slate/teal tones).
   - Crisp vector PDFs (`paper/figures/*.pdf`).
   - Publication-grade typography: 8–9 pt labels at 100% printed scale, no overlapping annotations, generous vertical headroom, and self-contained captions.
   - Strict page budget: manuscript maintains $\le 20$ pages (target 18 pages).

---

## 2. Complete 11-Figure Scientific Blueprint

| Fig. # | Research Question | Primary Scientific Finding | Input Data & Source Files | Previous Visual Limitation | Proposed New Visual Grammar | Statistical Calculations | Placement & Target Size | Main vs. Supp. | Verification Status |
|:---:|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| **Fig. 1** | How does the study identify lineage from raw leaderboard evaluations? | 8-stage attrition pipeline filters 6,896 models down to 590 primary (174k pairs) and 928 expanded models (430k pairs). | `model_flow.csv`, `sample_exclusions.csv`, `per_model.csv`, `denominators.csv` | Inverted narrative; small text in boxes. | **Tiered Dataflow Architecture:** Dual-track primary/expanded lanes with database cylinders, stage numbers, sample counts, and pre-specified vs post-hoc keys. | Exact sample counts and exclusion taxonomy. | Sec. I (Intro), Full-Width (`figure*`, $7.1 \times 2.4$ in) | Main | **Verified** |
| **Fig. 2** | What is the capability and temporal lineage structure of open LLMs? | Open LLMs span 0.25–0.85 accuracy; progress is driven by base releases; lineage is clustered in 10 major families over 27 months. | `per_model.csv`, `roster_v1_primary.csv`, `roster_v1_expanded.csv` | Competing label density; overlapping checkpoint text; cluttered table. | **3-Panel Ecosystem Overview:** (a) Capability PDF/CDF with 0.25 and 0.30 cutoffs; (b) Longitudinal scatter with rolling quantile envelope and 6 base callouts; (c) $11 \times 27$ month sparse lineage matrix with marginal totals. | Kernel density, rolling percentiles (25/50/75), monthly family counts. | Sec. III-A, Full-Width (`figure*`, $7.1 \times 4.0$ in) | Main | **Verified** |
| **Fig. 3** | Is error agreement globally clustered along declared lineage lines? | Same-root pairs show dark block-diagonal clustering ($0.468$ mean) vs different-root pairs ($0.354$ mean), giving a $+11.4$ pp raw contrast. | `prepared("primary")` from `run_exp04_final.py` (173,755 pairs) | Squeezed heatmaps; marginal panel too narrow; illegible block details. | **Signature Analytical Heatmap:** (a) Global $590 \times 590$ accuracy-sorted matrix; (b) Zoomed $140 \times 140$ root-grouped matrix with bounding boxes; (c) Aligned dual-KDE marginal contrast with shared horizontal colorbar. | Pairwise conditional agreement matrix, Gaussian KDEs, group means. | Sec. III-C, Full-Width (`figure*`, $7.1 \times 3.8$ in) | Main | **Verified** |
| **Fig. 4** | How is conditional distractor agreement mathematically defined? | Estimand isolates distractor concordance ($a_{ij}$) from joint co-failure ($c_{ij}$), conditioning on mutual error ($1/3$ null baseline). | Formal mathematical definitions matching manuscript Section II | Over-decorated; unclear distinction between outcome and confounder. | **Conceptual Identification Diagram:** Horizontal timeline lanes showing same-root vs contemporaneous contrast, paired with formal 2-column mathematical decomposition cards. | Mathematical formula cards and toy 4-choice probability trees. | Sec. II, Single-Column (`figure`, $3.5 \times 3.2$ in) | Main | **Verified (Conceptual)** |
| **Fig. 5** | Does raw agreement decay across release-month gaps? | Unadjusted lineage contrast ($\Delta$) remains stable ($+11.2$ to $+12.2$ pp) across all release horizons, while different-root pairs stay near 0.333. | `prepared("primary")`, `pair_gate.month_index` (173,755 pairs) | Basic violins followed by cramped bar chart. | **Stratified Bivariate Distribution Matrix:** Coordinated half-violins with median/IQR dots across 5 gap bins, with an aligned lower panel showing raw contrast bars ($\Delta$) and annotated pair counts. | Binned descriptive distributions, medians, IQRs, $\Delta$ contrast. | Sec. IV, Single-Column (`figure`, $3.5 \times 4.5$ in) | Main | **Verified** |
| **Fig. 6** | Does the primary lineage effect survive flexible controls and audits? | Lineage effect is robust across 18 specifications ($+11.9$ to $+16.0$ pp; primary: $+13.3$ pp $[10.8, 15.8]$), excluding zero in all tests. | `prereg_12.csv`, `R7.csv`, `R12.csv`, `extra_checks.csv`, `revision2.csv` | Repetitive horizontal whiskers without structural grouping. | **Flagship Specification Matrix & Forest Display:** Left-hand indicator grid showing active modeling choices (Sample, Accuracy form, Controls) paired with precision forest markers, benchmark band, and aligned data table. | Delete-one-root jackknife 95% CIs across 18 econometric models. | Sec. V, Full-Width (`figure*`, $7.1 \times 4.6$ in) | Main | **Verified** |
| **Fig. 7** | Does release timing explain error agreement, and is it separable? | Timing associations are small ($-0.13$ to $-0.26$ pp/mo) and vanish once lineage is controlled. Joint model preserves $b_L = +13.3$ pp. | `prereg_12.csv`, `revision2.csv`, `R7.csv`, `raw_vs_adjusted.csv` | Repetitive forest stack mimicking Fig. 6. | **Small-Multiples Timing Response & Joint Matrix:** (a) Continuous timing decay response curves comparing unadjusted vs adjusted agreement; (b) $3 \times 3$ coefficient matrix across timing measures and samples. | Linear dyadic regression slopes, confidence bands, joint collinear refits. | Sec. V-B, Single-Column (`figure`, $3.5 \times 4.6$ in) | Main | **Verified** |
| **Fig. 8** | How does dyadic clustering affect statistical inference? | Clustering widens CIs ($[10.8, 15.8]$ vs $[11.8, 14.8]$); concentration is extreme: top 2 roots account for $45.6\%$ and top 10 for $78.4\%$ of pairs. | `inference_audit.csv`, `R10.csv`, `delete_one_root.csv` | Squeezed intervals over an unannotated curve. | **Inference Precision & Concentration Diagnostic:** (a) Common-scale $[9, 21]$ pp interval comparison with annotated widths ($\Delta_{\text{CI}}$); (b) Pareto/Lorenz concentration curve showing extreme Gini inequality of same-root pairs. | Model dyadic, root dyadic, bootstrap, and jackknife SEs; Lorenz cumulative shares. | Sec. V-C, Single-Column (`figure`, $3.5 \times 4.4$ in) | Main | **Verified** |
| **Fig. 9** | Does error correlation decay monotonically with tree distance? | Monotonic genealogical gradient: $d=1$ ($+15.2$ pp), $d=2$ ($+13.5$ pp), $d \ge 3$ ($+8.2$ pp). Preserved within-root ($+5.5$ and $+2.3$ pp). | `revision2.csv`, `R8.csv` | Tight vertical headroom; repetitive point-whiskers. | **Genealogical Dose-Response & Decay Curves:** (a) Monotonic distance decay curve with shaded 95% confidence envelope; (b) Relation class taxonomy; (c) Within-root contrast isolating descent mechanisms. | Tree distance regressions, within-root contrasts, 95% CIs. | Sec. VI, Single-Column (`figure`, $3.5 \times 4.5$ in) | Main | **Verified** |
| **Fig. 10** | Is the result driven by a single dominant root or dataset error? | 351 leave-one-root-out refits strictly bounded $[13.1, 14.4]$ pp. Stable under omit-top-2 ($+16.0$), uploader controls ($+12.9$), and MMLU-Redux clean ($+13.5$). | `delete_one_root.csv`, `heterogeneity.csv`, `extra_checks.csv`, `R12.csv` | Spurious line connecting 351 unordered points. | **Ranked Influence Scatter & Stress Test Landscape:** (a) Ranked scatter of 351 refits against shaded benchmark band $[10.8, 15.8]$ with extreme callouts; (b) Substantive sensitivity panel with clean item sets. | 351 leave-one-root-out refits, MMLU-Redux sensitivity audits. | Sec. VI-B, Single-Column (`figure`, $3.5 \times 4.5$ in) | Main | **Verified** |
| **Fig. 11** | How does the effect vary across roots, capability, and disciplines? | Universal across roots ($+10.5$ to $+17.8$ pp) and capability quartiles ($+10.1$ to $+14.4$); all 57 MMLU subjects positive (median $+12.2$ pp). | `heterogeneity.csv`, `per_subject.csv` (57 subjects) | Illegible 57-subject label smudge in narrow column. | **Hierarchical Heterogeneity Matrix & Domain Strip Plot:** (a) Major root estimates; (b) Capability quartiles; (c) Swarm/strip plot of 57 subjects grouped into 4 broad disciplines (STEM, Social Sciences, Other, Humanities) with box/violin summaries and extreme callouts. | Subgroup dyadic regressions, disciplinary distributions, IQRs, medians. | Sec. VII, Full-Width (`figure*`, $7.1 \times 3.8$ in) | Main | **Verified** |

---

## 3. Supplementary Figures & Quarantine Architecture

All secondary diagnostics and audit records remain cleanly partitioned in `paper/src/supplement.tex`:
- **Figure S1 (`precision_scaling.pdf`):** Precision scaling curves and worst-case Monte Carlo RMSE across staggered designs ($N=8$ to $N=72$), explaining why per-model variance decomposition was mathematically unviable and motivated the pair-level design.
- **Section S7 (RunPod Audit):** Tables S-runpodplan, S-runpodenv, S-runpod, and S-runpodmain, transparently documenting the earlier incomplete GPU run as an execution environment audit without compromising the empirical integrity of the main manuscript.
