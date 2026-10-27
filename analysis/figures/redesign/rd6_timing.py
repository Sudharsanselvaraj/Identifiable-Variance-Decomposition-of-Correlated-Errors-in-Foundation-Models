"""Round-6 Fig. 5 (reference style): release-timing identification, support and robustness. Post hoc.

Same inputs and computations as rd_m_timing_identification.py (pair data; fe5_gap0_specs.csv; revision2.csv; cached RD-B resampling):
(a) pairs per accuracy-sum decile x gap bin (log colour, counts printed);
(b) standardised mean differences of accuracy sum and |accuracy difference| between each gap bin and the reference group (>= 12 months),
    primary and S2 (grouped bars; grey band |SMD| <= 0.25);
(c) same-root pairs per gap bin for the seven largest roots;
(d) same-month coefficient for seven specifications x four samples with jackknife 95% intervals (outlined: interval excludes 0);
(e) root-bootstrap distribution (999 draws; violin with inner box), leave-one-root-out estimates (points) and the jackknife 95% interval
    for the pre-specified same-month coefficient, primary and S2;
(f) upload and root-release same-month terms entered together (primary; revision2.csv), estimates with 95% intervals.
Run: python -m analysis.figures.redesign.rd6_timing
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.colors import LogNorm

from .. import data, style
from ..fe5_timing import SAMPLES, SPECS
from . import common6 as C
from . import rd_b_timing as RB
from .common6 import plt

FIG_ID = "R6_timing_identification"
BINS = ["0", "1-2", "3-5", "6-11", ">=12"]
SHORT = ["pre-specified", "accuracy cells", "ref.-group range", "ref. = 6-11 mo.", "overlap weights", "+ uploader", "diff.-root only"]


def context():
    res = RB.compute()
    specs = pd.read_csv(style.DATA_OUT / "fe5_gap0_specs.csv")
    rv = pd.read_csv(data.RES / "exp04_revision2/revision2.csv")
    d = data.pairs("primary"); X, names = d["X"], d["names"]
    gb = RB.bin_of(d); asum = X[:, names.index("acc_sum")]
    same = X[:, names.index("same_root")] == 1; rid = d["rid"]; i = d["i"]
    return dict(res=res, specs=specs, rv=rv, d=d, X=X, names=names, gb=gb, asum=asum, same=same, rid=rid, i=i)


def panel_a(fig, ctx, region):
    res, specs, rv, d, X, names, gb, asum, same, rid, i = (ctx[k] for k in ('res', 'specs', 'rv', 'd', 'X', 'names', 'gb', 'asum', 'same', 'rid', 'i'))
    # (a) support
    ax = fig.add_subplot(region)
    edges = np.quantile(asum, np.linspace(0, 1, 11)); dec = np.digitize(asum, edges[1:-1])
    Cn = np.zeros((10, 5), int)
    for k in range(5): Cn[:, k] = np.bincount(dec[gb == k], minlength=10)
    im = C.heat(ax, Cn.astype(float), cmap="YlGnBu", norm=LogNorm(vmin=max(Cn[Cn > 0].min(), 1), vmax=Cn.max()), fmt="{:,.0f}", fs=4.8,
                labels=[[f"{Cn[r, c]:,}" for c in range(5)] for r in range(10)])
    ax.set_xticks(range(5)); ax.set_xticklabels([f"{b}\n({Cn[:, k].sum():,})" for k, b in enumerate(BINS)], fontsize=C.f(5.2))
    ax.set_yticks(range(10)); ax.set_yticklabels([f"{edges[r]:.2f}-{edges[r + 1]:.2f}" for r in range(10)], fontsize=C.f(5.0))
    ax.set_ylabel("accuracy-sum decile"); ax.set_xlabel("release-gap bin (pairs)")
    C.cbar(fig, im, ax=ax, label="pairs (log)", fraction=0.05, pad=0.02)
    C.head(ax, "a", "Support: pairs by decile and gap bin", x=-0.25)


def panel_b(fig, ctx, region):
    res, specs, rv, d, X, names, gb, asum, same, rid, i = (ctx[k] for k in ('res', 'specs', 'rv', 'd', 'X', 'names', 'gb', 'asum', 'same', 'rid', 'i'))
    # (b) balance bars
    ax = fig.add_subplot(region)
    ax.axhspan(-0.25, 0.25, color="#E6E6E6", zorder=0); ax.axhline(0, color=C.INK, lw=0.8)
    bars = []
    for tag, ma in (("primary", None), ("S2", 0.30)):
        dd = data.pairs("primary", ma); XX, nm = dd["X"], dd["names"]; g2 = RB.bin_of(dd)
        for cov in ("acc_sum", "acc_absdiff"):
            v = XX[:, nm.index(cov)]; ref = v[g2 == 4]
            bars.append((cov, tag, [(v[g2 == k].mean() - ref.mean()) / np.sqrt((v[g2 == k].var() + ref.var()) / 2) for k in range(4)]))
    cols = {("acc_sum", "primary"): C.BLUE, ("acc_sum", "S2"): "#8CC2E8", ("acc_absdiff", "primary"): C.GREEN, ("acc_absdiff", "S2"): "#A6DBA0"}
    w = 0.2
    for n_, (cov, tag, smd) in enumerate(bars):
        xs = np.arange(4) + (n_ - 1.5) * w
        ax.bar(xs, smd, w, color=cols[(cov, tag)], ec=C.INK, lw=0.5, zorder=3,
               label=f"{'accuracy sum' if cov == 'acc_sum' else '|accuracy diff.|'}, {tag}")
        for x_, v_ in zip(xs, smd):
            ax.text(x_, v_ + (0.03 if v_ >= 0 else -0.03), f"{v_:.2f}", ha="center", va="bottom" if v_ >= 0 else "top", fontsize=C.f(4.0), rotation=90)
    ax.set_xticks(range(4)); ax.set_xticklabels(BINS[:4]); ax.set_xlabel("gap bin vs the reference group (>= 12 months)"); ax.set_ylabel("standardised mean difference")
    lo_, hi_ = min(min(b[2]) for b in bars), max(max(b[2]) for b in bars); ax.set_ylim(min(lo_ - 0.35, -0.5), hi_ + 0.8)
    h, l = ax.get_legend_handles_labels()
    ax.legend(h + [plt.Rectangle((0, 0), 1, 1, fc="#E6E6E6")], l + ["|SMD| <= 0.25 (balanced)"], loc="upper left", fontsize=C.f(4.9), ncol=2)
    C.head(ax, "b", "Overlap: covariate balance", x=-0.14)


def panel_c(fig, ctx, region):
    res, specs, rv, d, X, names, gb, asum, same, rid, i = (ctx[k] for k in ('res', 'specs', 'rv', 'd', 'X', 'names', 'gb', 'asum', 'same', 'rid', 'i'))
    # (c) within-root support
    ax = fig.add_subplot(region)
    top = pd.Series(rid[i][same]).value_counts().index[:7].tolist()
    W = np.array([[int(((gb == k) & same & (rid[i] == g)).sum()) for k in range(5)] for g in top]).astype(float)
    im = C.heat(ax, np.where(W > 0, W, np.nan), cmap="Purples", norm=LogNorm(vmin=1, vmax=W.max()), fs=5.4,
                labels=[[f"{int(W[r, c])}" for c in range(5)] for r in range(7)], mask_colour="#F1F1F1")
    ax.set_xticks(range(5)); ax.set_xticklabels(BINS); ax.set_yticks(range(7)); ax.set_yticklabels([str(d["group_name"].iloc[g]).split("/")[-1] for g in top], fontsize=C.f(5.4))
    ax.set_xlabel("release-gap bin (months)")
    C.cbar(fig, im, ax=ax, label="same-root pairs (log)", fraction=0.05, pad=0.02)
    C.head(ax, "c", "Within-root support (largest roots)", x=-0.25)


def panel_d(fig, ctx, region):
    res, specs, rv, d, X, names, gb, asum, same, rid, i = (ctx[k] for k in ('res', 'specs', 'rv', 'd', 'X', 'names', 'gb', 'asum', 'same', 'rid', 'i'))
    # (d) estimate matrix
    ax = fig.add_subplot(region)
    M = np.zeros((len(SPECS), 4)); LO = M.copy(); HI = M.copy()
    for c, smp in enumerate(SAMPLES):
        for r, (key, _) in enumerate(SPECS):
            q = specs[(specs["sample"] == smp) & (specs["spec"] == key)].iloc[0]
            M[r, c], LO[r, c], HI[r, c] = q.estimate_pts, q.ci95_low_pts, q.ci95_high_pts
    labels = [[f"{M[r, c]:+.2f}\n[{LO[r, c]:+.1f}, {HI[r, c]:+.1f}]" for c in range(4)] for r in range(len(SPECS))]
    im = C.heat(ax, M, cmap="RdBu_r", vmin=-3, vmax=3, labels=labels, fs=4.6)
    for r in range(M.shape[0]):
        for c in range(4):
            if LO[r, c] > 0 or HI[r, c] < 0: ax.add_patch(plt.Rectangle((c - 0.47, r - 0.47), 0.94, 0.94, fill=False, ec="black", lw=1.4, zorder=5))
    ax.set_yticks(range(len(SPECS))); ax.set_yticklabels(SHORT, fontsize=C.f(5.4)); ax.set_xticks(range(4)); ax.set_xticklabels(["primary", "primary,\nS2", "expanded", "expanded,\nS2"], fontsize=C.f(5.4))
    ax.axhline(0.5, color=C.INK, lw=1.4)
    C.cbar(fig, im, ax=ax, label="points (colour clipped at ±3)", fraction=0.05, pad=0.02)
    C.head(ax, "d", "Same-month coefficient (jackknife 95% CI)", x=-0.3)


def panel_e(fig, ctx, region):
    res, specs, rv, d, X, names, gb, asum, same, rid, i = (ctx[k] for k in ('res', 'specs', 'rv', 'd', 'X', 'names', 'gb', 'asum', 'same', 'rid', 'i'))
    # (e) resampling
    ax = fig.add_subplot(region)
    for r, (tag, lab) in enumerate((("primary", "primary\n(351 roots)"), ("primary_S2", "primary, S2\n(163 roots)"))):
        t = res[tag]; reps = t["reps"] * 100; col = [C.BLUE, C.PURPLE][r]
        C.violin(ax, reps, r * 2, col, width=0.95, alpha=0.45)
        loo = t["loo"] * 100
        ax.scatter(np.full(len(loo), r * 2 + 0.72) + np.random.default_rng(r).uniform(-0.12, 0.12, len(loo)), loo, s=2.5, color=col, ec="white", lw=0.1, alpha=0.8, zorder=3)
        lo_, hi_ = (t["b"] - 1.96 * t["se_j"]) * 100, (t["b"] + 1.96 * t["se_j"]) * 100
        ax.errorbar(r * 2 - 0.68, t["b"] * 100, yerr=[[t["b"] * 100 - lo_], [hi_ - t["b"] * 100]], fmt="o", color=C.ORANGE, ms=4, mec="white", capsize=2.5, lw=1.3, zorder=4)
    ax.axhline(0, color=C.INK, lw=0.8)
    ax.set_xticks([-0.68, 0, 0.72, 1.32, 2, 2.72]); ax.set_xticklabels(["jack-\nknife", "boot-\nstrap", "leave-\none-out"] * 2, fontsize=C.f(4.8))
    for r, lab in enumerate(("primary (351 roots)", "primary, S2 (163 roots)")):
        ax.text(r * 2, 1.01, lab, transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=C.f(5.6), fontweight="bold", color=[C.BLUE, C.PURPLE][r])
    ax.set_xlim(-1.2, 3.2); ax.set_ylabel("pre-specified same-month\ncoefficient (points)")
    C.head(ax, "e", None, x=-0.22, y=1.0)
    ax.set_title("Resampling and influence", fontsize=C.f(7.2), fontweight="bold", pad=12)


def panel_f(fig, ctx, region):
    res, specs, rv, d, X, names, gb, asum, same, rid, i = (ctx[k] for k in ('res', 'specs', 'rv', 'd', 'X', 'names', 'gb', 'asum', 'same', 'rid', 'i'))
    # (f) joint model
    ax = fig.add_subplot(region)
    jt = rv[(rv.analysis == "upload month and root release month together") & (rv.population == "primary")].set_index("term")
    for k, (t_, lab, col) in enumerate((("gap0", "upload\ngap 0", C.BLUE), ("root_gap0", "root-release\ngap 0", C.GREEN))):
        r_ = jt.loc[t_]; e, lo_, hi_ = r_.estimate * 100, r_.ci95_low * 100, r_.ci95_high * 100
        ax.bar(k, e, 0.55, color=col, alpha=0.85, ec=C.INK, lw=0.6, zorder=3)
        ax.errorbar(k, e, yerr=[[e - lo_], [hi_ - e]], fmt="none", ecolor=C.INK, capsize=4, lw=1.1, zorder=4)
        ax.text(k, hi_ + 0.3 if e > 0 else lo_ - 0.3, f"{e:+.2f}\n[{lo_:+.2f}, {hi_:+.2f}]", ha="center", va="bottom" if e > 0 else "top", fontsize=C.f(5.4), fontweight="bold", color=col)
    ax.axhline(0, color=C.INK, lw=0.8); ax.set_xticks([0, 1]); ax.set_xticklabels(["upload gap 0", "root-release gap 0"]); ax.set_xlim(-0.6, 1.6); ax.set_ylim(-5.5, 5.5)
    ax.set_ylabel("coefficient (points), 95% CI")
    C.statbox(ax, "joint model, primary sample;\nthe two terms are collinear", loc="lower left", fs=5.2)
    C.head(ax, "f", "Both timing measures together", x=-0.14)


def draw():
    C.apply()
    ctx = context()
    fig = plt.figure(figsize=(7.16, 8.4))
    G = fig.add_gridspec(3, 2, height_ratios=[1.1, 1.0, 0.95], width_ratios=[1.0, 1.08], hspace=0.45, wspace=0.42, left=0.11, right=0.95, top=0.96, bottom=0.05)
    for fn, cell in zip((panel_a, panel_b, panel_c, panel_d, panel_e, panel_f), (G[0, 0], G[0, 1], G[1, 0], G[1, 1], G[2, 0], G[2, 1])):
        fn(fig, ctx, cell)
    return fig


def export_panels():
    """Standalone panels: paper/figures/fig5a.pdf ... fig5f.pdf (+ 600-dpi PNG/TIFF)."""
    C.standalone()
    ctx = context(); script = "analysis/figures/redesign/rd6_timing.py"
    inputs = [style.DATA_OUT / "fe5_gap0_specs.csv", data.RES / "exp04_revision2/revision2.csv", style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary.csv",
              style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary_S2.csv"]
    spec = [("fig5a", C.SINGLE, 4.4, panel_a), ("fig5b", C.SINGLE, 3.8, panel_b), ("fig5c", C.SINGLE, 2.8, panel_c),
            ("fig5d", C.DOUBLE, 3.7, panel_d), ("fig5e", C.SINGLE, 2.9, panel_e), ("fig5f", C.SINGLE, 2.8, panel_f)]
    out = [C.export_panel(n, w, h, lambda fig, r, fn=fn: fn(fig, ctx, r), script=script, inputs=inputs) for n, w, h, fn in spec]
    C.combined()
    return out


def main():
    C.save6(draw(), FIG_ID, "analysis/figures/redesign/rd6_timing.py",
            [style.DATA_OUT / "fe5_gap0_specs.csv", data.RES / "exp04_revision2/revision2.csv", style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary.csv",
             style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary_S2.csv"], note="post hoc; same values as RD_M")


if __name__ == "__main__":
    main()
