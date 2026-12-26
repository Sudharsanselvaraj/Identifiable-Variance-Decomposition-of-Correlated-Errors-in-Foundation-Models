# Voice revision: change log (27 Oct 2026)

> **Note (27 Oct 2026, release boundary):** the files named below that contained the manuscript text (full copies of the source, per-page text of the manuscript, rewritten paragraphs, and sentence excerpts) were removed from this repository because the manuscript is not part of it while the release scope is under review. They exist in the authors' local working copy and in earlier git history. The counts and conclusions in this record are unchanged.
Removed: `pre_round4.tex`, `pre_round5.tex` (manuscript backups), `apply_round1.py` to `apply_round6.py` (they embed the rewritten text).

Rules applied: American English, authors' voice ("we"), finding first, each caveat stated once, no bold run-in headers, concrete statements, consistent terms. Author choices: keep the phi, accuracy-matched and S2 results in the abstract (abstract 194 words); state each caveat once but keep all of them; no voice samples supplied (rules only). Hard constraints kept: the Introduction's AI sentence, the seven section footnotes, the Acknowledgment, reference [4] and the supplement statement are unchanged. Backup of the source before this revision: `audit/2026-10-27_ai-disclosure/pre_voice_revision.tex`. Scripts: `apply_round1.py` (Abstract, Introduction, Discussion, Conclusion), `apply_round2.py` (Related Work), `apply_round3.py` (Study Design, Results, Limitations, spelling). Nothing committed.

## Style diagnosis (patterns found, one example each)
1. Bold run-in headers inside paragraphs ("What the results say.", "Inference.").
2. The same caveat in 4+ places ("no stable evidence ... under the pre-specified model": abstract, contributions, Discussion, Conclusion).
3. Audit-trail narration ("committed hours before the first pairwise outcome").
4. Stacked hedges ("plausibly ... may ... suggest").
5. "X, not Y" contrasts ("hypotheses, not mechanisms"; "association, not causation").
6. The plan chronology told twice in the Introduction.
7. An abstract with about 15 numbers.
8. "post hoc" several times per paragraph.
9. Meta framing ("This paper is a diagnostic study. It measures ...").
10. Inconsistent terms ("release gap" / "release-month gap"; "jointly wrong items" / "items both models get wrong").

## Per section
- **Abstract:** rewritten to 194 words. Kept: sample (977 models; 173,755 pairs of 590), 13.3 points with jackknife CI 10.8-15.8, the one-root 69% share and bootstrap 11.4-19.6, same-month +0.4 (-0.5 to +1.3), phi +0.018 (+0.007 to +0.030), matched +3.3, S2 negative, plan not externally registered, observational. Moved out (all remain in Results): expanded sample 12.7 (11.0-14.5), 928 models, 28.3 points without accuracy terms, "twelve analyses", "post hoc checks". Unsure: none on meaning.
- **Introduction:** facts unchanged; removed the second, duplicate statement of the plan chronology (it stays in Study Design, Fig. 1 caption and Limitations); contributions as plain sentences; "plausibly" became "probably". The final paragraph now only points to Fig. 1 and Section III (the dropped clause about the plan is in Section IV-F).
- **Discussion:** eight bold headers removed, paragraphs reordered around topic sentences, caveats stated once, "post hoc" labels kept once per claim. Meaning checks: "is associated with" kept (not "predicts"); "Release month shows no stable association once accuracies are known" replaces "we found no stable evidence of an association"; "the sizes of the two estimates do not rank the explanations" is the original point.
- **Conclusion:** same content; the long caveat sentence split into three; the 28 analyses, 11.7-16.0 points and the 69% share are unchanged.
- **Related Work:** bold run-in headers removed; each paragraph now opens with a topic sentence; every citation and fact retained; "(suggestive)" and "(not a systematic search)" kept because they qualify what the sources and our search support.
- **Data and Lineage:** no change needed (already plain, technical, American spelling).
- **Study Design:** the Inference paragraph's duplicated "main interval because it is the widest" clause was merged into one sentence and the long sentence split; "organisation" to "organization" in Table III. Equations, the plan paragraph and the simulation text are unchanged.
- **Results:** six bold headers removed and replaced by topic sentences ("Other outcome definitions also show a lineage association", "The item-difficulty-aware nulls remove most of the average outcome but not the lineage contrast", "Other controls, the timing measure and data-quality exclusions leave the estimate in a narrow range", "Declared lineage mostly agrees with the configuration files"). New wording is a summary of numbers already in each paragraph (12.3-14.6 points; 74% agreement). "items both models get wrong" became "jointly wrong items".
- **Limitations:** the seven bold item labels removed; the items still read as separate numbered limitations.

## Consistency checks (Step 4)
- Numbers before and after: all numbers in the abstract moved or kept as listed above; every other number, `\cite` and `\ref` unchanged except that Section IV-F's reference was dropped from the Introduction's last paragraph (it is still cited in the third paragraph).
- Terminology unified: "release gap" (not "release-month gap"); "jointly wrong items" in running text (captions untouched); "shared-root coefficient", "same-month coefficient" and "root" were already consistent.
- Build: 20 pages, 0 unresolved references, bibliography 45 entries in first-citation order (reordered by `--fix` because Related Work now cites Tieman before Li and Hai), 63 tests pass, submission build passes, 7 section footnotes and the Acknowledgment present.

