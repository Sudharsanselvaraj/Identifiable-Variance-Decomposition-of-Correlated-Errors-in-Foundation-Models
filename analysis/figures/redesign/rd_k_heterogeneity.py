"""Pilot figure RD-K (Fig. 11): heterogeneity of the lineage association across roots and subjects. Post hoc, exploratory.

(a) volcano-style root view: per-root shared-root coefficient (joint regression, model-level dyadic SE) against -log10 p for the 17 roots with
    >= 10 same-root pairs; bubble area = same-root pairs, dashed lines: pair-weighted estimate and p = 0.05; the 46 other roots with same-root pairs
    are drawn as a rug without p (variance not estimable from < 10 pairs);
(b) clustered matrix: root groups x 57 subjects, each cell the shared-root coefficient minus the group's median over subjects (diverging, centred
    on 0), columns and the six rows without masked cells hierarchically clustered (correlation distance, average linkage; the two rows with masked
    cells are placed below unclustered); tracks: MMLU category and number of items; left: group median and pair counts;
(c) subject bubble map: all-roots estimate against the across-group spread of the subject's cell estimates, bubble area = items, colour = category;
(d) distributions of cell estimates by root group (individual cells, median and IQR).
Source: results/figures/redesign_v3/data/rd_a_cells.csv, rd_a_groups.csv (validated against per_subject.csv and heterogeneity.csv by tests), fe6_per_root.csv.
Run: python -m analysis.figures.redesign.rd_k_heterogeneity
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.cluster import hierarchy as H
from scipy.stats import norm

from .. import data, style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_K_heterogeneity"
CAT = {"STEM": "#1B6CA8", "humanities": "#D1495B", "social sciences": "#2A9D8F", "other": "#8A8A8A"}
MIN_CELL = 20


def draw():
    style.apply()
    import make_exp04_figures as M
    plt.rcdefaults(); style.apply()
    V3 = style.OUT / "redesign_v3" / "data"
    cells = pd.read_csv(V3 / "rd_a_cells.csv"); groups = pd.read_csv(V3 / "rd_a_groups.csv"); per_root = pd.read_csv(style.DATA_OUT / "fe6_per_root.csv")
    G = len(groups)
    E = np.array([cells[f"est_{g}"] for g in range(G)]) * 100
    S = np.array([cells[f"se_{g}"] for g in range(G)]) * 100
    N = np.array([cells[f"n_{g}"] for g in range(G)])
    mask = (N < MIN_CELL) | ~np.isfinite(E)
    E = np.where(mask, np.nan, E)
    cat = cells.subject.map(M.MMLU_CATEGORY).to_numpy()
    full_rows = [g for g in range(G) if not mask[g].any()]; part_rows = [g for g in range(G) if mask[g].any()]
    med = np.nanmedian(E, axis=1); D = E - med[:, None]
    # clustering of subjects (columns) and complete rows
    Xc = D[full_rows]                                           # rows x subjects
    zc = H.linkage(Xc.T, "average", metric="correlation"); col_order = H.leaves_list(zc)
    zr = H.linkage(Xc, "average", metric="correlation"); row_order = [full_rows[k] for k in H.leaves_list(zr)] + part_rows
    fig = plt.figure(figsize=(7.16, 7.9))
    Gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.55], width_ratios=[1.0, 1.0], hspace=0.28, wspace=0.28, left=0.07, right=0.97, top=0.965, bottom=0.05)
    # (a) funnel-style support plot (per-root model-level SEs are degenerate for tiny roots, so no p-values are plotted)
    ax = fig.add_subplot(Gs[0, 0])
    pr = per_root[per_root.pairs >= 2].copy()
    ax.axvline(13.29, color=style.PRE, lw=0.6, ls=":"); 
    cmx = plt.get_cmap("viridis")
    big = pr[pr.pairs >= 10]; small = pr[pr.pairs < 10]
    ax.scatter(small.estimate * 100, small.pairs, s=7, color=style.GREY, alpha=0.7, lw=0, label=f"{len(small)} roots, 2-9 pairs")
    sc = ax.scatter(big.estimate * 100, big.pairs, s=14 + 1.4 * big.models, c=np.log10(big.models), cmap="viridis", ec="k", lw=0.3, zorder=3, label=f"{len(big)} roots, >= 10 pairs")
    for r in big.itertuples():
        if r.pairs >= 28:
            ax.annotate(r.root.split("/")[-1], (r.estimate * 100, r.pairs), xytext=(4, -1), textcoords="offset points", fontsize=4.5)
    ax.set_yscale("log"); ax.set_xlim(-2, 65)
    ax.set_xlabel("per-root shared-root coefficient (points)", fontsize=5.8); ax.set_ylabel("same-root pairs in the root (log)", fontsize=5.8)
    ax.set_title(f"Support funnel: {len(pr)} roots with >= 2 same-root pairs (single-pair roots omitted)", loc="left", fontsize=5.6, pad=3)
    ax.text(0.99, 0.97, "no p-values: per-root model-level SEs are\nunreliable for very small roots", transform=ax.transAxes, ha="right", va="top", fontsize=4.5, color=style.GREY)
    ax.legend(fontsize=4.7, loc="lower right", frameon=False)
    cb = fig.colorbar(sc, ax=ax, fraction=0.03, pad=0.01); cb.ax.tick_params(labelsize=4.5); cb.set_label("log10 models (>= 10 pairs)", fontsize=4.6)
    style.panel(ax, "a", x=-0.17, y=1.06)
    # (c) bubble map
    ax = fig.add_subplot(Gs[0, 1])
    spread = np.nanstd(E[full_rows], axis=0, ddof=1); pooled = cells.pooled.to_numpy() * 100
    for k in CAT:
        m = cat == k
        ax.scatter(pooled[m], spread[m], s=cells["items"].to_numpy()[m] * 0.35, color=CAT[k], alpha=0.75, ec="white", lw=0.4)
    top = np.argsort(-spread)[:3].tolist() + [int(np.argmax(pooled)), int(np.argmin(pooled))]
    for t in set(top):
        ax.annotate(cells.subject[t].replace("_", " "), (pooled[t], spread[t]), xytext=(3, 3), textcoords="offset points", fontsize=4.4)
    ax.axvline(13.29, color=style.PRE, lw=0.6, ls=":")
    ax.set_xlabel("all-roots coefficient of the subject (points)", fontsize=5.8); ax.set_ylabel("SD of the six unmasked root-group cells", fontsize=5.8)
    ax.set_title("Subjects: level vs between-root spread; area ~ items", loc="left", fontsize=5.8, pad=3)
    ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=c, ms=4, label=f"{k} ({int((cat == k).sum())})") for k, c in CAT.items()], fontsize=4.7, loc="upper left", frameon=False)
    style.panel(ax, "c", x=-0.17, y=1.06)
    # (b) matrix with dendrograms and tracks
    sub = Gs[1, :].subgridspec(4, 4, width_ratios=[0.1, 0.32, 1.0, 0.1], height_ratios=[0.2, 0.05, 0.05, 1.0], hspace=0.012, wspace=0.012)
    ax = fig.add_subplot(sub[3, 2])
    Mx = D[np.ix_(row_order, col_order)]
    lim = np.nanpercentile(np.abs(Mx), 98)
    cm = plt.get_cmap("RdBu_r").copy(); cm.set_bad("#E8E8E8")
    im = ax.imshow(np.ma.masked_invalid(Mx), cmap=cm, vmin=-lim, vmax=lim, aspect="auto", interpolation="nearest")
    for r_i, g in enumerate(row_order):
        for c_i, s_i in enumerate(col_order):
            if mask[g, s_i]:
                ax.plot(c_i, r_i, "x", color="#8A8A8A", ms=2.5, mew=0.5)
    ax.axhline(len(full_rows) - 0.5, color="k", lw=0.5)
    ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
    axt = fig.add_subplot(sub[0, 2]); dn = H.dendrogram(zc, no_plot=True)
    for xs, ys in zip(dn["icoord"], dn["dcoord"]): axt.plot(np.array(xs) / 10, ys, color="#555", lw=0.5)
    axt.set_xlim(0, 57); axt.axis("off")
    axl = fig.add_subplot(sub[3, 0]); dr = H.dendrogram(zr, no_plot=True)
    for xs, ys in zip(dr["icoord"], dr["dcoord"]): axl.plot(ys, (np.array(xs) - 5) / 10, color="#555", lw=0.5)
    axl.set_ylim(len(row_order) * 10 / 10, 0); axl.set_ylim(len(row_order) - 0.5 + 0, -0.5); axl.invert_xaxis(); axl.axis("off")
    t1 = fig.add_subplot(sub[1, 2]); t1.imshow(np.array([plt.matplotlib.colors.to_rgb(CAT[c]) for c in cat[col_order]])[None], aspect="auto"); t1.axis("off")
    t1.text(-0.005, 0.5, "category", transform=t1.transAxes, ha="right", va="center", fontsize=4.2)
    t2 = fig.add_subplot(sub[2, 2]); t2.imshow(plt.get_cmap("Greys")(plt.Normalize(0, cells["items"].max())(cells["items"].to_numpy()[col_order]))[None, :, :3], aspect="auto"); t2.axis("off")
    t2.text(-0.005, 0.5, "items", transform=t2.transAxes, ha="right", va="center", fontsize=4.2)
    # row annotation: group median and pairs
    axb = fig.add_subplot(sub[3, 1]); yy = np.arange(len(row_order))
    axb.barh(yy, med[row_order], color=style.SAME, height=0.7); axb.set_ylim(len(row_order) - 0.5, -0.5); axb.invert_xaxis()
    axb.set_yticks([]); axb.set_xlim(60, 0)
    for yv, g in zip(yy, row_order):
        axb.text(59, yv, f"{groups.group[g]} ({int(groups.same_root_pairs[g]):,} pairs)", fontsize=4.7, va="center", ha="left")
    axb.set_xlabel("group median (pts)", fontsize=4.8); axb.tick_params(axis="x", labelsize=4.5)
    for sp in ("left", "top"): axb.spines[sp].set_visible(False)
    cax = fig.add_subplot(sub[3, 3]); cb = fig.colorbar(im, cax=cax); cb.set_label("coefficient minus group median (points)", fontsize=4.8); cb.ax.tick_params(labelsize=4.5)
    fig.text(0.07, 0.585, "b", fontsize=9, fontweight="bold")
    fig.text(0.095, 0.585, f"Root group x 57 subjects, cell = shared-root coefficient minus the group's median over subjects; {int(mask.sum())} of {mask.size} cells masked (x, < {MIN_CELL} same-root pairs); dendrograms: correlation distance, average linkage on the six unmasked groups", fontsize=5.0)
    fig.legend(handles=[plt.Line2D([], [], marker="s", ls="", color=c, ms=4, label=k) for k, c in CAT.items()], loc="lower center", bbox_to_anchor=(0.55, 0.0), ncol=4, fontsize=5, frameon=False)
    # (d) distributions as rug inset below matrix title area: use ax placed in the left dendrogram column? place as separate axes
    return fig, dict(n_cells=int(mask.size), n_masked=int(mask.sum()), n_roots_volcano=int(len(big)))


def main():
    fig, info = draw()
    V3 = style.OUT / "redesign_v3" / "data"
    save5(fig, FIG_ID, "analysis/figures/redesign/rd_k_heterogeneity.py", [V3 / "rd_a_cells.csv", V3 / "rd_a_groups.csv", style.DATA_OUT / "fe6_per_root.csv"], summary=info)
    return info


if __name__ == "__main__":
    print(main())
