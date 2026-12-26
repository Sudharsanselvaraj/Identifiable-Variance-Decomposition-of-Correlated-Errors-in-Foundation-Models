# Layout optimisation report (27 Oct 2026)

> **Note (27 Oct 2026, release boundary):** the files named below that contained the manuscript text (full copies of the source, per-page text of the manuscript, rewritten paragraphs, and sentence excerpts) were removed from this repository because the manuscript is not part of it while the release scope is under review. They exist in the authors' local working copy and in earlier git history. The counts and conclusions in this record are unchanged.
Removed: `baseline/` (copy of the manuscript source and PDF at the baseline layout). `audit_floats.py` and the two float-audit CSVs remain.

Baseline: `baseline/ieee_access_manuscript.baseline.{tex,pdf}` (20 pages). Nothing committed or pushed. No figure, caption, result, reference or text was changed; the only source change is two `\includegraphics` widths.

## 1. Page counts
Baseline 20 pages. Final 20 pages (`make -C paper pdf`; submission build passes; 0 undefined citations/references; Overfull/Underfull log counts unchanged at 43/59; 63 tests pass).

## 2. Where the page budget goes (audit result, from the rendered PDF)
- **No avoidable whitespace.** Measured on all 20 rendered pages: trailing blank space at the bottom of a column is at most 4% of the body height, and the largest internal gap is at most 7% (page 1, around the title block). There are no float-only pages, no stranded captions and no large gaps, so float placement is not the cause of the length.
- **The page budget is spent on figure area, and the current widths are already the compromise.** Of the 25 figure floats, 12 are single-column panels drawn at 3.37 in (6.5 pt minimum text) but placed at 0.70-0.80 of the column (2.3-2.7 in), and 11 double-column panels are drawn at 7.02 in (6.5 pt) but placed at 0.60-0.75 of the text width (4.2-5.2 in). Their minimum placed text is **3.9-4.8 pt**.
- **Legibility and the 20-page target conflict.** Compiled variants in a scratch copy (source untouched):

| Variant | Pages | Min text |
|---|---|---|
| Baseline | 20 | 3.9-4.8 pt |
| All single-column panels to 0.75 / 0.78 / 0.80 / 0.85 of column | 21 / 21 / 21 / 21 | up to 5.6 pt |
| All single-column panels to full column | 21 | 6.5 pt |
| All double-column panels to 0.75 / 0.78 / 0.80 / 0.85 of text width | 21 / 21 / 21 / 21 | up to 5.7 pt |
| All double-column panels to full width | 22 | 6.5 pt |
| Both to full size | 23 | 6.5 pt |

- A greedy search (raise each panel by 0.05, keep it only if the paper stays at 20 pages and compiles) accepted exactly two changes: Figs. 6g and 6e, 0.75 to 0.80 of the column. Every other panel failed at the next step (21 pages).

## 3. Classification (Phase 2)
No panel can move from double to single column: the 11 double-column panels are 7.02 in designs, and at 3.37 in their text would be 3.1 pt. Panels already in one column (2c, 3c, 3d, 4a, 4b, 5a, 5b, 5c, 6b, 6d, 6e, 6g) stay single-column. Fig. 1 (pipeline) stays full width as the original diagram.

