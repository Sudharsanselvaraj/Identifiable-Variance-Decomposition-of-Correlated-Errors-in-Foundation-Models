# Prompt for Antigravity: advanced figures for the IEEE Access paper

Paste everything below the line into Antigravity, opened on this repository.

---

You are working in the repository `sudharsan2ndpaper` (paper: "Lineage and Release Timing in Correlated Errors of Open-Weight Language Models: A Pair-Level Study", IEEE Access). Your job is to add and upgrade result figures to a publication-grade, high-information-density standard, similar to multi-panel figures in Nature Communications / NeurIPS papers (lettered panels a-e, shared legends, annotated statistics, aligned axes, heatmaps with marginal plots, specification curves, ridgelines, dendrogram-clustered matrices).

## Hard rules (do not break)
1. **No invented numbers.** Every plotted value must be read from committed files under `results/` or `datasets/` (list below). No hard-coded results, no simulated data presented as real. If a figure needs data that does not exist, skip it and say so.
2. **Do not change any analysis, table, number or claim** in `paper/src/ieee_access_manuscript.tex` text. You may only (a) replace/add figure files and `\includegraphics`/caption lines for figures, and (b) add new figures to the supplement `paper/src/supplement.tex`. Captions must state only what the plotted data show; keep associations "conditional associations, not causal effects".
3. **Do not touch** `datasets/`, `results/`, `datasets/eval_samples/`, `results/phase2_empirical/`, `paper/tables/runpod_*`, or the `runpod_*` figures. The earlier RunPod per-model evaluation is withdrawn and must not appear in any new main-paper figure.
4. Do not commit or push. Stage nothing.
5. Existing scripts: `scripts/make_exp04_figures.py` (base figures) and `scripts/advanced_figure_redesign.py` (redesign, uncommitted). Put new figures in a **new** script `scripts/make_advanced_figures_v2.py`; reuse the palette and helpers from those scripts; do not rewrite them.

## Visual standard
- Vector PDF, `pdf.fonttype=42`, no creation timestamp (byte-stable reruns). Fonts: Times/STIX to match IEEE body; minimum 6.5 pt after scaling.
- Sizes: single column 3.5 in wide, full width 7.16 in; height <= 8.5 in. Check at 100% print size.
- Palette: restrained, colour-blind safe (existing steel blue `#6c8ebf`, salmon `#d8887f`, sage `#8fbc94`, grey ink `#333333`); sequential maps `viridis`/`mako`, diverging `RdBu_r`/`PuOr` centred on zero. Never rely on colour alone (add markers/hatching).
- Every panel: letter tag, axis labels with units, annotated key statistics (n, estimate, 95% CI), light grid, no chart junk, direct labels instead of legends where possible.
- Alt text-style caption: one bold title sentence, then what each panel shows, n, data source. Each caption must be readable stand-alone.

## Data you may use (all committed)
- Pair-level analysis inputs: `scripts/run_exp04_final.py::prepared("primary")` / `"expanded"` (pairs, agreement `a_ij`, lineage flag, month gap, accuracies). Needs validated answer files; see `docs/REPRODUCIBILITY_CHECKLIST.md`. If unavailable, use the CSVs below only.
- `results/exp04_final/` (`prereg_12.csv`, `extra_checks.csv`, `inference_audit.csv`, `model_flow.csv`, `sample_exclusions.csv`, `raw_vs_adjusted.csv`, `outcome_audit.csv`)
- `results/exp04_analysis/all_analyses.csv`, `exploratory_E1_E2.csv`
- `results/exp04_heterogeneity/` (`delete_one_root.csv`, `heterogeneity.csv`, `per_subject.csv`, `agreement_hist.csv`, `residual_hist.csv`)
- `results/exp04_revision2/revision2.csv`, `results/exp04_revision3/R7..R13.csv`, `results/exp04_item_null/item_null.csv`
- `results/exp04_rosters/`, `results/exp04_validation/per_model.csv`
- `results/pair_gate*/`, `results/precision_gate/summary.csv`

## Figures to build (in priority order)
1. **Specification curve (multiverse), main paper.** Top: shared-root coefficient with 95% CI for every analysis in `all_analyses.csv` + R-series (sorted by estimate), dashed zero and primary-estimate lines. Bottom: dot matrix showing which choices each specification uses (sample: primary/expanded; strict; S1 option control; S2 acc>=0.30; accuracy control form; inference method). Highlight the pre-specified primary. Second column: same for the same-month coefficient (which crosses zero).
2. **Clustered agreement map with annotations.** Hierarchically clustered (Ward, 1 - agreement) matrix of the 140 models from the 7 largest roots, with a dendrogram, side colour bars for root, upload quarter and accuracy, and a marginal bar chart of mean within-root vs between-root agreement per root.
3. **Ridgeline / raincloud of agreement by release gap x lineage status** (replaces simple violins in Fig. 5): ridges per gap bin for same-root and different-root pairs, with means, IQR, n per bin, and the 1/3 chance line; right panel: difference in means with jackknife CI per bin.
4. **Agreement surface vs accuracy.** 2-D hexbin (log colour) of `a_ij` against accuracy sum and accuracy difference with marginal densities, lineage pairs overlaid as contour; shows why accuracy controls matter.
5. **Subject x root heatmap.** From `per_subject.csv`: 57 MMLU subjects (grouped by STEM/humanities/social/other, category bar) x major roots, cell = same-root minus different-root agreement, with significance dots; top marginal bar and right marginal bar.
6. **Influence and inference panel.** Leave-one-root-out estimate (bubble size = same-root pairs) with the three interval types (dyadic, jackknife, cluster bootstrap) as stacked forest rows; cumulative-share-of-variance curve of influential roots.
7. **Sample-flow Sankey** from `model_flow.csv` / `sample_exclusions.csv` (6,896 -> 721 -> 613 -> 590 primary; 1,295 -> 967 -> 928 expanded), widths proportional to counts.
8. **Lineage-time tree.** Roots as horizontal lanes on a release-month axis, fine-tunes as points sized by accuracy, arcs coloured by pair agreement for the top roots.
Optional (supplement): Q-Q plot of jackknife vs bootstrap draws; permutation-null histogram with the observed estimate; item-level null panels from `item_null.csv`.

## Integration
- Output to `paper/figures/` with new names (`fig_v2_*.pdf`); keep old files.
- Update `\includegraphics` and captions in `paper/src/ieee_access_manuscript.tex` for figures that are *replaced*, or add new ones to `paper/src/supplement.tex` when the main paper is at its page budget (IEEE Access recommends < 20 pages; the manuscript is 18).
- Rebuild: `make -C paper` then `python3 scripts/make_master_manuscript.py && make -C master`.

## Verification (report back)
1. Every plotted number traced to a source file (write `audit/2026-10-17_figure-redesign/figure_v2_provenance.csv`: figure, panel, quantity, file, column).
2. No undefined references; page counts of main, supplement, master.
3. View every changed page at print size and list any overlap or illegible text.
4. Run `cd src && python3 -m pytest -q`.
5. List anything skipped for lack of data.
