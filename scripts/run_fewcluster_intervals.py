#!/usr/bin/env python3
"""Few-cluster reference intervals for the shared-root and same-month coefficients (post hoc, 23 Dec 2026).

Added after the main results were known, at the author's request, in response to a simulated review of the
supplement (LatAm/review_supplement/, item on the t(62) check). Exploratory; not in the analysis plan.

For each sample (primary, expanded, and each with accuracy >= 0.30, "S2") and each term (same_root, gap0):
  * the pre-specified pair model (main-paper Eq. 1) and its delete-one-root jackknife SE, as in run_exp04_final;
  * the share of the jackknife variance from each root and the effective number of clusters
    G_eff = 1 / sum(share^2), the definition the supplement uses (Fig. S39);
  * 95% intervals estimate +/- q * se_jackknife with q from the normal and from t with
    df = G_eff - 1 and df = G_eff. A Satterthwaite argument puts the degrees of freedom of a variance that is a
    weighted sum of G squared terms near G_eff; G_eff - 1 mirrors the usual G - 1. Both are reported because
    the result depends strongly on the choice when G_eff is near 2;
  * for gap0, the 90% bound (largest absolute value inside the 90% interval) under the same three references.

Not run: CR2 / Bell-McCaffrey and wild-cluster bootstrap. A pair belongs to two root clusters, so there is no
single cluster-level score to reweight or bias-correct (as noted in scripts/audit_stage_d_inference.py).

Reads frozen data through run_exp04_final.prepared; writes only results/exp04_fewcluster/.
Usage: python3 scripts/run_fewcluster_intervals.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, t as tdist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from run_exp04_final import prepared  # noqa: E402

OUT = ROOT / "results" / "exp04_fewcluster"
TERMS = ("same_root", "gap0")


def jackknife_betas(X, y, rid, i, j):
    G = rid.max() + 1
    with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
        XtX, Xty = X.T @ X, X.T @ y
        B = []
        for g in range(G):
            m = (rid[i] == g) | (rid[j] == g)
            B.append(np.linalg.solve(XtX - X[m].T @ X[m], Xty - X[m].T @ y[m]))
    return np.array(B)


def run(pop_name, min_acc):
    d = prepared(pop_name, min_acc=min_acc)
    X, y, i, j, rid = d["X"], d["y"], d["i"], d["j"], d["rid"]
    G = int(rid.max() + 1)
    with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
        b = np.linalg.lstsq(X, y, rcond=None)[0]
    B = jackknife_betas(X, y, rid, i, j)
    names = d["pop"].groupby(rid)["root"].first()
    sample = pop_name + ("_S2" if min_acc else "")
    rows, shares = [], []
    for term in TERMS:
        k = d["names"].index(term)
        dev2 = (B[:, k] - B[:, k].mean()) ** 2
        se = float(np.sqrt((G - 1) / G * dev2.sum()))
        share = dev2 / dev2.sum()
        geff = float(1 / (share ** 2).sum())
        order = np.argsort(-share)
        r = {"sample": sample, "term": term, "models": len(d["pop"]), "roots": G, "pairs": int(len(y)),
             "same_root_pairs": int((rid[i] == rid[j]).sum()), "estimate": float(b[k]), "se_jackknife": se,
             "effective_clusters": geff, "top_root": str(names.iloc[order[0]]), "top_root_share": float(share[order[0]])}
        for lab, q95, q90 in (("normal", norm.ppf(0.975), norm.ppf(0.95)),
                              ("t_geff_minus1", tdist.ppf(0.975, geff - 1), tdist.ppf(0.95, geff - 1)),
                              ("t_geff", tdist.ppf(0.975, geff), tdist.ppf(0.95, geff))):
            r[f"ci95_low_{lab}"], r[f"ci95_high_{lab}"] = b[k] - q95 * se, b[k] + q95 * se
            r[f"bound90_{lab}"] = max(abs(b[k] - q90 * se), abs(b[k] + q90 * se))
        r["df_geff_minus1"], r["df_geff"] = geff - 1, geff
        rows.append(r)
        shares.append(pd.DataFrame({"sample": sample, "term": term, "root": names.values, "jk_estimate": B[:, k],
                                    "jk_variance_share": share}).sort_values("jk_variance_share", ascending=False))
    return rows, pd.concat(shares)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, shares = [], []
    for pop in ("primary", "expanded"):
        for min_acc in (None, 0.30):
            r, s = run(pop, min_acc)
            rows += r; shares.append(s)
            print(pop, min_acc, "done", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "fewcluster.csv", index=False)
    pd.concat(shares).to_csv(OUT / "jk_variance_shares.csv", index=False)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", "scripts", "src"], cwd=ROOT,
                                capture_output=True, text=True).stdout.strip())
    frozen = ROOT / "datasets/ollb/frozen"
    info = {"status": "post hoc, exploratory (not in the analysis plan)", "date_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "script": "scripts/run_fewcluster_intervals.py", "git_commit": commit, "scripts_or_src_uncommitted_changes": dirty,
            "inputs_sha256": {p.name: sha(p) for p in sorted(frozen.glob("*.csv"))},
            "model": "pre-specified pair model (main-paper Eq. 1), OLS; delete-one-root jackknife over roots",
            "effective_clusters": "1 / sum of squared shares of the jackknife variance",
            "not_run": "CR2/Bell-McCaffrey and wild-cluster bootstrap (pairs belong to two root clusters)"}
    (OUT / "info.json").write_text(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