## Final lists (Step 5)
(a) Placeholders "??" or "[?]": none in the manuscript source.
(b) Claims to check against your intent: the Discussion's "a 31% increase over the mean" is 13.3 points over a mean of about 42.3 points (derived, not stated elsewhere); "which lineage and accuracy largely capture here" (timing paragraph) is the original claim in softer words.
(c) Numbers that look inconsistent: none found between sections. Note for readers: the shared-root range 11.7-13.4 (twelve pre-specified analyses) and 11.7-16.0 (28 same-estimand analyses) are different sets; the bootstrap interval 11.4-19.6 (999 draws) versus 11.4-18.8 (20,000 draws) is explained in the text.
Not changed on purpose: figure and table captions, equations, tables, references.

## Second pass (27 Oct 2026, from the author's review notes)
Scripts: `apply_round4.py`, `apply_round5.py`, `apply_round5b.py`. Backups: `pre_round4.tex`, `pre_round5.tex`.
- Abstract: 152 words (IEEE Access range 150-250). The bootstrap interval, phi, accuracy-matched pairs and the "negative above 0.30" result moved to Results (all were already there); the abstract says qualitatively that secondary analyses disagree on the sign of the timing association. Tests now check the phi and matched-pair numbers in Results and the 11.4-19.6 interval in the manuscript text.
- "X, not Y" contrasts in running text: 14 to 4 (kept: "conditional associations, not causal effects", "pre-specified rather than pre-registered", "It is not an equivalence test", "a pattern we do not test").
- "post hoc" in running text: 20 to 14 (once per paragraph in Robustness, Dose-Response and Heterogeneity; the Robustness opening states that all its checks are post hoc). Table III and captions carry the status.
- Repeated caveats: 69% of the jackknife variance is now stated once in the text (Results, V-B; Fig. 5g's caption keeps it); "not externally registered" stays in Study Design and Limitations only.
- Wording: "Shared lineage is associated with about 13 points more agreement" in the contributions. The Introduction's AI sentence is now a footnote on the section title like the other seven (it defines "AI"; the Acknowledgment is unchanged).
- Terminology: "release timing" is the concept (no more "release proximity", 8 changes; "release-time" to "release-timing", 8 changes); "release gap" is the pair predictor; "upload month" and "root release month" name the two measurements and stay distinct.
- Spelling: American throughout the main text and supplement (analyzed, artifact, standardized, Colors, color, toward, license, labeled, behavior, gray); bibliography entries unchanged.
- Fig. 6d caption now points to the dose-response section (new label `sec:dose`), not the robustness section.
- Figure order: the Results subsections now run Raw Pattern, Primary Result, Adjusting for Accuracy, Where the Lineage Association Comes From, Dose-Response, Robustness, Release Timing. The inference figure is Fig. 5 (panels a-g) and the timing figure Fig. 6 (a-e); the compiled figures appear as 1, 2a-c, 3a-e, 4a-d, 5a-g, 6a-e. Fig. 5e's caption cross-reference was updated (5f). The old section order would have put Fig. 5 (timing) after Fig. 6a.
- Checks: 20 pages, 63 tests pass (two tests updated for the new figure numbers and abstract), bibliography 45 entries in first-citation order (the AI reference [1] now comes first because the Introduction footnote cites it), submission build passes, every figure panel has a literal "Fig. N" citation, 0 unresolved references.

## Third pass (27 Oct 2026)
Script: `apply_round6.py`. Figure scripts edited and the figures regenerated (data and layout unchanged, text only): Fig. 3d legend "colour = density" to "color"; Fig. 6b axis "standardised mean difference" to "standardized"; Fig. 5b "grey" to "gray"; supplement figures RD_P_definition ("colored", "gray", "root color") and FE4_accuracy ("decile centers"); R6_agreement_landscape copy refreshed. All 3a-3e panels were re-exported by the same script; a scan of the text of every figure used by the paper and supplement finds no British spellings.
- Conclusion cut to the headline finding, the timing result, one limitation sentence and the next step; the "28 same-estimand analyses, 11.7 to 16.0 points, every interval above zero" evidence moved to the Robustness opening (V-F); phi and accuracy-matched results stay in Results.
- Discussion, "relation to earlier evidence": rewritten in plainer sentences (same facts).
- Limitations items 4 and 7 tightened.
- "29 calendar months (27 populated)" now used in the Discussion; Section III-B already says 27 populated months.
- Confirmed in the final PDF: float order 1, 2a-c, 3a-e, 4a-d, 5a-g, 6a-e; Fig. 5d's caption cites Section V-E (dose-response); Fig. 6e's caption cites Fig. 5f; all section references come from labels.
- Tests: the Conclusion test now checks the primary timing numbers; the 28-analysis range is tested where it now lives (Robustness). 63 pass; 20 pages; submission build passes.

## Fix after the "??" check (27 Oct 2026)
A clean build (aux files deleted) of the manuscript showed 6 "Section ??" marks, and the submission upload PDF had them too. Cause: the `\label{sec:...}\footnotetext{Drafted with ...}` line that follows each of the eight `\section{...\protect\footnotemark}` titles was missing from the source, so the section labels were undefined and the AI-use footnote text was not printed. Earlier builds hid it because stale `.aux` files still held the labels. Restored the eight lines (Introduction: "Drafted with artificial intelligence (AI) assistance"; the others "Drafted with AI assistance"), each with the citation to the AI system. A new test (`test_section_labels_and_ai_footnotes_present`) checks the eight labels and footnotes. Verified after deleting the aux files: 20 pages, 0 "??", 0 "[?]", 8 footnotes in the PDF; the rebuilt submission PDFs also have 0 "??"; 64 tests pass. Rule for builds: delete `paper/build/*.aux` before a final build, or run `make clean && make`.
