"""FE6: heterogeneity of the lineage association (primary sample, post hoc).

(a) per-root shared-root coefficients (one joint regression with an indicator per multi-model root, model-level
dyadic SEs, as in scripts/run_exp04_revision3.py r8) for roots with >= 10 same-root pairs, plus the
random-effects pooled estimate; roots with fewer pairs shown as grey points without intervals;
(b) capability strata; (c) 57 subjects ranked, coloured by MMLU category, with model-level 95% intervals.
Run: python -m analysis.figures.fe6_heterogeneity
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data, stats, style
from .style import COL2, plt

FIG_ID = "FE6_heterogeneity"
CAT_COL = {"STEM": "#0072B2", "humanities": "#D55E00", "social sciences": "#009E73", "other": "#7F7F7F"}
CAT_MK = {"STEM": "o", "humanities": "s", "social sciences": "^", "other": "D"}


def per_root():
    d = data.pairs("primary")
    X, y, i, j, rid = d["X"], d["y"], d["i"], d["j"], d["rid"]
    names = d["names"]
    N = len(d["pop"])
    multi = [g for g in np.unique(rid) if ((rid[i] == g) & (rid[j] == g)).sum() > 0]
    cols = [((rid[i] == g) & (rid[j] == g)).astype(float) for g in multi]
    Z = np.column_stack([X[:, :1]] + cols + [X[:, 2:]])
    b, se = stats.ols_twoway(Z, y, i, j, N)
    est, s2 = b[1:1 + len(cols)], se[1:1 + len(cols)] ** 2
    npairs = np.array([int(c.sum()) for c in cols])
    df = pd.DataFrame({"root": [str(d["group_name"].iloc[g]) for g in multi], "estimate": est, "se": np.sqrt(s2), "pairs": npairs,
                       "models": [int((rid == g).sum()) for g in multi]})
    ok = (npairs >= 10) & np.isfinite(s2) & (s2 > 0)
    mu, se_mu, tau = stats.dl_pool(est[ok], s2[ok])
    return df, ok, dict(pooled=mu, pooled_se=se_mu, tau=tau, n_pooled=int(ok.sum()), n_ge10=int((npairs >= 10).sum()),
                        unweighted_mean=float(est.mean()), n_roots=len(est))


def draw(df, ok, pool, cap, subj):
    style.apply()
    fig = plt.figure(figsize=(COL2, 4.6))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.2], width_ratios=[1.35, 0.8, 0.0001], hspace=0.38, wspace=0.55,
                          left=0.17, right=0.985, top=0.95, bottom=0.07)
    ax = fig.add_subplot(gs[0, 0])
    big = df[df.pairs >= 10].sort_values("pairs", ascending=True).reset_index(drop=True)
    for n_, r in big.iterrows():
        used = bool(ok[df.index[df.root == r.root][0]])
        ax.errorbar(r.estimate * 100, n_, xerr=1.96 * r.se * 100, fmt="o", ms=3.4, color=style.SAME if used else style.GREY, lw=0.8, capsize=1.5)
    ax.set_yticks(list(range(len(big))) + [-2.6])
    ax.set_yticklabels([f"{r.root.split('/')[-1]}  (n={r.pairs})" for _, r in big.iterrows()] + [f"{(df.pairs < 10).sum()} roots, < 10 pairs"], fontsize=5.5)
    small = df[df.pairs < 10]
    ypos = -2.6
    ax.plot(small.estimate * 100, np.full(len(small), ypos) + np.random.default_rng(1).uniform(-0.5, 0.5, len(small)), "o", ms=2, color=style.GREY, alpha=0.45, mew=0)
    ax.axvspan((pool["pooled"] - 1.96 * pool["pooled_se"]) * 100, (pool["pooled"] + 1.96 * pool["pooled_se"]) * 100, color=style.LIGHT, zorder=0)
    ax.axvline(pool["pooled"] * 100, color=style.INK, lw=0.7)
    ax.axvline(13.29, color=style.PRE, lw=0.7, ls="--")
    ax.set_ylim(-4.0, len(big) - 0.3)
    ax.set_xlabel("Shared-root coefficient (points; model-level dyadic 95% CI)")
    ax.set_title(f"Roots with >= 10 same-root pairs ({pool['n_ge10']} roots)", loc="left", pad=6)
    ax.text(0.99, 0.99, f"band, solid line: random-effects pool\n({pool['n_pooled']} of {pool['n_ge10']} roots; one has a\nnon-positive variance estimate)\n{pool['pooled']*100:.1f} [{(pool['pooled']-1.96*pool['pooled_se'])*100:.1f}, {(pool['pooled']+1.96*pool['pooled_se'])*100:.1f}], tau = {pool['tau']*100:.1f}\ndashed: pair-weighted estimate 13.3", transform=ax.transAxes, ha="right", va="top", fontsize=5.2)
    style.panel(ax, "a", x=-0.6)
    ax = fig.add_subplot(gs[0, 1])
    c = cap.reset_index(drop=True)
    order = c.index[::-1]
    for n_, k in enumerate(order):
        r = c.loc[k]
        ax.errorbar(r.estimate * 100, n_, xerr=1.96 * r.se * 100, fmt="s", ms=3.6, color=style.PRE, lw=0.8, capsize=1.5)
    ax.set_yticks(range(len(c)))
    ax.set_yticklabels([f"{c.loc[k].group.replace('lower accuracy ', '')}\n(n={int(c.loc[k].pairs):,})" for k in order], fontsize=5.5)
    ax.axvline(13.29, color=style.PRE, lw=0.7, ls="--")
    ax.set_xlabel("Shared-root coefficient (points)")
    ax.set_title("Accuracy of the weaker model\n(same-root pairs; 95% CI as recorded)", loc="left", pad=6, fontsize=6.6)
    style.panel(ax, "b", x=-0.33)
    ax = fig.add_subplot(gs[1, :2])
    s = subj.sort_values("estimate").reset_index(drop=True)
    for n_, r in s.iterrows():
        ax.errorbar(n_, r.estimate * 100, yerr=1.96 * r.se * 100, fmt=CAT_MK[r.domain], ms=3.2, color=CAT_COL[r.domain], lw=0.5, capsize=0, alpha=0.95)
    ax.axhline(s.estimate.median() * 100, color=style.GREY, lw=0.6, ls="--")
    ax.axhline(13.29, color=style.PRE, lw=0.6, ls=":")
    ax.set_xticks([0, len(s) - 1]); ax.set_xticklabels([f"{s.subject[0].replace('_', ' ')}\n({s.estimate[0]*100:.1f})", f"{s.subject.iloc[-1].replace('_', ' ')}\n({s.estimate.iloc[-1]*100:.1f})"], fontsize=5.5)
    ax.set_xlabel("57 MMLU subjects, ranked by estimate")
    ax.set_ylabel("Shared-root coefficient (points)")
    ax.set_title(f"By subject: all 57 positive; median {s.estimate.median()*100:.1f} (dashed), pair-weighted overall 13.3 (dotted). Model-level 95% CIs.", loc="left", pad=6, fontsize=6.6)
    ax.legend(handles=[plt.Line2D([], [], marker=CAT_MK[k], color=CAT_COL[k], ls="", ms=3.5, label=f"{k} ({(s.domain == k).sum()})") for k in CAT_COL],
              loc="upper left", ncol=4, fontsize=5.8)
    style.panel(ax, "c", x=-0.08)
    return fig


def main():
    df, ok, pool = per_root()
    cap = data.csv("exp04_heterogeneity/heterogeneity.csv")
    cap = cap[cap.analysis == "by capability"]
    subj = data.csv("exp04_heterogeneity/per_subject.csv")
    rc = plt.rcParams.copy()
    import make_exp04_figures as M
    plt.rcParams.update(rc)
    subj["domain"] = subj.subject.map(M.MMLU_CATEGORY)
    subj["se"] = subj["same_root_se"]
    subj["estimate"] = subj["same_root"]
    if subj["domain"].isna().any():
        raise ValueError("subjects without a category: " + ", ".join(subj[subj.domain.isna()].subject))
    df.to_csv(style.DATA_OUT / "fe6_per_root.csv", index=False)
    fig = draw(df, ok, pool, cap, subj)
    style.save(fig, FIG_ID, inputs=[data.RES / "exp04_heterogeneity/heterogeneity.csv", data.RES / "exp04_heterogeneity/per_subject.csv",
                                    style.DATA_OUT / "fe6_per_root.csv"],
               script="analysis/figures/fe6_heterogeneity.py", method="joint per-root regression; DerSimonian-Laird pooling; per-subject regressions (committed)",
               extra={"pooled": pool})
    return df, pool


if __name__ == "__main__":
    print(main()[1])
