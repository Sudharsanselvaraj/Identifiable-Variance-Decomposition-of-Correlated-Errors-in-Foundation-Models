#!/usr/bin/env python3
"""Master audit: does the optimizer in CrossedREML inflate the Table SI share RMSEs?

Replicates scripts/run_precision_gate.py's Monte Carlo (shares simulated on the design, refit, RMSE of the family and era
shares) for the 16-, 22- and 47-model designs and the four scenarios, comparing on every replicate
  (a) the repository estimator (CrossedREML.fit, Nelder-Mead from theta = 0),
  (b) a global REML optimum of an independent dense likelihood (multi-start L-BFGS-B).
Reports how often (a) stops at a point whose restricted likelihood is worse than (b)'s by more than 1e-3, and the RMSEs.
Output: audit/outputs/reml_rmse.json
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

SCEN = {"A_lineage": (0.50, 0.20, 0.30), "B_era": (0.20, 0.50, 0.30), "C_balanced": (0.33, 0.33, 0.34), "D_low_signal": (0.10, 0.10, 0.80)}
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 200
rng = np.random.default_rng(7)


def dummies(lab):
    return pd.get_dummies(np.asarray(lab)).to_numpy(float)


def dense_obj(theta, y, Zs, GG):
    n = len(y)
    V = np.exp(theta[-1]) * np.eye(n) + sum(np.exp(t) * G for t, G in zip(theta[:-1], GG))
    Vi = np.linalg.inv(V)
    one = np.ones(n)
    s = one @ Vi @ one
    u = Vi @ one
    return 0.5 * (np.linalg.slogdet(V)[1] + np.log(s) + y @ Vi @ y - (u @ y) ** 2 / s)


cov = pd.read_csv(ROOT / "datasets/coverage/minimum_valid_population.csv")
obs16 = [("Llama", "2023Q1"), ("Phi", "2023Q2"), ("Mistral", "2023Q3"), ("Phi", "2023Q3"), ("Qwen", "2023Q3"), ("Phi", "2023Q4"),
         ("Phi", "2024Q2"), ("Phi", "2024Q4"), ("Mistral", "2025Q1"), ("Mistral", "2025Q1"), ("Gemma", "2025Q2"),
         ("Mistral", "2025Q2"), ("Phi", "2025Q2"), ("Mistral", "2025Q4"), ("Mistral", "2026Q1"), ("Gemma", "2026Q2")]
designs = {"obs16": obs16, "sel22": list(zip(cov[cov.kept].family, cov[cov.kept].quarter)), "cand47": list(zip(cov.family, cov.quarter))}
committed = pd.read_csv(ROOT / "results/precision_gate/precision_gate.csv").set_index(["design", "scenario"])
out = {}
for dname, d in designs.items():
    fam, era = zip(*d)
    zf, ze = dummies(fam), dummies(era)
    GG = [zf @ zf.T, ze @ ze.T]
    n = len(fam)
    for sname, sh in SCEN.items():
        est_rep, est_den, worse = [], [], 0
        for _ in range(REPS):
            y = zf @ rng.normal(0, np.sqrt(sh[0]), zf.shape[1]) + ze @ rng.normal(0, np.sqrt(sh[1]), ze.shape[1]) + rng.normal(0, np.sqrt(sh[2]), n)
            solver = CrossedREML(y, [zf, ze])
            th, _, _ = solver.fit()
            v = np.exp(th); est_rep.append(v / v.sum())
            f_rep = dense_obj(np.clip(th, -12, 3), y, [zf, ze], GG)
            best = None
            for st in (np.zeros(3), np.array([-1.0, -1.0, 0.0]), np.array([-2.0, -2.0, -1.0]), np.array([0.0, -3.0, -1.0]), np.array([-3.0, 0.0, -1.0])):
                r = minimize(dense_obj, st, args=(y, [zf, ze], GG), method="L-BFGS-B", bounds=[(-12, 3)] * 3)
                if best is None or r.fun < best.fun:
                    best = r
            v2 = np.exp(best.x); est_den.append(v2 / v2.sum())
            worse += (f_rep - best.fun) > 1e-3
        e1, e2 = np.array(est_rep), np.array(est_den)
        tr = np.array(sh)
        rm = lambda e: [float(np.sqrt(((e[:, k] - tr[k]) ** 2).mean())) for k in (0, 1)]  # noqa: E731
        c = committed.loc[(dname, sname)]
        out[f"{dname}|{sname}"] = {"reps": REPS, "repo_suboptimal_share": worse / REPS, "rmse_repo": rm(e1), "rmse_global_reml": rm(e2),
                                   "committed_rmse": [float(c.rmse_share_family), float(c.rmse_share_era)]}
        print(f"{dname:7s} {sname:13s} optimizer worse than global REML in {100*worse/REPS:5.1f}% of reps | RMSE family/era: repo {rm(e1)[0]:.3f}/{rm(e1)[1]:.3f}"
              f"  global {rm(e2)[0]:.3f}/{rm(e2)[1]:.3f}  committed {c.rmse_share_family:.3f}/{c.rmse_share_era:.3f}", flush=True)
(ROOT / "audit/outputs/reml_rmse.json").write_text(json.dumps(out, indent=1))
