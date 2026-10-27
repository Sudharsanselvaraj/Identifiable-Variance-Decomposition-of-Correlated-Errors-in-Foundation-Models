"""Round-6 Fig. 3 (reference style): pairwise error dependence as an annotated landscape (primary sample, descriptive).

Same matrix, clustering and summaries as rd_j_flagship_agreement.py (prepare() is reused):
(a) 590 x 590 matrix of a_ij, average-linkage clustering on 1 - a_ij with coloured dendrograms, linear colour scale over the full data
    range, tracks for the seven largest roots, accuracy and upload month;
(b) block means between the seven largest roots and the rest (points) with pair counts;
(c) per-model scatter: mean agreement with own-root models vs with all other models (models in roots with >= 2 members);
(d) pair-level density-coloured scatter of a_ij against the accuracy sum (different-root pairs) with same-root pairs overlaid and
    binned medians with interquartile bands for both relations (bins of 0.1 in accuracy sum with >= 20 pairs);
(e) relationship map of the seven largest roots (node area ~ models, ring ~ within-root mean, edge width ~ between-root mean).
Run: python -m analysis.figures.redesign.rd6_agreement
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.cluster import hierarchy as H

from .. import data
from . import common6 as C
from .common6 import plt
from .rd_j_flagship_agreement import prepare

FIG_ID = "R6_agreement_landscape"
ROOTCOL = [C.BLUE, C.RED, C.GREEN, C.PURPLE, C.ORANGE, C.TEAL, C.BROWN]
CMAP = "RdYlBu_r"


def binned(x, y, edges, min_n=20):
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        v = y[(x >= a) & (x < b)]
        if len(v) >= min_n:
            out.append(((a + b) / 2, *np.percentile(v, [25, 50, 75]), len(v)))
    return np.array(out)


def context():
    d, A, Z, order, coph, top, names = prepare()
    N = A.shape[0]; rid = np.asarray(d["rid"]); acc = np.asarray(d["acc"]); pop = d["pop"]
    mon = pd.PeriodIndex(pop.created_month, freq="M").asi8; mon = (mon - mon.min()).astype(float)
    X, y = d["X"], d["y"].astype(float); nm = d["names"]
    asum = X[:, nm.index("acc_sum")]; same = X[:, nm.index("same_root")] == 1
    groups = [np.flatnonzero(rid == g) for g in top] + [np.flatnonzero(~np.isin(rid, top))]
    K = len(groups); BM = np.zeros((K, K)); BN = np.zeros((K, K), int)
    for a in range(K):
        for b in range(K):
            sb = A[np.ix_(groups[a], groups[b])]
            v = sb[np.triu_indices(len(groups[a]), 1)] if a == b else sb.ravel()
            BM[a, b] = v.mean(); BN[a, b] = len(v)
    return dict(d=d, A=A, Z=Z, order=order, coph=coph, top=top, names=names, N=N, rid=rid, acc=acc, pop=pop, mon=mon, X=X, y=y, nm=nm, asum=asum, same=same, groups=groups, K=K, BM=BM, BN=BN)


def panel_a(fig, ctx, region):
    d, A, Z, order, coph, top, names, N, rid, acc, pop, mon, X, y, nm, asum, same = (ctx[k] for k in ('d', 'A', 'Z', 'order', 'coph', 'top', 'names', 'N', 'rid', 'acc', 'pop', 'mon', 'X', 'y', 'nm', 'asum', 'same'))
    # (a) clustered matrix
    sub = region.subgridspec(3, 4, width_ratios=[0.1, 0.045, 1.0, 0.03], height_ratios=[0.11, 0.06, 1.0], hspace=0.012, wspace=0.012)
    ax = fig.add_subplot(sub[2, 2])
    vmin, vmax = np.nanmin(A), np.nanmax(A)
    im = ax.imshow(A[np.ix_(order, order)], cmap=CMAP, vmin=vmin, vmax=vmax, aspect="auto", interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    axt = fig.add_subplot(sub[0, 2]); axl = fig.add_subplot(sub[2, 0])
    for a_, orient in ((axt, "top"), (axl, "left")):
        H.dendrogram(Z, ax=a_, orientation=orient, no_labels=True, color_threshold=0, above_threshold_color="#3A3A3A")
        a_.axis("off")
    axl.set_ylim(N * 10, 0)
    for line in axt.collections + axl.collections:
        line.set_linewidth(0.5)
    rootrgb = np.ones((N, 3)) * 0.86
    for r, g in enumerate(top):
        rootrgb[rid == g] = plt.matplotlib.colors.to_rgb(ROOTCOL[r])
    trk = lambda v, cm, a, b: plt.get_cmap(cm)(plt.Normalize(a, b)(v))[:, :3]
    tr = [rootrgb[order], trk(acc[order], "viridis", 0.2, 0.85), trk(mon[order], "cividis", 0, mon.max())]
    axtr = fig.add_subplot(sub[1, 2]); axtr.imshow(np.stack(tr, axis=0), aspect="auto", interpolation="nearest"); axtr.axis("off")
    for k, lab in enumerate(("root", "accuracy", "month")):
        axtr.text(1.004, 1 - (k + 0.5) / 3, lab, transform=axtr.transAxes, fontsize=C.f(4.3), va="center")
    axlt = fig.add_subplot(sub[2, 1]); axlt.imshow(np.stack(tr, axis=1), aspect="auto", interpolation="nearest"); axlt.axis("off")
    cax = fig.add_subplot(sub[2, 3]); C.cbar(fig, im, cax=cax, label=f"$a_{{ij}}$ (linear, full range {vmin:.2f} to {vmax:.2f})")
    axt.text(-0.13, 1.0, "a", transform=axt.transAxes, fontsize=C.f(10.5), fontweight="bold", va="top")
    axt.set_title(f"590 x 590 agreement matrix, average-linkage clustering of 1 - $a_{{ij}}$ (cophenetic r = {coph:.2f})", fontsize=C.f(7.2), fontweight="bold", pad=3)
    fig.legend(handles=[plt.Line2D([], [], marker="s", ls="", color=ROOTCOL[r], ms=5, label=names[r]) for r in range(7)]
               + [plt.Line2D([], [], marker="s", ls="", color="#DBDBDB", ms=5, label="other roots")],
               loc="upper center", bbox_to_anchor=(0.52, ax.get_position().y0 - 0.004), ncol=4 if C.solo() else 8, fontsize=C.f(5.3), handletextpad=0.2, columnspacing=0.8)


def panel_b(fig, ctx, region):
    d, A, Z, order, coph, top, names, N, rid, acc, pop, mon, X, y, nm, asum, same = (ctx[k] for k in ('d', 'A', 'Z', 'order', 'coph', 'top', 'names', 'N', 'rid', 'acc', 'pop', 'mon', 'X', 'y', 'nm', 'asum', 'same'))
    # (b) block means
    ax = fig.add_subplot(region)
    groups, K, BM, BN = ctx["groups"], ctx["K"], ctx["BM"], ctx["BN"]
    labels = [[f"{BM[a, b] * 100:.0f}\n({BN[a, b]:,})" for b in range(K)] for a in range(K)]
    im2 = C.heat(ax, BM * 100, cmap="YlGnBu", vmin=30, vmax=90, labels=labels, fs=4.0)
    sh = [n.replace("Meta-", "").replace("Mixtral-8x7B", "Mixtral") for n in names] + ["others"]
    ax.set_xticks(range(K)); ax.set_xticklabels(sh, rotation=50, ha="right", fontsize=C.f(5.0)); ax.set_yticks(range(K)); ax.set_yticklabels(sh, fontsize=C.f(5.0))
    for t, c in zip(ax.get_xticklabels(), ROOTCOL + [C.GREY]): t.set_color(c)
    for t, c in zip(ax.get_yticklabels(), ROOTCOL + [C.GREY]): t.set_color(c)
    C.cbar(fig, im2, ax=ax, label="mean $a_{ij}$ (points)", fraction=0.045, pad=0.02)
    C.head(ax, "b", "Block means (points) and pair counts", x=-0.3)


def panel_c(fig, ctx, region):
    d, A, Z, order, coph, top, names, N, rid, acc, pop, mon, X, y, nm, asum, same = (ctx[k] for k in ('d', 'A', 'Z', 'order', 'coph', 'top', 'names', 'N', 'rid', 'acc', 'pop', 'mon', 'X', 'y', 'nm', 'asum', 'same'))
    # (c) per-model scatter
    ax = fig.add_subplot(region)
    pts = []
    for g in np.unique(rid):
        mem = np.flatnonzero(rid == g)
        if len(mem) < 2: continue
        out = np.flatnonzero(rid != g)
        for m in mem:
            pts.append((np.nanmean(A[m, mem[mem != m]]), np.nanmean(A[m, out]), g, acc[m]))
    P = pd.DataFrame(pts, columns=["within", "outside", "root", "acc"])
    ax.fill_between([30, 62], [30, 62], 30, color="#F2F2F2", zorder=0)
    rest = P[~P.root.isin(top)]
    ax.scatter(rest.outside * 100, rest.within * 100, s=10, color="#B5B5B5", ec="white", lw=0.3, zorder=2, label="other roots")
    for r, g in enumerate(top):
        s = P[P.root == g]
        ax.scatter(s.outside * 100, s.within * 100, s=6 + 34 * (s.acc - 0.2), color=ROOTCOL[r], alpha=0.9, lw=0.35, ec="white", zorder=3)
    ax.plot([30, 62], [30, 62], color=C.INK, lw=0.9, ls="--", zorder=1)
    ax.text(57, 54.5, "identity", rotation=33, fontsize=C.f(5.0), color=C.INK)
    ax.set_xlim(30, 62); ax.set_ylim(38, 98)
    ax.set_xlabel("mean agreement with models outside the root (points)"); ax.set_ylabel("mean agreement with own-root models (points)")
    n_above = int((P.within > P.outside).sum())
    C.statbox(ax, f"{len(P)} models in roots with >= 2 members\n{n_above} above the identity line\nmarker area ~ accuracy", loc="upper left", fs=5.3)
    C.head(ax, "c", "Per-model view", x=-0.15)
    return P, n_above


def panel_d(fig, ctx, region):
    d, A, Z, order, coph, top, names, N, rid, acc, pop, mon, X, y, nm, asum, same = (ctx[k] for k in ('d', 'A', 'Z', 'order', 'coph', 'top', 'names', 'N', 'rid', 'acc', 'pop', 'mon', 'X', 'y', 'nm', 'asum', 'same'))
    # (d) pair density
    ax = fig.add_subplot(region)
    ext = (0.3, 1.72, 0.0, 1.0)
    sc = C.density_scatter(ax, asum[~same], y[~same], s=0.6, extent=ext, bins=(160, 160), sigma=1.6)
    ax.scatter(asum[same], y[same], s=2.4, color="black", lw=0, alpha=0.55, rasterized=True, zorder=3)
    edges = np.arange(0.3, 1.8, 0.1)
    for m, col, lab in ((~same, "white", "different root"), (same, C.RED, "same root")):
        b = binned(asum[m], y[m], edges)
        ax.fill_between(b[:, 0], b[:, 1], b[:, 3], color=col, alpha=0.28 if col != "white" else 0.0, zorder=4)
        ax.plot(b[:, 0], b[:, 2], color=col if col != "white" else C.BLUE, lw=1.6, marker="o", ms=3.0, mec="white", mew=0.5, zorder=5,
                label=f"{lab}: median (IQR band)")
        if col == "white":
            ax.plot(b[:, 0], b[:, 1], color=C.BLUE, lw=0.7, ls="--", zorder=5); ax.plot(b[:, 0], b[:, 3], color=C.BLUE, lw=0.7, ls="--", zorder=5)
    ax.axhline(1 / 3, color=C.GREY, lw=0.6, ls=":")
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(0, 1.0)
    ax.set_xlabel("accuracy sum of the pair"); ax.set_ylabel("$a_{ij}$")
    ax.legend(loc="lower right", fontsize=C.f(5.0))
    C.statbox(ax, f"different root: n = {int((~same).sum()):,} (colour = density)\nsame root: n = {int(same.sum()):,} (black points)", loc="upper left", fs=5.1)
    ins = ax.inset_axes([0.05, 0.78, 0.22, 0.025]); cb = fig.colorbar(sc, cax=ins, orientation="horizontal"); cb.set_ticks([0, 1]); cb.set_ticklabels(["low", "high"])
    cb.ax.tick_params(labelsize=C.f(4.4), length=1.5); cb.outline.set_linewidth(0.4)
    C.head(ax, "d", "All 173,755 pairs by capability", x=-0.15)


BTW_Q = 0.98     # between-root pairs drawn: the top 2% of a_ij among models of the seven largest roots


def panel_e(fig, ctx, region):
    """Relationship map in network style: grey nodes = models of the seven largest roots, yellow hubs = roots, green = model-to-root,
    blue = within-root model pairs, light blue = the between-root pairs with the highest a_ij. Hub positions come from classical MDS of
    1 - (mean between-root a_ij); model positions inside a root are a deterministic spiral (no meaning)."""
    from matplotlib.collections import LineCollection
    A, rid, top, names = ctx["A"], np.asarray(ctx["rid"]), ctx["top"], ctx["names"]
    groups, BM = ctx["groups"], ctx["BM"]
    ax = fig.add_subplot(region); ax.axis("off"); ax.set_aspect("equal")
    D = 1 - BM[:7, :7]; np.fill_diagonal(D, 0)
    J = np.eye(7) - 1 / 7; B = -0.5 * J @ (D ** 2) @ J; w, v = np.linalg.eigh(B)
    mds = v[:, -2:] * np.sqrt(np.maximum(w[-2:], 0))
    order_ang = np.argsort(np.arctan2(mds[:, 1], mds[:, 0]))          # neighbours in similarity stay neighbours on the ring
    hub = np.zeros((7, 2))
    for k, r in enumerate(order_ang):
        t = np.pi / 2 - 2 * np.pi * k / 7; hub[r] = np.array([2.35 * np.cos(t), 1.3 * np.sin(t)])
    pos = {}
    for r, g in enumerate(top):
        mem = np.flatnonzero(rid == g)
        for k, m in enumerate(mem):
            rad = 0.072 * np.sqrt(k + 0.6); th = k * 2.399963
            pos[m] = hub[r] + rad * np.array([np.cos(th), np.sin(th)])
    idx = np.flatnonzero(np.isin(rid, top))
    sub = A[np.ix_(idx, idx)]; same_r = rid[idx][:, None] == rid[idx][None, :]; iu = np.triu(np.ones_like(sub, bool), 1)
    thr = np.quantile(sub[iu & ~same_r], BTW_Q)
    seg_in, seg_btw, seg_hub = [], [], []
    for a in range(len(idx)):
        for b in range(a + 1, len(idx)):
            pa, pb = pos[idx[a]], pos[idx[b]]
            if same_r[a, b]: seg_in.append((pa, pb))
            elif sub[a, b] >= thr: seg_btw.append((pa, pb))
    for r, g in enumerate(top):
        for m in np.flatnonzero(rid == g): seg_hub.append((pos[m], hub[r]))
    ax.add_collection(LineCollection(seg_btw, colors="#7DBCE8", lw=0.35, alpha=0.55, zorder=1))
    ax.add_collection(LineCollection(seg_in, colors="#2E8FD8", lw=0.3, alpha=0.45, zorder=2))
    ax.add_collection(LineCollection(seg_hub, colors="#3DB04A", lw=0.45, alpha=0.8, zorder=3))
    xy = np.array([pos[m] for m in idx]); ax.scatter(xy[:, 0], xy[:, 1], s=13, color="#808080", ec="#555555", lw=0.2, zorder=4)
    ax.scatter(hub[:, 0], hub[:, 1], s=60, color="#D4C21A", ec="#8A7F00", lw=0.5, zorder=5)
    serif = dict(family="serif")
    for r in range(7):
        lab = names[r].replace("Meta-", "").replace("Mixtral-8x7B-v0.1", "Mixtral-8x7B")
        out = hub[r] / np.linalg.norm(hub[r]); crad = 0.072 * np.sqrt(len(groups[r]) + 0.6) + 0.1
        pt = hub[r] + out * (crad + 0.12 * abs(out[0]) * 0)
        ha = "left" if out[0] > 0.35 else ("right" if out[0] < -0.35 else "center"); va = "bottom" if out[1] > 0.35 else ("top" if out[1] < -0.35 else "center")
        ax.text(pt[0], pt[1], f"{lab}\n$n$ = {len(groups[r])}, within {BM[r, r] * 100:.0f}", fontsize=C.f(7.0), ha=ha, va=va, zorder=6, linespacing=1.0, **serif)
    ax.set_xlim(-3.45, 3.45); ax.set_ylim(-1.95, 2.05)
    items = [("o", "#D4C21A", "Root (hub)"), ("o", "#808080", "Model"), ("-", "#3DB04A", "Model-to-root edge"), ("-", "#2E8FD8", "Within-root model pair"),
             ("-", "#7DBCE8", f"Between-root pair, $a_{{ij}} \\geq$ {thr:.2f}")]
    for k, (mk, col, lab) in enumerate(items):
        y0 = 1.95 - 0.16 * k
        if mk == "o": ax.scatter([-3.35], [y0], s=12, color=col, ec="#555555", lw=0.3, zorder=7)
        else: ax.plot([-3.42, -3.27], [y0, y0], color=col, lw=1.4, zorder=7)
        ax.text(-3.18, y0, lab, fontsize=C.f(5.2), va="center", ha="left", color=col if mk == "-" else "#333333", fontweight="bold", zorder=7, **serif)
    C.head(ax, "e", "Relationship map of the largest roots", x=0.0)
    return thr


def draw():
    C.apply()
    ctx = context()
    fig = plt.figure(figsize=(7.16, 9.0))
    G = fig.add_gridspec(3, 2, height_ratios=[1.6, 1.0, 1.0], hspace=0.3, wspace=0.36, left=0.135, right=0.945, top=0.955, bottom=0.045)
    panel_a(fig, ctx, G[0, :])
    panel_b(fig, ctx, G[1, 0])
    P, n_above = panel_c(fig, ctx, G[1, 1])
    panel_d(fig, ctx, G[2, 0])
    panel_e(fig, ctx, G[2, 1])
    coph, N, vmin, vmax = ctx["coph"], ctx["N"], np.nanmin(ctx["A"]), np.nanmax(ctx["A"])
    return fig, dict(cophenetic=float(coph), n_models=N, n_models_scatter=len(P), n_above_identity=n_above, vmin=float(vmin), vmax=float(vmax))




def export_panels():
    """Standalone panels: paper/figures/fig3a.pdf ... fig3e.pdf (+ 600-dpi PNG/TIFF)."""
    C.standalone()
    ctx = context(); script = "analysis/figures/redesign/rd6_agreement.py"; inputs = [data.RES / "exp04_final/outcome_audit.csv"]
    spec = [("fig3a", C.DOUBLE, 5.3, panel_a), ("fig3b", C.DOUBLE, 3.7, panel_b), ("fig3c", C.SINGLE, 3.4, panel_c),
            ("fig3d", C.SINGLE, 3.5, panel_d), ("fig3e", C.DOUBLE, 4.2, panel_e)]
    out = [C.export_panel(n, w, h, lambda fig, r, fn=fn: fn(fig, ctx, r), script=script, inputs=inputs) for n, w, h, fn in spec]
    C.combined()
    return out


def main():
    fig, info = draw()
    C.save6(fig, FIG_ID, "analysis/figures/redesign/rd6_agreement.py", [data.RES / "exp04_final/outcome_audit.csv"], summary=info, note="descriptive; same matrix as RD_J")
    return info


if __name__ == "__main__":
    print(main())
