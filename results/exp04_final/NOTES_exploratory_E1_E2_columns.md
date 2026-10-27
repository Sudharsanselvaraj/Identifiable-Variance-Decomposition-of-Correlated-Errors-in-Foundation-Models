# Column notes for `exploratory_E1_E2.csv` (audit items A-17 / D-02)

The CSV itself is unchanged (its header names are read by `scripts/make_exp04_tables.py` and `scripts/make_exp04_figures.py`, and
`run_exp04_final.py` checks it against the committed copy). This note labels the columns instead.

- Every column of this file is estimated **with the S1 covariate** (total-variation distance between the two models' option distributions) in the design, which is why primary same-month appears here as +0.0100 (root-cl) but as +0.0039 in the pre-specified table (model without S1).
- `same_root (model-cl)`, `same_root (root-cl)`, `gap0 (root-cl)`: shared-root and same-month coefficients with S1; the parentheses hold the SE of the cluster type shown.
- `same_root +size/arch`, `gap0 +size/arch`, `same_arch`: the same model plus the size and same-architecture controls (E1/E2, exploratory).
- `matches_committed`: whether the non-root-clustered columns equal the committed 679c5b7 values. The two `(root-cl)` columns were recomputed after the 2026-10-09 estimator correction (see `pair_gate.ols_twoway`), so they are excluded from that comparison.
