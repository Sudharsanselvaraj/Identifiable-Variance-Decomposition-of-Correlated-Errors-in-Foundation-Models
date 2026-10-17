#!/usr/bin/env python3
"""Master audit: is lineage_era.analysis.reml.CrossedREML a correct REML estimator?

Independent dense implementation (no Woodbury):
    V(theta) = sum_j exp(theta_j) Z_j Z_j' + exp(theta_u) I ;  X = 1
    -2 l_R = log|V| + log(1' V^-1 1) + y' P y ,  P = V^-1 - V^-1 1 (1'V^-1 1)^-1 1' V^-1   (+ const)
Tests
  1. the repository's objective equals the dense objective at 300 random parameter vectors, on 5 designs
     (the 16-model, 22-model, 47-model and nested designs of Table SI plus a balanced 6x6 design);
  2. the maximised restricted likelihood: repository optimum vs a multi-start L-BFGS-B optimum of the dense objective
     (compare objective values: variance components can be on a flat ridge, the likelihood cannot);
  3. balanced crossed data: both agree with the two-way ANOVA method-of-moments estimates (REML = ANOVA there when all
     ANOVA components are positive).
Output: audit/outputs/reml_check.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from lineage_era.analysis.reml import CrossedREML  # noqa: E402

rng = np.random.default_rng(20261016)


def dense_obj(theta, y, Zs):
    n = len(y)
    V = np.exp(theta[-1]) * np.eye(n)
    for t, Z in zip(theta[:-1], Zs):
        V += np.exp(t) * Z @ Z.T
    Vi = np.linalg.inv(V)
    one = np.ones(n)
    s = one @ Vi @ one
    P = Vi - np.outer(Vi @ one, Vi @ one) / s
    return 0.5 * (np.linalg.slogdet(V)[1] + np.log(s) + y @ P @ y)


def dummies(labels):
    return pd.get_dummies(np.asarray(labels)).to_numpy(float)


cov = pd.read_csv(ROOT / "datasets/coverage/minimum_valid_population.csv")
obs16 = [("Llama", "2023Q1"), ("Phi", "2023Q2"), ("Mistral", "2023Q3"), ("Phi", "2023Q3"), ("Qwen", "2023Q3"), ("Phi", "2023Q4"),
         ("Phi", "2024Q2"), ("Phi", "2024Q4"), ("Mistral", "2025Q1"), ("Mistral", "2025Q1"), ("Gemma", "2025Q2"),
         ("Mistral", "2025Q2"), ("Phi", "2025Q2"), ("Mistral", "2025Q4"), ("Mistral", "2026Q1"), ("Gemma", "2026Q2")]
designs = {"obs16": obs16, "sel22": list(zip(cov[cov.kept].family, cov[cov.kept].quarter)),
           "cand47": list(zip(cov.family, cov.quarter)),
           "nested72": [(f"F{f}", f"E{f}") for f in range(6) for _ in range(12)],
           "balanced6x6x2": [(f"F{a}", f"E{b}") for a in range(6) for b in range(6) for _ in range(2)]}
out = {}
for name, d in designs.items():
    fam, era = zip(*d)
    Zs = [dummies(fam), dummies(era)]
    n = len(fam)
    # simulate with true variances 0.04, 0.02, residual 0.03
    y = 0.4 + Zs[0] @ rng.normal(0, 0.2, Zs[0].shape[1]) + Zs[1] @ rng.normal(0, 0.14, Zs[1].shape[1]) + rng.normal(0, 0.17, n)
    est = CrossedREML(y, Zs)
    # 1. objective equality at random theta
    diffs = []
    ref_off = None
    for _ in range(300):
        th = rng.normal(-2.5, 1.2, 3)
        a, b = est._objective(th), dense_obj(th, y, Zs)
        diffs.append(a - b)
    spread = float(np.ptp(diffs))   # constant offset allowed
    # 2. optimum comparison
    th_rep, opt, ok = est.fit()
    best = None
    for s0 in range(25):
        r = minimize(dense_obj, rng.normal(-2.5, 1.0, 3), args=(y, Zs), method="L-BFGS-B", bounds=[(-12, 3)] * 3)
        if best is None or r.fun < best.fun:
            best = r
    gap = float(est._objective(th_rep) - dense_obj(th_rep, y, Zs) + (np.mean(diffs) * -1) - (best.fun - dense_obj(best.x, y, Zs) + 0) * 0)
    obj_rep = dense_obj(th_rep, y, Zs)
    out[name] = {"n": n, "objective_offset_spread_over_300_thetas": spread, "repo_converged": ok,
                 "dense_objective_at_repo_optimum": float(obj_rep), "dense_objective_at_dense_optimum": float(best.fun),
                 "repo_minus_dense_objective": float(obj_rep - best.fun),
                 "repo_variances": np.exp(th_rep).round(5).tolist(), "dense_variances": np.exp(best.x).round(5).tolist()}
    print(f"{name:14s} n={n:3d}  objective(repo)-objective(dense) varies by {spread:.1e} over 300 thetas | optimum: repo {obj_rep:.6f} vs dense {best.fun:.6f} "
          f"(diff {obj_rep-best.fun:+.1e}) | var comps repo {np.exp(th_rep).round(4)} dense {np.exp(best.x).round(4)}")

# 3. balanced crossed ANOVA check, one observation per cell, large levels
a_, b_ = 10, 12
fam = np.repeat(np.arange(a_), b_); era = np.tile(np.arange(b_), a_)
Zs = [dummies(fam), dummies(era)]
y = 1 + Zs[0] @ rng.normal(0, 0.5, a_) + Zs[1] @ rng.normal(0, 0.4, b_) + rng.normal(0, 0.3, a_ * b_)
Y = y.reshape(a_, b_); gm = Y.mean()
msa = b_ * ((Y.mean(1) - gm) ** 2).sum() / (a_ - 1); msb = a_ * ((Y.mean(0) - gm) ** 2).sum() / (b_ - 1)
mse = ((Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm) ** 2).sum() / ((a_ - 1) * (b_ - 1))
anova = [(msa - mse) / b_, (msb - mse) / a_, mse]
th, _, ok = CrossedREML(y, Zs).fit()
out["anova_balanced"] = {"anova": [float(v) for v in anova], "repo_reml": np.exp(th).tolist(), "converged": ok}
print("balanced 10x12 ANOVA vs repo REML:", np.round(anova, 4), np.round(np.exp(th), 4))
(ROOT / "audit/outputs/reml_check.json").write_text(json.dumps(out, indent=1))
