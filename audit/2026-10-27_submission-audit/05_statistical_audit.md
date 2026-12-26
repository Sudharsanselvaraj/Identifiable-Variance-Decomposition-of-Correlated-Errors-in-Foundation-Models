# 05 Results and statistical integrity audit

Basis: 45 claims checked against result files (40 VERIFIED, 5 PARTIALLY VERIFIED, 0 contradicted; see `05_claim_traceability.csv`), the plan document `docs/05_Experiments/Exp04_Leaderboard_Lineage_Era.md`, the scripts `run_exp04_final.py`, `run_exp04_revision3.py`, `analysis/figures/stats.py`, and the manuscript text. Nothing was re-estimated from raw answer files; checks were recomputations from the pair loader and saved outputs.

## A. Primary estimand (VERIFIED, with caveats)
- Outcome: a_ij = share of jointly wrong items on which two models give the same wrong option (Eq. 1). Pair-level, 1,166-10,820 jointly wrong items per pair (median 4,109). Baseline 1/3 under uniform choice.
- Exposure: `same_root` (shared declared lineage root). Comparison: all different-root pairs, at equal release-gap bin and linear accuracy sum and difference.
- Unit: unordered model pair (173,755 pairs from 590 models, 351 roots). Weighting: each pair equal, so the two largest roots supply 1,407 of 2,020 same-root pairs and dominate.
- Estimate 0.1329 (model-level CI 0.1175-0.1484; root-dyadic 0.1138-0.1521; jackknife 0.1078-0.1580; bootstrap 0.1142-0.1964). Pre-specified: the point estimate and the model-level interval. The jackknife, root-level SEs and bootstrap are exploratory or post hoc, and the manuscript says so.
- Different estimands are reported side by side and correctly labelled: 28.3 (no accuracy terms), 14.2 (WLS by jointly wrong items), 16.6 (random effects over 16 roots), 25.3 (unweighted over 63 roots), 12.5 (option-chance outcome). They are not presented as interchangeable (Fig. 6a and 6b, Discussion).
- Caveat: accuracy terms are post-exposure variables (lineage may act through accuracy); the paper states this and shows the unadjusted 28.3 beside the adjusted 13.3. Roughly half of the raw contrast (53%) is removed by the accuracy controls, so the headline number is conditional by construction.
- Caveat: accuracy is computed on the same 14,042 MMLU items as the outcome; a mechanical relation between accuracy and a_ij (conditional on both wrong) cannot be excluded. The flexible-control checks (R7) move the estimate by at most 1.5 points.

## B. Pre-specified analyses (VERIFIED against the plan; independence limited)
- Plan (`Exp04_Leaderboard_Lineage_Era.md`), commits 898c223 (11:27), 6ef5daa (13:09), e233fc5 (14:44), results 679c5b7 (15:55) on 9 Oct 2026. Table III labels match the plan: OLS pair model with model-level dyadic SEs, phi secondary, tree distance secondary (first run after review), simulation check pre-specified.
- Amendment 3 (S1, S2) followed per-model accuracies seen during download; the manuscript says so. It enlarges the "12 pre-specified analyses" from the plan's two samples to 12 (three strictness variants x S1/S2 x two samples); these are variants of one estimand on overlapping data.
- The 12 analyses reproduce to 1e-16 (`prereg_12.csv`), which verifies code determinism, not scientific replication.
- Chronology evidence is git author dates only (see D-06).

## C. Robustness (VERIFIED, scope limited)
| Check | Threat addressed | Result | What remains |
|---|---|---|---|
| Omit two largest roots | domination by Llama-3-8B and Mistral-7B-v0.1 | 16.0 (12.8-19.1) | other roots could dominate; the delete-one range 13.10-14.36 shows no single root matters for the point estimate, but 69% of the jackknife variance is one root |
| Same uploader | developer-practice confounding | 12.9; 12.3 excluding 140 pairs | uploader proxied by Hub namespace |
| MMLU-Redux item sets | answer-key errors | 13.5 / 13.4 / 12.9 | covers 5,698 of 14,042 items only |
| Item fixed effects (R9) | hard-item composition | 14.2 | same sample |
| Accuracy specs (R7) | non-linear accuracy dependence | 11.9-14.8 | matched pairs use 28,170 pairs |
| Item-difficulty nulls (N1a, N1b, N2) | popularity of distractors | contrast unchanged (13.3); N2 co-failure 4.0 | N1a close to zero largely by construction (stated) |
| Data quality, config, cap-15 | duplicates, degenerate models, config errors | 12.8-14.6 | lineage not verified from weights |
All checks use the same 590-model sample and the same outcome construction; they test specific threats, not independent replication. The manuscript wording ("stable under the checks we ran") is appropriate; "stable across the analyses" in the conclusion is slightly broader.

