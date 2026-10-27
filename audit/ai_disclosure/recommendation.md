# AI-use disclosure: inventory, policy and recommendation (27 Oct 2026)

> **Note (27 Oct 2026, release boundary):** the files named below that contained the manuscript text (full copies of the source, per-page text of the manuscript, rewritten paragraphs, and sentence excerpts) were removed from this repository because the manuscript is not part of it while the release scope is under review. They exist in the authors' local working copy and in earlier git history. The counts and conclusions in this record are unchanged.
Removed: `pre_voice_revision.tex` (manuscript backup).

No manuscript file was edited for this review.

## 1. Occurrence inventory (`paper/src/ieee_access_manuscript.tex`, `supplement.tex`)
| Location | Wording | Kind |
|---|---|---|
| Introduction, para. 1 (line 149) | "This text was drafted with artificial intelligence (AI) assistance [4]." (italic, in the text) | in-text sentence |
| II Related Work (179), III Data and Lineage (217), IV Study Design (317), V Results (408), VI Discussion (607), VII Limitations (627), VIII Conclusion (641) | "Drafted with AI assistance [4]." (standalone italic line under the heading) | section marker (7) |
| Acknowledgment (line 652) | Full statement: Claude Opus 5 (Aug 2026, earlier per-model work), Claude Opus 5.5 and Sonnet 5.5 (Oct 2026); wrote and debugged code; drafted Sections I-VIII and the supplement, revised by the authors; ran a pre-submission audit; "The sections drafted with AI assistance carry a citation to the system"; authors directed the study and take responsibility | acknowledgment disclosure |
| Reference [4] | Anthropic, "Claude (Claude Opus 5, Claude Opus 5.5 and Claude Sonnet 5.5), accessed through Claude Code," Aug.-Oct. 2026 | reference (no version string) |
| Supplement, opening paragraph (line 27) and its own bibliography | "The text of this supplement was drafted with AI assistance [4], as disclosed in the Acknowledgment of the main paper." | supplement disclosure |
Not marked: Abstract, Index Terms, Data Availability, Acknowledgment text, Table/figure captions. No other `.bib` file exists (hand-written bibliography). Project rules (`.claude/rules/research-integrity.md`) contain no AI-disclosure rule beyond "never say a component ran when it did not" and "do not present inferred numbers as measured".

## 2. What the policy requires
Evidence: (a) the IEEE Access submission-guidelines page, checklist item 2, as you supplied it, verbatim: "The use of artificial intelligence (AI)-generated text in an article shall be disclosed in the acknowledgements section. The sections of the paper that use AI-generated text shall have a citation to the AI system used to generate the text." (b) the IEEE Author Center policy page, fetched 27 Oct 2026 (a machine-summarised extraction, not read in full by me), which gives: AI-generated content (text, figures, images, code) "shall be disclosed in the acknowledgments section"; "The AI system used shall be identified, and specific sections of the article that use AI-generated content shall be identified and accompanied by a brief explanation regarding the level at which the AI system was used"; and for AI used only for editing or grammar, disclosure "is not required, but recommended".

Findings, separately:
1. Acknowledgment: **required**. Present and specific.
2. Section-level identification: **required** by both sources (a citation per section on the IEEE Access page; identification plus a brief level-of-use explanation on the Author Center page). The level-of-use explanation is satisfied by the Acknowledgment ("drafted ... which the authors then revised").
3. The standalone italic wording is **not mandated**; it is the current implementation. The policy requires the citation and the identification, not that format.
4. Removing the section markers while keeping the Acknowledgment would **not be compliant** on the evidence above, because the sections would then carry no citation to the AI system. Uncertainty: I could not read the Author Center page in full; confirm the exact wording there before any change.

## 3. Options compared
| Option | Compliant? | Honest to the reader? | Cost |
|---|---|---|---|
| A. Keep as is (7 standalone lines + intro sentence) | yes | yes, explicit | 7 short lines |
| B. Remove all markers, keep the Acknowledgment | no (no per-section citation) | partly | none |
| C. Put "[4]" inline at the end of each section's first sentence | arguably (citation present) | **no: a bare [4] after, e.g., a sentence on Kim et al. reads as citing Claude for that claim** | none |
| D. Footnote on each section title ("Drafted with AI assistance [4].") | yes (identification + citation) | yes | smaller type, but footnotes take column space; the paper is at exactly 20 pages, so it may push to 21 |
| E. One sentence in the Introduction listing all sections ("Sections II-VIII and the supplement were drafted with AI assistance [4]") plus the Acknowledgment | probably, but not clearly: the policy text says each such section "shall have a citation" | yes | saves about 6 lines |

## 4. Recommendation
Do not remove the disclosures. The least intrusive option that is clearly compliant is **A (keep)** or **D (footnotes)**; D is a cosmetic change with a page-count risk. E is a reasonable simplification only if the editor or the IEEE Access staff confirm that one listing sentence satisfies "the sections ... shall have a citation". Whichever is chosen, keep the Acknowledgment, reference [4] and the supplement statement.

## 5. Accuracy points for the authors (not edited)
- The Acknowledgment says the AI drafted Sections I-VIII; the Abstract and Data Availability are not marked although they were probably produced in the same way. If so, say so (extend the Acknowledgment sentence or mark them).
- The record does not show which sections were written, edited or only reviewed by the AI beyond the Acknowledgment's general statement; if some sections were written by the authors, state which.
- Reference [4] has no model version strings or access dates per model; the authors know which models they used.
- If AI was used only for editing in some section, the policy exempts it from mandatory disclosure, but that is the authors' factual call, not a way to hide drafting.

## 6. Implemented (27 Oct 2026, at the author's instruction; not committed)
Option D: the seven standalone italic lines were replaced by a footnote on each section title (`\section{...\protect\footnotemark}` and `\footnotetext{Drafted with AI assistance~\cite{claude2026}.}`): Related Work, Data and Lineage, Study Design, Results, Discussion, Limitations, Conclusion. Each footnote renders at the bottom of the column with the citation to [4]. The Introduction sentence, the Acknowledgment, reference [4] and the supplement statement are unchanged. A first attempt with `\footnote` inside the title printed nothing (the class swallows it) and `\footnote` after the title left a stray mark on its own line; both were discarded.
Cost: the footnotes pushed the paper to 21 pages. About 20 sentences were tightened in Study Design, Results, Related Work and Limitations, with no number, result or citation changed except that one pointer "(Supplementary Section S4)" after "28.3 points" was dropped (the same section is still cited in the previous sentence). Final: 20 pages, 0 unresolved citations, 63 tests pass (one test updated to find the Conclusion heading), submission build passes. The wording "carry a citation to the system" in the Acknowledgment remains accurate.
