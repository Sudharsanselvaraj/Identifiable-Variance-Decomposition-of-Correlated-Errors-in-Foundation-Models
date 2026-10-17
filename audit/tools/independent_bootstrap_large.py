#!/usr/bin/env python3
"""Master audit: large-B vertex (root) bootstrap of the shared-root coefficient, to separate Monte Carlo noise from disagreement.

The manuscript reports a 999-draw percentile interval of 11.4-19.6 points (primary); the first audit's 2,000-draw version gave
11.5-19.0. A pair from a root drawn k times enters k^2 times; a pair spanning roots drawn k and m times enters k*m times
(= WLS with weights k_r(i) k_r(j)). Here: B = 20,000 draws in 10 independent blocks of 2,000 (different seeds) to show the
Monte Carlo spread of the percentile bounds. Output: audit/outputs/bootstrap_large.json
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import independent_verify as V  # noqa: E402

s, pred, gold, acc = V.load("primary")
I, J, y, both, _ = V.pair_outcomes(pred, gold)
X, root = V.design(s, acc, I, J)
G = int(root.max() + 1)
sr = X[:, 1] == 1
rI, rJ = root[I], root[J]
blocks = []
for blk in range(10):
    rng = np.random.default_rng(1000 + blk)
    est = []
    for _ in range(2000):
        k = np.bincount(rng.integers(0, G, G), minlength=G).astype(float)
        w = k[rI] * k[rJ]
        if w[sr].sum() == 0:
            continue
        est.append(V.ols(X, y, w)[1])
    est = np.array(est)
    blocks.append({"seed": 1000 + blk, "n": int(len(est)), "lo": float(np.percentile(est, 2.5)), "hi": float(np.percentile(est, 97.5)),
                   "sd": float(est.std(ddof=1)), "est": est.tolist() if blk == 0 else None})
    print(f"block {blk}: n={len(est)} percentile CI [{100*blocks[-1]['lo']:.2f}, {100*blocks[-1]['hi']:.2f}] sd {100*blocks[-1]['sd']:.2f}", flush=True)
allest = np.concatenate([np.array(b["est"]) for b in blocks if b["est"]])
lo = np.array([b["lo"] for b in blocks]); hi = np.array([b["hi"] for b in blocks])
out = {"blocks": [{k: v for k, v in b.items() if k != "est"} for b in blocks],
       "lo_mean": float(lo.mean()), "lo_range": [float(lo.min()), float(lo.max())],
       "hi_mean": float(hi.mean()), "hi_range": [float(hi.min()), float(hi.max())]}
print(f"\nover 10 blocks of 2,000: lower bound {100*lo.mean():.2f} (range {100*lo.min():.2f}-{100*lo.max():.2f}); "
      f"upper bound {100*hi.mean():.2f} (range {100*hi.min():.2f}-{100*hi.max():.2f})   [manuscript: 11.4-19.6]")
(V.OUTD / "bootstrap_large.json").write_text(json.dumps(out, indent=1))
