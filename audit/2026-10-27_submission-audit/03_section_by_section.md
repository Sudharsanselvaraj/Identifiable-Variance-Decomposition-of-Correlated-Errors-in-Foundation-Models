# 03 Section-by-section audit

Companion table with one row per section: `02_section_map.csv`. Locations use section names and the float labels of the current PDF (20 pages).

## Title, abstract, keywords
Title: "Lineage and Release Timing in Correlated Errors of Open-Weight Language Models: A Pair-Level Study": accurate; no novelty overstatement. Abstract (245 words): every number traced (C01-C11); no causal language; limitations present ("diagnostic and observational", "two roots dominate"). Gaps: (i) the pre-specified secondary outcome (phi) shows a positive same-month association (+0.0184 (correlation scale), model-level CI +0.0097 to +0.0272) which the abstract does not mention (D-03); (ii) "holds across twelve analyses ... and across post hoc checks on the same observations" is accurate but invites reading the variants as independent. Keywords (7) specific.

## Introduction, Research Questions, Contributions
Problem and gap clear but the empty space is overstated: Kim et al. already study shared provider/architecture and a generation covariate. No hypotheses or refutation conditions are stated for RQ1 and RQ2. Contributions 1 and 2 are design and protocol claims; 3 is the finding. The paragraph on the withdrawn per-model study (tag `manuscript-v1-16model`, Supplementary S1, S2, S7) is long and belongs to a short context note. Unsupported priority claims: none ("we do not claim to be the first", Related Work).

## Related Work
Thematic (correlated errors; null models; lineage; tools; contribution). Citation checks in 08. Missing positioning against: shared fine-tuning data or tokenizer as the alternative explanation of the lineage effect; few-cluster bootstrap and equivalence-testing references. Table I not verified row by row.

## Data and Design
- Validation protocol is the paper's strongest engineering contribution: three checks, decisive check (ii), 977 of 1,018 accepted, 41 excluded and logged (33 no complete run, 7 repo missing, 1 schema error); VERIFIED counts.
- Selection: eligibility 721 of 6,896 (10.5%); 4,843 declare no parent, 1,637 are merges. The primary population is therefore documented community fine-tunes; the paper says so in Limitations but the abstract does not (it says "dominated by community fine-tunes"). A cap of 40 models per root is applied; the largest roots have 39 and 37 primary models.
- Dependence: unit is the pair; models and roots are the dependence units; correctly identified.
- Leakage: accuracy is measured on the same items as the outcome; flagged in 05.
- Missingness: 41 excluded models "none replaced"; not tested for selection on lineage.

## Methods and statistics
See 05. Estimand clear after reading four subsections; a one-box statement is missing. Models: OLS with linear accuracy controls (pre-specified), alternatives post hoc. Simulation check pre-specified but leakage criterion narrowly missed at the strongest simulated effect (10.8%, expanded 12.6%): reported.

## Results
Order follows the questions; every checked number matches its source. Wording issues: "stable" (few effective clusters), "monotone gradient" (post hoc, confounded), "equivalence bound" (post hoc).

## Discussion and Limitations
Discussion repeats results and Related Work in several paragraphs; mechanisms flagged as hypotheses. Limitations (seven) are specific; missing: the two bootstrap runs differ; the positive pre-specified phi association; the paper's dependence on one benchmark version.

## Conclusion
Answers both RQs; adds no evidence; "stable across the analyses" should be aligned with the Limitations.

## Figures and tables, references, supplement
See 06 and 08. The supplement (31 pages) is not reviewed in this pass; the main text refers to the supplement 25 times (counted in the LaTeX source), so important evidence for the reader sits outside the page-limited paper.
