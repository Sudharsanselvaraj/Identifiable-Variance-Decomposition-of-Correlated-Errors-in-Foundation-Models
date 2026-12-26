# Round 6: main-text figures redrawn in the author's reference style (26 Oct 2026)

Request: replace the figures in the manuscript with the style of the 20 reference images the author supplied (dense multi-panel journal figures), not the thin-line style of round 5.

## What changed visually (`analysis/figures/redesign/common6.py`)
Arial instead of STIX serif; boxed axes with dashed grids; bold lowercase panel letters with centred bold titles; saturated categorical palette (same root red, different root blue; pre-specified blue, exploratory orange, post hoc purple); filled bars with error bars instead of interval segments; density-coloured scatter (turbo) with colour key; annotated heatmaps with white cell borders and colour bars; split violins with inner box plots; median lines with interquartile bands on a light panel background; boxed statistics; rounded filled schematic boxes.

## Figures (scripts `rd6_*.py`, outputs `results/figures/redesign_v6/`, copied to `paper/figures/R6_*.pdf`)
| Manuscript | Script | Data and statistics | Content change vs round 5 |
|---|---|---|---|
| Fig. 1 | `scripts/make_exp04_figures.py::fig_dataflow` (`paper/figures/fig_pipeline.pdf`) | counts from `model_flow.csv`, `per_model.csv`, `denominators.csv`, `prereg_12.csv` | **author's choice (26 Oct, later the same day):** the original pipeline diagram restored instead of R6_study_design; regenerating it in a fresh process is byte-identical to the committed file. The round-5 note that this generator was "never found" was wrong. `R6_study_design.pdf` is kept in `paper/figures/` but not used. |
| Fig. 2 | `rd6_composition.py` | as RD_O (Spearman 0.41, CI 0.34-0.48, seed 20261026) | hexbin replaced by one density-coloured point per model (month jitter +-0.3, display only); KDE on marginals |
| Fig. 3 | `rd6_agreement.py` | as RD_J (`prepare()` reused; manifest summary equals RD_J) | (d) adds binned medians with IQR bands for both relations (bins of 0.1, >= 20 pairs) |
| Fig. 4 | `rd6_gap_patterns.py` | as RD_L | (e) ECDF wall replaced by median + IQR by gap bin per tertile (cells >= 20 pairs); caption now describes (e), which it previously omitted |
| Fig. 5 | `rd6_timing.py` | as RD_M | SMD as grouped bars; resampling as violins; joint model as bars with CIs |
| Fig. 6 | `rd6_inference.py` | as RD_R | interval ladder as grouped bars (estimate) with CI error bars |

All panels keep the round-5 pre-specified / post hoc status. New descriptive elements (Fig. 3d bands, Fig. 4e) are post hoc and described in the captions.

## Checks
- `python3 -m pytest analysis/figures -q`: 49 passed (after the Fig. 1 change; adds `test_fig1_pipeline_regenerates_byte_identical_and_counts_match`); earlier 48 passed (adds `test_round6_manifests_fonts_width_and_paper_copies`, `test_round6_values_match_round5_and_sources`).
- Native widths 6.87-7.08 in; no Type 3 fonts; every PNG inspected at full size; overlaps fixed.
- Manuscript rebuilt: 20 pages; with the pipeline diagram as Fig. 1, figures fall on pages 3, 6, 7, 11, 13, 15; LaTeX warnings identical in kind and count to the round-5 build. Submission folder rebuilt with `scripts/build_submission_folder.py` (standalone compile, PDF text identical).
- Backup of the round-5 sources, figures, PDFs and submission folder: `audit/2026-10-26_full-manuscript-repair/backup_before_round6/`.

## Not done
Supplementary figures (RD_K, RD_P, RD_Q, RD_S, RD_T and the older `fig_*`, `runpod_*`, `exp04_forest`, `precision_scaling` files) keep their previous style. Nothing committed.

