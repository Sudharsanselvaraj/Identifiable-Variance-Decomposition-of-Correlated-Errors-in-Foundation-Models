# Paperpal language-suggestion review (27 Oct 2026)

> **Note (27 Oct 2026, release boundary):** the files named below that contained the manuscript text (full copies of the source, per-page text of the manuscript, rewritten paragraphs, and sentence excerpts) were removed from this repository because the manuscript is not part of it while the release scope is under review. They exist in the authors' local working copy and in earlier git history. The counts and conclusions in this record are unchanged.
Removed: `pages.json`, `edits.json`, `word_ops*.json`, `paperpal_suggestions_classified.csv`. The extraction scripts (`extract_edits.py`, `word_diff.py`, `classify.py`) remain and regenerate them from the Paperpal report PDF.

Report: the Paperpal report PDF (`ieee_access_manuscript (Paperpal Edit).pdf`, kept outside the repository) (54 pages; Paperpal states 617 issues: 615 language suggestions, 2 technical errors).

## Part 1: the two technical issues (verified on the rebuilt PDF)
- Commit `988cbeb` verified (`paper/src/ieee_access_manuscript.tex`, 18 lines; submission copy and `SHA256SUMS.txt` updated).
- Rebuilt with `make -C paper pdf` and `scripts/build_submission_folder.py`; the build passes (20 pages, abstract 249 words, standalone compile text identical, 0 undefined references/citations, supplement 31 pages).
- `submission/ieee_access/upload/ieee_access_manuscript.pdf`: its extracted text is identical to `paper/build/ieee_access_manuscript.pdf` and contains the fixes ("Fig. 3a orders", "Fig. 4a,b", "5a-c", "Fig. 2c", the ICSTW citation); no "post-hoc"; the 3 "prespecified" matches in the PDF text are line-break extractions of "pre-specified" (the source has none).
- Tables: all 5 table labels are cited. Figures: every panel is cited by its own letter (checked with a script over the source); parent labels fig:composition/agreement/gap/timing/inference are referenced 4/6/4/7/16 times.
- Bibliography: 45 `\bibitem`, 45 cited keys, none uncited, none missing; first-citation order check passes.
- [26] Harville and [31] Cameron et al. appear in the compiled PDF only inside the grouped citations "[25]-[27]" (REML: Patterson, Harville, Searle) and "[30]-[32]" (dyadic SEs: Fafchamps, Cameron, Aronow), in the Related Work and the Inference method text. They are cited; a parser that expands ranges badly would miss them.
- **Not claimed:** Paperpal has not re-processed this PDF, so neither issue is shown cleared by Paperpal. Resubmit the file named above.

## Part 2: language suggestions
Method. The report marks each edit as crimson text, underlined for insertions and struck through for deletions. `extract_edits.py` rebuilds the original and edited text per page from the PDF, `word_diff.py` diffs them at word level, and `classify.py` triages each operation by rule. The reconstruction yields **533 word-level operations** (from 568 character-level hunks), not Paperpal's 615: edits that fall in line breaks, in the title page, or that the diff merges are not separately recoverable. Every operation found was reviewed (rule-based, then spot-checked by hand on the frequent patterns); the unrecoverable remainder was not.

| Disposition | Count | Meaning |
|---|---|---|
| Accepted | 1 (plus the consistency spellings below) | spelling, meaning-preserving |
| Rejected | 157 | 125 risky (numbers or numerals such as "twelve" to "12"; tense or agreement such as "is" to "was", "does" to "did", "report" to "reported", "paper is" to "was"; technical terms; claim wording; "wrong" to "incorrect" against our defined term); 18 extraction artefacts or wrong suggestions (e.g. "HuggingFace" to "hugging-f ace"); 14 capitalisation items, mainly "Hub" to "hub", which is a proper noun |
| Deferred for human review | 375 | commas/semicolons (63 comma insertions, 20 deletions), articles, "about" to "approximately", "on" to "for", other wording: not clearly meaning-preserving |

"This paper is a diagnostic study" is preserved (the suggestion to change it to "This was a diagnostic study", which also deletes the word "paper", is rejected; the sentence now reads "This paper is a diagnostic study").

Applied to `paper/src/ieee_access_manuscript.tex` (prose only, not bibliography, not figure files): the one Paperpal spelling suggestion (behaviour to behavior) and, for consistency with the many American spellings already in the text (summarized, synchronized, memorization), the other British forms: labelled, modelled, modelling, quantisations, favouring, coloured (6), colour (3). Checked: all numbers and all `\cite`/`\ref`/`\eqref` arguments are unchanged; page count still 20. "organisation" (Table I variable name) was left unchanged.

Full per-suggestion table: `paperpal_suggestions_classified.csv`. Scripts: `extract_edits.py`, `word_diff.py`, `classify.py` (re-run with the report path and `audit/2026-10-27_paperpal-review/edits.json`).
