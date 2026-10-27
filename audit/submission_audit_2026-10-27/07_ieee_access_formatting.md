# 07 IEEE Access formatting and compliance

## Official requirements checked (source and date)
Source: IEEE Access "Submission Guidelines for Authors", <https://ieeeaccess.ieee.org/authors/submission-guidelines/>, fetched 27 Oct 2026 (the page shows only "Copyright 2026", no revision date). Recorded as stated there:
- Page limit: none; the page "strongly recommends" keeping the page count **under 20**; submissions over 20 pages undergo initial editorial review and may be returned as a draft; a special reason to exceed 20 pages requires a pre-submission inquiry to the Editor-in-Chief; supplementary material and appendices are excluded from the count.
- Keywords: minimum 3, maximum 10 (manuscript has 7).
- Files: source (LaTeX or Word) and PDF, each up to 40 MB (upload PDF 2.9 MB, source zip 4.4 MB).
- AI-generated text must be disclosed in the Acknowledgment and the AI system cited in the sections that contain it (done: Acknowledgment paragraph; "Drafted with AI assistance" lines with `\cite{claude2026}`).
- Article types: no "regular paper"; the closest is "Research Article".
- Not found on that page: abstract word limit, figure/table rules, data-availability and code policy (a separate Reproducibility page is linked and was not read). The 150-250-word abstract range found by web search came from third-party template text; treat as unverified.

## Compliance status
| Requirement | Status | Evidence |
|---|---|---|
| Template | class `ieeeaccess` (official 13 May 2026 template files byte-identical per the build log) | `scripts/build_submission_folder.py` log |
| Page count | **20 pages: at the recommendation threshold, not under 20** | `pdfinfo` |
| Keywords | 7 | build log |
| Abstract | 245 words (script count) | build log |
| AI disclosure | present, names three model versions | Acknowledgment |
| Biographies | 6 present; **two lack a degree** ("received the degree from SRM...") | PDF page 20 |
| Fonts | 86 fonts, all embedded; no Type 3 | `pdffonts` |
| Page size | 576 x 782.9 pt as set by the class | `pdfinfo` |
| Undefined references | 0 | log |
| License | no LICENSE file; checklist says "pending" | repository root |

## Layout observations (LaTeX log and pages)
- Overfull and underfull warnings: 43 Overfull `\hbox`, of which 41 are the textwidth (505.12 pt) boxes "while \output is active" produced by double-column floats in the output routine (present in earlier builds), 2 are 9.27 pt in the abstract paragraph (lines 144); 54 Underfull messages (mostly `\output` routine); one "Text page 15 contains only floats". A "Package caption Warning: Unknown document class (or package)" appears (the caption package with this class), and a `T1/lmtt` font-shape substitution.
- Pages: 20; single-column and double-column floats are mixed on pages 3-18; no page is blank; a page of floats only (page 15: Figs. 5d, 5e, 6f).
- Equations: 3 numbered; Eq. 2 is long and uses an aligned environment.
- Citation style: numeric, citation order; `scripts/check_bibliography_order.py` exists but was not re-run.
- Orphaned headings: not checked page by page in this pass (outstanding).
- Supplement: built 26 Oct, before the 27 Oct edits to the manuscript; cross-references from the main text to "Supplementary Section S1-S8" were not re-checked against a current build (D-09).

## Compliance verdict
Formatting is essentially compliant. Two submission-completeness items are open (author degrees for two co-authors, licence) and the page count sits exactly at the recommended maximum.
