# Analysis: figure pipeline

[`figures/`](figures) is the reproducible pipeline for the current figures, with the tests that tie each figure and the paper's text to the committed result files.

| Path | Contents |
|---|---|
| `figures/fe1_overview.py` … `fe8_influence.py` | One module per figure family (overview, inference, distributions, accuracy, timing, heterogeneity, specification curve, influence) |
| `figures/redesign/` | Later redesign rounds (`rd10`–`rd13`) and their shared styles (`common4`–`common6`) |
| `figures/data.py`, `stats.py`, `style.py` | Shared data loading, statistics and plotting style |
| `figures/unified_bootstrap.py`, `jackknife_outcomes.py` | Saved bootstrap draws (seed 20261010, 999 draws) and jackknife intervals for the WLS and phi outcomes |
| `figures/run_all.py` | Regenerates every figure in the pipeline and runs its tests |
| `figures/test_*.py` | Figure and text-consistency tests (`python -m pytest analysis/figures`) |

Outputs go to `results/figures/`. Figures drawn from pair-level data need the rebuilt frozen inputs (see the [README](../README.md#full-reproduction)). The single driver for the current figure set is `make figures` ([`docs/figure-pipeline.md`](../docs/figure-pipeline.md)).