## D. Release timing (partly supported; see D-03 and D-04)
- Support: reference group (>= 12 months) has 27,623 pairs, one within a root; S2 reference 1,470 pairs, none within a root; accuracy-sum SMD between gap bins and reference 0.3-1.4 (beyond the 0.25 flag, Fig. 5b). Lineage and timing are therefore separated mainly among different-root pairs.
- Pre-specified model: same-month +0.39 (model CI -0.29 to +1.06; jackknife -0.48 to +1.25). Across 7 specifications x 4 samples (`fe5_gap0_specs.csv`, recomputed) the jackknife interval includes zero in 25 of 28 cells; the three exceptions are the reference-group-accuracy-range specification in primary S2 (-2.33, -4.21 to -0.44) and expanded S2 (-1.58, -3.04 to -0.12) and reference = 6-11 months in expanded S2 (+0.94, +0.11 to +1.77). Separately, accuracy-matched pairs (R13, 28,170 pairs) give +3.3 (+1.4 to +5.2) in primary and +3.4 to +5.6 elsewhere, an interval excluding zero in three of four samples; this is the only analysis in the paper with a clearly positive same-month estimate under adjustment.
- Pre-specified secondary outcome (phi): same-month +0.0184 on the correlation scale, model-level CI +0.0097 to +0.0272 (outcome_audit.csv row 7); WLS by jointly wrong items +1.17 (model-level CI +0.16 to +2.17). These are statistically distinguishable from zero at model level (D-03).
- Equivalence: the manuscript's "equivalence bound" is the largest absolute value inside the 90% jackknife interval, computed post hoc (1.1, 1.3, 2.0-2.8). It is not a pre-specified smallest effect of interest and not a TOST against a justified margin; in primary S2 the 90% interval (-2.78 to -0.12) excludes zero, so S2 is not equivalent to zero. "No stable evidence" is the right wording; "no effect" is not supported and is not claimed.
- Joint upload + root-release model splits into +1.80 and -1.54 (collinear indicators; interpretation stated).

## E. Dependence and uncertainty
- Dyadic cluster-robust SEs (Eq. 3) handle shared models. Simulation audit: model-level SEs 3-5% too small, and the leakage criterion narrowly missed (10.8%, expanded 12.6%, criterion 10%). The manuscript reports this.
- Jackknife over 351 roots: only 63 roots contribute same-root pairs; one root carries 68.6% of the variance; effective cluster count 2.07. A normal interval from so few effective clusters is unreliable; the t-reference (62 df) interval 10.7-15.9 and the percentile bootstrap (asymmetric, up to 19.6) are provided. The bootstrap upper bound is itself unstable across runs (D-01).
- Degenerate or unstable estimates: per-root model-level SEs for roots with few pairs (round-5 note: p-values near 1e-300); the figures now omit intervals for roots with < 10 pairs. R13.csv contains one degenerate CI (+-224).
- Random-effects pooling uses 16 roots, I2 = 0.94, tau = 7.9 points: large heterogeneity; the pooled 16.6 is not a typical-root effect with a narrow interval.
- Subject-level intervals are model-level and acknowledged as too narrow (57 of 57 exclude zero; same-month 13 of 57 exclude zero, about 3 expected by chance).

## F. Multiple testing and flexibility
- The paper reports many estimates (Table III lists 15 status rows; `fe7_specs.csv` alone has 52 specification fits; `fe5_gap0_specs.csv` 32; plus per-root, per-subject and dose-response estimates). No multiplicity correction is applied or claimed. Status labels (pre-spec., amend., explor., post hoc, run after review) are explicit and match the commit chronology. The conclusion and abstract do not promote post hoc results to confirmatory evidence. Residual risk: the dose-response and heterogeneity results are described with inferential language ("monotone gradient", "present in every subject") although they are post hoc.

## G. Heterogeneity and dose-response
- Eligibility thresholds and counts verify: 63 roots with same-root pairs, 17 with >= 10 pairs, 16 with positive variance used in the random-effects pooling, 57 subjects, 5 roots with >= 10 pairs in every distance class.
- Dose-response across roots (18.5 / 13.6 / 11.5) is confounded with root composition (82 of 177 parent-child pairs come from small roots); within-root contrasts (5.5, 2.3) rest on 51 roots but five roots carry the raw gradients. The text says the gradient is "consistent with inheritance but does not isolate it".
- Capability: the stratum with weaker-model accuracy < 0.30 has 22.1 (13.8-30.4), nearly twice the pooled value (124 pairs); S2 removes these models and gives 12.0.

## H. Overall assessment
The headline numbers are numerically correct and consistently reported. The main statistical weakness is not an error but fragility of the uncertainty statement (2.1 effective clusters; two roots supply 70% of same-root pairs) and an interpretation of the timing result that omits the pre-specified phi outcome from the abstract. No result was contradicted by its source.
