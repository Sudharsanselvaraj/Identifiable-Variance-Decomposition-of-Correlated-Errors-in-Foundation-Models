# Scripts

Command-line entry points. Run them from the repository root (`python scripts/<name>.py`). The scripts read inputs from `datasets/` and write outputs to `results/<folder>/`; none of them overwrites another analysis's output. The paper cites several scripts by path, so file names here are kept stable.

**Status labels:** *pre-specified* = fixed in the analysis plan before any pair outcome was computed ([`docs/05_Experiments/Exp04_Leaderboard_Lineage_Era.md`](../docs/05_Experiments/Exp04_Leaderboard_Lineage_Era.md)); *post hoc* = added after the main results were known.

## 1. Data: rebuild and validate the inputs

Run in this order (the [`Makefile`](../Makefile) target `reproduce-full` runs the whole chain).

| Script | What it does |
|---|---|
| `fetch_v1_contents_meta.py` | Regenerates the leaderboard metadata table from the public source (not redistributed: no declared license) |
| `rebuild_frozen_lists.py` | Rebuilds the full frozen model lists from the public versions and checks them against the recorded SHA-256 hashes |
| `compare_rosters.py` | Freezes and compares the primary and expanded rosters (seed 0, at most 40 models per root) |
| `download_ollb_v1.py` | Downloads exactly the frozen samples' per-item answer files (about 11 GB), reference model first |
| `validation_report.py` | Reconciled per-model validation manifest, read by every analysis |
| `build_item_map.py` | Maps each leaderboard item to its row in `cais/mmlu` (needed for the MMLU-Redux and item analyses) |

## 2. Analyses of the current study

| Script | Status | Output folder |
|---|---|---|
| `run_pair_gate.py` | pre-specified simulation check (no real outcomes) | `results/pair_gate/` |
| `run_exp04_final.py` | pre-specified analyses, reproduced, plus inference and outcome audits | `results/exp04_final/` |
| `run_exp04_item_null.py` | post hoc: item-difficulty-aware nulls | `results/exp04_item_null/` |
| `run_pair_gate_audit.py` | post hoc: high-replication audit of the simulation check | `results/pair_gate_audit/` |
| `run_exp04_revision2.py` | post hoc: release timing, dose-response, data-quality checks | `results/exp04_revision2/` |
| `run_exp04_heterogeneity.py` | post hoc: heterogeneity across roots, lineage detection | `results/exp04_heterogeneity/` |
| `run_exp04_revision3.py` | post hoc: flexible accuracy control, item fixed effects, bootstrap, MMLU-Redux | `results/exp04_revision3/` |
| `run_exp04_matched_followup.py` | post hoc: accuracy-matched pairs | `results/exp04_revision3/R13.csv` |
| `run_exp04_audit_followup.py` | post hoc: largest-root influence, same-uploader control | `results/exp04_audit_followup/` |
| `run_exp04_same_architecture.py` | post hoc (Dec 2026): same-architecture and size-matched comparisons | `results/exp04_same_architecture/` |
| `run_fewcluster_intervals.py` | post hoc (Dec 2026): few-cluster *t* intervals, root variance shares | `results/exp04_fewcluster/` |

## 3. Tables and figures

| Script | What it does |
|---|---|
| `make_exp04_tables.py` | Every results table in `paper/tables/`, read from `results/` (`make -C paper tables`) |
| `make_exp04_figures.py` | The figure set behind `make -C paper figures` |
| `figures/build_current_figures.py` | Single driver for the current figures (`make figures`; see [`docs/figure-pipeline.md`](../docs/figure-pipeline.md)) |
| `make_advanced_figures_v2.py`, `advanced_figure_redesign.py` | Earlier figure-redesign rounds (kept; superseded by `analysis/figures/`) |

## 4. Audits and records

| Script | What it does |
|---|---|
| `audit_stage_d_inference.py`, `audit_stage_e_sim.py`, `audit_stage_e_timing.py` | Audit checks (post hoc) written to `audit/2026-10-26_full-manuscript-repair/` |
| `make_runpod_audit.py`, `extract_runpod_audit_log.py` | Execution audit of the earlier rented-GPU evaluation (supplement S7), written to `results/runpod_audit/` |
| `check_bibliography_order.py` | Checks that a manual bibliography follows first-citation order |
| `release/make_source_zip.py` | Builds a release source ZIP and checks it against the release boundary (`make source-zip`) |
| `scholar/` | Checks for the optional Claude Code research-workflow tooling (`.claude/`); not needed for reproduction |

## 5. Withdrawn per-model study (history)

`run_precision_gate.py`, `run_precision_scaling.py`, `run_design_space_sweep.py` and `regen_figs_8_9.py` belong to the earlier per-model study. `run_precision_gate.py` also produces the precision analysis used in supplement S1 (`results/precision_gate/`). See [`RESEARCH_STATUS.md`](../RESEARCH_STATUS.md).

## 6. Manuscript builders (need the manuscript source, which is not in this repository)

`make_master_manuscript.py`, `make_submission_package.py` and `build_submission_folder.py` build manuscript and submission files from a manuscript source that is kept outside the repository (release boundary of 27 Oct 2026). They stop with a message when it is absent.
