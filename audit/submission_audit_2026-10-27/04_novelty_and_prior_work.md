# 04 Novelty and prior-work challenge

Method: reading of the manuscript's Related Work and Table I; six web searches (standard and extended) on lineage/base-model error agreement, release-date effects, and dyadic regression on model pairs; full-text or HTML inspection of Kim et al. (2025), Bradley (2024), Li and Hai (2026) and Hossain et al. (2026); abstract-level reading of ten more papers; venue checks for six conference papers. **This was not a systematic literature search.** A negative search result does not establish that no prior work exists.

## Decomposition of the claimed contribution
| Type | Claim | Assessment |
|---|---|---|
| Problem | do related models share errors, and is it lineage or era? | the shared-error problem is established (Kim 2025; Bradley 2024; Goel 2025); the lineage-versus-era framing is the paper's own |
| Research question | RQ1 lineage, RQ2 release proximity at equal accuracy | a refinement of Kim et al.'s regression with a different lineage variable and an explicit time-gap predictor |
| Conceptual | lineage and era are entangled (a fine-tune is always later than its base); identifiability study | genuine, and supported by the same-root-pair gap counts (711/1,004/259/45/1) and the simulation check |
| Methodological | dyadic SEs, root jackknife/bootstrap, item-level validation | standard tools applied; documentation, not novelty |
| Statistical/theoretical | none claimed | n/a |
| Empirical | 13.3-point shared-root association; no stable timing association | empirical refinement of a known effect; the timing result is inconclusive |
| Dataset/benchmark | validated predictions for 977 models | derived data, not redistributed |
| Practical | caution about independent confirmation by related models | hypothesis only; not tested |
| Reproducibility | frozen lists, hashes, scripts | credible; no licence |

## Attempts to falsify the novelty claims
- *Artefact?* The association could follow from near-chance models choosing the same letters (S1 and S2 address this: 12.0 under S2) and from shared answer-key errors (MMLU-Redux checks: 12.9-13.5). It does not follow from item difficulty (N1a/N1b leave it at 13.3).
- *Sampling design?* Only 721 of 6,896 leaderboard entries are eligible; the sample is documented community fine-tunes. The result applies to that population.
- *Already established?* The direction (shared base architecture or provider raises agreement) is in Kim et al. 2025; the manuscript acknowledges this ("We do not claim to be the first").
- *Benchmark-dependent?* One benchmark (MMLU, 4 options), one leaderboard version. Kim et al.'s data use v2 (10 options): the same estimand was not replicated on that version (gated).
- *Alternative definitions?* Root definition (declared root with documented collapses), timing definition (upload month; root release month post hoc), outcome variants (phi, CAPA, nulls) all give a positive lineage association; timing is definition-sensitive.
- *General mechanism or association?* Association only; no mechanism tested.

## Established knowledge versus contribution
- Established: shared-error phenomenon; more accurate and newer models more correlated; family/provider predicts agreement (Kim 2025); behaviours are inherited along lineages (Tamura, Choi).
- New application of known methods: dyadic regression with root-level resampling on LLM pairs.
- New combination: lineage and release gap in one pair model at equal accuracy.
- Genuinely new empirical finding: a quantified 13.3-point shared-root contrast on validated v1-leaderboard predictions, with a graded within-root pattern (post hoc) and a documented lack of identifiability for timing within lineage.
- Unverifiable from available evidence: that no prior study combines lineage and release timing at the pair level (searches found none, not exhaustive).

## Ranked novelty risks
1. **Incremental over Kim et al. (2025).** They already regress pairwise error agreement on shared architecture, provider and a generation covariate for Hugging Face models; the paper's improvement is the lineage variable and inference.
2. **Release-timing result is weak and not new in direction.** Kim et al. report that newer models are more correlated; this paper finds no stable evidence, with poor support; the contrast needs a precise explanation (different variables, population and controls).
3. **Inheritance is the expected result.** Lineage-based inheritance has been shown for performance and internal heads; one more trait is a modest advance.
4. **Contemporary 2026 preprints on families and recency** (Li and Hai; Hossain et al.; Tieman and Markou; Kim D.) may make the contribution look narrower and may be updated; a systematic search before submission is needed.
5. **Scope.** One benchmark, one leaderboard version, 10% of leaderboard entries, observational: novelty claims depend on the population.

## Recommendation (no changes made)
State the novelty as an empirical refinement with identifiability analysis; add a table row for Kim et al.'s release/generation covariate; run a systematic search and cite or distinguish the 2026 preprints before submission.
