"""Redesign of Fig. 2: dataset composition and lineage structure (primary sample, 590 models, descriptive).

(a) accuracy distribution (histogram, per-model rug, chance and S2 thresholds; outline: expanded sample);
(b) accuracy against Hub upload month: every model, monthly median with interquartile range (months with >= 8 models),
    Spearman correlation with a bootstrap-over-models interval (seed 20261026);
(c) root-by-upload-month matrix with marginals (models per month above, models per root and same-root pairs right);
(d) root sizes: models per root ranked, with the number of same-root pairs implied (n choose 2).
Run: python -m analysis.figures.redesign.rd_g_composition
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .. import data, style
from ..style import COL2, plt
from .common4 import OUT4, save4

FIG_ID = "RD_G_dataset_composition"
SEED, B = 20261026, 2000


def draw():
    style.apply()
    dp, de = data.pairs("primary"), data.pairs("expanded")
    pop = dp["pop"].copy(); pop["acc"] = np.asarray(dp["acc"])
    acc_e = np.asarray(de["acc"])
    months = pd.period_range(pop.created_month.min(), pop.created_month.max(), freq="M").astype(str).tolist()
    pop["m"] = pop.created_month.map({m: i for i, m in enumerate(months)})
    rho = spearmanr(pop.m, pop.acc)[0]
    rng = np.random.default_rng(SEED)
    boots = [spearmanr(pop.m.to_numpy()[ix], pop.acc.to_numpy()[ix])[0] for ix in (rng.integers(0, len(pop), len(pop)) for _ in range(B))]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    cnt = pop.groupby("root").size().sort_values(ascending=False)
    fig = plt.figure(figsize=(COL2, 6.1))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.0, 1.9], width_ratios=[1.0, 1.0], hspace=0.62, wspace=0.28, left=0.1, right=0.97, top=0.965, bottom=0.07)
    # (a)
    ax = fig.add_subplot(gs[0, 0])
    bins = np.linspace(0.2, 0.85, 40)
    ax.hist(pop.acc, bins=bins, color=style.SAMPLE["primary"], alpha=0.85, label=f"primary (n = {len(pop)})")
    ax.hist(acc_e, bins=bins, histtype="step", color=style.SAMPLE["expanded"], lw=1.0, label=f"expanded (n = {len(acc_e)})")
    ax.axvline(0.25, color=style.GREY, lw=0.7, ls=":"); ax.axvline(0.30, color=style.SAME, lw=0.8, ls="--")
    ax.axvline(pop.acc.median(), color=style.INK, lw=0.7)
    top = ax.get_ylim()[1]
    ax.text(0.246, top * 0.93, "chance\n0.25", fontsize=5.3, color=style.GREY, ha="right", va="top")
    ax.text(0.305, top * 0.93, f"S2 cutoff 0.30\n{int((pop.acc < 0.30).sum())} below", fontsize=5.3, color=style.SAME, va="top")
    ax.text(pop.acc.median() + 0.006, top * 0.6, f"median {pop.acc.median():.3f}", fontsize=5.3, rotation=90, va="top")
    ax.plot(pop.acc, np.full(len(pop), -top * 0.035), "|", color=style.SAMPLE["primary"], ms=3, alpha=0.4, clip_on=False)
    ax.set_xlabel("MMLU accuracy of the model"); ax.set_ylabel("Models")
    ax.legend(loc="upper right", fontsize=5.4)
    ax.set_title("Accuracy distribution", loc="left", pad=4, fontsize=6.8)
    style.panel(ax, "a", x=-0.16, y=1.08)
    # (b)
    ax = fig.add_subplot(gs[0, 1])
    jit = np.random.default_rng(1).uniform(-0.25, 0.25, len(pop))
    ax.scatter(pop.m + jit, pop.acc, s=3, color=style.GREY, alpha=0.45, lw=0)
    g = pop.groupby("m").acc
    ok = g.size()[g.size() >= 8].index
    med, q1, q3 = g.median()[ok], g.quantile(0.25)[ok], g.quantile(0.75)[ok]
    ax.vlines(ok, q1, q3, color=style.PRE, lw=2.2); ax.plot(ok, med, "o", color="white", mec=style.PRE, ms=3.2, mew=0.9, zorder=3)
    ax.axhline(0.30, color=style.SAME, lw=0.6, ls="--"); ax.axhline(0.25, color=style.GREY, lw=0.6, ls=":")
    tick = list(range(0, len(months), 6))
    ax.set_xticks(tick); ax.set_xticklabels([months[i] for i in tick], rotation=45, ha="right", fontsize=5.3)
    ax.set_ylabel("MMLU accuracy"); ax.set_xlabel("Hub upload month")
    ax.set_title(f"Accuracy by upload month: Spearman {rho:.2f}\n(95% CI {lo:.2f}-{hi:.2f}, bootstrap over models)", loc="left", pad=4, fontsize=6.0)
    ax.text(0.01, 0.97, "bars: IQR and median, months with >= 8 models", transform=ax.transAxes, fontsize=5.0, color=style.GREY, va="top")
    style.panel(ax, "b", x=-0.16, y=1.08)
    # (c)
    sub = gs[1:, :].subgridspec(2, 2, height_ratios=[0.22, 1], width_ratios=[1, 0.26], hspace=0.04, wspace=0.03)
    axm = fig.add_subplot(sub[1, 0])
    big = cnt[cnt >= 8].index.tolist()
    mid = cnt[(cnt >= 2) & (cnt < 8)].index.tolist()
    first = lambda r: pop[pop.root == r].m.min()
    mid = sorted(mid, key=lambda r: (first(r), -cnt[r]))
    rows = [(r, [r]) for r in big] + [(f"{len(mid)} roots with 2-7 models", mid), (f"{int((cnt == 1).sum())} single-model roots", cnt[cnt == 1].index.tolist())]
    M = np.zeros((len(rows), len(months)))
    for k, (_, rs) in enumerate(rows):
        vc = pop[pop.root.isin(rs)].groupby("m").size()
        M[k, vc.index.to_numpy()] = vc.to_numpy()
    cm = plt.get_cmap("viridis").copy(); cm.set_bad("white")
    im = axm.imshow(np.where(M > 0, M, np.nan), aspect="auto", cmap=cm, norm=plt.matplotlib.colors.LogNorm(vmin=1, vmax=M.max()))
    for k in range(M.shape[0]):
        for c in range(M.shape[1]):
            if M[k, c] > 0:
                axm.text(c, k, f"{int(M[k, c])}", ha="center", va="center", fontsize=4.4, color="white" if M[k, c] < 12 else "black")
    axm.set_yticks(range(len(rows))); axm.set_yticklabels([(r[0].split("/")[-1] + f" ({cnt[r[0]]})") if len(r[1]) == 1 else r[0] for r in rows], fontsize=5.4)
    axm.set_xticks(range(0, len(months), 3)); axm.set_xticklabels([months[i] for i in range(0, len(months), 3)], rotation=60, ha="right", fontsize=5.0)
    axm.set_xlabel("Hub upload month"); [sp.set_visible(False) for sp in axm.spines.values()]
    axt = fig.add_subplot(sub[0, 0], sharex=axm)
    axt.bar(range(len(months)), M.sum(0), color=style.SAMPLE["primary"], width=0.8); axt.set_ylabel("models", fontsize=5.5)
    axt.tick_params(labelbottom=False, labelsize=5); axt.spines["bottom"].set_visible(False)
    axt.set_title("Models by root and upload month (each cell: number of models; root rows pooled as labelled)", loc="left", pad=3, fontsize=6.4)
    style.panel(axt, "c", x=-0.17, y=0.95)
    axr = fig.add_subplot(sub[1, 1], sharey=axm)
    tot = M.sum(1); pairs = np.array([sum(cnt[r] * (cnt[r] - 1) // 2 for r in rs) for _, rs in rows])
    axr.barh(range(len(rows)), pairs, color=style.SAME, height=0.7)
    for k, v in enumerate(pairs):
        axr.text(v + max(pairs) * 0.03, k, f"{int(v):,}", va="center", fontsize=4.8)
    axr.set_xlim(0, max(pairs) * 1.45); axr.set_xlabel("same-root pairs", fontsize=5.6); axr.tick_params(labelleft=False, labelsize=5)
    axr.spines["left"].set_visible(False); axr.set_ylim(len(rows) - 0.5, -0.5)
    return fig, dict(rho=rho, ci=(lo, hi), n=len(pop), same_pairs=int(pairs.sum()))


def main():
    fig, info = draw()
    save4(fig, FIG_ID, "analysis/figures/redesign/rd_g_composition.py", [data.RES / "exp04_final/model_flow.csv"], summary=info, seed=SEED, bootstrap_draws=B)
    return info


if __name__ == "__main__":
    print(main())
