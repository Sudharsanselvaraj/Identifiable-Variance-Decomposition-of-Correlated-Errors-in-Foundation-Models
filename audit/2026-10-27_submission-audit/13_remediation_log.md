# 13 Remediation log (27 Oct 2026): A-01, A-02 done; A-03 drafted

Scope approved by the author: A-01 (unify the bootstrap), A-02 (phi and accuracy-matched results in the abstract and Fig. 5d), A-03 prepared for review. Manuscript edits were limited to those items (plus the width of the three affected figures to stay at 20 pages). Source backup before edits: scratchpad `tex_before_remediation.tex`. Nothing committed.

## A-01: bootstrap unified (status: DONE)
- New script `analysis/figures/unified_bootstrap.py`; output `results/exp04_bootstrap_unified/` (`draws_primary|expanded|primary_S2.csv`, `summary.json`, `percentile_mcse.json`). No committed result file was overwritten.
- The run re-executes the R10 procedure (seed 20261010, B = 999, pigeonhole root-cluster bootstrap). It reproduces `R10.csv` **exactly** for primary and expanded (shared-root 11.42-19.64 and 10.60-16.17; same-month -0.34 to +1.44 and -0.21 to +1.48); `matches_R10` is true in all four cases. The abstract's 11.4-19.6 is therefore the unified run.
- It also gives the same procedure for primary S2 (not in R10): shared-root 10.09-15.76, same-month -2.97 to +0.34.
- Monte Carlo error of the percentile limits (resampling the draws): upper limit of the primary shared-root interval 0.37 points, which explains the earlier 18.2 versus 19.6 spread and agrees with the supplement's ten 2,000-draw blocks (18.6-19.4) and the 20,000-draw value 18.8; same-month limits 0.03-0.11 points.
- Figures: `analysis/figures/redesign/rd9_remediation.py` regenerates Figs. 5e and 6f from the unified draws (rd8 versions untouched). Boxes and violins now come from one run. Captions cite seed 20261010 (previously 20261026, the figure pipeline's seed). Fig. 5e values changed: primary -0.34 to +1.44 (was -0.30 to +1.38), S2 -2.97 to +0.34 (was -3.07 to +0.35), P(draw > 0) 0.85 and 0.05. The old numbers appeared only in the Fig. 5e caption.
- Text: the Robustness sentence now notes the Monte Carlo error of the upper limit (about 0.4 points at 999 draws).
- The only remaining `20261026` in the manuscript is the Fig. 2a Spearman bootstrap over models (a different procedure).
- Tests: `test_a01_unified_bootstrap_reproduces_R10_and_feeds_figures_and_text`.
- D-01 status: resolved. Residual: the headline interval is still wide at the top (19.6 with MC error 0.4) and rests on few effective clusters; that is a substantive limitation, not a provenance defect.

## A-02: phi and accuracy-matched results (status: DONE for abstract and Fig. 5d; conclusion NOT changed)
- Correction to my audit: phi is on a correlation scale; the pre-specified secondary outcome's same-month coefficient is **+0.0184 (model-level 95% CI +0.0097 to +0.0272)**, not "+1.84 points". All audit files were corrected.
- Abstract (248 words, within 150-250): now states the primary same-month coefficient (+0.4, jackknife -0.5 to +1.3), the positive phi association, the accuracy-matched +3.3 points and the negative S2 estimates. To stay within the word limit the abstract lost the list "including root-level inference, item-difficulty-aware nulls, a chance-adjusted agreement metric and removal of duplicate and degenerate models", the phrase "forming two overlapping samples", and the word "diagnostic".
- Fig. 5d (now `v9_fig5d`): adds a category for the WLS outcome (primary +1.17, +0.16 to +2.17; expanded also drawn) and a right-hand axis for phi on its own scale, both for primary and expanded only, both with model-level dyadic intervals (the jackknife was not computed for them; the caption says so). Accuracy-matched pairs were already in Fig. 5d. Caption updated.
- Not done (outside the approved scope): the Conclusion still says only that timing estimates were "sensitive to the accuracy-control specification and to the support of the long-gap comparison group". The Results and Table V already report phi and WLS.
- Tests: `test_a02_abstract_and_fig5d_report_phi_wls_and_matched_pairs`.

## A-03: chronology disclosure (status: APPLIED 27 Oct on the author's instruction)
See `A03_chronology_disclosure_DRAFT.md`. Verified facts: a history rewrite (one unlicensed file, 7,261 lines, removed) on 9 Oct about 17:35 IST; pre-rewrite history preserved on `backup/pre-history-rewrite` (local and remote); author dates identical across twins; plan document byte-identical; earliest GitHub push event visible for `main` at 20:13 IST, after the first outcomes (15:55 IST), so no independent third-party timestamp precedes the outcomes.

## Build and checks
- Manuscript 20 pages; `build_submission_folder.py` passes (standalone compile identical to the repository PDF); 0 undefined references; abstract 248 words.
- Figure panels for 5d, 5e, 6f placed at 0.73 of the text width (was 0.75): minimum placed text about 4.7 pt.
- `python3 -m pytest analysis/figures -q`: 62 passed (re-run on the final build).

## Update after author approval (27 Oct 2026)
- A-03 applied to the manuscript (see A03 file, Resolution). Page count 20; 62 tests pass; `build_submission_folder.py` passes (text identical, 0 undefined references). Backup of the pre-edit source: scratchpad `tex_before_A03.tex`. Nothing committed or pushed.
- Still open, needing author facts (not invented): biographies of Shree Harish V and Lavanya R lack a degree (the submission build flags them); confirmation that no push preceded 20:13 IST.
- Still open, outside the scope approved so far: Conclusion wording ("stable") and phi mention (A-04 onward).
- No independent timestamp (Software Heritage, Zenodo, OpenTimestamps) was created, as it publishes externally.
- Author confirmed in chat (27 Oct 2026): no push before 20:13 IST; rewrite only removed the unlicensed file. Recorded in the A-03 file. Remaining open: biography degrees for Shree Harish V and Lavanya R; A-04 onward not authorized.

## Second remediation pass (27 Oct 2026, author: "fix all this")
Status of the four open points and of A-04 to A-23. Source backup: scratchpad `tex_before_A03.tex` (before the first of these edits is not kept per edit; use git diff). Nothing committed.

| Item | Status | What was done / why not |
|---|---|---|
| Conclusion "stable", phi (A-02, A-13) | DONE | Conclusion now: positive in all 28 same-estimand analyses (11.7-16.0, every interval above 0) but on one dataset and few roots; timing +0.4 (jackknife -0.5 to +1.3); phi small positive; accuracy-matched positive; S2 negative. Discussion "large and stable" sentence rewritten. Test `test_a02...` checks Conclusion against Fig. 6a rows. |
| WLS/phi jackknife | DONE, changes one result | `analysis/figures/jackknife_outcomes.py` -> `results/exp04_bootstrap_unified/outcome_jackknife.csv` (estimates reproduce outcome_audit.csv). phi same-month primary +0.0184, jackknife +0.0071 to +0.0298 (still excludes 0). WLS +1.17, jackknife -0.11 to +2.44 (**includes zero**; the earlier model-level +0.16 to +2.17 excluded it). Abstract, Fig. 5d (now jackknife for WLS and phi) and caption updated; caption states the WLS interval includes zero. |
| A-04 "equivalence" | DONE | Renamed "90% bound"; text states it is not an equivalence test and that no margin was set; TOST references (Schuirmann 1987; Lakens 2017) added; figure legends changed. |
| A-05 hypotheses | DONE (compact) | H1 and H2 with refutation conditions and the estimand added to the RQ list (not a separate box, to save space). |
| A-06 Kim positioning | PARTLY | Related Work now states what Kim et al. cover and what this paper adds. No Table I row added; no systematic search for 2026 preprints was run (the earlier search was not systematic). |
| A-07 references | DONE for 16 of 18 | 16 standard sources verified against Crossref/arXiv/DOI (matrix updated). Added Schuirmann, Lakens, Owen (pigeonhole bootstrap), Cameron-Gelbach-Miller 2008, Zheng et al. (arXiv only; ICLR venue could not be confirmed, so cited as arXiv). Not verifiable: beeching2023 (web page); claude2026 (see A-20). The audit's wording fixes for Kim D., Chen and Hossain were not re-checked here. Bibliography order check passes (45). |
| A-08 legibility / A-09 length | PARTLY | Paper held at 20 pages by tightening ~25 passages (no result removed); Fig. 6a lost its pair-count column. Figures were not merged and not enlarged to 0.85; min placed text still about 4.7 pt in the 5d/5e/6f panels. 18-19 pages not reached. |
| A-10 supplement | PARTLY | Rebuilt by the submission build; all S1-S8 references in the paper resolve to existing sections. Section-by-section content audit of the supplement was not done. |
| A-11 LICENSE | NOT DONE | Needs co-author and institutional approval; the GitHub repository is private. |
| A-12 Fig. 6a | DONE (minor) | Pair-count column removed; caption updated; rows still equal sources (test). |
| A-14 Discussion cut | PARTLY | Discussion tightened (about 20%), not 33%. |
| A-15 intro digression | DONE | Reduced to one sentence pointing to S1, S2, S7. |
| A-16 duplicate table rows | NOT DONE | Table IV is the pre-specified result table and is not a duplicate of the figure for a reader; left in place. |
| A-17 / A-18 CSV hygiene | DONE non-destructively | Header notes in `results/exp04_final/NOTES_exploratory_E1_E2_columns.md` and `results/exp04_revision3/NOTES_R13_degenerate_row.md` (CSV files untouched because scripts read their headers); test for the degenerate rows. |
| A-19 biographies | OPEN | Degrees of Shree Harish V and Lavanya R needed from the authors. |
| A-20 Claude entry | OPEN | Needs the exact model identifiers and dates the authors used; entry unchanged. |
| A-21 tests | DONE | Tests now compare abstract, Conclusion and caption numbers with the result files; 63 pass. |
| A-22 alternative explanations | DONE (one clause) | Tokenizer and fine-tuning data added to the observational caveat. |
| A-23 Fig. 3e | KEPT | The author earlier asked to keep it. |
| Independent timestamp | PARTLY | GitHub repository is private, so Software Heritage cannot archive it and Zenodo needs the author's account; neither was done. An OpenTimestamps proof of a manifest of the key commit hashes (`docs/workflow/chronology_anchor/commit_manifest.txt` and `.ots`) was submitted to public calendar servers (only a hash leaves the machine); the proof is pending Bitcoin confirmation (run `ots upgrade` later) and fixes the record from 27 Oct only, so the manuscript sentence "not independently timestamped" stays true. |
