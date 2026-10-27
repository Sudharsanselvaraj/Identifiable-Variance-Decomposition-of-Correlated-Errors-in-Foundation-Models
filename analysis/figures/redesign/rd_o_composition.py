"""Pilot-style redesign of Fig. 2: dataset composition (primary sample, descriptive).

(a) accuracy x upload-month density (hexbin) with marginal histograms; Spearman with bootstrap-over-models CI (seed 20261026);
(b) clustered root-by-month heatmap: the 28 roots with >= 3 models, rows ordered by average-linkage clustering of their
    upload-month profiles (distance 1 - Pearson correlation of monthly counts), dendrogram at left, annotation tracks for
    models, mean accuracy and same-root pairs; metric and order are descriptive, not an inferential grouping;
(c) concentration: cumulative share of models and of same-root pairs when roots are ranked by size.
Run: python -m analysis.figures.redesign.rd_o_composition
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, linkage, leaves_list
from scipy.spatial.distance import squareform
from scipy.stats import spearmanr

from .. import data, style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_O_composition"
SEED, B, MINM, MINMED = 20261026, 2000, 3, 8


def draw():
    style.apply()
    dp = data.pairs("primary")
    pop = dp["pop"].copy(); pop["acc"] = np.asarray(dp["acc"])
    months = pd.period_range(pop.created_month.min(), pop.created_month.max(), freq="M").astype(str).tolist()
    pop["m"] = pop.created_month.map({m: i for i, m in enumerate(months)})
    rho = spearmanr(pop.m, pop.acc)[0]; rng = np.random.default_rng(SEED)
    bt = [spearmanr(pop.m.to_numpy()[ix], pop.acc.to_numpy()[ix])[0] for ix in (rng.integers(0, len(pop), len(pop)) for _ in range(B))]
    lo, hi = np.percentile(bt, [2.5, 97.5])
    cnt = pop.groupby("root").size().sort_values(ascending=False)
    fig = plt.figure(figsize=(6.9, 7.3))
    G = fig.add_gridspec(2, 1, height_ratios=[0.95, 1.7], hspace=0.32, left=0.07, right=0.975, top=0.96, bottom=0.05)
    # (a)
    sub = G[0].subgridspec(2, 3, height_ratios=[0.25, 1], width_ratios=[1.5, 0.22, 1.1], hspace=0.04, wspace=0.12)
    ax = fig.add_subplot(sub[1, 0]); axt = fig.add_subplot(sub[0, 0], sharex=ax); axr = fig.add_subplot(sub[1, 1], sharey=ax)
    hb = ax.hexbin(pop.m, pop.acc, gridsize=(20, 14), cmap="Blues", mincnt=1, linewidths=0.2, edgecolors="white")
    ax.axhline(0.30, color=style.SAME, lw=0.6, ls="--"); ax.axhline(0.25, color=style.GREY, lw=0.6, ls=":")
    ax.text(len(months) - 1, 0.305, f"S2 cutoff 0.30 ({int((pop.acc < 0.30).sum())} models below)", fontsize=4.6, color=style.SAME, ha="right", va="bottom")
    g = pop.groupby("m").acc; ok = g.size()[g.size() >= MINMED].index
    ax.plot(ok, g.median()[ok], "-", color=style.INK, lw=0.9); ax.text(ok[0], g.median()[ok].iloc[0] + 0.04, "monthly median\n(months with >= 8 models)", fontsize=4.4)
    tick = list(range(0, len(months), 6)); ax.set_xticks(tick); ax.set_xticklabels([months[i] for i in tick], rotation=45, ha="right", fontsize=4.8)
    ax.set_ylabel("MMLU accuracy"); ax.set_xlabel("Hub upload month")
    axt.hist(pop.m, bins=np.arange(-0.5, len(months) + 0.5), color=style.PRE); axt.set_ylabel("models", fontsize=4.8); plt.setp(axt.get_xticklabels(), visible=False)
    axr.hist(pop.acc, bins=24, orientation="horizontal", color=style.PRE); plt.setp(axr.get_yticklabels(), visible=False); axr.set_xlabel("models", fontsize=4.8)
    axt.set_title(f"Accuracy rises with upload month: Spearman {rho:.2f} (95% CI {lo:.2f}-{hi:.2f}, bootstrap over models)", loc="left", fontsize=5.6, pad=2)
    cax = fig.add_axes([0.3, 0.915 - 0.0, 0.0, 0.0]); cax.remove()
    style.panel(axt, "a", x=-0.09, y=1.2)
    # (c) concentration
    ac = fig.add_subplot(sub[:, 2])
    pairs = cnt * (cnt - 1) / 2; k = np.arange(1, len(cnt) + 1)
    ac.plot(k, np.cumsum(cnt) / cnt.sum(), color=style.PRE, lw=1.1, label="models")
    ac.plot(k, np.cumsum(pairs) / pairs.sum(), color=style.SAME, lw=1.1, label="same-root pairs"); ac.set_xscale("log")
    for q, c in ((1, style.SAME), (5, style.SAME)): ac.plot([q, q], [0, (np.cumsum(pairs.to_numpy()) / pairs.sum())[q - 1]], color=c, lw=0.5, ls=":")
    ac.text(1.2, (pairs / pairs.sum()).iloc[0] + 0.03, f"largest root: {int(cnt.iloc[0])} models,\n{100 * pairs.iloc[0] / pairs.sum():.0f}% of same-root pairs", fontsize=4.6, color=style.SAME)
    ac.text(len(cnt) * 0.9, 0.35, f"{len(cnt)} roots;\n{int((cnt == 1).sum())} have one model", fontsize=4.6, ha="right")
    ac.set_xlabel("roots ranked by size (log)"); ac.set_ylabel("cumulative share"); ac.legend(fontsize=4.8, loc="lower right", bbox_to_anchor=(1, 0.05)); ac.set_ylim(0, 1.02)
    ac.set_title("Concentration", loc="left", fontsize=5.6, pad=2); style.panel(ac, "c", x=-0.2, y=1.1)
    # (b) clustered heatmap
    sub = G[1].subgridspec(1, 5, width_ratios=[0.16, 1.0, 0.06, 0.06, 0.06], wspace=0.2)
    big = cnt[cnt >= MINM].index.tolist()
    M = np.zeros((len(big), len(months)))
    for r, root in enumerate(big):
        vc = pop[pop.root == root].groupby("m").size(); M[r, vc.index.to_numpy()] = vc.to_numpy()
    D = 1 - np.corrcoef(M); np.fill_diagonal(D, 0); D = np.clip((D + D.T) / 2, 0, None)
    Z = linkage(squareform(D, checks=False), "average"); order = leaves_list(Z)[::-1]
    from scipy.cluster.hierarchy import cophenet
    coph = cophenet(Z, squareform(D, checks=False))[0]
    ad = fig.add_subplot(sub[0, 0]); dendrogram(Z, orientation="left", ax=ad, no_labels=True, color_threshold=0, above_threshold_color=style.GREY, link_color_func=lambda k: style.GREY)
    ad.set_xlim(ad.get_xlim()[0], -0.12 * ad.get_xlim()[0] * -1 if False else -0.18 * abs(ad.get_xlim()[0])); ad.axis("off")
    ah = fig.add_subplot(sub[0, 1])
    Mo = M[order]; ah.imshow(np.where(Mo > 0, Mo, np.nan), aspect="auto", cmap="YlGnBu", interpolation="nearest", vmin=0, vmax=np.nanmax(M))
    ah.set_facecolor("#F4F4F4")
    ah.set_yticks(range(len(big))); ah.set_yticklabels([str(big[o]).split("/")[-1][:24] for o in order], fontsize=4.3)
    cols = np.where(M.sum(0) > 0)[0]; c0, c1 = cols.min(), cols.max(); ah.set_xlim(c0 - 0.5, c1 + 0.5)
    tick = list(range(c0, c1 + 1, 3)); ah.set_xticks(tick); ah.set_xticklabels([months[i] for i in tick], rotation=45, ha="right", fontsize=4.8); ah.set_xlabel("Hub upload month (cells with 0 models blank)", fontsize=5)
    for s in ah.spines.values(): s.set_visible(False)
    tr = [("models", cnt[big].to_numpy()[order], "Greens"), ("mean acc.", np.array([pop[pop.root == r].acc.mean() for r in big])[order], "viridis"), ("same-root\npairs", pairs[big].to_numpy()[order], "Oranges")]
    for j, (lab, v, cm) in enumerate(tr):
        at = fig.add_subplot(sub[0, 2 + j]); at.imshow(v[:, None], aspect="auto", cmap=cm, norm=plt.matplotlib.colors.LogNorm(vmin=max(v.min(), 1), vmax=v.max()) if lab != "mean acc." else None)
        at.set_xticks([]); at.set_yticks([]); at.set_title(lab, fontsize=4.3, rotation=60, loc="left", pad=1)
        for r in range(len(v)): at.text(0, r, f"{v[r]:.2f}" if lab == "mean acc." else f"{int(v[r])}", ha="center", va="center", fontsize=3.3, color="black")
        for s in at.spines.values(): s.set_visible(False)
    ah.set_title(f"Root release-time profiles: {len(big)} roots with >= {MINM} models ({int(cnt[big].sum())} of {len(pop)} models); rows by clustering, cophenetic r = {coph:.2f}", loc="left", fontsize=5.4, pad=14)
    style.panel(ah, "b", x=-0.18, y=1.07)
    return fig


def main():
    save5(draw(), FIG_ID, "analysis/figures/redesign/rd_o_composition.py", [data.RES / "exp04_final/model_flow.csv"], note="descriptive")


if __name__ == "__main__":
    main()
