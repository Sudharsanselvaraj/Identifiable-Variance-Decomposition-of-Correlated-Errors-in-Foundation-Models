# Reviewer 1: novelty and scientific contribution

(Based on the manuscript and the checks in 04 and 08; not an invented review of the actual submission.)

**Summary of the contribution.** The paper studies, for 590 (and 928) open-weight models on the first Open LLM Leaderboard, whether two models that share a declared lineage root choose the same wrong MMLU option more often than unrelated models of equal accuracy and release gap. The answer is about 13.3 percentage points (jackknife 95% CI 10.8-15.8). Release proximity is found to have no stable association under the pre-specified model.

**Major concerns.**
1. The central finding is a refinement of Kim et al. (ICML 2025), who regress pairwise error agreement on shared base architecture and provider for Hugging Face models and include a "generation" covariate. The manuscript acknowledges this, but the Introduction opens as if the lineage question were open. The authors should state exactly which parts of Kim et al. are extended (finer lineage variable, release-gap bins, item validation, dependence-aware inference) and show the comparison in Table I.
2. Inheritance of behaviour along lineages is established for performance and internal structure (Tamura et al.; Choi et al.). The paper should explain why inheritance of wrong-option choice is surprising or informative beyond confirmation.
3. The release-timing finding is inconclusive: poor support for the long-gap reference group, a positive pre-specified secondary outcome, a positive accuracy-matched estimate and negative S2 estimates. A conclusion of "no stable evidence" is not a contribution unless the paper shows what effect size would have been detectable; the post hoc bounds are not a pre-specified margin.
4. Generality: one benchmark and leaderboard version, 10% of leaderboard entries. The v2 replication is marked "Not done".

**Minor concerns.** The Introduction digression about the withdrawn earlier study; Table I rows not verifiably accurate; several citations rely on 2026 preprints.

**Closest prior work.** Kim et al. 2025 (verified); Bradley 2024 (verified); Li and Hai 2026 (20 open-weight models, family association with interval including zero); Hossain et al. 2026 (suggestive recency link); Tamura et al. 2025; Choi et al. 2026.

**Novelty threats.** See 04 (ranked list of five).

**Missing comparisons.** Kim et al.'s generation coefficient (0.0031) against this paper's same-month coefficient; a comparison of the lineage contrast with the architecture dummy under the same specification (E2 partly does: same_arch +0.0027).

**Required revisions.** Reposition as an empirical refinement; add a systematic related-work search; add the Kim et al. comparison; state hypotheses.

**Questions for the authors.** Why not 10-option MMLU-Pro-style data? Does the lineage effect survive on leaderboard v2? Which alternative explanation (shared fine-tuning data, tokenizer) can the data distinguish?

**Provisional recommendation.** Major revision.