## Split into one float per panel (author's request, 26 Oct 2026, later)
- Each `rd6_*.py` now has `prepare()`/`context()`, one `panel_x()` per panel and `export_panels()`; `draw()` composes the combined figure from the same functions and regenerates it byte-identically (checked for all five against the pre-split outputs). Combined copies kept in `paper/figures/combined/`.
- Standalone panels `paper/figures/fig2a.pdf` ... `fig6d.pdf` (+ 600-dpi PNG and LZW TIFF), drawn at the class's exact `\textwidth` (505.12 pt = 7.02 in) and `\columnwidth` (242.67 pt = 3.37 in), not the nominal 7.16/3.5 in, so they are placed at 100% and no text is below 6.5 pt (literal sizes x1.25, floor 6.5 pt; manifests in `results/figures/redesign_v6/panels/`). Fig. 6d is double width because its row labels and notes do not fit a column.
- Manuscript: 23 panel floats captioned "FIGURE 4d:" etc. (number fixed by `\panelfig`), old labels kept by `\numberlabel`, standalone captions (also in `paper/captions_split.md`), `\FloatBarrier` before each section, at most one double float per page and one float per column (`[!t]` removed from tables and Fig. 1).
- Result: 33 pages (was 20). Float-only pages 7-14 and 26-29, forced by the section barriers (without them: 26 pages, 3 float-only pages, but panels up to 12 pages from their citation and in other sections). Distance to first citation 1-9 pages; the 1-page target is infeasible with one double float per page (Fig. 4 has five double panels cited in one paragraph).
- Known issue left as instructed (no wording edits): the Simulation Check paragraph cites "Fig. 1c", which no longer exists since Fig. 1 became the single pipeline diagram.

## Pagination pass (26 Oct 2026, last)
Split layout was 33 pages. Removed the section `\FloatBarrier`s and the one-float-per-page limits (IEEEtran-style counters, `[!t]`/`[!tb]`), scaled the standalone panels in the manuscript only (double: 0.70-0.85 of `\textwidth`, single: 0.90-0.92 of `\columnwidth`; figure files and appearance unchanged): 23 pages. Smallest panel text is about 4.5-5 pt at placed size (tall panels 3a, 2b), so no further shrinking. Remaining: pages 12-14 hold Fig. 4 (five double-column panels, two per page); about 3 pages above the 20-page target.

## 21-page layout (27 Oct 2026)
Kept the per-panel order. Re-exported 4a, 4b, 4c, 6c at single-column width; shortened the exported heights of 2b, 3a, 3b, 4d, 4e, 5d, 6a, 6d, 2c, 4a-c, 5c, 5e, 5f, 6b (same drawing code; PNG/TIFF regenerated); panels placed at 0.80 of the column or text width; figure captions at IEEEtran's own 8 pt (`font=footnotesize`, was `small`). Result 21 pages, figures spread through the text, no float-only pages. Smallest panel text is about 5.2 pt at placed size; 20 pages would need about 4 pt, so it was not forced.

## 20-page layout (27 Oct 2026)
Per-panel order kept. About 410 words trimmed (no result, number, citation or conclusion removed: Introduction/Related Work/Discussion/Limitations wording, repeated sentences, config-file breakdown counts summarised, Llama-2 spot-check and simulation-design sentences shortened); panels placed at 0.75 of the column/text width (smallest text about 4.9 pt); `\EOD` moved into the last biography as the class requires, which removed an empty 21st page. Result: 20 pages.

## Fig. 3e redrawn as a network map (27 Oct 2026)
Author supplied a document/topic network figure as the target look. Panel 3e (`rd6_agreement.py::panel_e`) now draws the 140 models of the seven largest roots as grey nodes, each root as a yellow hub with green model-to-root edges, blue edges for all 1,812 within-root model pairs, and light-blue edges for the between-root pairs with a_ij >= 0.74 (top 2% of 7,918; 159 drawn). Hubs sit on an ellipse ordered by classical MDS of 1 - mean between-root a_ij; positions inside a root are a deterministic spiral and carry no meaning. All values come from the pair matrix (no typed numbers); the panel is double width and is placed at 0.60 of the text width, other panels at 0.72; 20 pages; ~4.6 pt smallest map text at placed size. Caption rewritten accordingly (also in `paper/captions_split.md`). The earlier block-mean-based map is replaced; its numbers (43-68 between-root means) are still in panel 3b.

## Fig. 4e redrawn as a multi-row grid (27 Oct 2026)
Author supplied a 3 x 4 grid of line-and-marker plots as the target. Panel 4e (`rd6_gap_patterns.py::panel_e`) is now a 3 x 4 grid: rows = accuracy-sum tertiles; columns = (i) P10/P25/P50/P75/P90 of a_ij by gap bin, different-root pairs; (ii) the same for same-root pairs; (iii) pairs per bin (log) with the same-root share on a right axis; (iv) same-root minus different-root median (points). Shared legend on top; cells with < 20 pairs not drawn. New descriptive content (percentiles other than the quartiles, pair counts, share) is post hoc and in the caption. Layout: 4e at 0.75 text width (4.6 in native height), other panels 0.70, Fig. 3e 0.60; about 90 more words of redundant prose trimmed (robustness intro, a repeated 13-point clause, a duplicate null sentence, "what would change" paragraph shortened). 20 pages; smallest placed panel text about 4.5 pt.
