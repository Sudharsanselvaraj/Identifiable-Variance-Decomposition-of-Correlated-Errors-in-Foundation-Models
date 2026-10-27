"""Round-6 Fig. 4 (reference style): agreement on wrong options by release-month gap, lineage status and capability.
Primary sample, descriptive, post hoc. Same inputs as rd_l_gap_patterns.py (pair data; rd_d_cells.csv and rd_d_cuts.json for panel d).

(a) density-coloured scatter of a_ij against the release gap in months (different-root pairs; months jittered +-0.3 for display) with
    same-root pairs overlaid, per-month different-root median with interquartile band, and marginal densities of both relations;
(b) split violins per gap bin (different-root left, same-root right) with inner box plots and same-root pairs as points, n per half;
(c) deciles of a_ij by gap bin and relation (bins with >= 45 pairs), annotated;
(d) mean a_ij by accuracy tertile x gap bin for both relations and the same-minus-different difference with delete-one-root
    jackknife 95% half-widths (cells with >= 20 same-root pairs; from rd_d_cells.csv);
(e) median a_ij with interquartile band by gap bin within each accuracy tertile, both relations (cells with >= 20 pairs).
Run: python -m analysis.figures.redesign.rd6_gap_patterns
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

from .. import data, style
from . import common6 as C
from .common6 import plt

FIG_ID = "R6_gap_patterns"
BINS = ["0", "1-2", "3-5", "6-11", ">=12"]


def context():
    from lineage_era.ollb.pair_gate import month_index
    d = data.pairs("primary")
    X, y, i, j = d["X"], d["y"].astype(float), d["i"], d["j"]
    names = d["names"]; mon = month_index(d["pop"].created_month)
    gap = np.abs(mon[i] - mon[j]).astype(float)
    same = X[:, names.index("same_root")] == 1
    gb = np.full(len(y), 4)
    for k, n in enumerate(["gap0", "gap1_2", "gap3_5", "gap6_11"]): gb[X[:, names.index(n)] == 1] = k
    cells = pd.read_csv(style.OUT / "redesign_v3" / "data" / "rd_d_cells.csv")
    cuts = json.load(open(style.OUT / "redesign_v3" / "data" / "rd_d_cuts.json"))["cuts"]
    tl = [f"< {cuts[0]:.2f}", f"{cuts[0]:.2f}-{cuts[1]:.2f}", f"> {cuts[1]:.2f}"]
    return dict(d=d, X=X, y=y, i=i, j=j, names=names, mon=mon, gap=gap, same=same, gb=gb, cells=cells, cuts=cuts, tl=tl)


def panel_a(fig, ctx, region):
    d, X, y, i, j, names, mon, gap, same, gb, cells, cuts, tl = (ctx[k] for k in ('d', 'X', 'y', 'i', 'j', 'names', 'mon', 'gap', 'same', 'gb', 'cells', 'cuts', 'tl'))
    # (a)
    sub = region.subgridspec(1, 2, width_ratios=[1, 0.2], wspace=0.04)
    ax = fig.add_subplot(sub[0]); axm = fig.add_subplot(sub[1], sharey=ax)
    gx = gap[~same] + np.random.default_rng(0).uniform(-0.3, 0.3, (~same).sum())
    sc = C.density_scatter(ax, gx, y[~same], s=0.6, extent=(-0.5, 27.5, 0.0, 1.0), bins=(140, 140), sigma=1.5)
    ax.scatter(gap[same] + np.random.default_rng(1).uniform(-0.3, 0.3, same.sum()), y[same], s=2.2, color="black", alpha=0.5, lw=0, rasterized=True, zorder=3)
    q = pd.DataFrame({"g": gap[~same], "y": y[~same]}).groupby("g").y.quantile([0.25, 0.5, 0.75]).unstack()
    ax.fill_between(q.index, q[0.25], q[0.75], color="white", alpha=0.35, zorder=4)
    ax.plot(q.index, q[0.5], color="white", lw=2.6, zorder=4)
    ax.plot(q.index, q[0.5], color=C.BLUE, lw=1.4, marker="o", ms=2.6, mfc="white", mec=C.BLUE, mew=0.6, zorder=5, label="different-root median per month (IQR band)")
    ax.axhline(1 / 3, color=C.GREY, lw=0.6, ls=":")
    ax.set_xlabel("release gap (months between uploads)"); ax.set_ylabel("$a_{ij}$"); ax.set_xlim(-0.8, 27.5); ax.set_ylim(0, 1.0)
    ax.legend(loc="upper right", fontsize=C.f(4.9))
    C.statbox(ax, f"different root: n = {int((~same).sum()):,}\nsame root: n = {int(same.sum()):,} (black)", loc=(0.97, 0.80, "right", "top"), fs=5.0)
    ys = np.linspace(0, 1, 200)
    for v, c in ((y[~same], C.BLUE), (y[same], C.RED)):
        kd = gaussian_kde(v)(ys); axm.fill_betweenx(ys, 0, kd, color=c, alpha=0.35); axm.plot(kd, ys, color=c, lw=1.0)
    axm.tick_params(labelleft=False, labelbottom=False, length=0); axm.grid(False); axm.set_xlim(0, None)
    axm.set_title("density", fontsize=C.f(5.4), fontweight="normal", pad=2)
    C.head(ax, "a", "Agreement against the gap in months", x=-0.1)


def panel_b(fig, ctx, region):
    d, X, y, i, j, names, mon, gap, same, gb, cells, cuts, tl = (ctx[k] for k in ('d', 'X', 'y', 'i', 'j', 'names', 'mon', 'gap', 'same', 'gb', 'cells', 'cuts', 'tl'))
    # (b) split violins
    ax = fig.add_subplot(region); rng = np.random.default_rng(2)
    for k in range(5):
        for m, side, col in ((~same, -1, C.BLUE), (same, 1, C.RED)):
            v = y[(gb == k) & m]
            if len(v) < 5: continue
            C.violin(ax, v, k, col, width=0.9, side=side, alpha=0.5, pts=(v if (side > 0 and len(v) < 800) else None), rng=rng, pt_size=1.6)
            ax.text(k + side * 0.24, 0.015, f"{len(v):,}", fontsize=C.f(4.4), ha="center", rotation=90, va="bottom", color=col, fontweight="bold")
    ax.axhline(1 / 3, color=C.GREY, lw=0.6, ls=":")
    ax.set_xticks(range(5)); ax.set_xticklabels(BINS); ax.set_xlabel("release gap (months)"); ax.set_ylabel("$a_{ij}$"); ax.set_ylim(0, 1.02); ax.set_xlim(-0.6, 4.6)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc=C.BLUE, alpha=0.55, label="different root (left)"), plt.Rectangle((0, 0), 1, 1, fc=C.RED, alpha=0.55, label="same root (right)")],
              loc="upper right", fontsize=C.f(5.0), ncol=2)
    C.head(ax, "b", "Distributions by gap bin (box: IQR and median)", x=-0.1)


def panel_c(fig, ctx, region):
    d, X, y, i, j, names, mon, gap, same, gb, cells, cuts, tl = (ctx[k] for k in ('d', 'X', 'y', 'i', 'j', 'names', 'mon', 'gap', 'same', 'gb', 'cells', 'cuts', 'tl'))
    # (c) decile matrix
    ax = fig.add_subplot(region)
    qs = np.arange(10, 100, 10); rows, lab = [], []
    for rel, m in (("diff.", ~same), ("same", same)):
        for k in range(5):
            v = y[(gb == k) & m]
            if len(v) >= 45:
                rows.append(np.percentile(v, qs)); lab.append(f"{rel} {BINS[k]} ({len(v):,})")
    Q = np.array(rows) * 100
    im = C.heat(ax, Q, cmap="Spectral_r", vmin=20, vmax=95, fmt="{:.0f}", fs=5.0)
    ax.set_xticks(range(len(qs))); ax.set_xticklabels([f"{q}%" for q in qs], fontsize=C.f(5.6)); ax.set_yticks(range(len(lab))); ax.set_yticklabels(lab, fontsize=C.f(5.0))
    for t in ax.get_yticklabels(): t.set_color(C.BLUE if t.get_text().startswith("diff") else C.RED)
    ax.set_ylabel("relation, gap bin (pairs)", fontsize=C.f(6.0))
    ax.axhline(4.5, color=C.INK, lw=1.4)
    ax.set_xlabel("percentile of $a_{ij}$")
    C.cbar(fig, im, ax=ax, label="$a_{ij}$ (points)", fraction=0.04, pad=0.02)
    C.head(ax, "c", "Deciles: the whole distribution", x=-0.3)


def panel_d(fig, ctx, region):
    d, X, y, i, j, names, mon, gap, same, gb, cells, cuts, tl = (ctx[k] for k in ('d', 'X', 'y', 'i', 'j', 'names', 'mon', 'gap', 'same', 'gb', 'cells', 'cuts', 'tl'))
    # (d) tertile x gap matrices
    sub = region.subgridspec(1, 3, wspace=0.1)
    def mat(col):
        Mx = np.full((3, 5), np.nan)
        for r in cells.itertuples(): Mx[r.tertile, r.bin] = getattr(r, col)
        return Mx
    for n_, (col, ncol, ttl, cmap, vmn, vmx) in enumerate((("diff_mean", "diff_n", "different root", "YlGnBu", 30, 85),
                                                           ("same_mean", "same_n", "same root", "YlGnBu", 30, 85),
                                                           ("diff", "same_n", "same minus diff.", "RdBu_r", -35, 35))):
        a_ = fig.add_subplot(sub[n_]); Mx, Nn = mat(col) * 100, mat(ncol)
        if n_ >= 1: Mx = np.where(Nn >= 20, Mx, np.nan)
        labels = [["" for _ in range(5)] for _ in range(3)]
        for t in range(3):
            for k in range(5):
                if np.isfinite(Mx[t, k]):
                    labels[t][k] = f"{Mx[t, k]:.0f}"
                    if n_ == 2:
                        r_ = cells[(cells.tertile == t) & (cells.bin == k)].iloc[0]; labels[t][k] += f"\n±{196 * r_.diff_se:.0f}"
        imd = C.heat(a_, Mx, cmap=cmap, vmin=vmn, vmax=vmx, labels=labels, fs=4.6)
        a_.set_xticks(range(5)); a_.set_xticklabels(BINS, fontsize=C.f(4.8), rotation=90); a_.set_yticks(range(3))
        a_.set_yticklabels(tl if n_ == 0 else [], fontsize=C.f(5.0))
        a_.set_title(ttl, fontsize=C.f(6.0), pad=2, color=[C.BLUE, C.RED, C.INK][n_])
        if n_ == 0:
            a_.text(-0.5, 1.2, "d", transform=a_.transAxes, fontsize=C.f(10.5), fontweight="bold", va="bottom")
        if n_ == 1: a_.set_xlabel("release gap (months)")
        cb = fig.colorbar(imd, ax=a_, orientation="horizontal", fraction=0.07, pad=0.2 if C.solo() else 0.27, aspect=12); cb.ax.tick_params(labelsize=C.f(4.6), length=1.5); cb.outline.set_linewidth(0.5)
    fig.text((sub[0].get_position(fig).x0 + sub[2].get_position(fig).x1) / 2 if C.solo() else 0.77, sub[0].get_position(fig).y1 + (0.075 if C.solo() else 0.032), "Mean $a_{ij}$ by accuracy-sum tertile (rows) and gap bin\n(right: difference ± jackknife 95% half-width)",
             ha="center", fontsize=C.f(6.6), fontweight="bold", va="bottom")


QS = (10, 25, 50, 75, 90)
QCOL = ["#252525", "#8C564B", "#FF7F0E", "#17BECF", "#BCBD22"]
QMK = ["s", "o", "^", "v", "D"]


def panel_e(fig, ctx, region):
    """(e) grid: rows = accuracy-sum tertiles; columns = (i) percentiles of a_ij by gap bin, different-root pairs; (ii) the same for
    same-root pairs; (iii) pairs per bin (log) with the same-root share as an inset; (iv) same-root minus different-root median.
    Cells with fewer than 20 pairs are not drawn."""
    d, X, y, i, j, names, mon, gap, same, gb, cells, cuts, tl = (ctx[k] for k in ('d', 'X', 'y', 'i', 'j', 'names', 'mon', 'gap', 'same', 'gb', 'cells', 'cuts', 'tl'))
    tb = np.digitize(X[:, names.index("acc_sum")], cuts)
    sub = region.subgridspec(3, 4, hspace=0.12, wspace=0.62)
    xs = np.arange(5)
    def pct(t, m):
        out = np.full((5, len(QS)), np.nan); n = np.zeros(5, int)
        for k in range(5):
            v = y[(gb == k) & (tb == t) & m]; n[k] = len(v)
            if len(v) >= 20: out[k] = np.percentile(v, QS)
        return out, n
    rowname = ["lowest", "middle", "highest"]
    for t in range(3):
        Pd, nd = pct(t, ~same); Ps, ns = pct(t, same)
        for c in range(4):
            a_ = fig.add_subplot(sub[t, c]); a_.set_xlim(-0.3, 4.3); a_.set_xticks(xs)
            a_.set_xticklabels(BINS if t == 2 else [], fontsize=C.f(5.2))
            if c < 2:
                P = Pd if c == 0 else Ps
                for q in range(len(QS)):
                    ok = np.isfinite(P[:, q])
                    a_.plot(xs[ok], P[ok, q], color=QCOL[q], marker=QMK[q], ms=3.0, mec="white", mew=0.4, lw=1.2, label=f"P{QS[q]}" if (t == 0 and c == 0) else None)
                a_.axhline(1 / 3, color=C.GREY, lw=0.6, ls=":"); a_.set_ylim(0.1, 1.0)
                a_.set_ylabel(f"{rowname[t]} tertile\n$a_{{ij}}$" if c == 0 else "$a_{ij}$", fontsize=C.f(5.6))
            elif c == 2:
                a_.plot(xs, np.maximum(nd, 0.8), color=C.BLUE, marker="o", ms=3.0, mec="white", mew=0.4, lw=1.2, label="different root" if t == 0 else None)
                a_.plot(xs, np.maximum(ns, 0.8), color=C.RED, marker="s", ms=3.0, mec="white", mew=0.4, lw=1.2, label="same root" if t == 0 else None)
                a_.set_yscale("log"); a_.set_ylim(0.6, 1e5); a_.set_ylabel("pairs (log)", fontsize=C.f(5.6))
                share = 100 * ns / np.maximum(ns + nd, 1); tw = a_.twinx()
                tw.plot(xs, share, color=C.RED, marker="s", ms=3.0, mfc="white", mew=0.8, lw=1.0, ls="--", label="same-root share (right axis)" if t == 0 else None)
                tw.set_ylim(0, 12); tw.grid(False); tw.tick_params(labelsize=C.f(5.2)); tw.set_ylabel("share (%)", fontsize=C.f(5.2), color=C.RED, labelpad=1)
            else:
                dm = Ps[:, 2] - Pd[:, 2]; ok = np.isfinite(dm)
                a_.axhline(0, color=C.INK, lw=0.7)
                a_.plot(xs[ok], 100 * dm[ok], color=C.PURPLE, marker="D", ms=3.0, mec="white", mew=0.4, lw=1.3, label="same minus different (median)" if t == 0 else None)
                a_.set_ylim(-5, 45); a_.set_ylabel("points", fontsize=C.f(5.6))
            a_.tick_params(labelsize=C.f(5.2))
            if t == 2:
                a_.set_xlabel("release gap (months)", fontsize=C.f(5.6))
                a_.text(0.5, -0.62, ["(i) different root: percentiles", "(ii) same root: percentiles", "(iii) pairs per bin", "(iv) median difference"][c],
                        transform=a_.transAxes, ha="center", va="top", fontsize=C.f(6.2), fontweight="bold") if False else a_.set_title(["(i) different root: percentiles", "(ii) same root: percentiles", "(iii) pairs per bin", "(iv) median difference"][c], fontsize=C.f(6.2), fontweight="bold", y=-0.62)
            if t == 0 and c == 0:
                a_.text(-0.45, 1.12, "e", transform=a_.transAxes, fontsize=C.f(10.5), fontweight="bold", va="bottom")
    h = [plt.Line2D([], [], color=QCOL[q], marker=QMK[q], ms=3.5, lw=1.2, label=f"P{QS[q]}") for q in range(len(QS))]
    h += [plt.Line2D([], [], color=C.BLUE, marker="o", ms=3.5, lw=1.2, label="different root"), plt.Line2D([], [], color=C.RED, marker="s", ms=3.5, lw=1.2, label="same root"),
          plt.Line2D([], [], color=C.RED, marker="s", mfc="white", ms=3.5, lw=1.0, ls="--", label="same-root share (%)"),
          plt.Line2D([], [], color=C.PURPLE, marker="D", ms=3.5, lw=1.2, label="same minus different (median, points)")]
    top = fig.axes[-12].get_position() if len(fig.axes) >= 12 else None
    fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, sub[0, 0].get_position(fig).y1 + 0.01), ncol=9, fontsize=C.f(5.0),
               handletextpad=0.3, columnspacing=0.8, frameon=True)


def draw():
    C.apply()
    ctx = context()
    fig = plt.figure(figsize=(7.16, 8.6))
    G = fig.add_gridspec(3, 2, height_ratios=[1.12, 1.0, 0.92], width_ratios=[1.0, 1.0], hspace=0.46, wspace=0.26, left=0.135, right=0.985, top=0.96, bottom=0.05)
    panel_a(fig, ctx, G[0, 0])
    panel_b(fig, ctx, G[0, 1])
    panel_c(fig, ctx, G[1, 0])
    panel_d(fig, ctx, G[1, 1])
    panel_e(fig, ctx, G[2, :])
    return fig


def export_panels():
    """Standalone panels: paper/figures/fig4a.pdf ... fig4e.pdf (+ 600-dpi PNG/TIFF)."""
    C.standalone()
    ctx = context(); script = "analysis/figures/redesign/rd6_gap_patterns.py"
    inputs = [style.OUT / "redesign_v3" / "data" / "rd_d_cells.csv", style.OUT / "redesign_v3" / "data" / "rd_d_cuts.json"]
    spec = [("fig4a", C.SINGLE, 3.0, panel_a), ("fig4b", C.SINGLE, 3.0, panel_b), ("fig4c", C.SINGLE, 3.1, panel_c),
            ("fig4d", C.DOUBLE, 2.8, panel_d), ("fig4e", C.DOUBLE, 4.6, panel_e)]
    out = [C.export_panel(n, w, h, lambda fig, r, fn=fn: fn(fig, ctx, r), script=script, inputs=inputs) for n, w, h, fn in spec]
    C.combined()
    return out


def main():
    fig = draw()
    C.save6(fig, FIG_ID, "analysis/figures/redesign/rd6_gap_patterns.py",
            [style.OUT / "redesign_v3" / "data" / "rd_d_cells.csv", style.OUT / "redesign_v3" / "data" / "rd_d_cuts.json"], note="descriptive, post hoc; panel e replaces the ECDF wall of RD_L")


if __name__ == "__main__":
    main()
