# Reviewer 2: methods and statistical validity

**Estimand clarity.** The shared-root coefficient is a conditional association: equal gap bin and linear accuracy sum and difference. Accuracy is plausibly on the causal pathway; 53% of the raw contrast (28.3) disappears after adjustment. The paper reports both, which is appropriate, but the abstract should state in one clause that 13.3 is accuracy-adjusted.

**Design validity.** Lineage and timing are separated mainly among different-root pairs (the reference group has 27,623 pairs, one same-root). Same-root pairs occur at gaps 0-11 months almost exclusively (711/1,004/259/45/1). The design cannot separate lineage from era within a lineage; the manuscript says so.

**Dependence structure.** Dyadic cluster-robust SEs handle shared models. Root-level dependence is addressed by root-dyadic clustering, a delete-one-root jackknife and a root bootstrap. With 63 informative roots, one carrying 69% of the jackknife variance (effective clusters 2.07), normal intervals are unreliable. The percentile bootstrap is better but not stable: two 999-draw runs give upper bounds 18.2 and 19.6, and a 20,000-draw run 18.8. The headline CI (10.8-15.8) is therefore plausibly too narrow at the upper end.

**Uncertainty.** Intervals are shown for all coefficients in the new figures. Per-subject CIs are model-level and too narrow (acknowledged). Per-root CIs are shown only for roots with >= 10 pairs.

**Prespecification.** Plan chronology is supported only by git dates (D-06). Amendment 3 used per-model accuracies seen during download. "12 pre-specified analyses" are variants of one estimand on overlapping data.

**Multiple testing.** Dozens of estimates, none corrected; the text avoids confirmatory language for post hoc ones.

**Robustness.** Broad but all on one sample and one outcome construction. A negative-control analysis (for example permuting root labels within upload quarter: R10, p = 0.001) is present.

**Alternative explanations.** Shared fine-tuning data or tokenizer; benchmark contamination; answer-letter bias in near-chance models (247 of 590 primary models are below 0.30 accuracy); selection of the 10% of models with declared parents. Each is mentioned or partly addressed (S1, S2, MMLU-Redux).

**Inference limits.** "No stable evidence for timing" is acceptable; "equivalence" is not established (post hoc bound, S2 interval excludes zero). The pre-specified phi outcome shows +0.0184 (correlation scale; 0.0097-0.0272).

**Required revisions.** (1) Use a single, documented bootstrap and report its Monte Carlo error. (2) Report the phi and WLS timing results in the abstract and Fig. 5. (3) Replace "equivalence bound" or justify a margin. (4) Cite and apply few-cluster methods. (5) State the estimand in one sentence. (6) Provide an independent timestamp for the plan.

**Provisional recommendation.** Major revision.
