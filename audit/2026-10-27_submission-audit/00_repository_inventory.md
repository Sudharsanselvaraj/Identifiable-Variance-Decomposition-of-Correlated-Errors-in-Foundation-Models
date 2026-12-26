# 00 Repository and evidence inventory (audit pass of 27 Oct 2026)

Read-only audit: no manuscript, data, script, figure or Git state was modified. All new files are in this folder.
Two files, `audit/2026-10-27_submission-audit/earlier_drafts/00_repository_inventory.md` and `audit/2026-10-27_submission-audit/earlier_drafts/01_editorial_verdict.md`, already existed when this pass started (timestamps 09:55-09:56 on 27 Oct, provenance unknown, no other Claude session running, content unverified, one contains an unexpanded `$(date -Iseconds)`). They were NOT overwritten; this folder supersedes them for the purposes of this audit.

## State at start (observed)
| Item | Value | Evidence |
|---|---|---|
| Git branch | `feat/figure-engineering` (HEAD `e8c4e5d`, 26 Oct 2026) | `git branch`, `git log -1` |
| Working tree | 258 entries: 179 untracked, 50 staged-added, 11 deleted, 17 modified, 1 both | `git status --short` |
| Uncommitted manuscript work | yes: `paper/src/ieee_access_manuscript.tex`, `paper/src/supplement.tex`, all `paper/figures/*`, `submission/ieee_access/*` | `git status` |
| Tags | `manuscript-v1-16model`, `manuscript-v2-exp04`, `manuscript-v3`, `manuscript-v3-dev`, `manuscript-v5`, `manuscript-v6`, `submission-candidate` | `git tag` |
| Commits | 181 | `git log --oneline | wc -l` |
| Main source | `paper/src/ieee_access_manuscript.tex` (830 lines, class `ieeeaccess`, 11 packages) | read |
| Compiled PDF | `paper/build/ieee_access_manuscript.pdf`, **20 pages** (27 Oct 08:55); upload copy `submission/ieee_access/upload/ieee_access_manuscript.pdf`, 20 pages | `pdfinfo` |
| Supplement | `paper/src/supplement.tex` -> `paper/build/supplement.pdf`, 31 pages (built 26 Oct, before the 27 Oct manuscript edits) | `pdfinfo` |
| Bibliography | embedded `thebibliography`, 40 entries, all cited, none missing | script |
| Tables | 5 in main text (3 via `\tabinput` from `paper/tables/`), 26 table files total | read |
| Figures | 25 float environments in the main text; 24 panel PDFs + `fig_pipeline.pdf` | `grep` |
| Equations | 3 numbered (Eq. 1 outcome, Eq. 2 pair model, Eq. 3 dyadic variance) | read |
| Main-text words | about 9,000 words excluding floats and references | script |

## Manuscript structure (current)
Introduction (Research Questions, Contributions) / Related Work / Data and Lineage (Source and Validation; Lineage and Release Timing; Samples; Data Quality; How Lineage and Release Timing Overlap) / Study Design (Why Pairs; Outcome; Pair Model; Secondary Outcomes and Null Models; Inference; Analysis Plan and Deviations; Simulation Check) / Results (Raw Pattern; Primary Result; Adjusting for Accuracy; Release Timing in Detail; Robustness; Lineage Dose-Response; Where the Lineage Association Comes From) / Discussion / Limitations / Conclusion / Data Availability / Acknowledgment / References / 6 biographies.
Floats: Fig. 1 (pipeline), Figs. 2a-2c, 3a-3e, 4a-4d, 5a-5e, 6a-6g; Tables I (prior work), II (samples), III (analysis status), IV (pre-specified analyses), V (robustness).

## Source artifacts located
- Analysis scripts: `scripts/run_exp04_final.py` (pre-specified 12 analyses, inference audit, outcome audit), `run_exp04_heterogeneity.py`, `run_exp04_item_null.py`, `run_exp04_revision2.py`, `run_exp04_revision3.py` (R7-R13), `run_exp04_audit_followup.py`, `run_pair_gate*.py`; library `src/lineage_era/ollb/`.
- Figure code: `analysis/figures/` (style, data loader, `redesign/rd6_*`, `rd7_*`, `rd8_*`), `scripts/make_exp04_figures.py` (Fig. 1).
- Results: `results/exp04_final`, `exp04_heterogeneity`, `exp04_revision2`, `exp04_revision3`, `exp04_item_null`, `exp04_audit_followup`, `exp04_validation`, `results/figures/data`, `results/figures/redesign_v3/data`, `redesign_v7`, `redesign_v8`.
- Plan: `docs/05_Experiments/Exp04_Leaderboard_Lineage_Era.md` (plan + 3 amendments), `docs/REPRODUCIBILITY_CHECKLIST.md`, `docs/history/withdrawn-per-model-study/00_Project/*` (mostly the superseded 16-model study).
- Prior reviews: `audit/2026-10-16_master-audit/MASTER_AUDIT_REPORT.md` (16 Oct), `audit/*.md`, `docs/PEER_REVIEW*.md`, `docs/figure-engineering/round6-reference-style.md`, `round7-audit-plan.md`.
- Tests: `analysis/figures/test_*.py` (60 pass as of the last figure run this session); `pyproject.toml` pytest `testpaths = ["src/lineage_era"]` (the figure tests are not in the default test path); no `LICENSE` file in the repository root.
- Not located: frozen item-level answer files (`datasets/ollb/...`, not redistributed by design); external registration (none exists).

## Traceability map (claim -> location -> table/figure -> result file -> script -> data)
| Claim | Manuscript | Table/figure | Result file | Script | Data | Chain |
|---|---|---|---|---|---|---|
| 977 validated; 590/928 analysed | Abstract; Data | Fig. 1, Table II | `exp04_validation/per_model.csv`, `exp04_final/model_flow.csv` | `validation_report.py`, `run_exp04_final.py` | frozen lists + downloaded answers (not redistributed) | complete except raw data |
| 13.3 pt shared-root coefficient, CI 10.8-15.8 | Abstract; Results | Table IV, Fig. 6a | `exp04_final/prereg_12.csv`, `inference_audit.csv` | `run_exp04_final.py` | pair data | complete (recomputed jackknife from `delete_one_root.csv`) |
| Root bootstrap 11.4-19.6 | Abstract; Robustness | Fig. 6f | `exp04_revision3/R10.csv` (seed 20261010) | `run_exp04_revision3.py::r10` | pair data | complete, but figure/caption cite a different bootstrap (seed 20261026): see D-01 |
| No stable timing evidence | Abstract; Release Timing | Fig. 5d, Table IV | `fe5_gap0_specs.csv`, `revision2.csv`, `R13.csv` | `audit_stage_e_timing.py`, `run_exp04_revision2.py` | pair data | complete |
| Dose-response, heterogeneity, influence | Results | Figs. 6b-6e | `revision2.csv`, `R8.csv`, `heterogeneity.csv`, `per_subject.csv`, `delete_one_root.csv` | rev2/rev3/heterogeneity scripts | pair data | complete |
| Pre-specification chronology | Study Design | Table III | `git log` commit times | n/a | repository history | only as strong as the history (see 09) |

Complete numerical traceability for 45 claims is in `05_claim_traceability.csv`.
