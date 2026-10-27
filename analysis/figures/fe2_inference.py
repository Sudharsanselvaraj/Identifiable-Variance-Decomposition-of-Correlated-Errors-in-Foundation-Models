"""FE2: how the uncertainty of the shared-root coefficient depends on the dependence unit.

(a,b) confidence curves (two-sided p-value as a function of the hypothesised coefficient) for the primary
and expanded samples under five interval methods; (c) Lorenz curve of jackknife variance against same-root
pairs; (d) estimate after leaving the k roots with most same-root pairs out (k = 0..5), with delete-one-root
jackknife 95% intervals recomputed on the remaining roots.
All of it is post hoc; the pre-specified interval is the model-level one.
Run: python -m analysis.figures.fe2_inference   (from the repository root)
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import data, stats, style
from .style import COL2, plt

FIG_ID = "FE2_inference"
SEED = 20261026
B = 999
POPS = ("primary", "expanded")


def compute():
    res = {}
    for pop in POPS:
        d = data.pairs(pop)
        X, y, i, j, rid = d["X"], d["y"], d["i"], d["j"], d["rid"]
        k = d["names"].index("same_root")
        N, G = len(d["pop"]), int(rid.max() + 1)
        b, se_m = stats.ols_twoway(X, y, i, j, N)
        _, se_r = stats.ols_twoway(X, y, rid[i], rid[j], G)
        Bj = stats.jackknife_betas(X, y, rid, i, j)
        se_j = stats.jackknife_se(Bj)[k]
        same = rid[i] == rid[j]
        per_root = pd.Series(rid[i][same]).value_counts()
        reps_path = style.DATA_OUT / f"fe2_bootstrap_{pop}.csv"
        if reps_path.exists():
            reps = pd.read_csv(reps_path)["same_root"].to_numpy()
        else:
            reps = stats.root_bootstrap(d, k, B, SEED)
            style.DATA_OUT.mkdir(parents=True, exist_ok=True)
            pd.DataFrame({"same_root": reps}).to_csv(reps_path, index=False)
        contrib = (G - 1) / G * (Bj[:, k] - Bj[:, k].mean()) ** 2
        share = contrib / contrib.sum()
        # leave-k-largest-out
        order = per_root.index.tolist()
        lk = []
        for kk in range(0, 6):
            drop = order[:kk]
            keep = ~(np.isin(rid[i], drop) | np.isin(rid[j], drop))
            Xk, yk, ik, jk = X[keep], y[keep], i[keep], j[keep]
            bk = np.linalg.lstsq(Xk, yk, rcond=None)[0]
            Bk = stats.jackknife_betas(Xk, yk, rid, ik, jk)
            sek = stats.jackknife_se(Bk)[k]
            lk.append({"k": kk, "dropped": [str(d["group_name"].iloc[g]) for g in drop], "estimate": float(bk[k]),
                       "se": float(sek), "pairs": int(keep.sum()), "same_root_pairs": int((same & keep).sum())})
        res[pop] = dict(b=float(b[k]), se_model=float(se_m[k]), se_root=float(se_r[k]), se_jk=float(se_j), reps=reps,
                        df=int(len(per_root) - 1), share=share, per_root=per_root, leave=lk, G=G,
                        names=[str(d["group_name"].iloc[g]) for g in range(G)], contrib_order=np.argsort(-share), same_pairs=int(same.sum()))
    return res


def draw(res):
    style.apply()
    fig = plt.figure(figsize=(COL2, 4.2))
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 1], width_ratios=[1, 1, 1], hspace=0.55, wspace=0.42,
                          left=0.07, right=0.985, top=0.95, bottom=0.09)
    letters = iter("abcde")
    for col, pop in enumerate(POPS):
        r = res[pop]
        ax = fig.add_subplot(gs[0, col])
        xs = np.linspace(r["b"] - 0.05, r["b"] + 0.095, 800)
        curves = {"model-dyadic": stats.normal_pvalue(xs, r["b"], r["se_model"]),
                  "root-dyadic": stats.normal_pvalue(xs, r["b"], r["se_root"]),
                  "jackknife (normal)": stats.normal_pvalue(xs, r["b"], r["se_jk"]),
                  "jackknife (t, 62 df)": stats.t_pvalue(xs, r["b"], r["se_jk"], r["df"]),
                  "root bootstrap": stats.empirical_pvalue(xs, r["reps"])}
        ls = {"model-dyadic": "-", "root-dyadic": "--", "jackknife (normal)": "-", "jackknife (t, 62 df)": ":", "root bootstrap": "-."}
        for name, p in curves.items():
            lab = name.replace("62 df", f"{r['df']} df")
            ax.plot(xs * 100, p, color=style.METHOD[name], ls=ls[name], lw=1.2 if "jackknife (normal)" in name else 0.9, label=lab)
        ax.axhline(0.05, color=style.GREY, lw=0.5)
        ax.text(ax.get_xlim()[1], 0.058, "p = 0.05", ha="right", fontsize=5.5, color=style.GREY)
        ax.set_xlabel("Shared-root coefficient (percentage points)")
        ax.set_ylabel("Two-sided p-value of hypothesised value")
        ax.set_ylim(0, 1.02)
        ax.set_title(f"{pop.capitalize()} sample: {r['b']*100:.1f} points", loc="left", pad=8)
        style.panel(ax, next(letters))
        if col == 0:
            ax.legend(loc="upper right", handlelength=2.2, labelspacing=0.25)
    # (c) Lorenz concentration, primary
    ax = fig.add_subplot(gs[0, 2])
    r = res["primary"]
    o = r["contrib_order"]
    pairs_by_root = np.array([int(r["per_root"].get(g, 0)) for g in range(r["G"])], float)
    xs = np.r_[0, np.cumsum(pairs_by_root[o]) / pairs_by_root.sum()]
    ys = np.r_[0, np.cumsum(r["share"][o])]
    ax.plot([0, 1], [0, 1], color=style.GREY, lw=0.6, ls="--", label="equal contribution")
    ax.plot(xs * 100, ys * 100, color=style.SAME, lw=1.2, label="roots ordered by variance share")
    ax.plot([0, 100], [0, 100], color=style.GREY, lw=0.6, ls="--")
    lines = [f"{r['names'][g].split('/')[-1]}: {r['share'][g]*100:.0f}% of variance, {pairs_by_root[g]/pairs_by_root.sum()*100:.0f}% of pairs" for g in o[:3]]
    ax.text(97, 47, "largest contributors\n" + "\n".join(lines), ha="right", va="top", fontsize=5.2)
    ax.plot(xs[1] * 100, ys[1] * 100, "o", color=style.SAME, ms=3)
    eff = 1 / (r["share"] ** 2).sum()
    ax.text(97, 4, f"effective clusters = {eff:.1f}\n(1 / sum of squared shares)", ha="right", fontsize=5.5)
    ax.set_xlabel("Cumulative share of same-root pairs (%)")
    ax.set_ylabel("Cumulative share of jackknife variance (%)")
    ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.set_title("Primary sample: variance concentration", loc="left", pad=8)
    style.panel(ax, next(letters))
    # (d) leave-k-largest-out
    ax = fig.add_subplot(gs[1, :])
    w = 0.34
    for n_, pop in enumerate(POPS):
        lk = res[pop]["leave"]
        ks = np.array([e["k"] for e in lk]) + (n_ - 0.5) * w
        est = np.array([e["estimate"] for e in lk]) * 100
        lo = est - 196 * np.array([e["se"] for e in lk])
        hi = est + 196 * np.array([e["se"] for e in lk])
        ax.errorbar(ks, est, yerr=[est - lo, hi - est], fmt="o" if n_ == 0 else "s", ms=3.8, color=style.SAMPLE[pop],
                    capsize=2, lw=0.9, label=f"{pop} sample")
        for kk, e, l_ in zip(ks, est, lk):
            ax.text(kk, e + (hi[0] - est[0]) * 0 + 0, "", fontsize=4)
    labels = ["none"] + [", ".join(n.split("/")[-1] for n in res["primary"]["leave"][kk]["dropped"][-1:]) + f" (+{kk-1} more)" if kk > 1 else res["primary"]["leave"][kk]["dropped"][-1].split("/")[-1] for kk in range(1, 6)]
    ax.set_xticks(range(6))
    ax.set_xticklabels([f"k = {kk}\n" + ("none dropped" if kk == 0 else "+ " + res['primary']['leave'][kk]['dropped'][-1].split('/')[-1]) for kk in range(6)], fontsize=5.8)
    ax.set_ylabel("Shared-root coefficient (points)")
    ax.set_title("Estimate after removing the k roots with most same-root pairs", loc="left", pad=8)
    ax.axhline(res["primary"]["b"] * 100, color=style.GREY, lw=0.5, ls=":")
    ax.legend(loc="upper left", ncol=2)
    style.panel(ax, next(letters), x=-0.045)
    return fig


def main():
    res = compute()
    rows = [dict(population=p, **{k: (';'.join(v) if k == 'dropped' else v) for k, v in e.items()}) for p in POPS for e in res[p]['leave']]
    pd.DataFrame(rows).to_csv(style.DATA_OUT / 'fe2_leave_k.csv', index=False)
    fig = draw(res)
    inputs = [data.need(data.RES / "exp04_final" / "inference_audit.csv"), style.DATA_OUT / "fe2_bootstrap_primary.csv",
              style.DATA_OUT / "fe2_bootstrap_expanded.csv"]
    extra = {"summary": {p: {k: (v if not isinstance(v, (np.ndarray, pd.Series)) else None) for k, v in res[p].items()
                             if k in ("b", "se_model", "se_root", "se_jk", "df", "G", "same_pairs", "leave")} for p in POPS}}
    style.save(fig, FIG_ID, inputs=inputs, script="analysis/figures/fe2_inference.py",
               method="OLS Eq.2; dyadic SEs (model, root); delete-one-root jackknife; root cluster bootstrap B=999; leave-k-largest-roots-out",
               seed=SEED, extra=extra)
    return res


if __name__ == "__main__":
    main()
