# Analysis opportunities

Classes: A directly supported; B supported after reproducible preprocessing; C needs new data; D not justified. Ranked by scientific importance, feasibility and risk. All new analyses are post hoc and must be labelled so; none changes a pre-specified result.

| # | Analysis | Class | Question | Method and dependence | Multiplicity / bias | Cost | Decision |
|---|---|---|---|---|---|---|---|
| 1 | Confidence curves and effective-cluster summary for the lineage coefficient | A | How sensitive is the uncertainty to the dependence unit? | Same OLS; model-, root-dyadic, jackknife (normal and t), root bootstrap (B=999, fixed seed) | One coefficient, five interval methods; no testing | minutes | Do (FE2) |
| 2 | Leave-k-largest-roots-out (k = 0..5) | A | Does the estimate depend on the few dominant roots? | Refit without all pairs touching the k roots; jackknife over the rest | Order fixed by pair count, stated | seconds | Do (FE2c) |
| 3 | Gap-bin support and alternative timing specifications | A | Is release timing identified? | Support table; cells; common support; reference 6-11; overlap weights (done in Stage E) | Several specifications, none selected; reported as a set | done | Plot (FE5) |
| 4 | Raw agreement differences by gap bin with root-jackknife intervals | A | Is the raw lineage gap consistent across bins, with honest intervals? | Mean difference per bin; delete-one-root | Descriptive | seconds | Do (FE3) |
| 5 | Agreement along the accuracy axis (binned means by relation) | A | Does the lineage gap persist at matched accuracy? | Binned means by accuracy-sum decile and relation; jackknife per bin | Descriptive; not adjusted for gap | seconds | Do (FE4) |
| 6 | Per-root coefficients for all 63 roots, reproduced | B | Is heterogeneity driven by a few roots? | One joint regression, model-level dyadic SEs (as `run_exp04_revision3.r8`); validate against R8 (pooled 16.6, tau 7.9) | Post hoc; small-root estimates imprecise | seconds | Do (FE6a) |
| 7 | Per-subject coefficients as a ranked dot plot | A | Is the lineage effect present in every subject? | From `per_subject.csv` | 57 subjects: descriptive, no tests added | none | Do (FE6c) |
| 8 | Specification-curve table with an explicit SE-type column | A | Do SE types change conclusions across the specification space? | Assemble from `prereg_12.csv`, `R7.csv`, `revision2.csv` | Space is the union of earlier analyses | small | Do (FE7) |
| 9 | Item-level error concentration (which items drive same-wrong-option agreement) | B | Is agreement concentrated in few items or distractors? | Needs per-item agreement from the `.npz` files; item as cluster | Subject structure; exploratory | medium | Defer: not needed for current claims |
| 10 | Calibration or discrimination of agreement | D | n/a | The study has no predictive model | n/a | n/a | Do not do |
| 11 | Ensemble gain vs lineage diversity | C | Does lineage diversity improve voting? | Needs ensemble evaluations not in the repository | n/a | needs new runs | Out of scope; stays a stated hypothesis |
| 12 | Same-organisation or shared-fine-tuning-data covariate | C | Does organisation explain the lineage effect? | Metadata not in repository beyond Hub namespace | n/a | needs data collection | Not done |
| 13 | Time-series or trend model of release effects | D | Period spans 29 months with nested eras | Would repeat the timing analysis | n/a | n/a | Do not do |
