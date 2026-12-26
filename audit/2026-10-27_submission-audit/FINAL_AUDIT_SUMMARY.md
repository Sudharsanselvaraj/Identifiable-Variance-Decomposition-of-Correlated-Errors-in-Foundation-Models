# Final audit summary (27 Oct 2026)

## 1. Provisional editorial verdict
**MAJOR REVISION REQUIRED.** Provisional, from the available evidence; not a prediction of an editor's decision.

## 2. Five most serious rejection risks
1. The central interval is fragile: one root carries 69% of the jackknife variance (2.1 effective clusters), two roots supply 70% of same-root pairs, and two independent 999-draw bootstraps give different upper bounds (18.2 vs 19.6; D-01).
2. The contribution is incremental over Kim et al. (ICML 2025), on one benchmark, one leaderboard version and about 10% of leaderboard entries (04).
3. The release-timing conclusion is incomplete: the pre-specified phi outcome (+0.0184 (correlation scale), model-level CI 0.0097-0.0272) and the accuracy-matched estimate (+3.3) are not in the abstract; the "equivalence bound" is post hoc (D-03, D-04).
4. The pre-specification claim rests on git author dates; a prior history rewrite noted in the authors' project notes is not disclosed in the manuscript (D-06; unverified lead).
5. Presentation: 20 pages against a recommendation of under 20, figure text 3.9-4.9 pt, redundant panels, a supplement not rebuilt since 26 Oct, 18 references unchecked.

## 3. Is the primary result numerically verified?
Yes, to its source files: 46 claims traced (41 verified, 5 partially verified, 0 contradicted); the 13.3-point estimate, its three intervals, the 69% variance share and the 2.07 effective-cluster count were independently recomputed from the pair loader or delete-one-root file. The bootstrap interval was verified only to `R10.csv` and conflicts with a second bootstrap. Raw answer data were not re-processed.

## 4. Does the novelty claim survive the prior-work challenge?
As an empirical refinement, yes; as a new phenomenon, no. The shared-error phenomenon and its dependence on base architecture and provider are established; the paper adds a finer lineage variable, a release-gap predictor and dependence-aware inference. The search was not systematic.

## 5. Is the main conclusion supported by the statistical evidence?
Lineage: supported as an association of roughly 11-16 points with a documented fragility. Timing: "no stable evidence" is supported; "no association" is not, and the pre-specified secondary outcome points the other way.

## 6. Have all important citations been checked for identity and claim support?
**No.** 22 of 40 identity-checked, 3 claim-verified at full-text level (Kim 2025, Bradley 2024, Li and Hai 2026), 19 supported only at abstract level, 18 unchecked (17 standard sources plus the AI system entry). No broken or invented reference was found. Two statements go beyond their source (Kim D. 2026; Chen 2026).

## 7. Is the manuscript currently ready for submission?
**No.**

## 8. What must be done before any submission
A-01 to A-11, A-19 and A-20 in `11_action_items.csv`: re-run and unify the bootstrap; add the phi and accuracy-matched results to the abstract and Fig. 5; confirm and independently date the pre-specification; replace or justify "equivalence bound"; state hypotheses and the estimand; reposition against Kim et al. after a systematic search; verify the 18 unchecked references and fix two over-strong citations; consolidate figures to legible size and aim for 18-19 pages; rebuild and audit the supplement; add a licence; complete two biographies.

---
## Findings by section
See `03_section_by_section.md` and `02_section_map.csv` (31 rows). Strongest sections: Data Quality, Analysis Plan and Deviations (Table III), Limitations. Weakest: Abstract (omissions), Introduction (digression, no hypotheses), Discussion (repeats results).

## Results and numerical discrepancies
`05_discrepancies.md`: D-01 bootstrap provenance (MAJOR), D-03 phi omission (MAJOR), D-04 equivalence wording (MAJOR), D-06 chronology (MAJOR), D-09 stale supplement (MAJOR); D-02, D-05, D-07, D-08, D-10 minor.

## Novelty and related work
`04_novelty_and_prior_work.md`, `04_prior_work_matrix.csv`: ranked risks above.

## Figure and table findings
`06_figure_table_audit.md`, `06_figure_inventory.csv`, `06_redesign_specifications.md` (F-01 to F-10).

## Citation audit summary
`08_citation_audit.md`, `08_citation_matrix.csv`, `08_missing_citations.md`, `08_bibliography_issues.csv`.

## Reproducibility findings
`09_reproducibility.md`, `09_artifact_traceability.csv`: reproducible with the answer-file download; no licence; test scope; seed mix-up.

## Page-budget and formatting
`07_*`: IEEE Access has no page limit but recommends under 20 (official page, 27 Oct 2026); compliance otherwise adequate.

## Unresolved questions for the authors
Was any 9 October commit rewritten? Is the v2 replication feasible? Should Fig. 3e stay? Which two sentences trimmed this week do you not want trimmed? Is MIT approved?

## Checks not completed, and why
- The 31-page supplement and its 22 figures were not read or audited (scope).
- 17 standard references and `claude2026` not identity-checked (time; web checks prioritised related work).
- Full texts were read for four related-work papers (Kim 2025, Bradley 2024, Li and Hai 2026, Hossain 2026) and partly for Li et al. 2025; the other 2025-2026 preprints and conference papers were checked at abstract or proceedings level only.
- The R10 bootstrap and the primary pipeline were not re-run (needs approval and the 11 GB download).
- Independent re-implementation files (`audit/outputs/independent_*.json`), `chktex`, a clean LaTeX rebuild and an orphaned-heading check were not done.
- The IEEE Access Reproducibility page was not read.
- Table I rows were not verified against sources.

## Pre-existing files
`audit/2026-10-27_submission-audit/earlier_drafts/00_repository_inventory.md` and `audit/2026-10-27_submission-audit/earlier_drafts/01_editorial_verdict.md` existed before this pass (provenance unknown, unverified content, one with an unexpanded `$(date)` placeholder). They were not modified.
