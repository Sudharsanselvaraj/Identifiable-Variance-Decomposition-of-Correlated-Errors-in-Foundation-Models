# Reviewer 3: presentation, reproducibility and IEEE Access readiness

**Narrative and organisation.** The argument is logical but dense: 9,000 words, 25 floats, 25 pointers to a 31-page supplement. The Discussion repeats Results and Related Work; the Introduction digresses to a withdrawn study.

**Figures and tables.** Coefficients are now plotted with intervals. Text at placed size is 3.9-4.9 pt, which is small. Three pairs of panels are redundant (3b/3e, 4a/4b, 5a/5c); Table IV and Fig. 6a duplicate rows. Captions are long and repeat definitions. Fig. 6f mixes two bootstrap sources (D-01).

**Citation integrity.** 22 of 40 references identity-checked; 3 claim-verified; 19 supported only at abstract level; 18 not checked. No broken reference, no invented reference found. Wording stronger than the source in two places (Kim D. "only"; Chen mixture-of-agents).

**Reproducibility.** Scripts, frozen lists and hashes are committed; raw answer files are not (licence). No LICENSE file. The test suite that guards the figures is outside the default test path. Seeds are mixed in captions.

**Formatting and layout.** Class and template compliant; 20 pages versus the IEEE Access recommendation of under 20; two biographies lack degrees; LaTeX log has no undefined references; the 41 `\output` overfull boxes are inherited from the class and float setup.

**Missing information.** Hypotheses; estimand box; a current supplement; version string for the AI system; archive link for the leaderboard.

**Required revisions.** Consolidate figures; shorten captions; rebuild and re-check the supplement; add LICENSE; complete biographies; verify the 17 unchecked references; target 18-19 pages.

**Provisional recommendation.** Major revision (presentation and completeness), conditional on the statistical points in Reviewer 2's report.
