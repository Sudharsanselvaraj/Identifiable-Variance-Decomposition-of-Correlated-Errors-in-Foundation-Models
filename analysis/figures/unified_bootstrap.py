"""Unified root-cluster bootstrap with saved draws (audit item A-01).

Re-runs the R10 procedure (scripts/run_exp04_revision3.py::r10: pigeonhole root-cluster bootstrap, B = 999, seed 20261010, a fresh
default_rng(seed) per sample) but saves every draw of the shared-root and same-month coefficients, and applies the identical procedure to the
primary S2 sample (R10 has none). Nothing committed is overwritten: output goes to results/exp04_bootstrap_unified/.
Self-check: the primary and expanded percentile intervals must equal results/exp04_revision3/R10.csv to rounding.
Run: python -m analysis.figures.unified_bootstrap   (about 10-20 minutes)
"""
from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd

from . import data
from .stats import design, month_index, root_bootstrap_pairs

SEED, B = 20261010, 999
OUT = data.ROOT / "results" / "exp04_bootstrap_unified"
SAMPLES = [("primary", None), ("expanded", None), ("primary_S2", 0.30)]


def run(label, pop, min_acc):
    d = data.pairs(pop, min_acc)
    rid, acc, names = d["rid"], d["acc"], d["names"]
    N = len(d["pop"]); mon = month_index(d["pop"].created_month)
    Y = np.full((N, N), np.nan); Y[d["i"], d["j"]] = d["y"]; Y[d["j"], d["i"]] = d["y"]
    kk = [names.index("same_root"), names.index("gap0")]
    b0 = np.linalg.lstsq(d["X"], d["y"], rcond=None)[0][kk]
    rng = np.random.default_rng(SEED)
    members = [np.flatnonzero(rid == g) for g in range(int(rid.max()) + 1)]
    boot, t0 = [], time.time()
    for r in range(B):
        draw = rng.integers(0, len(members), len(members))
        a, c = root_bootstrap_pairs(members, draw)
        yy = Y[a, c]; fin = np.isfinite(yy)
        X, _ = design(a[fin], c[fin], rid, mon, acc)
        boot.append(np.linalg.lstsq(X, yy[fin], rcond=None)[0][kk])
        if r % 100 == 0:
            print(label, r, round(time.time() - t0), "s", flush=True)
    boot = np.array(boot)
    pd.DataFrame(boot, columns=["same_root", "gap0"]).to_csv(OUT / f"draws_{label}.csv", index=False)
    summ = {}
    for k, term in enumerate(("same_root", "gap0")):
        lo, hi = np.percentile(boot[:, k], [2.5, 97.5])
        summ[term] = dict(estimate=float(b0[k]), ci95_low=float(lo), ci95_high=float(hi), se=float(boot[:, k].std(ddof=1)),
                          share_above_zero=float((boot[:, k] > 0).mean()))
    return summ


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out = {"seed": SEED, "B": B, "procedure": "scripts/run_exp04_revision3.py::r10 (pigeonhole root-cluster bootstrap)"}
    r10 = pd.read_csv(data.RES / "exp04_revision3" / "R10.csv").query("analysis == 'root cluster bootstrap (percentile)'")
    for label, min_acc in SAMPLES:
        pop = "primary" if label == "primary_S2" else label
        out[label] = run(label, pop, min_acc)
        if label in ("primary", "expanded"):
            for term in ("same_root", "gap0"):
                ref = r10[(r10["sample"] == label) & (r10.term == term)].iloc[0]
                new = out[label][term]
                out[label][term]["matches_R10"] = bool(abs(new["ci95_low"] - ref.ci95_low) < 1e-9 and abs(new["ci95_high"] - ref.ci95_high) < 1e-9)
        (OUT / "summary.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
