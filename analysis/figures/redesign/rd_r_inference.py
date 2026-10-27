"""Pilot-style redesign of Fig. 8: how the uncertainty of the shared-root and same-month coefficients depends on the dependence unit.

(a) interval ladder: 4 samples x 3 inference methods (model-dyadic, pre-specified; root-dyadic; delete-one-root jackknife), both coefficients,
    with the interval width relative to the model-level interval (inference_audit.csv);
(b) root-bootstrap distribution of the primary and expanded shared-root coefficient (999 draws, seed 20261026; fe2_bootstrap_*.csv)
    with the percentile interval and the pre-specified point estimate;
(c) who drives the jackknife: share of the jackknife variance by root (top 12), cumulative share, effective number of clusters 1 / sum(share^2);
(d) three estimands of the root-level association (R8): pair-weighted, random-effects over roots with >= 10 pairs, unweighted mean over roots with same-root pairs.
Only the model-level interval was fixed before pair outcomes; root-level intervals and the bootstrap are post hoc.
Run: python -m analysis.figures.redesign.rd_r_inference
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import data, style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_R_inference"
POPS = [("primary", "primary"), ("primary_S2", "primary, S2"), ("expanded", "expanded"), ("expanded_S2", "expanded, S2")]
METH = [("model-dyadic (pre-registered)", "model-level (pre-specified)", style.PRE), ("root-dyadic", "root-level dyadic", "#E69F00"), ("delete-one-root jackknife", "jackknife over roots", style.POST)]


def jackknife_shares():
    d = data.csv("exp04_heterogeneity/delete_one_root.csv")
    full = float(data.csv("exp04_final/inference_audit.csv").query("population=='primary' and term=='same_root'").estimate.iloc[0])
    dev = (d.same_root - d.same_root.mean()) ** 2
    share = (dev / dev.sum()).to_numpy()
    d = d.assign(share=share).sort_values("share", ascending=False).reset_index(drop=True)
    return d, float(1 / np.sum(share ** 2)), full


def short(r): return r.split("/")[-1]


def draw():
    style.apply()
    inf = data.csv("exp04_final/inference_audit.csv"); r8 = data.csv("exp04_revision3/R8.csv")
    fig = plt.figure(figsize=(6.6, 7.2))
    G = fig.add_gridspec(3, 4, height_ratios=[1.6, 1.0, 0.6], hspace=0.5, wspace=0.55, left=0.12, right=0.975, top=0.955, bottom=0.055)
    # (a)
    for c, (term, lab) in enumerate((("same_root", "Shared-root coefficient"), ("gap0", "Same-month coefficient"))):
        ax = fig.add_subplot(G[0, 2 * c:2 * c + 2]); y = 0; yt = []; yl = []
        for pop, pl in POPS:
            base = inf[(inf.population == pop) & (inf.term == term)].set_index("inference")
            ys = []
            for k, (key, ml, col) in enumerate(METH):
                r = base.loc[key]; ax.plot([100 * r.ci_low, 100 * r.ci_high], [y, y], color=col, lw=2.4, solid_capstyle="butt")
                ax.plot(100 * r.estimate, y, "|", color="white", ms=5, mew=0.8, zorder=3)
                w = (r.ci_high - r.ci_low) / (base.loc[METH[0][0]].ci_high - base.loc[METH[0][0]].ci_low)
                ax.text(100 * r.ci_high + 0.4, y, f"x{w:.2f}" if k else "", fontsize=4.2, va="center", color=col)
                ys.append(y); y += 1
            yt.append(np.mean(ys)); yl.append(pl); y += 0.8
        ax.axvline(0, color=style.INK, lw=0.6)
        if term == "same_root": ax.set_xlim(8, 20)
        ax.set_ylim(y - 0.8, -0.7); ax.set_yticks(yt if c == 0 else []); ax.set_yticklabels(yl if c == 0 else [], fontsize=5)
        ax.set_xlabel(f"{lab} (points), 95% intervals; x = width relative to model-level", fontsize=4.8)
        ax.set_title(lab, loc="left", fontsize=5.8, pad=3); style.panel(ax, "a" if c == 0 else "", x=-0.2 if c == 0 else -0.05, y=1.05)
        if c == 0:
            ax.legend(handles=[plt.Line2D([], [], color=col, lw=2.4, label=ml) for _, ml, col in METH], fontsize=4.6, loc="lower right", frameon=False)
    # (b)
    ax = fig.add_subplot(G[1, 0:2])
    for pop, col in (("primary", style.PRE), ("expanded", style.EXPL)):
        v = 100 * pd.read_csv(style.DATA_OUT / f"fe2_bootstrap_{pop}.csv")["same_root"].to_numpy(); lo, hi = np.percentile(v, [2.5, 97.5])
        ax.hist(v, bins=34, histtype="stepfilled", color=col, alpha=0.35, density=True); ax.hist(v, bins=34, histtype="step", color=col, lw=0.8, density=True)
        ax.plot([lo, hi], [-0.02, -0.02], color=col, lw=2.2, clip_on=False, solid_capstyle="butt")
        est = 100 * float(inf[(inf.population == pop) & (inf.term == "same_root")].estimate.iloc[0]); ax.axvline(est, color=col, lw=0.7)
        ax.text(0.98, 0.95 if pop == "primary" else 0.82, f"{pop}: percentile [{lo:.1f}, {hi:.1f}]", fontsize=4.8, color=col, ha="right", va="top", transform=ax.transAxes)
    ax.set_xlabel("root-bootstrap shared-root coefficient (points)", fontsize=5.2, labelpad=4); ax.set_ylabel("density", fontsize=5.2)
    ax.set_title("Root bootstrap (999 draws, post hoc)", loc="left", fontsize=5.8, pad=3); style.panel(ax, "b", x=-0.2, y=1.05)
    # (c)
    d, eff, full = jackknife_shares()
    ax = fig.add_subplot(G[1, 2:4]); top = d.head(12)
    ax.bar(range(12), 100 * top.share, color=style.POST)
    ax2 = ax.twinx(); ax2.plot(range(12), 100 * np.cumsum(d.share)[:12], color=style.INK, lw=0.8, marker="o", ms=2); ax2.set_ylim(0, 105); ax2.set_ylabel("cumulative share (%)", fontsize=4.8); ax2.tick_params(labelsize=4.6)
    ax.set_xticks(range(12)); ax.set_xticklabels([short(r)[:22] for r in top.root], rotation=60, ha="right", fontsize=4.2); ax.set_ylabel("share of jackknife variance (%)", fontsize=4.8)
    ax.text(0.98, 0.55, f"top root {100 * d.share[0]:.0f}%; effective clusters\n1/sum(share^2) = {eff:.1f} of {len(d)} roots", transform=ax.transAxes, fontsize=4.6, ha="right", va="top")
    ax.set_title("What drives the jackknife (primary)", loc="left", fontsize=5.8, pad=3); style.panel(ax, "c", x=-0.2, y=1.05)
    # (d)
    ax = fig.add_subplot(G[2, 0:4])
    p = inf[(inf.population == "primary") & (inf.term == "same_root") & inf.inference.str.contains("jackknife")].iloc[0]
    re = r8[r8.analysis.str.contains("random-effects")].iloc[0]; um = r8[r8.analysis.str.contains("unweighted")].iloc[0]
    rows = [("pair-weighted (pre-specified model)", p.estimate, p.ci_low, p.ci_high, "all pairs; each root counts in proportion to its pairs", style.PRE),
            ("random effects, roots with >= 10 pairs", re.estimate, re.ci95_low, re.ci95_high, "DerSimonian-Laird; model-level dyadic SEs", style.POST),
            ("unweighted mean over 63 roots", um.estimate, um.ci95_low, um.ci95_high, "each root counts equally; mostly tiny roots", style.POST)]
    for k, (lab, e, lo, hi, note, col) in enumerate(rows):
        ax.plot([100 * lo, 100 * hi], [k, k], color=col, lw=3, solid_capstyle="butt"); ax.plot(100 * e, k, "o", color="white", mec=col, ms=4.5, mew=1)
        ax.text(100 * hi + 0.5, k, f"{100 * e:.1f} [{100 * lo:.1f}, {100 * hi:.1f}]   {note}", fontsize=4.8, va="center")
    ax.set_yticks(range(3)); ax.set_yticklabels([r[0] for r in rows], fontsize=5); ax.set_ylim(2.6, -0.6); ax.set_xlim(-8, 52)
    ax.set_xlabel("shared-root coefficient (points); different estimands, not alternative estimates of one quantity", fontsize=5)
    ax.set_title("Three summaries of the same-root association (primary)", loc="left", fontsize=5.8, pad=3); style.panel(ax, "d", x=-0.06, y=1.05)
    return fig


def main():
    save5(draw(), FIG_ID, "analysis/figures/redesign/rd_r_inference.py", [data.RES / "exp04_final/inference_audit.csv", data.RES / "exp04_revision3/R8.csv", data.RES / "exp04_heterogeneity/delete_one_root.csv", style.DATA_OUT / "fe2_bootstrap_primary.csv", style.DATA_OUT / "fe2_bootstrap_expanded.csv"], note="model-level interval pre-specified; others post hoc")


if __name__ == "__main__":
    main()
