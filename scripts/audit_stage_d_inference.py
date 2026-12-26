#!/usr/bin/env python3
"""Stage D inference checks for the shared-root coefficient (audit, post hoc).

Everything here is exploratory and added after the main results were known.
It reads frozen data through run_exp04_final.prepared and writes only to
audit/2026-10-26_full-manuscript-repair/stage_d/.

  D2  audit of the delete-one-root jackknife (cluster count, informative roots)
  D3  t-reference intervals; studentized root bootstrap (bootstrap-t)
  D4  jackknife variance shares, effective number of clusters, leave-two-out

Wild-cluster bootstrap is not run: a pair belongs to two root clusters, so
there is no single cluster-level score to reweight (see the report).

Usage: python3 scripts/audit_stage_d_inference.py [--boot B] [--seed S]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, t as tdist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from lineage_era.ollb.pair_gate import design, month_index, ols_twoway, root_bootstrap_pairs  # noqa: E402
from run_exp04_final import jackknife_roots, prepared  # noqa: E402

OUT = ROOT / "audit" / "full-manuscript-repair" / "stage_d"


def jackknife_betas(X, y, rid, i, j):
    G = rid.max() + 1
    XtX, Xty = X.T @ X, X.T @ y
    B = []
    for g in range(G):
        m = (rid[i] == g) | (rid[j] == g)
        B.append(np.linalg.solve(XtX - X[m].T @ X[m], Xty - X[m].T @ y[m]))
    return np.array(B)


def one_population(pop_name, boot_B, seed):
    d = prepared(pop_name)
    X, y, i, j, rid = d["X"], d["y"], d["i"], d["j"], d["rid"]
    k = d["names"].index("same_root")
    N, G = len(d["pop"]), int(rid.max() + 1)
    b, se_model = ols_twoway(X, y, i, j, N)
    _, se_root = ols_twoway(X, y, rid[i], rid[j], G)
    B = jackknife_betas(X, y, rid, i, j)
    se_jk = np.sqrt((G - 1) / G * ((B - B.mean(0)) ** 2).sum(0))
    out = {"population": pop_name, "models": N, "roots": G, "pairs": int(len(y)),
           "estimate": float(b[k]), "se_model": float(se_model[k]),
           "se_root": float(se_root[k]), "se_jackknife": float(se_jk[k])}

    # D2: how many clusters carry information about same_root
    same = rid[i] == rid[j]
    per_root_same = pd.Series(rid[i][same]).value_counts()
    out["roots_with_same_root_pairs"] = int(len(per_root_same))
    out["roots_with_ge10_same_root_pairs"] = int((per_root_same >= 10).sum())
    out["same_root_pairs"] = int(same.sum())
    out["psd_adjustment_in_dyadic_estimator"] = False  # ols_twoway clips only negative diagonal variances

    # D4: jackknife variance shares
    contrib = (G - 1) / G * (B[:, k] - B[:, k].mean()) ** 2
    share = contrib / contrib.sum()
    order = np.argsort(-share)
    names = d["pop"].groupby(rid)["root"].first()
    out["jk_variance_share_top1"] = float(share[order[0]])
    out["jk_variance_share_top5"] = float(share[order[:5]].sum())
    out["jk_variance_share_top10"] = float(share[order[:10]].sum())
    out["jk_top_roots"] = [(str(names.iloc[g]), float(share[g]), int(per_root_same.get(g, 0))) for g in order[:5]]
    out["effective_clusters_1_over_sum_share_sq"] = float(1 / (share ** 2).sum())

    # D3: t-reference intervals around the point estimate with the jackknife SE
    for label, df in [("df=roots with same-root pairs-1", out["roots_with_same_root_pairs"] - 1),
                      ("df=roots with >=10 same-root pairs-1", out["roots_with_ge10_same_root_pairs"] - 1),
                      ("df=effective clusters-1", out["effective_clusters_1_over_sum_share_sq"] - 1),
                      ("df=all roots-1", G - 1)]:
        q = tdist.ppf(0.975, df)
        out.setdefault("t_intervals", {})[label] = [float(b[k] - q * se_jk[k]), float(b[k] + q * se_jk[k]), float(df)]
    out["normal_jackknife"] = [float(b[k] - 1.96 * se_jk[k]), float(b[k] + 1.96 * se_jk[k])]
    out["normal_model"] = [float(b[k] - 1.96 * se_model[k]), float(b[k] + 1.96 * se_model[k])]
    out["normal_root_dyadic"] = [float(b[k] - 1.96 * se_root[k]), float(b[k] + 1.96 * se_root[k])]

    # D4: leave the two largest roots out (all pairs touching either), jackknife over the rest
    top2 = per_root_same.index[:2].tolist()
    keep = ~(np.isin(rid[i], top2) | np.isin(rid[j], top2))
    Xk, yk, ik, jk_ = X[keep], y[keep], i[keep], j[keep]
    bk = np.linalg.lstsq(Xk, yk, rcond=None)[0]
    sek = jackknife_roots(Xk, yk, rid, ik, jk_)
    out["leave_two_largest"] = {"roots": [str(names.iloc[g]) for g in top2], "pairs": int(keep.sum()),
                                "estimate": float(bk[k]), "ci_low": float(bk[k] - 1.96 * sek[k]),
                                "ci_high": float(bk[k] + 1.96 * sek[k])}

    # D3: studentized root bootstrap (bootstrap-t), root-dyadic SE inside each replicate
    if boot_B:
        mon = month_index(d["pop"].created_month)
        Y = np.full((N, N), np.nan)
        Y[i, j] = y
        Y[j, i] = y
        members = [np.flatnonzero(rid == g) for g in range(G)]
        rng = np.random.default_rng(seed)
        tstar, bstar = [], []
        for _ in range(boot_B):
            draw = rng.integers(0, G, G)
            a, c = root_bootstrap_pairs(members, draw)
            yy = Y[a, c]
            fin = np.isfinite(yy)
            a, c, yy = a[fin], c[fin], yy[fin]
            Xb, _ = design(a, c, rid, mon, d["acc"])
            try:
                bb, sb = ols_twoway(Xb, yy, rid[a], rid[c], G)
            except np.linalg.LinAlgError:
                continue
            if sb[k] > 0:
                tstar.append((bb[k] - b[k]) / sb[k])
                bstar.append(bb[k])
        tstar, bstar = np.array(tstar), np.array(bstar)
        qlo, qhi = np.percentile(tstar, [2.5, 97.5])
        out["bootstrap_t"] = {"B_used": int(len(tstar)), "interval_with_root_dyadic_se": [float(b[k] - qhi * se_root[k]),
                              float(b[k] - qlo * se_root[k])], "t_quantiles": [float(qlo), float(qhi)],
                              "percentile_interval": [float(np.percentile(bstar, 2.5)), float(np.percentile(bstar, 97.5))],
                              "seed": seed}
    return out, pd.DataFrame({"root": names.values, "jk_beta_same_root": B[:, k],
                              "jk_variance_share": share, "same_root_pairs": [int(per_root_same.get(g, 0)) for g in range(G)]})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=0)
    ap.add_argument("--seed", type=int, default=20261026)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    np.seterr(all="ignore")
    res = {}
    for pop in ("primary", "expanded"):
        r, tbl = one_population(pop, a.boot, a.seed)
        res[pop] = r
        tbl.sort_values("jk_variance_share", ascending=False).to_csv(OUT / f"root_influence_{pop}.csv", index=False)
        print(pop, "done", flush=True)
    (OUT / "stage_d_inference.json").write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
