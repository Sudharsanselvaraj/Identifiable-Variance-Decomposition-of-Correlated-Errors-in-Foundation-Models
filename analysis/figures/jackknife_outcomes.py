"""Delete-one-root jackknife for the WLS and phi outcomes (audit item: WLS/phi had model-level intervals only).
Same estimator as scripts/run_exp04_final.py::outcome_audit (point estimates must equal outcome_audit.csv) and the same jackknife as
scripts/run_exp04_final.py::jackknife_roots (95% CI = estimate +/- 1.96 SE). Output: results/exp04_bootstrap_unified/outcome_jackknife.csv.
Run: python -m analysis.figures.jackknife_outcomes
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data
from .stats import jackknife_betas, jackknife_se

OUT = data.ROOT / "results" / "exp04_bootstrap_unified" / "outcome_jackknife.csv"


def main():
    audit = data.csv("exp04_final/outcome_audit.csv")
    rows = []
    for pop in ("primary", "expanded"):
        d = data.pairs(pop)
        X, y, i, j, nb, rid, names = d["X"], d["y"], d["i"], d["j"], d["nb"], d["rid"], d["names"]
        W = (d["pred"] != d["gold"][None, :]).astype(np.float64)
        W -= W.mean(1, keepdims=True)
        sd = np.sqrt((W ** 2).mean(1))
        phi = (W @ W.T) / W.shape[1] / np.outer(sd, sd)
        sw = np.sqrt(nb / nb.mean())
        for label, key, Xv, yv in (("WLS, weight = jointly-wrong items", "wls", X * sw[:, None], y * sw),
                                   ("phi of error indicators (secondary)", "phi", X, phi[i, j])):
            b = np.linalg.lstsq(Xv, yv, rcond=None)[0]
            se = jackknife_se(jackknife_betas(Xv, yv, rid, i, j))
            for t in ("same_root", "gap0"):
                k = names.index(t)
                ref = audit[(audit.population == pop) & (audit.variant == label) & (audit.term == t)].iloc[0]
                rows.append(dict(population=pop, outcome=key, term=t, estimate=b[k], se_jackknife=se[k],
                                 ci_low=b[k] - 1.96 * se[k], ci_high=b[k] + 1.96 * se[k], roots=int(rid.max() + 1),
                                 matches_outcome_audit=bool(abs(b[k] - ref.estimate) < 1e-9)))
    df = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True); df.to_csv(OUT, index=False)
    print(df.to_string())


if __name__ == "__main__":
    main()
