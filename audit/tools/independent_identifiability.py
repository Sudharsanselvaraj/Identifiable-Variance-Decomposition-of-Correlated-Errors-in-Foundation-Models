#!/usr/bin/env python3
"""Master audit: independent recomputation of the identifiability quantities in Supplementary Table SI.

Separates the four notions the audit prompt asks to keep apart:
  (a) fixed-effects (mean-model) identifiability: rank of [1 | Z_F | Z_E] versus its number of columns p
  (b) numerical conditioning: kappa(X'X) over every choice of reference levels
  (c) covariance (variance-component) identifiability: rank of the basis {Z_F Z_F', Z_E Z_E', I}
  (d) reportability under the protocol (RMSE gate) - NOT recomputed here; that needs the REML Monte Carlo.

Designs are rebuilt from the paper's own tables / the coverage file, not from lineage_era:
  obs16, obs16_noLlama1   Supplementary Table SXV (models with a recorded run)
  cand47, sel22           datasets/coverage/minimum_valid_population.csv ('kept' flag marks the 22-model selection)
  nested72                six families of 12 models, each family in exactly one era (as described for the D3-style reference)
Output: audit/outputs/identifiability.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
summ = pd.read_csv(ROOT / "results/precision_gate/summary.csv").set_index("design")


def gate(fam, era):
    fam, era = np.asarray(fam), np.asarray(era)
    zf = pd.get_dummies(fam).to_numpy(float); ze = pd.get_dummies(era).to_numpy(float)
    p = 1 + zf.shape[1] - 1 + ze.shape[1] - 1
    X = np.column_stack([np.ones(len(fam)), zf[:, :-1], ze[:, :-1]])
    rank = int(np.linalg.matrix_rank(X))
    kap = []
    if rank == p:
        for i in range(zf.shape[1]):
            for j in range(ze.shape[1]):
                Xr = np.column_stack([np.ones(len(fam)), np.delete(zf, i, 1), np.delete(ze, j, 1)])
                kap.append(np.linalg.cond(Xr.T @ Xr))
    basis = np.stack([(zf @ zf.T).ravel(), (ze @ ze.T).ravel(), np.eye(len(fam)).ravel()])
    return {"n": len(fam), "families": zf.shape[1], "eras": ze.shape[1], "fe_rank": rank, "fe_p": p,
            "kappa_range": [float(min(kap)), float(max(kap))] if kap else None,
            "cov_basis_rank": int(np.linalg.matrix_rank(basis))}


obs16 = [("Llama", "2023Q1"), ("Phi", "2023Q2"), ("Mistral", "2023Q3"), ("Phi", "2023Q3"), ("Qwen", "2023Q3"), ("Phi", "2023Q4"),
         ("Phi", "2024Q2"), ("Phi", "2024Q4"), ("Mistral", "2025Q1"), ("Mistral", "2025Q1"), ("Gemma", "2025Q2"),
         ("Mistral", "2025Q2"), ("Phi", "2025Q2"), ("Mistral", "2025Q4"), ("Mistral", "2026Q1"), ("Gemma", "2026Q2")]
cov = pd.read_csv(ROOT / "datasets/coverage/minimum_valid_population.csv")
designs = {"obs16": obs16,
           "obs16_noLlama1": [x for x in obs16 if x != ("Llama", "2023Q1")],
           "sel22": list(zip(cov[cov.kept].family, cov[cov.kept].quarter)),
           "cand47": list(zip(cov.family, cov.quarter)),
           "nested72": [(f"F{f}", f"E{f}") for f in range(6) for _ in range(12)]}
out = {}
print(f"{'design':15s} {'n':>3s} {'fam':>3s} {'era':>3s} {'FE rank/p':>10s} {'kappa range':>16s} {'cov-basis':>9s} | committed: rank/p, kappa, basis")
for name, d in designs.items():
    g = gate(*zip(*d))
    s = summ.loc[name]
    out[name] = g | {"committed": {"fe_rank": int(s.fe_rank), "fe_p": int(s.fe_p), "kappa_min": float(s.fe_kappa_min_over_ref),
                                   "kappa_max": float(s.fe_kappa_max_over_ref), "basis_rank": int(s.basis_rank),
                                   "n": int(s.n), "families": int(s.families), "eras": int(s.eras)}}
    kr = "singular" if g["kappa_range"] is None else f"{g['kappa_range'][0]:.0f}-{g['kappa_range'][1]:.0f}"
    print(f"{name:15s} {g['n']:3d} {g['families']:3d} {g['eras']:3d} {g['fe_rank']:>5d}/{g['fe_p']:<4d} {kr:>16s} {g['cov_basis_rank']:>7d}/3 | "
          f"{int(s.fe_rank)}/{int(s.fe_p)}, {s.fe_kappa_min_over_ref:.0f}-{s.fe_kappa_max_over_ref:.0f}, {int(s.basis_rank)}")
(ROOT / "audit/outputs/identifiability.json").write_text(json.dumps(out, indent=1))
