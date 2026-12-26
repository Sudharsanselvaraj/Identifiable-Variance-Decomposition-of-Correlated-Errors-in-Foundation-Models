# Round-5 integration (Option D), 26 October 2026

Backup before the edit: `audit/2026-10-26_full-manuscript-repair/backup_before_round5/` (sources, built PDFs, replaced figure PDFs, previous `submission/ieee_access`).

## Layout
- Main text (6 figures): Fig. 1 RD_N (reconstruction), Fig. 2 RD_O, Fig. 3 RD_J, Fig. 4 RD_L, Fig. 5 RD_M, Fig. 6 RD_R. Numbers are assigned by LaTeX; these were Figs. 1, 2, 3, 5, 7 and 8 of the eleven-figure plan.
- Supplement: RD_P (worked example, start of S4), RD_Q (specification landscape, S4), RD_S (dose-response, S6), RD_T (influence, S6), RD_K (heterogeneity, S6).
- Figures taller than 7.6 in (RD_N, RD_O, RD_J, RD_L, RD_M) are capped with `height=7.6in,keepaspectratio` so each figure and its caption fit one page above the footer; the shrink is at most 9%.

## Text changes
Captions of all eleven figures were rewritten from the figure scripts. Panel references were updated: composition b -> a (accuracy by month), c -> b (root-by-month) and pipeline c (same-root pairs by gap); agreement landscape paragraph rewritten for the new panels; gap d; timing e; inference c; the schematic and heterogeneity references now point to Supplementary Sections S4 and S6. Supplement captions cite Eqs. (1) and (2) of the main paper as text.

## Results
- Manuscript 20 pages, supplement 31 pages (was 29); no undefined references or citations in either build; submission package and `submission/ieee_access` rebuilt, standalone compile OK, PDF text identical to the repository PDF; abstract 245 words, 7 keywords, 6 biographies (two lack degrees: author input).
- 46 figure tests pass.

## Not done or not verified
- Labels in the dense figures are 4 to 5 pt at native size; legibility at print size was checked on page renders only.
- The Type 3 fonts reported in the supplement (2) were present before this change.
- Nothing is committed or pushed.
