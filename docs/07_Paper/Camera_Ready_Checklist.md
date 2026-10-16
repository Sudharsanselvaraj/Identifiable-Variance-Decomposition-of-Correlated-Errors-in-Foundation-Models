> **Terminology note:** "pre-registered" in this document means a dated, version-controlled plan in this repository, **not** external registration. The manuscript says "pre-specified". See [`docs/TERMINOLOGY_NOTE.md`](../TERMINOLOGY_NOTE.md).

> **Superseded: earlier study (notice added 2026-10-10).** This document belongs to the earlier per-model variance-decomposition study. That study's item-level predictions were invalid (the extraction code read only option A's log-likelihood) and its findings are withdrawn or corrected (Supplementary Section S2 of the current manuscript). It is kept as research history and is not evidence for the current pair-level study: see [RESEARCH_STATUS.md](../../RESEARCH_STATUS.md).

# Camera-Ready Checklist — manuscript.tex

Fill-in items that remain in `docs/07_Paper/manuscript.tex`. Nothing is ever
invented; each item is a marked placeholder (`% TODO`) until filled from a real
source. Checked items are done.

- [x] **Authors** — S. Kanaga Suba Raja (corresponding, kanagass@srmist.edu.in) and
      Sudharsan S (ss0856@srmist.edu.in); both Dept. of CSE, SRM Institute of Science
      and Technology, Tiruchirappalli, Tamil Nadu 621105, India.
- [x] **Bibliography** — all entries match `docs/01_Literature/Literature_Map.md` and
      arXiv records (verified 2026-08-05). No fabricated references.
- [x] **Figures** — all five figure slots in `manuscript.tex` reference
      `figs/fig_placeholder.png`; final author-submitted artwork is added later.
      Template `fig1.png` never used.
- [x] **Abstract / conclusion / §VI status** — honest-methods framing applied.
- [ ] **History dates** — `\history{...}` placeholders (Date of publication / current
      version) set at submission.
- [ ] **DOI** — `\doi{10.1109/ACCESS...}` placeholder; assigned by IEEE at submission.
- [ ] **Funding statement** — `\tfootnote{This work was supported in part by ...}`
      left as a marked placeholder until a real funding/acknowledgment source exists.
- [ ] **Biographies** — names filled; degree/interest text is a marked placeholder.
      Do not invent degrees or research interests.
- [ ] **Acknowledgment** — currently a marked placeholder.
- [ ] **Pending figures** — replace `figs/fig_placeholder.png` (per figure slot) with
      the final author artwork; un-mark the pending captions ONLY after the
      pre-registered measurement pass completes for the eval-dependent figures.
- [ ] **Pending results** — fill the §VI.D `(TBD)` entries from the eval pass; remove
      the "No empirical claim is made" status callout only when real results exist.
- [ ] **Recompile + verify** — two pdflatex passes, 0 errors, all refs/cites resolve.
- [ ] **Venue norms** — re-verify CFP-specific format rules at submission time
      (operating rule 1); never assert from memory.
