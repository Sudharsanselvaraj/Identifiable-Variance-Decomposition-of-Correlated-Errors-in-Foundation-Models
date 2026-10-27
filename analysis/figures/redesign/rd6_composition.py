"""Round-6 Fig. 2 (reference style): dataset composition, model capability and lineage structure (primary sample, descriptive).

Same data and statistics as rd_o_composition.py:
(a) accuracy x upload month, density-coloured scatter (one point per model, month jittered +-0.3 for display only) with marginal
    histograms and densities, monthly medians, S2 cutoff, Spearman with bootstrap-over-models CI (seed 20261026, 2,000 draws);
(b) clustered root-by-month heatmap (28 roots with >= 3 models; average linkage on 1 - Pearson correlation of monthly counts),
    counts printed in cells, annotation tracks for models, mean accuracy and same-root pairs;
(c) concentration curves: cumulative share of models and of same-root pairs when roots are ranked by size.
Run: python -m analysis.figures.redesign.rd6_composition
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.colors import LogNorm
from scipy.cluster.hierarchy import cophenet, dendrogram, leaves_list, linkage
from scipy.spatial.distance import squareform
from scipy.stats import gaussian_kde, spearmanr

from .. import data
from . import common6 as C
from .common6 import plt
from .rd_o_composition import B, MINM, MINMED, SEED

FIG_ID = "R6_composition"


def prepare():
    dp = data.pairs("primary")
    pop = dp["pop"].copy(); pop["acc"] = np.asarray(dp["acc"])
    months = pd.period_range(pop.created_month.min(), pop.created_month.max(), freq="M").astype(str).tolist()
    pop["m"] = pop.created_month.map({m: i for i, m in enumerate(months)})
    rho = spearmanr(pop.m, pop.acc)[0]; rng = np.random.default_rng(SEED)
    bt = [spearmanr(pop.m.to_numpy()[ix], pop.acc.to_numpy()[ix])[0] for ix in (rng.integers(0, len(pop), len(pop)) for _ in range(B))]
    lo, hi = np.percentile(bt, [2.5, 97.5])
    cnt = pop.groupby("root").size().sort_values(ascending=False)
    return dict(dp=dp, pop=pop, months=months, rho=rho, lo=lo, hi=hi, cnt=cnt)


def panel_a(fig, ctx, sub):
    """(a) cells: sub[0, 0] top marginal, sub[1, 0] main, sub[1, 1] right marginal, sub[1, 2] spacer."""
    dp, pop, months, rho, lo, hi, cnt = (ctx[k] for k in ("dp", "pop", "months", "rho", "lo", "hi", "cnt"))
    # (a) density scatter with marginals
    ax = fig.add_subplot(sub[1, 0]); axt = fig.add_subplot(sub[0, 0], sharex=ax); axr = fig.add_subplot(sub[1, 1], sharey=ax)
    jit = np.random.default_rng(7).uniform(-0.3, 0.3, len(pop))
    x = pop.m.to_numpy() + jit; yv = pop.acc.to_numpy()
    xyk = gaussian_kde(np.vstack([x / len(months), yv]))(np.vstack([x / len(months), yv])); o = np.argsort(xyk)
    sc = ax.scatter(x[o], yv[o], c=xyk[o] / xyk.max(), cmap="turbo", s=9, lw=0.25, ec="white", vmin=0, vmax=1, zorder=3)
    g = pop.groupby("m").acc; ok = g.size()[g.size() >= MINMED].index
    ax.plot(ok, g.median()[ok], "-", color="black", lw=1.4, marker="o", ms=3.2, mfc="white", mec="black", zorder=4, label=f"monthly median (months with >= {MINMED} models)")
    ax.axhline(0.30, color=C.RED, lw=1.0, ls="--", zorder=2, label=f"S2 cutoff 0.30 ({int((pop.acc < 0.30).sum())} models below)")
    ax.axhline(0.25, color=C.GREY, lw=0.8, ls=":", zorder=2, label="chance (0.25)")
    tick = list(range(0, len(months), 6)); ax.set_xticks(tick); ax.set_xticklabels([months[i] for i in tick], rotation=40, ha="right", fontsize=C.f(5.6))
    ax.set_ylabel("MMLU accuracy"); ax.set_xlabel("Hub upload month"); ax.set_xlim(-1, len(months)); ax.set_ylim(0.15, 0.85)
    ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.56), fontsize=C.f(5.0))
    C.statbox(ax, f"n = {len(pop)} models\nSpearman $\\rho$ = {rho:.2f}\n95% CI {lo:.2f} to {hi:.2f}\n(bootstrap over models)", loc="upper left", fs=5.4)
    axt.hist(pop.m, bins=np.arange(-0.5, len(months) + 0.5), color=C.BLUE, alpha=0.75, ec="white", lw=0.3)
    xs = np.linspace(-1, len(months), 200); kd = gaussian_kde(pop.m.to_numpy())(xs)
    axt.plot(xs, kd * len(pop), color="#0B3C6E", lw=1.1)
    axt.set_ylabel("models", fontsize=C.f(5.6)); axt.tick_params(labelbottom=False, labelsize=C.f(5.2))
    axr.hist(pop.acc, bins=26, orientation="horizontal", color=C.BLUE, alpha=0.75, ec="white", lw=0.3)
    ys = np.linspace(0.15, 0.85, 200); axr.plot(gaussian_kde(pop.acc.to_numpy())(ys) * len(pop) * (pop.acc.max() - pop.acc.min()) / 26, ys, color="#0B3C6E", lw=1.1)
    axr.tick_params(labelleft=False, labelsize=C.f(5.2)); axr.set_xlabel("models", fontsize=C.f(5.6))
    cax = fig.add_subplot(sub[1, 2]); cax.set_visible(False)
    cb_ax = fig.add_axes([0.0, 0.0, 0.01, 0.01]); cb_ax.set_visible(False)
    C.head(axt, "a", "Accuracy rises with upload month", x=-0.07, y=1.06)
    inset = ax.inset_axes([0.47, 0.935, 0.2, 0.03]); cb = fig.colorbar(sc, cax=inset, orientation="horizontal"); cb.set_ticks([0, 1]); cb.set_ticklabels(["low", "high"])
    cb.ax.tick_params(labelsize=C.f(4.6), length=1.5); cb.outline.set_linewidth(0.4)
    inset.text(-0.04, 0.5, "point density", transform=inset.transAxes, ha="right", va="center", fontsize=C.f(4.8))


def panel_c(fig, ctx, region):
    dp, pop, months, rho, lo, hi, cnt = (ctx[k] for k in ("dp", "pop", "months", "rho", "lo", "hi", "cnt"))
    # (c) concentration
    ac = fig.add_subplot(region)
    pairs = cnt * (cnt - 1) / 2; k = np.arange(1, len(cnt) + 1)
    cm_ = np.cumsum(cnt.to_numpy()) / cnt.sum(); cp_ = np.cumsum(pairs.to_numpy()) / pairs.sum()
    ac.fill_between(k, 0, cp_, color=C.RED, alpha=0.18, step=None); ac.fill_between(k, 0, cm_, color=C.BLUE, alpha=0.18)
    ac.plot(k, cp_, color=C.RED, lw=1.6, label="same-root pairs"); ac.plot(k, cm_, color=C.BLUE, lw=1.6, label="models")
    for q in (1, 5, 10):
        ac.scatter([q, q], [cp_[q - 1], cm_[q - 1]], s=[22, 22], c=[C.RED, C.BLUE], ec="white", lw=0.6, zorder=4)
        ac.text(q * 1.12, cp_[q - 1] - 0.005, f"{100 * cp_[q - 1]:.0f}%", fontsize=C.f(5.0), color=C.RED, va="top", fontweight="bold")
    ac.set_xscale("log"); ac.set_ylim(0, 1.02); ac.set_xlim(0.9, len(cnt) * 1.1)
    ac.set_xlabel("roots ranked by size (log)"); ac.set_ylabel("cumulative share")
    ac.legend(loc="lower right", fontsize=C.f(5.4))
    C.statbox(ac, f"{len(cnt)} roots; {int((cnt == 1).sum())} with one model\nlargest root: {int(cnt.iloc[0])} models,\n"
              f"{100 * pairs.iloc[0] / pairs.sum():.0f}% of same-root pairs", loc=(0.97, 0.42, "right", "center"), fs=5.2)
    C.head(ac, "c", "Concentration of lineage", x=-0.12, y=1.02)


def panel_b(fig, ctx, region):
    dp, pop, months, rho, lo, hi, cnt = (ctx[k] for k in ("dp", "pop", "months", "rho", "lo", "hi", "cnt"))
    pairs = cnt * (cnt - 1) / 2
    # (b) clustered heatmap
    sub = region.subgridspec(1, 6, width_ratios=[0.08, 1.0, 0.06, 0.06, 0.06, 0.62] if C.solo() else [0.1, 1.0, 0.05, 0.05, 0.05, 0.26], wspace=0.05)
    big = cnt[cnt >= MINM].index.tolist()
    M = np.zeros((len(big), len(months)))
    for r, root in enumerate(big):
        vc = pop[pop.root == root].groupby("m").size(); M[r, vc.index.to_numpy()] = vc.to_numpy()
    D = 1 - np.corrcoef(M); np.fill_diagonal(D, 0); D = np.clip((D + D.T) / 2, 0, None)
    Z = linkage(squareform(D, checks=False), "average"); order = leaves_list(Z)
    coph = cophenet(Z, squareform(D, checks=False))[0]
    ad = fig.add_subplot(sub[0, 0])
    dendrogram(Z, orientation="left", ax=ad, no_labels=True, color_threshold=0.7 * Z[:, 2].max(),
               above_threshold_color="#555555")
    ad.set_ylim(len(big) * 10, 0); ad.axis("off")
    ah = fig.add_subplot(sub[0, 1])
    cols = np.where(M.sum(0) > 0)[0]; c0, c1 = cols.min(), cols.max()
    Mo = M[order][:, c0:c1 + 1]
    im = C.heat(ah, np.where(Mo > 0, Mo, np.nan), cmap="YlOrRd", vmin=0.5, vmax=np.nanmax(M) + 0.5, fmt="{:.0f}", fs=4.2, mask_colour="#F3F6FA", lw=0.5)
    ah.set_yticks(range(len(big))); ah.set_yticklabels([str(big[o]).split("/")[-1][:26] for o in order], fontsize=C.f(4.9))
    ah.set_yticks([])
    tick = list(range(0, c1 - c0 + 1, 2)); ah.set_xticks(tick); ah.set_xticklabels([months[c0 + i] for i in tick], rotation=55, ha="right", fontsize=C.f(5.0))
    ah.set_xlabel("Hub upload month (empty cells: no models)")
    tr = [("models", cnt[big].to_numpy()[order], "Blues", "{:.0f}", True), ("acc.", np.array([pop[pop.root == r].acc.mean() for r in big])[order], "viridis", "{:.2f}", False),
          ("pairs", pairs[big].to_numpy()[order], "Purples", "{:.0f}", True)]
    for jx, (lab, v, cm, fmt, logn) in enumerate(tr):
        at = fig.add_subplot(sub[0, 2 + jx])
        C.heat(at, v[:, None], cmap=cm, norm=LogNorm(vmin=max(v.min(), 1), vmax=v.max()) if logn else None, fmt=fmt, fs=4.0, lw=0.5)
        at.set_xticks([]); at.set_yticks([]); at.set_title(lab, fontsize=C.f(5.0), pad=5 if C.solo() else 2, fontweight="bold", rotation=90 if C.solo() else 0)
    at.yaxis.tick_right(); at.set_yticks(range(len(big))); at.set_yticklabels([str(big[o]).split("/")[-1][:34] for o in order], fontsize=C.f(4.9))
    at.tick_params(axis="y", length=0, pad=2)
    pos = fig.add_subplot(sub[0, 5]).get_position(); fig.axes[-1].remove()
    cax = fig.add_axes([pos.x0 + pos.width * 0.82, pos.y0 + 0.01, pos.width * 0.06, pos.height * 0.35] if C.solo() else [pos.x0 + pos.width * 0.55, pos.y0 + 0.01, pos.width * 0.12, pos.height * 0.35])
    C.cbar(fig, im, cax=cax, label="models per root and month").set_ticks([1, 5, 10, 15, 20])
    fig.text(0.004, ad.get_position().y1 + 0.03, "b", fontsize=C.f(10.5), fontweight="bold", va="bottom", ha="left")
    ah.set_title(f"Root release-time profiles: {len(big)} roots with >= {MINM} models ({int(cnt[big].sum())} of {len(pop)} models); "
                 f"{chr(10) if C.solo() else ''}rows clustered (cophenetic r = {coph:.2f})", fontsize=C.f(7.0), pad=13 if not C.solo() else 34)
    return big, coph


def draw():
    C.apply()
    ctx = prepare()
    fig = plt.figure(figsize=(7.16, 7.6))
    G = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.75], hspace=0.27, left=0.075, right=0.985, top=0.955, bottom=0.05)
    sub = G[0].subgridspec(2, 4, height_ratios=[0.26, 1], width_ratios=[1.55, 0.24, 0.32, 1.05], hspace=0.05, wspace=0.06)
    panel_a(fig, ctx, sub)
    panel_c(fig, ctx, sub[:, 3])
    big, coph = panel_b(fig, ctx, G[1])
    rho, lo, hi = ctx["rho"], ctx["lo"], ctx["hi"]
    return fig, dict(rho=float(rho), ci=[float(lo), float(hi)], n_roots_heatmap=len(big), cophenetic=float(coph))




def export_panels():
    """Standalone panels for the manuscript: paper/figures/fig2a.pdf ... fig2c.pdf (+ 600-dpi PNG/TIFF)."""
    C.standalone()
    ctx = prepare(); script = "analysis/figures/redesign/rd6_composition.py"; inputs = [data.RES / "exp04_final/model_flow.csv"]
    out = [C.export_panel("fig2a", C.DOUBLE, 3.7, lambda fig, r: panel_a(fig, ctx, r.subgridspec(2, 3, height_ratios=[0.26, 1], width_ratios=[1.55, 0.24, 0.02], hspace=0.05, wspace=0.06)), script=script, inputs=inputs),
           C.export_panel("fig2b", C.DOUBLE, 4.9, lambda fig, r: panel_b(fig, ctx, r), script=script, inputs=inputs),
           C.export_panel("fig2c", C.SINGLE, 2.8, lambda fig, r: panel_c(fig, ctx, r), script=script, inputs=inputs)]
    C.combined()
    return out


def main():
    fig, info = draw()
    C.save6(fig, FIG_ID, "analysis/figures/redesign/rd6_composition.py", [data.RES / "exp04_final/model_flow.csv"], summary=info, note="descriptive; same statistics as RD_O")
    return info


if __name__ == "__main__":
    print(main())
