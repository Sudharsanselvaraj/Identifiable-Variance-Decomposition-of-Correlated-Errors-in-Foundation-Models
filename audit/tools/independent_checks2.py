#!/usr/bin/env python3
"""Master audit: second set of independent re-implementations (items the first audit could only match to committed outputs).

  A. accuracy specifications: quadratic surface, decile cells (55), 20-bin cells (210), accuracy-matched pairs
  B. tree distance and relation classes (lineage chains rebuilt from the cached Hub metadata), within-root dose-response
  C. per-subject shared-root / same-month coefficients (57 subjects), model-level dyadic SEs
  D. N1b distractor null (roots weighted equally)

Imports only independent_verify (itself independent of lineage_era). Definitions that the manuscript text does not fix
(quantile bins, mirror table, chain-walk stopping rules) follow the manuscript's wording and, where silent, the committed
scripts; this is flagged in the report. Output: audit/outputs/independent_checks2.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import independent_verify as V  # noqa: E402

R = V.ROOT / "results"
OUT = {}
Zc = V.Z


def jk_pinv(X, y, root, I, J, G=None):
    """Delete-one-root jackknife; pseudo-inverse so that an emptied cell cannot make a refit singular."""
    G = int(root.max() + 1) if G is None else G
    XtX, Xty = X.T @ X, X.T @ y
    B = []
    for g in range(G):
        m = (root[I] == g) | (root[J] == g)
        B.append(np.linalg.pinv(XtX - X[m].T @ X[m]) @ (Xty - X[m].T @ y[m]))
    B = np.array(B)
    return np.sqrt((G - 1) / G * ((B - B.mean(0)) ** 2).sum(0))


def fit(X, y, root, I, J, cols=(1, 2)):
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    se = jk_pinv(X, y, root, I, J)
    return {c: (float(b[c]), float(se[c])) for c in cols}


s, pred, gold, acc = V.load("primary")
I, J, y, both, _ = V.pair_outcomes(pred, gold)
X, root = V.design(s, acc, I, J)
n = len(s)

# ---------------------------------------------------------------- A. accuracy specifications
def acc_cells(acc, I, J, nbins):
    edges = np.quantile(acc, np.linspace(0, 1, nbins + 1)[1:-1])
    b = np.digitize(acc, edges)
    lo, hi = np.minimum(b[I], b[J]), np.maximum(b[I], b[J])
    cell = pd.factorize(lo * nbins + hi)[0]
    D = np.zeros((len(I), cell.max() + 1)); D[np.arange(len(I)), cell] = 1.0
    return D[:, 1:]


base = [0, 1, 2, 3, 4, 5]
sm, ab = acc[I] + acc[J], np.abs(acc[I] - acc[J])
A = {}
specs = {"quadratic": np.column_stack([X, sm ** 2, ab ** 2, sm * ab]),
         "deciles_55": np.column_stack([X[:, base], acc_cells(acc, I, J, 10)]),
         "bins20_210": np.column_stack([X[:, base], acc_cells(acc, I, J, 20)])}
for name, Z in specs.items():
    A[name] = fit(Z, y, root, I, J)
close = ab <= 0.02
Z = np.column_stack([X[:, base], acc_cells(acc, I, J, 10)])[close]
keep = np.abs(Z).sum(0) > 0
b = np.linalg.lstsq(Z[:, keep], y[close], rcond=None)[0]
se = jk_pinv(Z[:, keep], y[close], root, I[close], J[close], G=int(root.max() + 1))
A["matched_0.02"] = {c: (float(b[c]), float(se[c])) for c in (1, 2)}
A["matched_0.02"]["pairs"] = int(close.sum())
OUT["A_accuracy_specs"] = A
rev3 = pd.read_csv(R / "exp04_revision3/R7.csv")
print("[A] accuracy specifications (primary, jackknife): mine vs committed")
lab = {"quadratic": "quadratic accuracy surface", "deciles_55": "accuracy cells: deciles (55 cells)",
       "bins20_210": "accuracy cells: 20 bins (210 cells)",
       "matched_0.02": "accuracy-matched pairs (|diff| <= 0.02) + decile cells"}
for k, name in lab.items():
    for c, term in ((1, "same_root"), (2, "gap0")):
        r = rev3[(rev3.analysis == name) & (rev3["sample"] == "primary") & (rev3.term == term)].iloc[0]
        print(f"   {k:13s} {term:9s} mine {100*A[k][c][0]:+7.3f} (se {100*A[k][c][1]:.3f})   committed {100*r.estimate:+7.3f} (se {100*r.se:.3f})")

# ---------------------------------------------------------------- B. tree distance
hub = [json.loads(l) for l in open(V.ROOT / "datasets/ollb/hub_meta.jsonl")]
canon = {r["repo"]: r["id"] for r in hub}
recs = {r["id"]: r for r in hub}
node = lambda x: canon.get(x, x)  # noqa: E731
parent, multi = {}, set()
for r in recs.values():
    bm = r["base_model"]
    bm = [bm] if isinstance(bm, str) else bm
    if bm and len(bm) > 1:
        multi.add(r["id"])
    parent[r["id"]] = node(bm[0]) if bm and len(bm) == 1 else None
MIRRORS = {  # the manuscript's "documented list of straight re-uploads and quantisations" (data table in roster_v1.py)
    "unsloth/mistral-7b-bnb-4bit": "mistralai/Mistral-7B-v0.1",
    "unsloth/llama-3-8b-Instruct": "meta-llama/Meta-Llama-3-8B-Instruct",
    "unsloth/llama-3-8b-bnb-4bit": "meta-llama/Meta-Llama-3-8B",
    "unsloth/tinyllama-chat-bnb-4bit": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    "NousResearch/Meta-Llama-3-8B": "meta-llama/Meta-Llama-3-8B",
    "kuotient/Meta-Llama-3-8B": "meta-llama/Meta-Llama-3-8B",
    "mistral-community/Mixtral-8x22B-v0.1": "mistralai/Mixtral-8x22B-v0.1",
    "NousResearch/Llama-2-7b-hf": "meta-llama/Llama-2-7b-hf",
    "NousResearch/Llama-2-13b-hf": "meta-llama/Llama-2-13b-hf"}


def chain(m):
    n_, out = node(m), []
    for _ in range(20):
        out.append(n_)
        p = parent.get(n_)
        if (p is None or p == n_) and n_ in MIRRORS:
            p = node(MIRRORS[n_])
        if p is None or p == n_ or p in out:
            break
        n_ = node(p)
    return out


ch = [chain(m) for m in s.model]
sr = root[I] == root[J]
dist = np.full(len(I), -1); rel = np.full(len(I), "", dtype=object)
for k in np.flatnonzero(sr):
    a, bb = ch[I[k]], ch[J[k]]
    c = next((x for x in a if x in bb), None)
    if c is None:
        continue
    dist[k] = a.index(c) + bb.index(c)
    rel[k] = ("same repository" if dist[k] == 0 else "ancestor-descendant" if a[0] in bb or bb[0] in a
              else "siblings" if len(a) > 1 and len(bb) > 1 and a[1] == bb[1] else "more distant")
OUT["B_tree"] = {"same_root_pairs": int(sr.sum()), "same_root_pairs_without_common_node": int((sr & (dist < 0)).sum()),
                 "dist_counts": {str(k): int((dist == k).sum()) for k in (0, 1, 2)} | {"3+": int((dist >= 3).sum())},
                 "relation_counts": {k: int((rel == k).sum()) for k in ("same repository", "ancestor-descendant", "siblings", "more distant")}}
print("[B] pairs by tree distance:", OUT["B_tree"]["dist_counts"], "| relation:", OUT["B_tree"]["relation_counts"])
rev2 = pd.read_csv(R / "exp04_revision2/revision2.csv")


def dummies(cls_list):
    return np.column_stack([cls.astype(float) for cls in cls_list])


tr = {}
for label, cls, names in (
        ("tree distance", [dist == 0, dist == 1, dist == 2, dist >= 3], ["same repository", "distance 1", "distance 2", "distance 3+"]),
        ("relation type", [rel == "same repository", rel == "ancestor-descendant", rel == "siblings", rel == "more distant"],
         ["same repository", "ancestor-descendant", "siblings", "more distant"])):
    Z = np.column_stack([X[:, :1], dummies(cls), X[:, 2:]])
    b = np.linalg.lstsq(Z, y, rcond=None)[0]
    se = jk_pinv(Z, y, root, I, J)
    for q, nm in enumerate(names):
        r = rev2[(rev2.analysis == f"lineage dose-response: {label}") & (rev2["population"] == "primary") & (rev2.term == nm)]
        com = (100 * r.estimate.iloc[0]) if len(r) else float("nan")
        tr[f"{label}|{nm}"] = {"mine": float(b[1 + q]), "se_jk": float(se[1 + q])}
        print(f"   {label:13s} {nm:20s} mine {100*b[1+q]:+7.3f} [{100*(b[1+q]-Zc*se[1+q]):+.2f}, {100*(b[1+q]+Zc*se[1+q]):+.2f}]   committed {com:+7.3f}")
OUT["B_tree"]["estimates"] = tr

# within-root dose-response
rr = pd.read_csv(R / "exp04_revision3/R8.csv")
sel = sr & (dist > 0)
roots = np.unique(root[I][sel])
ctrl = list(range(2, 8))
F = (root[I][sel][:, None] == roots[None, 1:]).astype(float)
ys = y[sel]; g_of = root[I][sel]
within = {}
for label, cols, names in (("within root: tree distance (ref. 3+)", [dist[sel] == 1, dist[sel] == 2], ["distance 1", "distance 2"]),
                           ("within root: relation (ref. more distant)", [rel[sel] == "ancestor-descendant", rel[sel] == "siblings"],
                            ["ancestor-descendant", "siblings"])):
    Z = np.column_stack([np.ones(sel.sum())] + [c.astype(float) for c in cols] + [X[sel][:, ctrl], F])
    b = np.linalg.lstsq(Z, ys, rcond=None)[0]
    bs = []
    for g in roots:
        kp = g_of != g
        idx = np.flatnonzero(np.abs(Z[kp]).sum(0) > 0)
        bk = np.linalg.lstsq(Z[kp][:, idx], ys[kp], rcond=None)[0]
        full = np.full(Z.shape[1], np.nan); full[idx] = bk; bs.append(full[1:3])
    bs = np.array(bs); G = len(roots)
    se = np.sqrt((G - 1) / G * np.nansum((bs - np.nanmean(bs, 0)) ** 2, 0))
    for q, nm in enumerate(names):
        com = rr[(rr.analysis == label) & (rr.term == nm)].iloc[0]
        within[f"{label}|{nm}"] = {"mine": float(b[1 + q]), "se_jk": float(se[q]), "committed": float(com.estimate)}
        print(f"   {label[:38]:38s} {nm:20s} mine {100*b[1+q]:+6.2f} [{100*(b[1+q]-Zc*se[q]):+.2f}, {100*(b[1+q]+Zc*se[q]):+.2f}] committed {100*com.estimate:+6.2f} ({com.ci95_low*100:+.2f}, {com.ci95_high*100:+.2f})  roots {G}")
OUT["B_within_root"] = within

# ---------------------------------------------------------------- C. per-subject coefficients
items = np.load(V.ROOT / "datasets/ollb/v1/meta-llama__Llama-2-7b-hf.npz")["item"]
subj = np.array([i.split(":")[0] for i in items])
ps = pd.read_csv(R / "exp04_heterogeneity/per_subject.csv").set_index("subject")
rows = []
for sub in sorted(set(subj)):
    mk = subj == sub
    # Specification as stated in the committed script (the manuscript does not say): outcome on the subject's items,
    # accuracy control = overall accuracy, pairs with at least 10 jointly wrong items in the subject.
    Is, Js, ys_, both_s, dropped = V.pair_outcomes(pred[:, mk], gold[mk])
    kp = both_s >= 10
    Is, Js, ys_ = Is[kp], Js[kp], ys_[kp]
    Xs, _r = V.design(s, acc, Is, Js)
    b = V.ols(Xs, ys_)
    se = V.dyadic_se(Xs, ys_, b, Is, Js, n)
    rows.append({"subject": sub, "pairs": int(len(ys_)), "same_root": float(b[1]), "se": float(se[1]), "gap0": float(b[2]), "gap0_se": float(se[2]),
                 "committed_same_root": float(ps.loc[sub, "same_root"]), "committed_gap0": float(ps.loc[sub, "gap0"])})
sub = pd.DataFrame(rows)
sub["lo"] = sub.same_root - Zc * sub.se; sub["g_lo"] = sub.gap0 - Zc * sub.gap0_se; sub["g_hi"] = sub.gap0 + Zc * sub.gap0_se
OUT["C_per_subject"] = {
    "max_abs_diff_same_root": float((sub.same_root - sub.committed_same_root).abs().max()),
    "max_abs_diff_gap0": float((sub.gap0 - sub.committed_gap0).abs().max()),
    "n_positive_ci_excl_zero": int((sub.lo > 0).sum()), "median_same_root": float(sub.same_root.median()),
    "min": [sub.subject[sub.same_root.idxmin()], float(sub.same_root.min())], "max": [sub.subject[sub.same_root.idxmax()], float(sub.same_root.max())],
    "median_gap0": float(sub.gap0.median()), "gap0_ci_excl_zero": int(((sub.g_lo > 0) | (sub.g_hi < 0)).sum()),
    "gap0_ci_excl_zero_positive": int((sub.g_lo > 0).sum())}
print("[C] per-subject:", OUT["C_per_subject"])

# ---------------------------------------------------------------- D. N1b (roots weighted equally) and N1a
wrong = pred != gold[None, :]
q_a = np.zeros(pred.shape[1]); q_b = np.zeros(pred.shape[1])
rootsets = [np.flatnonzero(root_i == np.arange(1)) for root_i in []]  # placeholder (kept for clarity)
rid_models = pd.Series(np.arange(n)).groupby(pd.Series(root).values).apply(np.array)
for o in range(4):
    pass
share_all = np.zeros((4, pred.shape[1]))
for o in range(4):
    share_all[o] = ((pred == o) & wrong).sum(0)
tot = wrong.sum(0)
q_a = ((share_all / np.maximum(tot, 1)) ** 2).sum(0)
# roots equal: average over roots with >=1 wrong model on the item of the within-root share vector
num = np.zeros((4, pred.shape[1])); cnt = np.zeros(pred.shape[1])
for g, mem in rid_models.items():
    w_g = wrong[mem]
    nw = w_g.sum(0)
    has = nw > 0
    for o in range(4):
        num[o] += np.where(has, ((pred[mem] == o) & w_g).sum(0) / np.maximum(nw, 1), 0.0)
    cnt += has
q_b = ((num / np.maximum(cnt, 1)) ** 2).sum(0)
Wf = wrong.astype(float)
both_f = Wf @ Wf.T
res = {}
for name, q in (("N1a", q_a), ("N1b", q_b)):
    qbar = ((Wf * q) @ Wf.T)[I, J] / both_f[I, J]
    yy = y - qbar
    b = np.linalg.lstsq(X, yy, rcond=None)[0]
    se = jk_pinv(X, yy, root, I, J)
    res[name] = {"mean": float(yy.mean()), "shared_root": float(b[1]), "se_jk": float(se[1]), "same_month": float(b[2])}
    print(f"[D] {name}: mean {yy.mean():.4f}  shared-root {100*b[1]:.3f} (se {100*se[1]:.3f})  same-month {100*b[2]:+.3f}")
OUT["D_item_null"] = res
nul = pd.read_csv(R / "exp04_item_null/item_null.csv")
for key in ("N1a", "N1b"):
    r = nul[(nul["population"] == "primary") & nul.outcome.str.startswith(key) & (nul.term == "same_root")].iloc[0]
    print(f"   committed {key}: mean {r.outcome_mean:.4f}  shared-root {100*r.estimate:.3f}")
(V.OUTD / "independent_checks2.json").write_text(json.dumps(OUT, indent=1, default=float))
