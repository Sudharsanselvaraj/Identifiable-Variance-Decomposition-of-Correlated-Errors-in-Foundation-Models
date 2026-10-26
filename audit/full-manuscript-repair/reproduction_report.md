# Reproduction report (Stage B, partial)

Run in a scratch copy (373 MB, committed results untouched). Command: `python3 scripts/run_exp04_final.py` (exit 0; RuntimeWarnings from overflow in a phi matmul; documented below).

| Result | Manuscript | Recomputed | Difference | Source | Status |
|---|---:|---:|---:|---|---|
| 12 pre-specified analyses (`prereg_12.csv`) | committed | reproduced | max abs 0.0 (script reports 9.9e-17 vs exp04_analysis) | run_exp04_final.py | reproduced |
| Inference audit (`inference_audit.csv`) | 13.29 pts, jackknife CI 10.78-15.80 | 0.132929 [0.107819, 0.158039] | 0.0 | same | reproduced |
| `model_flow`, `sample_exclusions`, `denominators`, `outcome_audit`, `extra_checks`, `exploratory_E1_E2` | committed | byte-identical | 0 | same | reproduced |
| `raw_vs_adjusted.csv` | committed | numerically identical (bytes differ) | 0.0 | same | reproduced |
| Same-root pairs, primary | 2,020 | 2,020 | 0 | prepared('primary') | reproduced |
| Pairs, primary | 173,755 | 173,755 | 0 | same | reproduced |
| Top-2 roots' same-root pairs | 1,407 | 1,407 (741+666) | 0 | same | reproduced |
| Roots with same-root pairs | 63 | 63 | 0 | same | reproduced |
| Sub-0.30 accuracy: 590 / 928 / 977 | 247 / - / 339 | 247 / 339 / 339 | 0 | per_model.csv | reproduced |

Not run: item-null, revision2, heterogeneity, revision3 (R7-R13), simulation gate audit, tables, figures 1-11 values. Those claims remain unverified here; committed outputs exist but were not recomputed.
Reproduction of the data download itself (11 GB) was not attempted; the frozen `.npz` files in the repository were used.

## Added 2026-10-26 (Stages C-E)

| Result | Manuscript / committed | Recomputed | Difference | Source | Status |
|---|---:|---:|---:|---|---|
| R11 simulation (7 scenarios x 200 reps, seed 11) | `results/exp04_revision3/R11.csv` | re-run to `stage_e/sim_R11_rerun.csv` | max rate diff 0; max mean-estimate diff 9e-17 over 42 matched rows | `scripts/audit_stage_e_sim.py` | reproduced |
| Attractor scenario false rejection | 27% / 31% | 27.0% (shared root), 31.0% (gap1-2) | 0 | R11 | reproduced |
| Strongest simulated same-month effect (lam_E 0.10) | 0.65 pts | 0.64 pts (0.006391) | rounding | R11 | reproduced |
| Same-root pairs by gap bin | 711/1004/259/45/1 | 711/1004/259/45/1 | 0 | stage_e/gap_support.csv | reproduced |
| Leave-two-largest-roots-out | 16.00 [12.80,19.10] | 15.95 [12.79,19.11] | 0.05 (rounded value in Fig. 10b is typed in the script) | stage_d | reproduced within rounding |
| Jackknife variance share, top-1 / top-5 root | 69% / 86% | 68.6% / 86.4% | <0.5 pt | stage_d | reproduced |
| Jackknife widening vs model CI (primary) | 39-63% | 62.8% | - | inference_audit.csv | primary reproduced; other samples not checked |
| Root bootstrap (B=999) | 11.4-19.6 | 11.5-18.2 (new seed) | Monte Carlo (paper: 11.4-18.8 at B=20,000) | stage_d | consistent |

Still not recomputed: item-null, revision2, heterogeneity, revision3 R7-R10/R12-R13, tables, per-figure plotted values, data download.
