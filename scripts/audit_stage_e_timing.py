#!/usr/bin/env python3
"""Stage E: support and sensitivity of the release-timing (gap) coefficients.

All analyses are post hoc sensitivity analyses added after the main results
were known. Reads frozen data via run_exp04_final.prepared; writes to
audit/2026-10-26_full-manuscript-repair/stage_e/. No committed result file is touched.

E1/E2  per-gap-bin pair counts and accuracy support, by sample
E3/E4  same-month (gap0) coefficient under alternative specifications:
         pre-specified | accuracy-cell fixed effects (deciles of acc_sum x absdiff)
         | reference = 6-11 months | common-support restriction
         | overlap weighting (gap0 vs >=12) | + same-uploader indicator
       reported with delete-one-root jackknife 95% CI (weights and cells held fixed)

Usage: python3 scripts/audit_stage_e_timing.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from run_exp04_final import jackknife_roots, prepared  # noqa: E402

OUT = ROOT / "audit" / "full-manuscript-repair" / "stage_e"
BINS = ["gap0", "gap1_2", "gap3_5", "gap6_11", "gap12plus"]


def bin_of(d):
    names = d["names"]
    X = d["X"]
    b = np.full(len(X), 4)
    for k, n in enumerate(BINS[:4]):
        b[X[:, names.index(n)] == 1] = k
    return b


def jk_fit(X, y, rid, i, j, w=None):
    if w is not None:
        s = np.sqrt(w)
        X, y = X * s[:, None], y * s
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    try:
        se = jackknife_roots(X, y, rid, i, j)
    except np.linalg.LinAlgError:
        G = rid.max() + 1
        XtX, Xty = X.T @ X, X.T @ y
        Bs = []
        for g in range(G):
            m = (rid[i] == g) | (rid[j] == g)
            Bs.append(np.linalg.pinv(XtX - X[m].T @ X[m]) @ (Xty - X[m].T @ y[m]))
        Bs = np.array(Bs)
        se = np.sqrt((G - 1) / G * ((Bs - Bs.mean(0)) ** 2).sum(0))
    return beta, se


def cells(a, b, n=10):
    qa = np.quantile(a, np.linspace(0, 1, n + 1)[1:-1])
    qb = np.quantile(b, np.linspace(0, 1, n + 1)[1:-1])
    c = np.digitize(a, qa) * n + np.digitize(b, qb)
    u, inv = np.unique(c, return_inverse=True)
    D = np.zeros((len(a), len(u) - 1))
    for k in range(1, len(u)):
        D[:, k - 1] = inv == k
    return D


def overlap_weights(Z, treat):
    """Overlap weights from a logistic propensity fitted by Newton steps (no regularisation)."""
    Zc = np.column_stack([np.ones(len(Z)), Z])
    beta = np.zeros(Zc.shape[1])
    for _ in range(25):
        p = 1 / (1 + np.exp(-Zc @ beta))
        W = p * (1 - p)
        H = Zc.T @ (Zc * W[:, None]) + 1e-8 * np.eye(Zc.shape[1])
        step = np.linalg.solve(H, Zc.T @ (treat - p))
        beta += step
        if np.abs(step).max() < 1e-8:
            break
    p = 1 / (1 + np.exp(-Zc @ beta))
    return np.where(treat == 1, 1 - p, p), p


def one(pop_name, min_acc):
    d = prepared(pop_name, min_acc=min_acc)
    X, y, i, j, rid, acc = d["X"], d["y"], d["i"], d["j"], d["rid"], d["acc"]
    names = d["names"]
    tag = pop_name + ("_S2" if min_acc else "")
    asum, adiff = X[:, names.index("acc_sum")], X[:, names.index("acc_absdiff")]
    gb = bin_of(d)
    same = X[:, names.index("same_root")] == 1
    up = d["pop"]["model"].astype(str).str.split("/").str[0].values
    same_up = (up[i] == up[j]).astype(float)

    # E1/E2 support table
    sup = []
    ref = gb == 4
    lo_s, hi_s = np.percentile(asum[ref], [5, 95])
    lo_d, hi_d = np.percentile(adiff[ref], [5, 95])
    for k, n in enumerate(BINS):
        m = gb == k
        dr = m & ~same
        inside = (asum[m] >= lo_s) & (asum[m] <= hi_s) & (adiff[m] >= lo_d) & (adiff[m] <= hi_d)
        sup.append({"sample": tag, "bin": n, "pairs": int(m.sum()), "same_root_pairs": int((m & same).sum()),
                    "diff_root_pairs": int(dr.sum()), "mean_acc_sum": float(asum[m].mean()),
                    "mean_abs_acc_diff": float(adiff[m].mean()),
                    "share_pairs_with_absdiff_le_0.02": float((adiff[m] <= 0.02).mean()),
                    "share_inside_reference_5_95_box": float(inside.mean()),
                    "share_same_uploader": float(same_up[m].mean())})

    # E3/E4 specifications for gap0 (and gap6_11 as the alternative reference)
    kk = names.index("gap0")
    base_cols = [n for n in names if not n.startswith("acc")]
    Xb = X[:, [names.index(n) for n in base_cols]]
    rows = []

    def add(label, beta, se, cols, n_pairs, extra=None):
        k = cols.index("gap0")
        rows.append({"sample": tag, "spec": label, "estimate_pts": 100 * beta[k],
                     "ci95_low_pts": 100 * (beta[k] - 1.96 * se[k]), "ci95_high_pts": 100 * (beta[k] + 1.96 * se[k]),
                     "pairs": int(n_pairs), **(extra or {})})

    b, se = jk_fit(X, y, rid, i, j)
    add("pre-specified (linear acc_sum, absdiff)", b, se, names, len(y))
    b, se = jk_fit(Xb, y, rid, i, j)
    add("no accuracy terms", b, se, base_cols, len(y))
    C = cells(asum, adiff, 10)
    Xc = np.column_stack([Xb, C])
    b, se = jk_fit(Xc, y, rid, i, j)
    add("accuracy cells (10x10 deciles)", b, se, base_cols + [f"c{k}" for k in range(C.shape[1])], len(y))
    # common support: keep pairs inside reference 5-95% box on both covariates
    keep = (asum >= lo_s) & (asum <= hi_s) & (adiff >= lo_d) & (adiff <= hi_d)
    b, se = jk_fit(X[keep], y[keep], rid, i[keep], j[keep])
    add("restricted to reference-group 5-95% accuracy box", b, se, names, keep.sum())
    # reference = 6-11 months: drop >=12 pairs, gap0 relative to 6-11
    m = gb != 4
    cols2 = [n for n in names if n != "gap6_11"]
    X2 = X[m][:, [names.index(n) for n in cols2]]
    b, se = jk_fit(X2, y[m], rid, i[m], j[m])
    add("reference = 6-11 months (>=12 dropped)", b, se, cols2, m.sum())
    # overlap weighting gap0 vs >=12 among all pairs with accuracy covariates
    mm = (gb == 0) | (gb == 4)
    t = (gb[mm] == 0).astype(float)
    Z = np.column_stack([asum[mm], adiff[mm], asum[mm] ** 2, adiff[mm] ** 2, asum[mm] * adiff[mm], same[mm]])
    Z = (Z - Z.mean(0)) / Z.std(0)
    w, p = overlap_weights(Z, t)
    Xo = np.column_stack([np.ones(mm.sum()), t, same[mm].astype(float)])
    b, se = jk_fit(Xo, y[mm], rid, i[mm], j[mm], w=w)
    ess = lambda v: float(v.sum() ** 2 / (v ** 2).sum())
    rows.append({"sample": tag, "spec": "overlap-weighted gap0 vs >=12 (weights fixed in jackknife)",
                 "estimate_pts": 100 * b[1], "ci95_low_pts": 100 * (b[1] - 1.96 * se[1]),
                 "ci95_high_pts": 100 * (b[1] + 1.96 * se[1]), "pairs": int(mm.sum()),
                 "effective_n_treated": ess(w[t == 1]), "effective_n_control": ess(w[t == 0]),
                 "n_treated": int(t.sum()), "n_control": int((1 - t).sum()),
                 "propensity_min": float(p.min()), "propensity_max": float(p.max())})
    # same-uploader indicator
    Xu = np.column_stack([X, same_up])
    b, se = jk_fit(Xu, y, rid, i, j)
    add("pre-specified + same-uploader indicator", b, se, names + ["same_uploader"], len(y),
        {"same_uploader_coef_pts": 100 * b[-1]})
    # different-root pairs only (timing without any same-root pairs)
    dr = ~same
    cols3 = [n for n in names if n != "same_root"]
    b, se = jk_fit(X[dr][:, [names.index(n) for n in cols3]], y[dr], rid, i[dr], j[dr])
    add("different-root pairs only", b, se, cols3, dr.sum())
    return pd.DataFrame(sup), pd.DataFrame(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    np.seterr(all="ignore")
    S, R = [], []
    for pop in ("primary", "expanded"):
        for ma in (None, 0.30):
            s, r = one(pop, ma)
            S.append(s)
            R.append(r)
            print(pop, ma, "done", flush=True)
    pd.concat(S).to_csv(OUT / "gap_support.csv", index=False)
    pd.concat(R).to_csv(OUT / "gap0_sensitivity.csv", index=False)


if __name__ == "__main__":
    main()
