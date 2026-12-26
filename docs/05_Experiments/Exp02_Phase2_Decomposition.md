> **Terminology note:** "pre-registered" in this document means a dated, version-controlled plan in this repository, **not** external registration. The manuscript says "pre-specified". See [`docs/TERMINOLOGY_NOTE.md`](../TERMINOLOGY_NOTE.md).

> **Superseded: earlier study (notice added 2026-10-10).** This document belongs to the earlier per-model variance-decomposition study. That study's item-level predictions were invalid (the extraction code read only option A's log-likelihood) and its findings are withdrawn or corrected (Supplementary Section S2 of the current manuscript). It is kept as research history and is not evidence for the current pair-level study: see [RESEARCH_STATUS.md](../../RESEARCH_STATUS.md).

# Exp02 — Phase 2 Real-Data Decomposition

**Status:** INSTRUMENT BUILT — G1 PASSED (GO WITH CHANGES); G3 population gate
**PASS (22 of 47)**; path decided (fresh MMLU eval on the G3 subset, LPM-REML on
continuous per-model traits). Awaiting the GPU-host eval run; execution runbook
in [`RESEARCH_PROTOCOL.md`](../history/withdrawn-per-model-study/00_Project/RESEARCH_PROTOCOL.md) (Stage 2),
replacing the earlier external-data procurement plan (fresh-eval decision,
[`Research_Decision_Log.md`](../history/withdrawn-per-model-study/00_Project/Research_Decision_Log.md) 2026-08-03).
The G3 gate (decision log 2026-08-03, `analysis/population_optimizer.py`) showed
the 22-model minimum valid population clears the strict Phase 1 D2 bar (with
margin confirmation, register A25), so the run scope is the subset — not all 47.

## Purpose

Estimate θ_P (primary, observational) and θ_M (mechanistic, separate) on the connected
subset; produce the partition table; report the era-convergence trend as a table entry
(RQ3, RQ4, RQ5).

## Design

1. Assemble item-level response logs for the connected subset models
   (`docs/history/withdrawn-per-model-study/03_Data/Dataset_Inventory.md`) and **aggregate to a continuous
   per-model trait** (mean accuracy or IRT person ability over the common item
   set). Raw per-item Bernoulli responses are NOT the fitted outcome (Phase 1
   F4: era underpowered on binary at 47 models).
2. Build family × quarter design matrix from Phase 0 table + parent–offspring edges from
   technical reports/papers (`base_model` too sparse — 5 verified edges).
3. Fit the validated Phase 1 estimator: **LPM-REML (CrossedREML) on the
   continuous per-model trait**. Binomial GLMM only as a robustness check, with
   the F4 era-power caveat.
4. Report partition σ²_L / σ²_E / σ²_U with CIs as a table — not a headline.
5. Report θ_M separately on co-released cohorts and staggered fine-tune chains; never
   merge into θ_P (two-estimand rule).
6. **Secondary panel — error similarity** (observational, supporting; runs
   automatically after sensitivity when per-question samples exist): pairwise
   within- vs between-family error overlap on the shared item set, reported via a
   pre-registered chance-corrected measure (rule locks phi, not effect size; see
   `analysis/error_similarity.py` `evaluate_criteria` + `metric_selection.csv`),
   against the null ladder (matched-accuracy / item-difficulty / independence).
   Pre-registered in the decision log 2026-08-03.

## Data

Connected subset models, public item-level benchmark responses (primary
candidate: Kim et al. 2506.07962 public data, aggregated per model). Coverage,
contamination, and aggregation caveats in `Dataset_Inventory.md`.

## Intake validation + GPU-free dry-run

- `analysis/eval_check.py` validates the runbook output (CSV columns, exactly
  the expected connected-subset models — the full 47 by default or the G3
  22-row subset with `--manifest datasets/coverage/minimum_valid_population.csv` —
  acc/samples sanity, per-question JSONL row counts, `correct` values,
  common-item-set A15) and **aborts the pipeline with a precise message on any
  violation** (exit 3). Missing per-question samples are a warning, not a fail.
- `analysis/eval_simulate.py` writes shape-exact simulated eval output
  (`datasets/phase2_eval_results.sim.csv` + `eval_samples.sim/`) from a
  per-question DGP with known family/era/model effects on the accuracy scale,
  so the full real-data path runs GPU-free. Dry-run artifact:
  `results/withdrawn_study_dryrun/phase2_sim_dryrun/`. Single-seed share recovery is noisy at the
  6-family occupancy (register A21); round-trip checks use mean-over-seeds.
- `analysis/population_optimizer.py` (G3 gate) pre-validates the *design* on
  GPU-free fixed-design simulations before any spend; `test_population_optimizer.py`
  (11 tests) pins the gate invariants + runbook plumbing.
- Validated by `src/lineage_era/test_eval_check.py` (11 tests: validator
  pass/fail paths + round-trip).

## Metrics

Variance shares with CIs; per-item-set precision; era-convergence slope (table entry).

## Results

_(To be filled after run: `PHASE2_REPORT.md`.)_

## Interpretation / Failure

Interpreted against the Disconfirmability Register. Flat era-convergence = refuted
convergence; V_lineage|era ≈ 0 = lineage refuted; θ_M ≈ 0 = mechanistic lineage refuted;
θ_M nonzero with θ_P ≈ 0 = primary confounded by era.
