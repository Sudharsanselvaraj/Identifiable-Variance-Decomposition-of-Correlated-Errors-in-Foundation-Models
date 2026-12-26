#!/usr/bin/env python3
"""Exp04: is the shared-root association more than shared architecture? (POST HOC)

Not in the analysis plan; written 2026-12-20, after all main results were known.
Architecture is the leaderboard's declared model class. "Unknown" is treated as
missing (pairs with an unknown class are dropped from every specification but the
baseline); the earlier exploratory E2 control counted Unknown-Unknown as a match.

  baseline        Eq. (2), all pairs (must reproduce the committed estimate)
  known           Eq. (2), pairs whose two architectures are known
  + same_arch     the same pairs, with a same-architecture indicator
  within          same-architecture pairs only
  within + FE     ... with a fixed effect per architecture
  within + cells  ... and accuracy-decile cells instead of the linear terms
  within + size   ... FE, and parameter counts within 10% of each other
  within: <arch>  each architecture with >= 20 same-root pairs in >= 3 roots

SEs: delete-one-root jackknife (headline) and model-level dyadic.
Usage (repo root): python3 scripts/run_exp04_same_architecture.py
Output: results/exp04_same_architecture/{estimates.csv,info.json}
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from lineage_era.ollb.pair_gate import ols_twoway  # noqa: E402
from run_exp04_final import prepared  # noqa: E402
from run_exp04_revision3 import acc_cells  # noqa: E402

OUT = ROOT / "results" / "exp04_same_architecture"
SAMPLES = [(p, s, m) for p in ("primary", "expanded")
           for s, m in ((False, None), (False, 0.30), (True, None))]


def independent(X):
    """Indices of a maximal set of independent columns, earlier columns first."""
    scale = np.sqrt((X ** 2).sum(0))
    cand = [k for k in range(X.shape[1]) if scale[k] > 0]
    with np.errstate(all="ignore"):
        C = (X[:, cand] / scale[cand]).T @ (X[:, cand] / scale[cand])
    keep = []
    for a, k in enumerate(cand):
        t = [c for c, _ in keep] + [a]
        if np.linalg.eigvalsh(C[np.ix_(t, t)])[0] > 1e-9:
            keep.append((a, k))
    return [k for _, k in keep]


def fit(X, y, i, j, rid, n_models):
    """OLS; delete-one-root jackknife over roots present; model-level dyadic SE."""
    assert np.linalg.matrix_rank(X) == X.shape[1], "design is rank deficient"
    with np.errstate(all="ignore"):          # spurious Accelerate matmul flags
        b, se_m = ols_twoway(X, y, i, j, n_models)
        XtX, Xty, B = X.T @ X, X.T @ y, []
        for g in np.unique(np.r_[rid[i], rid[j]]):
            m = (rid[i] == g) | (rid[j] == g)
            B.append(np.linalg.pinv(XtX - X[m].T @ X[m], rcond=1e-11, hermitian=True)
                     @ (Xty - X[m].T @ y[m]))
    B = np.array(B)
    G = len(B)
    dev = (B - B.mean(0)) ** 2
    share = dev[:, 1] / dev[:, 1].sum()
    return b, se_m, np.sqrt((G - 1) / G * dev.sum(0)), G, float(1 / (share ** 2).sum())


def sample(args):
    pop_name, strict, min_acc = args
    tag = pop_name + ("_strict" if strict else "") + ("_S2" if min_acc else "")
    d = prepared(pop_name, strict=strict, min_acc=min_acc)
    X, y, i, j, rid, acc, names = (d[k] for k in ("X", "y", "i", "j", "rid", "acc", "names"))
    pop, N, sr = d["pop"], len(d["pop"]), rid[i] == rid[j]
    arch = pop.architecture.fillna("Unknown").to_numpy()
    size = pd.to_numeric(pop.params_b, errors="coerce").to_numpy(float)
    known = (arch[i] != "Unknown") & (arch[j] != "Unknown")
    same = known & (arch[i] == arch[j])
    ok = (size[i] > 0) & (size[j] > 0)
    near = np.zeros(len(i), bool)
    near[ok] = np.maximum(size[i], size[j])[ok] <= 1.1 * np.minimum(size[i], size[j])[ok]
    rows = []

    def add(spec, m, extra=None, linear=True, fe=False):
        cols = [X[m]] if linear else [X[m][:, :6], acc_cells(acc, i[m], j[m], 10)]
        nm = names if linear else names[:6]
        if extra is not None:
            cols.append(extra[m].astype(float)[:, None])
        if fe:                               # FE for classes present, first = reference
            lv = np.unique(arch[i[m]])
            # classes without any variation left are harmless: they only absorb their mean
            cols.append((arch[i[m]][:, None] == lv[None, 1:]).astype(float))
        Z = np.column_stack(cols)
        kept = independent(Z)
        b, sm, sj, G, eff = fit(Z[:, kept], y[m], i[m], j[m], rid, N)
        pos = {n: kept.index(k) for k, n in enumerate(nm) if k in kept}
        assert pos["same_root"] == 1
        if not (X[m][:, 2:6].sum(1) == 0).any():
            pos.pop("gap0", None)            # no 12+ month pairs: no reference group
        terms = ["same_root", "gap0"] + (["same_arch"] if extra is not None else [])
        if extra is not None:
            pos["same_arch"] = kept.index(X.shape[1])
        for t in terms:
            if t not in pos:
                continue
            k = pos[t]
            rows.append(dict(sample=tag, spec=spec, term=t, estimate=b[k],
                             se_jackknife=sj[k], jk_low=b[k] - 1.96 * sj[k],
                             jk_high=b[k] + 1.96 * sj[k], se_model=sm[k], pairs=int(m.sum()),
                             same_root_pairs=int((m & sr).sum()),
                             multi_roots=len(np.unique(rid[i][m & sr])), roots=G,
                             eff_clusters=eff if t == "same_root" else np.nan,
                             raw_same=y[m & sr].mean(), raw_diff=y[m & ~sr].mean()))

    every = np.ones(len(i), bool)
    add("baseline", every)
    add("known", known)
    add("known + same_arch", known, extra=same)
    add("within", same)
    add("within + FE", same, fe=True)
    add("within + FE + accuracy cells", same, linear=False, fe=True)
    add("within + FE, size within 10%", same & near, fe=True)
    for a in pd.Series(arch[arch != "Unknown"]).value_counts().index:
        m = same & (arch[i] == a)
        s = m & sr
        if s.sum() >= 20 and len(np.unique(rid[i][s])) >= 3 and (m & ~sr).sum() >= 20:
            add(f"within: {a}", m)
    info = dict(models=N, unknown_arch_models=int((arch == "Unknown").sum()),
                same_arch_pairs=int(same.sum()), same_arch_diff_root=int((same & ~sr).sum()),
                same_root_diff_arch=int((known & ~same & sr).sum()),
                same_root_unknown_arch=int((~known & sr).sum()),
                missing_size_models=int((~(size > 0)).sum()),
                near_pairs=int((same & near).sum()),
                near_diff_root=int((same & near & ~sr).sum()),
                near_diff_root_agree_ge_070=int((same & near & ~sr & (y >= 0.70)).sum()))
    return tag, rows, info


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        res = list(ex.map(sample, SAMPLES))
    df = pd.DataFrame([r for _, rows, _ in res for r in rows])
    ref = pd.read_csv(ROOT / "results/exp04_final/inference_audit.csv")
    ref = ref[ref.inference == "delete-one-root jackknife"].set_index(["population", "term"])
    worst = 0.0
    for r in df[(df.spec == "baseline") & ~df["sample"].str.contains("strict")].itertuples():
        c = ref.loc[(r.sample, r.term)]
        worst = max(worst, abs(r.estimate - c.estimate), abs(r.se_jackknife - c.se))
    assert worst < 1e-6, f"baseline differs from committed result by {worst}"
    df.to_csv(OUT / "estimates.csv", index=False)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip()
    (OUT / "info.json").write_text(json.dumps(dict(
        status="post hoc, 2026-12-20", base_commit=commit, unit="model pair",
        random_seed="none (deterministic)", baseline_max_abs_diff=worst,
        samples={t: n for t, _, n in res}), indent=1))
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    pd.set_option("display.max_columns", 30)
    print("baseline max diff vs committed", worst)
    print(json.dumps({t: n for t, _, n in res}, indent=0))
    print(df[df.term != "gap0"].drop(columns="roots").round(4).to_string(index=False))
    print(df[(df.term == "gap0") & df.spec.str.startswith("within +")].round(4)
          [["sample", "spec", "estimate", "jk_low", "jk_high"]].to_string(index=False))


if __name__ == "__main__":
    main()
