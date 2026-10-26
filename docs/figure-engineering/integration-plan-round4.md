# Plan: integrating the round-4 figures (proposal; nothing edited)

Baseline for these trials = the committed manuscript with the updated RD-B (joint-model panel) in place: **20 pages, last page 761 words**. Trials were built in a scratch copy (figure files swapped, captions unchanged, `pdflatex` twice). Float layout is not monotonic in figure height, so page counts below are measured, not inferred.

| Swap in (F=Fig. 1, G=Fig. 2, H=Fig. 4, I=Fig. 8) | Moved to supplement | Pages | Last page |
|---|---|---:|---|
| none (updated RD-B only) | none | 20 | 761 words |
| F | none | 20 | 1,005 |
| G | none | 20 | 1,095 |
| I | none | 20 | 1,005 |
| H | none | 21 | 15 |
| F, I | none | 21 | 15 |
| G, I | none | 21 | 60 |
| F, G, I | none | 21 | 263 |
| F, G, H, I | none | 21 | 675 |
| F, G, I | Fig. 10 (FE8) | 20 | 1,070 (full) |
| F, G, H, I | Fig. 10 | 21 | 263 |
| F, G, H, I | Fig. 9 (RD-E) | 20 | 1,152 (full) |
| F, G, H, I | Fig. 10 and Fig. 9 | 20 | 642 |

Fig. 4 (H) is the costly one: the old Fig. 4 is single column and RD-H needs full width.

## Recommendation

**Option B: swap all four (F, G, H, I) and move Fig. 9 (RD-E) and Fig. 10 (FE8) to the supplement.** 20 pages with 642 words on the last page (the most slack of the combinations that keep all four). The two moved figures lose nothing: their numbers stay in the text and in the supplement, and Fig. 9's main message (parent-child pairs agree most, within and across roots) is carried by one sentence and Table V. Fig. 10b's uploader and MMLU-Redux checks are in Table V rows and in the text.
Alternatives:
- **Option A:** swap F, G, I only (keep the old Fig. 4 schematic), move Fig. 10: 20 pages but a full last page, so any caption growth breaks it.
- **Option C:** all four, move only Fig. 9: 20 pages, full last page.
- **Option D:** accept 21 pages (F, G, H, I, nothing moved): the IEEE Access page recommends under 20; 21 triggers an editorial length check, so I advise against it.

## Edits if Option B is approved
1. Back up both sources (same location as before); copy RD-F..RD-I and the updated RD-B PDFs to `paper/figures/`.
2. Fig. 1 `fig:pipeline` -> RD-F: caption lists the four stages, the three evidence lanes, states it is drawn from committed counts and that times are git commits, not an external registration; the intro sentence that describes Fig. 1 stays valid.
3. Fig. 2 `fig:composition` -> RD-G: new caption (panels a-c, Spearman 0.41 with CI, matrix pooling); update the sentence quoting accuracy by period to add the bootstrap interval.
4. Fig. 4 `fig:schematic` -> RD-H (full width): caption describes the worked example; text in IV-A unchanged.
5. Fig. 7 `fig:timing` -> updated RD-B: caption adds panel (e) and the joint estimates (+1.80 [+0.32, +3.27], -1.54 [-3.00, -0.08]); the RQ2 text already quotes them.
6. Fig. 8 `fig:inference` -> RD-I: caption for panels a-f; text references to panel b/c of the old figure (variance share) change to c/d.
7. Fig. 9 `fig:dose` and Fig. 10 `fig:influence` -> supplement S4/S6 (labels renamed, two main-text references each replaced by a supplement pointer).
8. Rebuild in scratch, check pages/undefined references; rebuild `make -C paper`, the package, and the submission folder; verify the source zip compiles from a clean directory; run all test suites.

## Decisions needed
1. Option B (recommended), A, C or D?
2. Fig. 1 is a reconstruction: are you content to state that in the caption, or do you want the original recovered first?
