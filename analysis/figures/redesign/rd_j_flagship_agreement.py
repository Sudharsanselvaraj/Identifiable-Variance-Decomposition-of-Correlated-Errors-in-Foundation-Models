"""Pilot figure RD-J (Fig. 3): pairwise error dependence as a clustered, annotated landscape. Descriptive.

(a) 590 x 590 matrix of a_ij, hierarchical clustering (average linkage on d = 1 - a_ij; leaf order and dendrograms drawn), full data range
    on a linear 0-1 scale (no clipping), annotation tracks: lineage root (seven largest, others grey), accuracy, Hub upload month;
(b) block means between the seven largest roots and the rest, with pair counts;
(c) per-model density scatter: mean agreement with own-root models vs with all other models (identity line), models of roots with >= 2 members;
(d) pair-level density of a_ij against the pair's accuracy sum (different-root pairs, hexbin) with same-root pairs overlaid, and marginal ECDFs of a_ij;
(e) relationship map: nodes = the seven largest roots (area ~ models, ring = within-root mean), edges = mean agreement between roots (width ~ value).
Run: python -m analysis.figures.redesign.rd_j_flagship_agreement
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.cluster import hierarchy as H
from scipy.cluster.hierarchy import cophenet
from scipy.spatial.distance import squareform

from .. import data, style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_J_agreement_landscape"
ROOTCOL = ["#1B6CA8", "#D1495B", "#2A9D8F", "#8E5BA8", "#E9A23B", "#3FA7D6", "#6B4226"]


def prepare():
    d = data.pairs("primary")
    N = len(d["pop"])
    A = np.full((N, N), np.nan)
    A[d["i"], d["j"]] = d["y"]; A[d["j"], d["i"]] = d["y"]
    assert np.isfinite(A[np.triu_indices(N, 1)]).all()      # every pair has a defined outcome
    D = 1 - A; np.fill_diagonal(D, 0)
    Z = H.linkage(squareform(D, checks=False), "average")
    coph = cophenet(Z, squareform(D, checks=False))[0]
    order = H.leaves_list(Z)
    rid = d["rid"]; same = rid[d["i"]] == rid[d["j"]]
    top = pd.Series(rid[d["i"]][same]).value_counts().index[:7].tolist()
    names = [str(d["group_name"].iloc[g]).split("/")[-1] for g in top]
    return d, A, Z, order, coph, top, names


def draw():
    style.apply()
    d, A, Z, order, coph, top, names = prepare()
    N = A.shape[0]; rid = np.asarray(d["rid"]); acc = np.asarray(d["acc"]); pop = d["pop"]
    mon = pd.PeriodIndex(pop.created_month, freq="M").asi8; mon = (mon - mon.min()).astype(float)
    X, y, i, j = d["X"], d["y"].astype(float), d["i"], d["j"]
    names_all = d["names"]
    asum = X[:, names_all.index("acc_sum")]
    same = X[:, names_all.index("same_root")] == 1
    fig = plt.figure(figsize=(7.16, 8.6))
    G = fig.add_gridspec(3, 2, height_ratios=[1.55, 1.0, 1.0], width_ratios=[1.0, 1.0], hspace=0.38, wspace=0.28, left=0.07, right=0.97, top=0.965, bottom=0.05)
    # (a) clustered matrix
    sub = G[0, :].subgridspec(3, 4, width_ratios=[0.09, 0.05, 1.0, 0.12], height_ratios=[0.11, 0.07, 1.0], hspace=0.012, wspace=0.012)
    ax = fig.add_subplot(sub[2, 2])
    M = A[np.ix_(order, order)]
    vmin, vmax = np.nanmin(A), np.nanmax(A)
    cm = plt.get_cmap("magma_r").copy(); cm.set_bad("white")
    im = ax.imshow(np.ma.masked_invalid(M), cmap=cm, vmin=vmin, vmax=vmax, aspect="auto", interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
    axt = fig.add_subplot(sub[0, 2]); axl = fig.add_subplot(sub[2, 0])
    with plt.rc_context({"lines.linewidth": 0.5}):
        dn = H.dendrogram(Z, no_plot=True)
        for xs, ys in zip(dn["icoord"], dn["dcoord"]):
            axt.plot(np.array(xs) / 10, ys, color="#555555", lw=0.4)
            axl.plot(ys, np.array(xs) / 10, color="#555555", lw=0.4)
    axt.set_xlim(0, N); axt.set_ylim(0, None); axt.axis("off")
    axl.set_ylim(N, 0); axl.invert_xaxis(); axl.axis("off")
    # tracks
    rootrgb = np.ones((N, 3)) * 0.85
    for r, g in enumerate(top):
        rootrgb[rid == g] = plt.matplotlib.colors.to_rgb(ROOTCOL[r])
    def track(vals, cmap, vmn, vmx):
        c = plt.get_cmap(cmap)(plt.Normalize(vmn, vmx)(vals))[:, :3]; return c
    tr = [rootrgb[order], track(acc[order], "viridis", 0.2, 0.85), track(mon[order], "cividis", 0, mon.max())]
    # two stacked top tracks and left tracks via a nested layout
    axtr = fig.add_subplot(sub[1, 2]); axtr.imshow(np.stack(tr[:1] + tr[1:2] + tr[2:3], axis=0), aspect="auto"); axtr.axis("off")
    axtr.text(-0.004, 0.5, "root | acc. | month", transform=axtr.transAxes, ha="right", va="center", fontsize=4.2)
    axlt = fig.add_subplot(sub[2, 1]); axlt.imshow(np.stack(tr, axis=1), aspect="auto"); axlt.axis("off")
    cax = fig.add_subplot(sub[2, 3]); cb = fig.colorbar(im, cax=cax); cb.set_label(f"$a_{{ij}}$ (linear, full range {vmin:.2f}-{vmax:.2f})", fontsize=5.4); cb.ax.tick_params(labelsize=5)
    fig.text(0.07, 0.975, "a", fontsize=9, fontweight="bold")
    fig.text(0.095, 0.975, f"590 models, average-linkage clustering of 1 - $a_{{ij}}$ (cophenetic r = {coph:.2f}); tracks: seven largest roots, accuracy (viridis, 0.2-0.85), upload month (cividis)", fontsize=5.8)
    # legend for roots
    fig.legend(handles=[plt.Line2D([], [], marker="s", ls="", color=ROOTCOL[r], ms=4, label=names[r]) for r in range(7)], loc="upper center", bbox_to_anchor=(0.47, 0.668), ncol=7, fontsize=4.9, handletextpad=0.2, columnspacing=0.8, frameon=False)
    # (b) block means
    ax = fig.add_subplot(G[1, 0])
    groups = [np.flatnonzero(rid == g) for g in top]; others = np.flatnonzero(~np.isin(rid, top)); groups.append(others)
    K = len(groups); BM = np.zeros((K, K)); BN = np.zeros((K, K), int)
    for a in range(K):
        for b in range(K):
            sb = A[np.ix_(groups[a], groups[b])]
            v = sb[np.triu_indices(len(groups[a]), 1)] if a == b else sb.ravel()
            BM[a, b] = v.mean(); BN[a, b] = len(v)
    im2 = ax.imshow(BM, cmap="magma_r", vmin=vmin, vmax=vmax)
    for a in range(K):
        for b in range(K):
            ax.text(b, a, f"{BM[a,b]*100:.0f}\n({BN[a,b]:,})", ha="center", va="center", fontsize=3.9, color="white" if BM[a, b] > 0.55 else "black")
    sh = [n.replace("Meta-", "").replace("-v0.", " v0.").replace("Mixtral-8x7B", "Mixtral") for n in names] + ["others"]
    ax.set_xticks(range(K)); ax.set_xticklabels(sh, rotation=55, ha="right", fontsize=4.6); ax.set_yticks(range(K)); ax.set_yticklabels(sh, fontsize=4.6)
    ax.set_title("Block means of $a_{ij}$ (points) and pair counts", loc="left", fontsize=6.4, pad=3)
    style.panel(ax, "b", x=-0.36, y=1.05)
    # (c) per-model scatter
    ax = fig.add_subplot(G[1, 1])
    pts = []
    for g in np.unique(rid):
        mem = np.flatnonzero(rid == g)
        if len(mem) < 2: continue
        out = np.flatnonzero(rid != g)
        for m in mem:
            others_in = mem[mem != m]
            pts.append((np.nanmean(A[m, others_in]), np.nanmean(A[m, out]), g, acc[m]))
    P = pd.DataFrame(pts, columns=["within", "outside", "root", "acc"])
    hb = ax.hexbin(P.outside * 100, P.within * 100, gridsize=26, cmap="Greys", mincnt=1, bins="log", linewidths=0, alpha=0.55, extent=(30, 60, 40, 100))
    for r, g in enumerate(top):
        s = P[P.root == g]
        ax.scatter(s.outside * 100, s.within * 100, s=6 + 30 * (s.acc - 0.2), color=ROOTCOL[r], alpha=0.85, lw=0.2, ec="white", label=names[r], zorder=3)
    ax.plot([30, 60], [30, 60], color=style.INK, lw=0.5, ls="--")
    ax.set_xlim(30, 60); ax.set_ylim(40, 98)
    ax.set_xlabel("mean agreement with models outside the root (points)", fontsize=5.8); ax.set_ylabel("mean agreement with own-root models", fontsize=5.8)
    n_above = int((P.within > P.outside).sum())
    ax.set_title(f"Per-model view: {len(P)} models in roots with >= 2 members; {n_above} above the identity line", loc="left", fontsize=5.8, pad=3)
    ax.text(0.02, 0.97, "marker area ~ accuracy; grey: all roots (log density)", transform=ax.transAxes, fontsize=4.6, va="top", color=style.GREY)
    style.panel(ax, "c", x=-0.17, y=1.05)
    # (d) pair-level density with marginals
    sub = G[2, 0].subgridspec(1, 2, width_ratios=[1.0, 0.0001], wspace=0)
    ax = fig.add_subplot(G[2, 0])
    hb = ax.hexbin(asum[~same], y[~same], gridsize=48, bins="log", cmap="Greys", mincnt=1, linewidths=0, extent=(0.3, 1.7, 0.05, 1.0))
    ax.scatter(asum[same], y[same], s=1.6, color="#D1495B", alpha=0.5, lw=0, label=f"same-root pairs (n = {int(same.sum()):,})", rasterized=True)
    ax.axhline(1 / 3, color=style.GREY, lw=0.5, ls=":")
    ax.set_xlabel("accuracy sum of the pair", fontsize=5.8); ax.set_ylabel("$a_{ij}$", fontsize=6.2)
    ax.legend(loc="lower right", fontsize=4.9, frameon=False)
    ax.set_title(f"All pairs: different-root density (n = {int((~same).sum()):,}) with same-root pairs overlaid", loc="left", fontsize=5.8, pad=3)
    style.panel(ax, "d", x=-0.17, y=1.05)
    # (e) relationship map
    ax = fig.add_subplot(G[2, 1]); ax.set_xlim(-1.75, 1.75); ax.set_ylim(-1.7, 1.7); ax.axis("off")
    ang = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, 7, endpoint=False)
    xy = np.c_[np.cos(ang), np.sin(ang)] * 1.0
    cross = BM[:7, :7]; lo, hi = np.min(cross[~np.eye(7, dtype=bool)]), np.max(cross[~np.eye(7, dtype=bool)])
    for a in range(7):
        for b in range(a + 1, 7):
            w = (cross[a, b] - lo) / (hi - lo)
            ax.plot(*zip(xy[a], xy[b]), color=plt.get_cmap("magma_r")(0.25 + 0.6 * w), lw=0.4 + 3.2 * w, alpha=0.8, zorder=1, solid_capstyle="round")
            if cross[a, b] >= np.quantile(cross[np.triu_indices(7, 1)], 0.75):
                mid = (xy[a] + xy[b]) / 2; ax.text(*(mid * 0.82), f"{cross[a,b]*100:.0f}", fontsize=4.4, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.8), zorder=4)
    for r in range(7):
        n_m = len(groups[r])
        ax.scatter(*xy[r], s=40 + 12 * n_m, color=ROOTCOL[r], zorder=3, ec=plt.get_cmap("magma_r")(BM[r, r]), lw=2.2 + 3 * (BM[r, r] - 0.4))
        ax.text(*(xy[r] * 1.42), f"{names[r]}\nn = {n_m}, within {BM[r,r]*100:.0f}", fontsize=4.5, ha="center", va="center")
    ax.set_title("Relationship map between the largest roots", loc="left", fontsize=6.2, pad=3)
    ax.text(-1.7, -1.68, f"node area ~ models; ring colour and width ~ within-root mean; edge width/colour ~ mean agreement between roots\n(range {lo*100:.0f}-{hi*100:.0f} points; labels: top quartile of edges)", fontsize=4.5, color=style.GREY, va="bottom")
    style.panel(ax, "e", x=-0.02, y=1.05)
    return fig, dict(cophenetic=float(coph), n_models=N, n_models_scatter=len(P), n_above_identity=n_above, vmin=float(vmin), vmax=float(vmax))


def main():
    fig, info = draw()
    save5(fig, FIG_ID, "analysis/figures/redesign/rd_j_flagship_agreement.py", [data.RES / "exp04_final/outcome_audit.csv"], summary=info)
    return info


if __name__ == "__main__":
    print(main())