## 4. Float table (final)
| Float | Env | Baseline width | Final width | Page | Notes |
|---|---|---|---|---|---|
| FIGURE 1 | figure* | full text width | same | (unchanged) | original pipeline diagram kept as is |
| TABLE I | figure* | full text width | same | (unchanged) | original pipeline diagram kept as is |
| TABLE II | figure* | full text width | same | (unchanged) | original pipeline diagram kept as is |
| FIGURE 2a | figure* | 0.70\textwidth (4.87 in) | 0.70\textwidth (4.87 in x 2.57 in) | 5 (was 5) | min text 4.5 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| FIGURE 2b | figure* | 0.70\textwidth (4.87 in) | 0.70\textwidth (4.87 in x 3.4 in) | 6 (was 6) | min text 4.5 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| FIGURE 2c | figure | 0.70\columnwidth (2.34 in) | 0.70\columnwidth (2.34 in x 1.95 in) | 6 (was 6) | min text 4.5 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 3a | figure* | 0.70\textwidth (4.87 in) | 0.70\textwidth (4.87 in x 3.68 in) | 7 (was 7) | min text 4.5 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| FIGURE 3b | figure* | 0.70\textwidth (4.87 in) | 0.70\textwidth (4.87 in x 2.57 in) | 7 (was 7) | min text 4.5 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| FIGURE 3c | figure | 0.70\columnwidth (2.34 in) | 0.70\columnwidth (2.34 in x 2.36 in) | 8 (was 8) | min text 4.5 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 3d | figure | 0.70\columnwidth (2.34 in) | 0.70\columnwidth (2.34 in x 2.43 in) | 8 (was 8) | min text 4.5 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 3e | figure* | 0.60\textwidth (4.18 in) | 0.60\textwidth (4.18 in x 2.5 in) | 9 (was 9) | min text 3.9 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| TABLE III | figure* | full text width | same | (unchanged) | original pipeline diagram kept as is |
| FIGURE 4a | figure | 0.70\columnwidth (2.34 in) | 0.70\columnwidth (2.34 in x 2.08 in) | 10 (was 10) | min text 4.5 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 4b | figure | 0.70\columnwidth (2.34 in) | 0.70\columnwidth (2.34 in x 2.08 in) | 11 (was 11) | min text 4.5 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 4c | figure* | 0.70\textwidth (4.87 in) | 0.70\textwidth (4.87 in x 1.95 in) | 12 (was 12) | min text 4.5 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| FIGURE 4d | figure* | 0.75\textwidth (5.22 in) | 0.75\textwidth (5.22 in x 2.98 in) | 12 (was 12) | min text 4.8 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| FIGURE 6a | figure* | 0.75\textwidth (5.22 in) | 0.75\textwidth (5.22 in x 3.24 in) | 13 (was 13) | min text 4.8 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| TABLE IV | figure* | full text width | same | (unchanged) | original pipeline diagram kept as is |
| FIGURE 5a | figure | 0.70\columnwidth (2.34 in) | 0.70\columnwidth (2.34 in x 3.06 in) | 14 (was 14) | min text 4.5 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 5b | figure | 0.75\columnwidth (2.51 in) | 0.75\columnwidth (2.51 in x 2.01 in) | 14 (was 14) | min text 4.8 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 5c | figure | 0.70\columnwidth (2.34 in) | 0.70\columnwidth (2.34 in x 1.95 in) | 14 (was 14) | min text 4.5 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 5d | figure* | 0.73\textwidth (5.08 in) | 0.73\textwidth (5.08 in x 2.25 in) | 15 (was 15) | min text 4.7 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| FIGURE 5e | figure* | 0.73\textwidth (5.08 in) | 0.73\textwidth (5.08 in x 1.96 in) | 15 (was 15) | min text 4.7 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| FIGURE 6f | figure* | 0.73\textwidth (5.08 in) | 0.73\textwidth (5.08 in x 1.88 in) | 16 (was 16) | min text 4.7 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| FIGURE 6g | figure | 0.75\columnwidth (2.51 in) | 0.80\columnwidth (2.68 in x 2.38 in) | 17 (was 17) | min text 5.2 pt; A single column; raised 0.75 to 0.80 column width: the only change that still compiled to 20 pages |
| FIGURE 6e | figure | 0.75\columnwidth (2.51 in) | 0.80\columnwidth (2.68 in x 2.7 in) | 17 (was 17) | min text 5.2 pt; A single column; raised 0.75 to 0.80 column width: the only change that still compiled to 20 pages |
| TABLE V | figure* | full text width | same | (unchanged) | original pipeline diagram kept as is |
| FIGURE 6d | figure | 0.75\columnwidth (2.51 in) | 0.75\columnwidth (2.51 in x 2.38 in) | 17 (was 17) | min text 4.8 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 6b | figure | 0.75\columnwidth (2.51 in) | 0.75\columnwidth (2.51 in x 2.16 in) | 17 (was 17) | min text 4.8 pt; A single column; drawn for one column (3.37 in); full column would give 6.5 pt but costs +1 page |
| FIGURE 6c | figure* | 0.75\textwidth (5.22 in) | 0.75\textwidth (5.22 in x 1.94 in) | 18 (was 18) | min text 4.8 pt; B double column; drawn for 7.02 in; wider placement costs +1 or more pages |
| TABLE I | table* | unchanged | unchanged | 4 | table; caption 207 words |
| TABLE II | table* | unchanged | unchanged | 5 | table; caption 37 words |
| TABLE III | table | unchanged | unchanged | 10 | table; caption 256 words |
| TABLE IV | table* | unchanged | unchanged | 13 | table; caption 75 words |
| TABLE V | table* | unchanged | unchanged | 16 | table; caption 79 words |

## 5. Placement and caption changes
None. No float options, barriers or page breaks were added; no caption was edited.

## 6. Confirmations
- All 25 figure floats and 5 tables are present (same `\includegraphics` and `\caption` counts as the baseline; per-float audit in `baseline_float_audit.csv` and `final_float_audit.csv`).
- Bibliography: 45 entries, all cited, first-citation order passes; no undefined citations or references.
- Source diff against the baseline: 4 changed lines (the two widths, in the two copies counted by `diff`).

## 7. Remaining issues for human decision
- Figure text is 3.9-4.8 pt at current widths (6.5 pt at the drawn size). Reaching 6 pt or more everywhere needs 22-23 pages, or fewer or merged panels (not done: the brief forbids deleting panels), or a shorter text.
- The paper is exactly 20 pages; IEEE Access recommends under 20, so submitting at 19 pages would also need cuts.
- Minimum placed text is unchanged elsewhere, so the earlier legibility concern stands.
