# Results

Committed outputs from which every number in the paper is generated. Tables are rebuilt by `scripts/make_exp04_tables.py`; figures by the pipeline in `analysis/figures/`.

**Status labels:** `primary` = fixed before any pair outcome was computed; `post hoc` = added after the first results; `validation` = data checks; `simulation` = design checks on simulated data; `generated` = rebuilt from other results; `WITHDRAWN` = earlier study, not used for current inference.

| Directory | Status | What it holds | Produced by |
|---|---|---|---|
| `exp04_rosters/`, `exp04_validation/` | validation | Sample freeze (SHA-256) and the per-model validation manifest the analysis reads | `scripts/compare_rosters.py`, `scripts/validation_report.py` |
| `pair_gate/` | simulation (planned) | Simulation check run before any pair outcome (chose the per-root cap) | `scripts/run_pair_gate.py` |
| `exp04_analysis/` | primary | The 12 analyses fixed before any pair outcome, as first committed (commit `679c5b7`) | historical commit outputs |
| `exp04_final/` | primary + post hoc | The 12 analyses reproduced and diffed (`prereg/`), plus the inference and outcome audits added after the first results | `scripts/run_exp04_final.py` |
| `exp04_item_null/` | post hoc | Item-difficulty-aware nulls | `scripts/run_exp04_item_null.py` |
| `pair_gate_audit/`, `pair_gate_*.log` | simulation (post hoc) | 500-replicate re-run of the simulation check | `scripts/run_pair_gate_audit.py` |
| `exp04_revision2/` | post hoc | Timing, dose-response, CAPA and data-quality checks | `scripts/run_exp04_revision2.py` |
| `exp04_heterogeneity/` | post hoc | Heterogeneity by root, capability and subject; lineage detection | `scripts/run_exp04_heterogeneity.py` |
| `exp04_revision3/` | post hoc | R7-R13: flexible accuracy control, item fixed effects, bootstrap, permutation, MMLU-Redux, accuracy-matched pairs | `scripts/run_exp04_revision3.py`, `run_exp04_matched_followup.py` |
| `exp04_audit_followup/` | post hoc | Largest-root influence, same-uploader control | `scripts/run_exp04_audit_followup.py` |
| `exp04_same_architecture/` | post hoc | Shared-root coefficient among models of the same architecture and of similar size (main paper Table II) | `scripts/run_exp04_same_architecture.py` |
| `exp04_fewcluster/` | post hoc | Few-cluster t-reference intervals with df = G_eff and G_eff - 1, and per-root jackknife variance shares | `scripts/run_fewcluster_intervals.py` |
| `exp04_bootstrap_unified/` | post hoc | One saved-draw root bootstrap (seed 20261010, 999 draws; reproduces `exp04_revision3/R10.csv`) and jackknife intervals for the WLS and phi outcomes | `python -m analysis.figures.unified_bootstrap`, `python -m analysis.figures.jackknife_outcomes` |
| `precision_gate/` | simulation | Per-model precision analysis that motivates the pair-level design (Supplementary S1) | `scripts/run_precision_gate.py` |
| `figures/` | generated | Figure outputs of the redesign rounds (`redesign_v3` to `redesign_v9`); only the panels referenced by the manuscript are canonical (see `audit/2026-10-27_repository-cleanup/figure_asset_map.csv`) | `analysis/figures/` |
| `design_space/` | **WITHDRAWN** | Design-space sweep of the earlier per-model study | `scripts/run_design_space_sweep.py` |
| `phase2_empirical/`, `runpod_audit/` | **WITHDRAWN** | Earlier per-model evaluation: every per-question output is invalid (extraction read only option A's log-likelihood) | not reproducible; kept as history |
| `withdrawn_study_dryrun/` (`phase1/`, `phase2_sim_dryrun/`) | **WITHDRAWN** | Simulated dry-run outputs of the earlier per-model study (moved from `src/results/` on 26 Dec 2026) | `src/lineage_era/phase1_simulation.py`, `src/lineage_era/test_error_similarity.py` |

**Do not cite the WITHDRAWN rows as evidence for the current paper.** `phase2_empirical/INVALID_DO_NOT_USE.md` and Supplementary Sections S2 and S7 explain why.

Folders not listed here follow the `exp04_*` pattern and are covered by [`../RESEARCH_STATUS.md`](../RESEARCH_STATUS.md).
