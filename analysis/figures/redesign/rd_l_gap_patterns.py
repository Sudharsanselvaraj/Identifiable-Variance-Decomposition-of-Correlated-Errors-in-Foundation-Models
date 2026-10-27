"""Pilot-style redesign of Fig. 5: raw agreement patterns by release gap, lineage status and capability. Descriptive, post hoc.

(a) density map of a_ij against the release gap in months (different-root pairs, hexbin, log colour) with same-root pairs overlaid and per-month medians;
(b) split raincloud per gap bin: different-root (left) and same-root (right) distributions, individual same-root pairs as points, n per half;
(c) quantile matrix: deciles of a_ij by gap bin for different-root pairs and (bins with >= 45 pairs) same-root pairs, so shape differences are read directly;
(d) mean-agreement matrix by accuracy tertile x gap bin for both relations, then the same-minus-different difference with delete-one-root jackknife 95% CI
    (cells with >= 20 same-root pairs; values from rd_d_cells.csv, which tests tie to the pair data).
Run: python -m analysis.figures.redesign.rd_l_gap_patterns
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import data, style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_L_gap_patterns"
BINS = ["0", "1-2", "3-5", "6-11", ">=12"]


def draw():
    style.apply()
    from lineage_era.ollb.pair_gate import month_index
    d = data.pairs("primary")
    X, y, i, j = d["X"], d["y"].astype(float), d["i"], d["j"]
    names = d["names"]; mon = month_index(d["pop"].created_month)
    gap = np.abs(mon[i] - mon[j]).astype(float)
    same = X[:, names.index("same_root")] == 1
    gb = np.full(len(y), 4)
    for k, n in enumerate(["gap0", "gap1_2", "gap3_5", "gap6_11"]): gb[X[:, names.index(n)] == 1] = k
    cells = pd.read_csv(style.OUT / "redesign_v3" / "data" / "rd_d_cells.csv")
    cuts = __import__("json").load(open(style.OUT / "redesign_v3" / "data" / "rd_d_cuts.json"))["cuts"]
    fig = plt.figure(figsize=(6.6, 7.5))
    G = fig.add_gridspec(3, 2, height_ratios=[1.15, 1.0, 1.15], width_ratios=[1.0, 1.0], hspace=0.5, wspace=0.3, left=0.17, right=0.97, top=0.965, bottom=0.055)
    # (a) gap x a_ij density
    sub = G[0, 0].subgridspec(1, 2, width_ratios=[1, 0.18], wspace=0.04)
    ax = fig.add_subplot(sub[0]); axm = fig.add_subplot(sub[1], sharey=ax)
    hb = ax.hexbin(gap[~same] + np.random.default_rng(0).uniform(-0.3, 0.3, (~same).sum()), y[~same], gridsize=(26, 40), bins="log", cmap="Greys", mincnt=1, linewidths=0, extent=(-0.5, 26.5, 0.05, 1.0))
    ax.scatter(gap[same] + np.random.default_rng(1).uniform(-0.3, 0.3, same.sum()), y[same], s=1.5, color="#D1495B", alpha=0.45, lw=0, rasterized=True)
    mm = pd.DataFrame({"g": gap[~same], "y": y[~same]}).groupby("g").y.median()
    ax.plot(mm.index, mm.values, color="#1B6CA8", lw=1.2, marker="o", ms=1.8, label="different-root median per month (an ordered, continuous gap)")
    ax.set_xlabel("release gap (months between uploads)", fontsize=5.8); ax.set_ylabel("$a_{ij}$", fontsize=6.4)
    ax.set_title(f"Gap in months vs agreement: {int((~same).sum()):,} different-root pairs\n(density) and {int(same.sum()):,} same-root pairs (red)", loc="left", fontsize=5.3, pad=3)
    ax.legend(fontsize=4.6, loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False)
    ys = np.linspace(0.05, 1, 40)
    for v, c in ((y[~same], "#555"), (y[same], "#D1495B")):
        h, _ = np.histogram(v, bins=ys, density=True); axm.plot(h, (ys[1:] + ys[:-1]) / 2, color=c, lw=0.8)
    axm.tick_params(labelleft=False, labelbottom=False); axm.spines["bottom"].set_visible(False)
    style.panel(ax, "a", x=-0.16, y=1.07)
    # (b) split raincloud
    ax = fig.add_subplot(G[0, 1])
    rng = np.random.default_rng(2)
    for k in range(5):
        for rel, m, side, col in (("diff", ~same, -1, "#1B6CA8"), ("same", same, 1, "#D1495B")):
            v = y[(gb == k) & m]
            if len(v) < 5: continue
            kde = np.histogram(v, bins=np.linspace(0.05, 1, 36), density=True)
            h, e = kde; h = h / h.max() * 0.42
            ax.fill_betweenx((e[1:] + e[:-1]) / 2, k, k + side * h, color=col, alpha=0.55, lw=0)
            if rel == "same" and len(v) < 800:
                ax.scatter(k + 0.05 + rng.uniform(0, 0.25, len(v)), v, s=1.6, color="#8E2A38", alpha=0.6, lw=0)
            ax.plot([k, k + side * 0.45], [np.median(v)] * 2, color="k", lw=0.8)
            ax.text(k + side * 0.22, 0.02, f"{len(v):,}", fontsize=3.8, ha="center", rotation=90, va="bottom", color=col)
    ax.set_xticks(range(5)); ax.set_xticklabels(BINS); ax.set_xlabel("release gap (months)", fontsize=5.8); ax.set_ylabel("$a_{ij}$", fontsize=6.4); ax.set_ylim(0, 1.02)
    ax.axhline(1 / 3, color=style.GREY, lw=0.5, ls=":")
    ax.set_title("Distributions by gap bin: different-root (blue, left),\nsame-root (red, right); bar = median", loc="left", fontsize=5.3, pad=3)
    style.panel(ax, "b", x=-0.16, y=1.07)
    # (c) quantile matrix
    ax = fig.add_subplot(G[1, 0])
    qs = np.arange(10, 100, 10)
    rows, lab = [], []
    short = {"different-root": "diff.-root", "same-root": "same-root"}
    for rel, m in (("different-root", ~same), ("same-root", same)):
        for k in range(5):
            v = y[(gb == k) & m]
            if len(v) >= 45:
                rows.append(np.percentile(v, qs)); lab.append(f"{short[rel]}, gap {BINS[k]} (n={len(v):,})")
    Q = np.array(rows) * 100
    im = ax.imshow(Q, aspect="auto", cmap="magma_r", vmin=0, vmax=100)
    for r in range(Q.shape[0]):
        for c in range(Q.shape[1]): ax.text(c, r, f"{Q[r,c]:.0f}", ha="center", va="center", fontsize=4.3, color="white" if Q[r, c] > 55 else "black")
    ax.set_xticks(range(len(qs))); ax.set_xticklabels([f"{q}%" for q in qs], fontsize=5); ax.set_yticks(range(len(lab))); ax.set_yticklabels(lab, fontsize=4.6)
    ax.axhline(5 - 0.5, color="white", lw=1.2)
    ax.set_xlabel("percentile of $a_{ij}$ (points)", fontsize=5.8)
    ax.set_title("Quantile matrix: the whole distribution", loc="left", fontsize=5.6, pad=3)
    style.panel(ax, "c", x=-0.62, y=1.07)
    # (d) tertile x gap matrices
    sub = G[1, 1].subgridspec(1, 3, wspace=0.12)
    tl = [f"< {cuts[0]:.2f}", f"{cuts[0]:.2f}-{cuts[1]:.2f}", f"> {cuts[1]:.2f}"]
    def mat(col):
        Mx = np.full((3, 5), np.nan)
        for r in cells.itertuples(): Mx[r.tertile, r.bin] = getattr(r, col)
        return Mx
    for n_, (col, ncol, ttl, cmap, vmn, vmx) in enumerate((("diff_mean", "diff_n", "different-root", "magma_r", 30, 85), ("same_mean", "same_n", "same-root", "magma_r", 30, 85), ("diff", "same_n", "same minus diff.", "PuOr_r", -35, 35))):
        a_ = fig.add_subplot(sub[n_]); Mx, Nn = mat(col) * 100, mat(ncol)
        if n_ >= 1: Mx = np.where(Nn >= 20, Mx, np.nan)
        cm = plt.get_cmap(cmap).copy(); cm.set_bad("#EDEDED")
        a_.imshow(np.ma.masked_invalid(Mx), cmap=cm, vmin=vmn, vmax=vmx, aspect="auto")
        for t in range(3):
            for k in range(5):
                if np.isfinite(Mx[t, k]):
                    extra = ""
                    if n_ == 2:
                        r_ = cells[(cells.tertile == t) & (cells.bin == k)].iloc[0]; extra = f"\n±{196*r_.diff_se:.0f}"
                    a_.text(k, t, f"{Mx[t,k]:.0f}{extra}", ha="center", va="center", fontsize=4.0, color="white" if (n_ < 2 and Mx[t, k] > 58) else "black")
        a_.set_xticks(range(5)); a_.set_xticklabels(BINS, fontsize=4.4); a_.set_yticks(range(3)); a_.set_yticklabels(tl if n_ == 0 else [], fontsize=4.4)
        a_.set_title(ttl, fontsize=5.0, pad=2)
    fig.text(0.535, 0.636, "d", fontsize=9, fontweight="bold")
    fig.text(0.56, 0.636, "Mean agreement by accuracy tertile x gap bin;\nright: difference ± jackknife 95% half-width", fontsize=4.7, va="bottom")
    # (e) ECDF wall: tertile columns, all gap bins
    sub = G[2, :].subgridspec(1, 3, wspace=0.12)
    cmg = plt.get_cmap("magma")
    tb = np.digitize(X[:, names.index("acc_sum")], cuts)
    for t in range(3):
        a_ = fig.add_subplot(sub[t])
        for k in range(5):
            for rel, m, ls in (("diff", ~same, "-"), ("same", same, "--")):
                v = np.sort(y[(gb == k) & (tb == t) & m])
                if len(v) < 20: continue
                a_.step(v, np.arange(1, len(v) + 1) / len(v), color=cmg(0.1 + 0.17 * k), ls=ls, lw=0.9, label=f"{BINS[k]} {rel} ({len(v):,})")
        a_.axvline(1 / 3, color=style.GREY, lw=0.4, ls=":"); a_.set_xlim(0.1, 1); a_.set_ylim(0, 1.02)
        a_.set_title(f"accuracy sum {tl[t]}", fontsize=5.4, pad=2); a_.set_xlabel("$a_{ij}$", fontsize=5.6)
        if t == 0: a_.set_ylabel("empirical CDF", fontsize=5.8); style.panel(a_, "e", x=-0.28, y=1.1)
        else: a_.tick_params(labelleft=False)
        a_.legend(fontsize=3.4, loc="lower right", frameon=False, ncol=1)
    return fig


def main():
    fig = draw()
    cells = style.OUT / "redesign_v3" / "data" / "rd_d_cells.csv"
    save5(fig, FIG_ID, "analysis/figures/redesign/rd_l_gap_patterns.py", [cells, style.OUT / "redesign_v3" / "data" / "rd_d_cuts.json"])


if __name__ == "__main__":
    main()
