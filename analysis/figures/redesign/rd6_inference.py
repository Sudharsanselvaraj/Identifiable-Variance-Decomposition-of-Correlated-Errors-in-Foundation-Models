"""Round-6 Fig. 6 (reference style): sensitivity of the coefficients' uncertainty to the dependence unit.
Only the model-level interval was pre-specified; root-level intervals and the bootstrap are post hoc.

Same inputs as rd_r_inference.py (inference_audit.csv, R8.csv, delete_one_root.csv, fe2_bootstrap_*.csv):
(a) shared-root and same-month coefficients in four samples, one bar per inference method (bar = point estimate, error bar = 95% interval),
    with each interval's width relative to the model-level interval;
(b) root-bootstrap distribution of the shared-root coefficient (999 draws, seed 20261026), primary and expanded, with percentile intervals;
(c) share of the delete-one-root jackknife variance for the twelve roots with most variance (primary), cumulative share, effective clusters;
(d) three summaries of the primary same-root association (different estimands): pair-weighted, random effects, unweighted mean over roots.
Run: python -m analysis.figures.redesign.rd6_inference
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

from .. import data, style
from . import common6 as C
from .common6 import plt
from .rd_r_inference import POPS, jackknife_shares, short

FIG_ID = "R6_inference"
METH = [("model-dyadic (pre-registered)", "model-level dyadic (pre-specified)", C.BLUE), ("root-dyadic", "root-level dyadic", C.ORANGE),
        ("delete-one-root jackknife", "jackknife over roots", C.PURPLE)]


def context():
    inf = data.csv("exp04_final/inference_audit.csv"); r8 = data.csv("exp04_revision3/R8.csv")
    return dict(inf=inf, r8=r8)


def panel_a(fig, ctx, cells):
    """(a) cells: two SubplotSpecs (shared-root, same-month)."""
    inf, r8 = ctx["inf"], ctx["r8"]
    # (a)
    for c, (term, lab, ylim) in enumerate((("same_root", "Shared-root coefficient", (0, 21)), ("gap0", "Same-month coefficient", (-4.1, 2.4)))):
        ax = fig.add_subplot(cells[c]); w = 0.26
        if c == 1: ax.axhline(0, color=C.INK, lw=0.8)
        for s_, (pop, pl) in enumerate(POPS):
            base = inf[(inf.population == pop) & (inf.term == term)].set_index("inference")
            ref = base.loc[METH[0][0]]
            for k, (key, ml, col) in enumerate(METH):
                r = base.loc[key]; x = s_ + (k - 1) * w; e = 100 * r.estimate
                ax.bar(x, e, w * 0.92, color=col, alpha=0.85, ec=C.INK, lw=0.5, zorder=3, label=ml if s_ == 0 else None)
                ax.errorbar(x, e, yerr=[[e - 100 * r.ci_low], [100 * r.ci_high - e]], fmt="none", ecolor=C.INK, capsize=1.8, lw=0.9, zorder=4)
                wr = (r.ci_high - r.ci_low) / (ref.ci_high - ref.ci_low)
                if k:
                    yv = 100 * r.ci_high + 0.25 if (term == "same_root" or e >= 0) else 100 * r.ci_low - 0.12
                    ax.text(x, yv, f"x{wr:.2f}", ha="center", va="bottom" if (term == "same_root" or e >= 0) else "top", fontsize=C.f(4.3), rotation=90, color=col, fontweight="bold")
        ax.set_xticks(range(4)); ax.set_xticklabels([p[1] for p in POPS]); ax.set_ylim(*ylim)
        ax.set_ylabel(f"{lab.lower()} (points), 95% CI")
        if c == 0: ax.legend(loc="lower center", fontsize=C.f(5.0), ncol=1)
        C.head(ax, "a" if c == 0 else "", lab, x=-0.12)
    if C.solo():
        p0, p1 = fig.axes[-2].get_position(), fig.axes[-1].get_position()
        fig.text((p0.x0 + p1.x1) / 2, p1.y1 + 0.27 / fig.get_size_inches()[1], "x = interval width relative to the model-level interval", ha="center", fontsize=C.f(5.6), color="#444444", va="bottom")
    else:
        fig.text(0.53, 0.988, "x = interval width relative to the model-level interval", ha="center", fontsize=C.f(5.6), color="#444444", va="top")


def panel_b(fig, ctx, region):
    inf, r8 = ctx["inf"], ctx["r8"]
    # (b) bootstrap
    ax = fig.add_subplot(region)
    xs = np.linspace(7, 24, 300)
    for n_, (pop, col) in enumerate((("primary", C.BLUE), ("expanded", C.GREEN))):
        v = 100 * pd.read_csv(style.DATA_OUT / f"fe2_bootstrap_{pop}.csv")["same_root"].to_numpy(); lo, hi = np.percentile(v, [2.5, 97.5])
        ax.hist(v, bins=34, color=col, alpha=0.3, density=True, ec="white", lw=0.3)
        kd = gaussian_kde(v)(xs); ax.plot(xs, kd, color=col, lw=1.5)
        m = (xs >= lo) & (xs <= hi); ax.fill_between(xs[m], 0, kd[m], color=col, alpha=0.15)
        est = 100 * float(inf[(inf.population == pop) & (inf.term == "same_root")].estimate.iloc[0]); ax.axvline(est, color=col, lw=1.0, ls="--")
        ax.text(0.97, 0.95 - 0.13 * n_, f"{pop}: {est:.1f}\npercentile [{lo:.1f}, {hi:.1f}]", fontsize=C.f(5.3), color=col, ha="right", va="top", transform=ax.transAxes, fontweight="bold")
    ax.set_xlim(7, 24); ax.set_ylim(0, None)
    ax.set_xlabel("root-bootstrap shared-root coefficient (points)"); ax.set_ylabel("density")
    C.head(ax, "b", "Root bootstrap (999 draws, post hoc)", x=-0.12)


def panel_c(fig, ctx, region):
    inf, r8 = ctx["inf"], ctx["r8"]
    # (c) jackknife shares
    d, eff, full = jackknife_shares()
    ax = fig.add_subplot(region); top = d.head(12)
    cols = plt.get_cmap("plasma")(np.linspace(0.15, 0.85, 12))
    ax.bar(range(12), 100 * top.share, color=cols, ec=C.INK, lw=0.5, zorder=3)
    for k, v in enumerate(100 * top.share):
        ax.text(k, v + 1.2, f"{v:.1f}", ha="center", va="bottom", fontsize=C.f(4.4), rotation=90)
    ax2 = ax.twinx(); ax2.plot(range(12), 100 * np.cumsum(d.share)[:12], color=C.INK, lw=1.2, marker="o", ms=3.5, mfc="white", mec=C.INK, zorder=5)
    ax2.set_ylim(0, 108); ax2.set_ylabel("cumulative share (%)", fontsize=C.f(6.0)); ax2.tick_params(labelsize=C.f(5.6)); ax2.grid(False)
    ax.set_ylim(0, 85)
    ax.set_xticks(range(12)); ax.set_xticklabels([short(r)[:20] for r in top.root], rotation=55, ha="right", fontsize=C.f(4.8)); ax.set_ylabel("share of jackknife variance (%)")
    C.statbox(ax, f"top root {100 * d.share[0]:.0f}%\neffective clusters 1/sum(share$^2$)\n= {eff:.1f} of {len(d)} roots", loc=(0.97, 0.55, "right", "center"), fs=5.2)
    C.head(ax, "c", "What drives the jackknife (primary)", x=-0.12)


def panel_d(fig, ctx, region):
    inf, r8 = ctx["inf"], ctx["r8"]
    # (d) estimands
    ax = fig.add_subplot(region.subgridspec(1, 2, width_ratios=[0.27, 0.73], wspace=0)[1])
    p = inf[(inf.population == "primary") & (inf.term == "same_root") & inf.inference.str.contains("jackknife")].iloc[0]
    re = r8[r8.analysis.str.contains("random-effects")].iloc[0]; um = r8[r8.analysis.str.contains("unweighted")].iloc[0]
    rows = [("pair-weighted (pre-specified model)", p.estimate, p.ci_low, p.ci_high, "all pairs; each root counts in proportion to its pairs", C.BLUE),
            ("random effects, roots with >= 10 pairs", re.estimate, re.ci95_low, re.ci95_high, "DerSimonian-Laird; model-level dyadic SEs", C.PURPLE),
            ("unweighted mean over 63 roots", um.estimate, um.ci95_low, um.ci95_high, "each root counts equally; mostly tiny roots", C.PINK)]
    for k, (lab, e, lo, hi, note, col) in enumerate(rows):
        ax.barh(k, 100 * e, 0.6, color=col, alpha=0.85, ec=C.INK, lw=0.5, zorder=3)
        ax.errorbar(100 * e, k, xerr=[[100 * (e - lo)], [100 * (hi - e)]], fmt="none", ecolor=C.INK, capsize=2.5, lw=1.0, zorder=4)
        ax.text(100 * hi + 0.8, k, f"{100 * e:.1f} [{100 * lo:.1f}, {100 * hi:.1f}]  {note}", fontsize=C.f(5.5), va="center")
    ax.set_yticks(range(3)); ax.set_yticklabels([r[0] for r in rows], fontsize=C.f(5.8)); ax.set_ylim(2.6, -0.6); ax.set_xlim(0, 66)
    ax.set_xlabel("shared-root coefficient (points); different estimands, not alternative estimates of one quantity")
    C.head(ax, "d", "Three summaries of the same-root association (primary)", x=-0.36)


def draw():
    C.apply()
    ctx = context()
    fig = plt.figure(figsize=(7.16, 7.4))
    G = fig.add_gridspec(3, 2, height_ratios=[1.15, 1.0, 0.62], hspace=0.5, wspace=0.3, left=0.09, right=0.935, top=0.96, bottom=0.06)
    panel_a(fig, ctx, (G[0, 0], G[0, 1]))
    panel_b(fig, ctx, G[1, 0])
    panel_c(fig, ctx, G[1, 1])
    panel_d(fig, ctx, G[2, :])
    return fig


def export_panels():
    """Standalone panels: paper/figures/fig6a.pdf ... fig6d.pdf (+ 600-dpi PNG/TIFF)."""
    C.standalone()
    ctx = context(); script = "analysis/figures/redesign/rd6_inference.py"
    inputs = [data.RES / "exp04_final/inference_audit.csv", data.RES / "exp04_revision3/R8.csv", data.RES / "exp04_heterogeneity/delete_one_root.csv",
              style.DATA_OUT / "fe2_bootstrap_primary.csv", style.DATA_OUT / "fe2_bootstrap_expanded.csv"]
    spec = [("fig6a", C.DOUBLE, 2.9, lambda fig, r: panel_a(fig, ctx, tuple(r.subgridspec(1, 2, wspace=0.3)))),
            ("fig6b", C.SINGLE, 2.8, lambda fig, r: panel_b(fig, ctx, r)), ("fig6c", C.SINGLE, 3.0, lambda fig, r: panel_c(fig, ctx, r)),
            ("fig6d", C.DOUBLE, 1.9, lambda fig, r: panel_d(fig, ctx, r))]
    out = [C.export_panel(n, w, h, fn, script=script, inputs=inputs,
                          note="double width: the row labels and notes do not fit a single column" if n == "fig6d" else "") for n, w, h, fn in spec]
    C.combined()
    return out


def main():
    C.save6(draw(), FIG_ID, "analysis/figures/redesign/rd6_inference.py",
            [data.RES / "exp04_final/inference_audit.csv", data.RES / "exp04_revision3/R8.csv", data.RES / "exp04_heterogeneity/delete_one_root.csv",
             style.DATA_OUT / "fe2_bootstrap_primary.csv", style.DATA_OUT / "fe2_bootstrap_expanded.csv"], note="model-level interval pre-specified; others post hoc")


if __name__ == "__main__":
    main()
