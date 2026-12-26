#!/usr/bin/env python3
"""Stage E5: re-run the committed R11 simulation (seed 11, 200 reps) into the audit directory
and compare it with results/exp04_revision3/R11.csv, then add release-time effect sizes
(lam_E = 0.15, 0.20) so the observed coefficients can be placed on the simulated scale.
Output: audit/2026-10-26_full-manuscript-repair/stage_e/sim_*.csv. Committed results are not touched.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
import run_exp04_revision3 as R  # noqa: E402
from lineage_era.ollb.pair_gate import Truth  # noqa: E402

OUT = ROOT / "audit" / "full-manuscript-repair" / "stage_e"
OUT.mkdir(parents=True, exist_ok=True)
np.seterr(all="ignore")

df, info = R.r11(reps=200, K=1500, seed=11)
df.to_csv(OUT / "sim_R11_rerun.csv", index=False)
old = pd.read_csv(ROOT / "results/exp04_revision3/R11.csv")
key = ["scenario", "spec", "term"]
m = old.fillna({"scenario": ""}).merge(df.fillna({"scenario": ""}), on=key, suffixes=("_old", "_new"))
print("rows compared:", len(m), "max |rate diff|:", float((m.rate_old - m.rate_new).abs().max()),
      "max |mean_estimate diff|:", float((m.mean_estimate_old - m.mean_estimate_new).abs().max()))

# extra effect sizes, same simulator and seed offset
orig = R.Truth
rows = []
d = R.prepared("primary")
import pandas as pd2
from lineage_era.ollb.pair_gate import design, month_index, ols_twoway, pair_agreement
pop = d["pop"]; rid = pd.factorize(pop.root)[0]; mon = month_index(pop.created_month)
rng = np.random.default_rng(111); theta = R.theta_for(d["acc"], rng)
for lam in (0.15, 0.20):
    est, rej = [], []
    for _ in range(200):
        ch = R.simulate(rid, mon, theta, Truth(lam_E=lam), 1500, rng, None)
        acc = (ch == 0).mean(1); i, j, y = pair_agreement(ch)
        X, names = design(i, j, rid, mon, acc); b, se = ols_twoway(X, y, i, j, len(pop))
        k = names.index("gap0"); est.append(b[k]); rej.append(abs(b[k] / se[k]) > 1.96)
    rows.append({"lam_E": lam, "reps": 200, "mean_gap0_pts": 100 * np.mean(est),
                 "mcse_pts": 100 * np.std(est, ddof=1) / np.sqrt(200), "rejection_rate": float(np.mean(rej))})
pd.DataFrame(rows).to_csv(OUT / "sim_extra_lamE.csv", index=False)
print(pd.DataFrame(rows))
