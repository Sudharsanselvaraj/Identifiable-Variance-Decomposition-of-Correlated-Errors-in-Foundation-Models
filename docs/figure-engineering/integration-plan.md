# Plan: integrating RD-A to RD-E into the manuscript (proposal; nothing edited yet)

RD-A to RD-E are approved as designs. Page-count trials were built in a scratch copy of `paper/` (figure files swapped, captions unchanged, `pdflatex` twice). Baseline: 20 pages, last page 82 words.

| Option | Figures swapped in | Moved to supplement | Pages | Last page |
|---|---|---|---:|---|
| 0 current | none | none | 20 | 82 words |
| 1 | A, B, C, D, E | none | **21** | 15 words |
| 2 (recommended) | A, B, C, D, E | Fig. 6 (FE7 spec. curve), Fig. 10 (FE8 influence) | 20 | 15 words |
| 3 | A, B, D, E | Fig. 10 (FE8) | 20 | 495 words |
| 4 | A, B, D, E | Fig. 6 (FE7) | 20 | 82 words |
| 5 | A, B, C, D, E | Fig. 6 (FE7) | 20 | 395 words |

Measured height cost (two-column width, inches): RD-C +2.4 over Fig. 3, RD-B +2.5 over Fig. 7, RD-D +0.9 over Fig. 5, RD-E +1.7 (was single column, becomes full width), RD-A about 0. FE7 frees about 4.9 in and FE8 about 2.5 in.

## Recommendation

Option 5 or 2, depending on how much margin you want.
- **Option 5** (all five redesigns; move only the specification curve, Fig. 6, to the supplement): 20 pages with 395 words on the last page, so it has about a third of a page of slack. The 52-specification list is already summarised by Table V and Fig. 7 (RD-B b), and the supplement already holds the detailed robustness tables.
- **Option 2** also moves Fig. 10 (leave-one-root-out and data checks): 20 pages but only 15 words on the last page, i.e. no slack; any caption growth would give 21 pages. I do not recommend it unless you want Fig. 10 in the supplement anyway.
- Option 3/4 skip RD-C (agreement landscape) if you prefer to keep Fig. 3 as it is.

Why Fig. 6 and not Fig. 10 or others: the specification curve answers the same question as Table V plus RD-B panel (b), and all of its numbers stay available in the supplement; Fig. 10b's checks (uploader, MMLU-Redux, omit two roots) have no other figure.

## Figure by figure (Option 5)

| Manuscript figure | Becomes | Caption changes needed | Text changes needed |
|---|---|---|---|
| Fig. 3 `fig:agreement` | RD-C | new caption: matrix sorted by accuracy with root track, block means, within-vs-outside per root with jackknife-over-models intervals, ECDFs; state unadjusted and pairs not independent | the paragraph before the figure (V-A) should quote the per-root excess (+20 to +43 points) |
| Fig. 5 `fig:gap` | RD-D | caption: tertile definition (cuts 0.79 and 0.97), per-cell counts, masking below 20 pairs, post hoc | add two sentences: gap profile flat in the two lower tertiles, falls only in the top one; same-root excess 17-30 points per supported cell |
| Fig. 7 `fig:timing` | RD-B | caption: support maps with reference box, seven specifications, leave-one-root-out change, bootstrap (999 draws, seed) | the RQ2 paragraph already quotes the specification numbers; add the leave-one-out ranges (primary 0.29 to 0.51; S2 -1.86 to -1.06) and bootstrap intervals (primary -0.30 to +1.38; S2 -3.07 to +0.35) |
| Fig. 9 `fig:dose` | RD-E | caption: panels a-d, per-root points without intervals and why | one sentence on composition (two roots supply 950 of 1,112 distance-3+ pairs) and the within-root result (positive in 5 of 5 roots for distance 1; not monotone at distance 2) |
| Fig. 11 `fig:heterogeneity` | RD-A | caption: root group x subject matrix, masking, open circles = CI includes zero, model-level SEs known to be narrow | one sentence: 39 of 444 shown cells include zero; the effect is larger for the 56 pooled smaller roots (median cell 21.8) than for the two largest (about 11) |
| Fig. 6 `fig:forest` | moved to supplement (S4) as FE7 | caption kept | replace two text references (`fig:forest`) by a Table V / supplement pointer |

Also required: the data-availability line and checklist stay unchanged; `scripts/build_submission_folder.py` will pick up the new PDFs because it copies everything in the package; the new figures need to be copied from `results/figures/redesign_v3/` to `paper/figures/` and listed in `make_submission_package.py` if it names figures explicitly (to be checked, not assumed).

## Checks before and after editing

1. Back up `ieee_access_manuscript.tex` and `supplement.tex` (same location as before).
2. Rebuild in a scratch directory, confirm page count, undefined references, overfull boxes.
3. Every number added to the text is copied from `results/figures/redesign_v3/data/` or the committed result files and checked by a test.
4. Rebuild the submission folder with the existing script and verify the source zip compiles from a clean directory.
5. Run `analysis/figures` tests, the 81 project tests, and the workflow tests.

## Decisions needed from you

1. Option 5 (recommended), Option 2, or Option 3/4?
2. Should Fig. 10 stay in the main text (Option 5) or also move (Option 2)?
3. Fig. 1 still has no generator; it stays as is unless you tell me which tool made it.
