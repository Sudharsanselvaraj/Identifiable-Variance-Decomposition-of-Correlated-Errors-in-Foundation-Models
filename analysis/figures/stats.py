"""Statistical helpers used by the figure scripts (thin wrappers over the project's estimators)."""
from __future__ import annotations

import numpy as np
from scipy.stats import norm, t as tdist

from . import data  # noqa: F401  (sets sys.path for project imports)
from lineage_era.ollb.pair_gate import design, month_index, ols_twoway, root_bootstrap_pairs  # noqa: E402


def jackknife_betas(X, y, rid, i, j):
    """Coefficient vectors after deleting every pair that touches one root, for each root."""
    G = int(rid.max() + 1)
    XtX, Xty = X.T @ X, X.T @ y
    out = np.empty((G, X.shape[1]))
    for g in range(G):
        m = (rid[i] == g) | (rid[j] == g)
        out[g] = np.linalg.solve(XtX - X[m].T @ X[m], Xty - X[m].T @ y[m])
    return out


def jackknife_se(B):
    G = len(B)
    return np.sqrt((G - 1) / G * ((B - B.mean(0)) ** 2).sum(0))


def normal_pvalue(beta, est, se):
    return 2 * norm.sf(np.abs(beta - est) / se)


def t_pvalue(beta, est, se, df):
    return 2 * tdist.sf(np.abs(beta - est) / se, df)


def empirical_pvalue(beta, reps):
    """Two-sided p-value function from a bootstrap distribution (percentile construction)."""
    reps = np.sort(np.asarray(reps))
    F = np.searchsorted(reps, beta, side="right") / len(reps)
    return np.clip(2 * np.minimum(F, 1 - F), 0, 1)


def root_bootstrap(d, term_idx, B, seed):
    """Cluster bootstrap over roots (pigeonhole pairing of drawn roots; see root_bootstrap_pairs)."""
    X, y, i, j, rid, acc = d["X"], d["y"], d["i"], d["j"], d["rid"], d["acc"]
    N, G = len(d["pop"]), int(rid.max() + 1)
    mon = month_index(d["pop"].created_month)
    Y = np.full((N, N), np.nan)
    Y[i, j] = y
    Y[j, i] = y
    members = [np.flatnonzero(rid == g) for g in range(G)]
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(B):
        draw = rng.integers(0, G, G)
        a, c = root_bootstrap_pairs(members, draw)
        yy = Y[a, c]
        ok = np.isfinite(yy)
        Xb, _ = design(a[ok], c[ok], rid, mon, acc)
        out.append(np.linalg.lstsq(Xb, yy[ok], rcond=None)[0][term_idx])
    return np.array(out)


def group_mean_jackknife(yv, ri, rj, G):
    """Mean of yv with delete-one-root jackknife SE. A pair is dropped with root g if either endpoint is g."""
    yv = np.asarray(yv, float)
    n = len(yv)
    if n == 0:
        return np.nan, np.nan, 0
    Sg = np.bincount(ri, yv, G).astype(float)
    ng = np.bincount(ri, minlength=G).astype(float)
    dif = rj != ri
    Sg += np.bincount(rj[dif], yv[dif], G)
    ng += np.bincount(rj[dif], minlength=G)
    tot, mean = yv.sum(), yv.mean()
    keep = n - ng
    with np.errstate(divide="ignore", invalid="ignore"):
        loo = (tot - Sg) / keep
    ok = keep > 0
    # roots that touch no pair leave the mean unchanged: they still count as clusters
    loo = np.where(ok, loo, np.nan)
    m = loo[ok]
    Gk = len(loo)
    se = np.sqrt((Gk - 1) / Gk * np.nansum((loo - np.nanmean(loo)) ** 2))
    return float(mean), float(se), n


def dl_pool(est, var):
    """DerSimonian-Laird random-effects pooling. Returns pooled estimate, its SE, tau."""
    est, var = np.asarray(est, float), np.asarray(var, float)
    w = 1 / var
    fe = (w * est).sum() / w.sum()
    Q = (w * (est - fe) ** 2).sum()
    c = w.sum() - (w ** 2).sum() / w.sum()
    tau2 = max(0.0, (Q - (len(est) - 1)) / c)
    ws = 1 / (var + tau2)
    mu = (ws * est).sum() / ws.sum()
    return float(mu), float(np.sqrt(1 / ws.sum())), float(np.sqrt(tau2))
