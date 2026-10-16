# IEEE Access submission checklist

Sources read on 16 October 2026:
[Submission Guidelines for Authors](https://ieeeaccess.ieee.org/authors/submission-guidelines/),
[IEEE Author Center: submission and peer-review policies, AI-generated content](https://journals.ieeeauthorcenter.ieee.org/become-an-ieee-journal-author/publishing-ethics/guidelines-and-policies/submission-and-peer-review-policies/),
and the files in `~/Downloads` (`ACCESS_latex_template_20260513`, `Access-Template-2024.docx`).
Machine-checked facts are in `ieee_access/checks/verification_log.txt` (rebuilt by `scripts/build_submission_folder.py`).

Status key: **DONE** = checked in this repository; **AUTHOR** = only the authors can do it; **OPTIONAL** = recommended.

## A. Files and format

| # | Requirement (IEEE Access) | Status | Evidence |
|---|---|---|---|
| 1 | Double-column, single-spaced, **required IEEE Access template** | DONE | The manuscript uses `ieeeaccess.cls`; `ieeeaccess.cls`, `IEEEtran.cls` and `spotcolor.sty` are byte-identical to the official template of 13 May 2026 in Downloads |
| 2 | A Word **or** LaTeX file **and** a PDF are both required; their content must match exactly | DONE | `upload/ieee_access_manuscript.pdf` and `upload/ieee_access_manuscript_source.zip`; `make_submission_package.py` compiles the flat source in a clean directory and its PDF text equals the repository PDF |
| 3 | File sizes at most 40 MB | DONE | PDF 1.2 MB, source zip 0.8 MB, supplement 0.7 MB |
| 4 | Fewer than 20 pages recommended | DONE | 17 pages (supplementary material is separate) |
| 5 | Abstract 150-250 words, one paragraph, self-contained, no abbreviations, footnotes or references | DONE | 239 words; the acronym in parentheses was removed from the abstract |
| 6 | 3-10 keywords | DONE | 7, alphabetical |
| 7 | Define abbreviations at first use in the text even if defined in the abstract | DONE | scanned 16 Oct: MMLU, CI, AI, STEM and SHA-256 defined at first body use; remaining capitalised tokens are proper names (PhyloLM, LLM DNA, institution names) |
| 8 | All authors listed on the source file and the PDF; the system must extract the full list | DONE | six authors on both; check the portal's extracted list after upload |
| 9 | Short biographies for **all** authors, below the references | **AUTHOR** | present for all six; Shree Harish V and Lavanya R still say "received the degree" without naming it |
| 10 | The **submitting author must have a public, populated ORCID iD** | **AUTHOR** | not in any file; needed for the portal account |
| 11 | Supplementary material ready for the submission | DONE | `upload/supplementary_material.pdf` (S1-S8) |
| 12 | Manuscript type chosen (default "Research Article") | DONE | Research Article |
| 13 | List of opposed reviewers, if any | **AUTHOR** | optional list |
| 14 | Video | n/a | none |
| 15 | Resubmission needs a "list of updates" | n/a | first submission |
| 16 | No "Lena" image | DONE | none |

## B. AI-generated content (two requirements)

| # | Requirement | Status | Evidence |
|---|---|---|---|
| 17 | Disclose AI-generated content (text, figures, images, **code**) in the **Acknowledgment** | DONE | Acknowledgment names the system (Claude, Anthropic, via Claude Code: Opus 5, Opus 5.5, Sonnet 5.5), the sections (I-VIII and the supplement) and the level of use (first drafts revised by the authors; code; a pre-submission audit) |
| 18 | Identify the specific sections that use AI-generated content and briefly explain the level of use | DONE | same paragraph |
| 19 | **The sections that use AI-generated text shall carry a citation to the AI system** (IEEE Access guideline) | DONE | an italic note with the citation opens each of Sections II-VIII and ends the first paragraph of Section I; the supplement cites it too (reference [4]) |
| 20 | The authors confirm the model list and the level of use | **AUTHOR** | session logs show Claude Opus 5 (6 Aug), Opus 5.5 (9-16 Oct) and Sonnet 5.5 (10-16 Oct). No logs exist for commits of 2-5 Aug and 16 Aug-16 Sep: confirm whether another AI system or version was used then |
| 21 | If an AI tool was used for grammar/editing, exclude the reference list | n/a | the assistant drafted text rather than editing grammar only |

## C. Ethics and policy

| # | Requirement | Status | Evidence |
|---|---|---|---|
| 22 | Original work, not under consideration elsewhere; disclose prior publication and how this differs | **AUTHOR** | an earlier per-model version was public in the repository (tag `manuscript-v1-16model`), withdrawn, not published elsewhere: authors confirm (drafted in the portal answers and cover letter) |
| 23 | Author list and contributor rules; contributors who are not authors go in the Acknowledgment | **AUTHOR** | confirm that all six meet IEEE's definition of authorship |
| 24 | Do not cite irrelevant or retracted references; check each reference | DONE | all 40 references checked against arXiv, Crossref, DataCite and conference pages; no retraction or correction notice in Crossref for the ten DOI-bearing journal and proceedings entries; arXiv and web entries have no retraction mechanism to query |
| 25 | Statement on human/animal subjects if applicable | n/a | no participants |
| 26 | Grammar: poor grammar leads to immediate rejection; Paperpal Preflight is offered | OPTIONAL | not machine-checked beyond the LaTeX build; run Paperpal Preflight before uploading |
| 27 | Publication fee (article processing charge, $2,160 at the time of reading) | **AUTHOR** | due at acceptance |

## D. Reproducibility items the editors may check

| # | Item | Status |
|---|---|---|
| 28 | Repository live; version pinned by a tag | tag `submission-candidate` exists; **re-point it to the submitted commit after merging the remediation branch** |
| 29 | Code licence | **AUTHOR**: no LICENSE file; the draft needs co-author and institutional approval and a copyright-holder line |
| 30 | Clean-room reproduction (download of 977 files, validation, analysis) | see `audit/master_audit/MASTER_AUDIT_REPORT.md` section K and the changelog |
