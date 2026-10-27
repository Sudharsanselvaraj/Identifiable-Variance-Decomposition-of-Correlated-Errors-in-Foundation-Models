"""Round-8 Fig. 5e: resampling and influence of the pre-specified same-month coefficient (primary and primary S2), redesigned.
Same computations as the round-6 panel (rd_b_timing.compute(): 999 root-bootstrap draws, seed 20261026; one delete-one-root refit per root;
jackknife SE); the 90% equivalence bounds are read from revision2.csv. Nothing new is estimated; the shares and ranks are arithmetic on these.
(i) raincloud per sample: half-violin of the bootstrap draws, inner box (IQR, median), leave-one-root-out estimates as dots coloured by their
    shift from the full estimate, jackknife 95% interval as a bar, 90% equivalence band;
(ii) ECDF of the bootstrap draws with the 2.5/97.5 percentiles and the share of draws above zero;
(iii) the eight roots whose removal moves the estimate most (shift in points), per sample.
Run: python -m analysis.figures.redesign.rd8_resampling
"""
from __future__ import annotations

import numpy as np
from matplotlib.colors import TwoSlopeNorm
from scipy.stats import gaussian_kde

from .. import data, style
from . import common6 as C
from . import rd_b_timing as RB
from .common6 import plt
from .rd8_coefplots import OUT8

SCRIPT = "analysis/figures/redesign/rd8_resampling.py"
TAGS = [("primary", "primary", "#2B6CB0", "primary"), ("primary_S2", "primary, S2", "#8E44AD", "primary_S2")]


def panel(fig, region, res=None):
    res = res or RB.compute()
    rv = data.csv("exp04_revision2/revision2.csv").query("analysis == 'pre-registered model' and term == 'gap0'").set_index("population")
    sub = region.subgridspec(1, 3, width_ratios=[1.35, 0.8, 0.85], wspace=0.55)
    ax = fig.add_subplot(sub[0]); ae = fig.add_subplot(sub[1]); ai = fig.add_subplot(sub[2])
    norm = TwoSlopeNorm(vcenter=0, vmin=-0.45, vmax=0.45); cm = plt.get_cmap("coolwarm")
    xs = np.linspace(-6.5, 3.5, 500); out = {}; tick_y, tick_l, tick_c = [], [], []
    for r, (tag, lab, col, pop) in enumerate(TAGS):
        t = res[tag]; reps = 100 * np.asarray(t["reps"]); loo = 100 * np.asarray(t["loo"]); b = 100 * t["b"]; se = 100 * t["se_j"]
        eq = 100 * rv.loc[pop].equivalence_bound_90; y0 = r * 1.0
        ax.add_patch(plt.Rectangle((-eq, y0 - 0.42), 2 * eq, 0.84, fc=col, alpha=0.07, lw=0, zorder=0))
        kd = gaussian_kde(reps)(xs); kd = kd / kd.max() * 0.36
        ax.fill_between(xs, y0 - 0.02, y0 - 0.02 - kd, color=col, alpha=0.45, lw=0, zorder=2); ax.plot(xs, y0 - 0.02 - kd, color=col, lw=0.9, zorder=2)
        q1, md, q3 = np.percentile(reps, [25, 50, 75]); p2, p97 = np.percentile(reps, [2.5, 97.5])
        ax.plot([p2, p97], [y0 + 0.04] * 2, color=col, lw=0.9, zorder=3)
        ax.add_patch(plt.Rectangle((q1, y0 + 0.0), q3 - q1, 0.08, fc="white", ec=col, lw=0.9, zorder=4)); ax.plot([md, md], [y0, y0 + 0.08], color=col, lw=1.4, zorder=5)
        jit = np.random.default_rng(r).uniform(0.15, 0.33, len(loo))
        ax.scatter(loo, y0 + jit, c=loo - b, cmap=cm, norm=norm, s=6, ec="none", zorder=4)
        ax.errorbar(b, y0 + 0.40, xerr=1.959964 * se, fmt="o", color=C.ORANGE, ms=4, mec="white", mew=0.5, capsize=2.5, lw=1.4, zorder=6)
        share = (reps > 0).mean()
        ax.text(-6.35, y0 - 0.22, f"{lab}\n{len(loo)} roots, {t['n_pairs']:,} pairs\nP(draw > 0) = {share:.2f}", ha="left", va="center", fontsize=C.f(4.6), color=col, fontweight="bold")
        # ECDF
        v = np.sort(reps); ae.step(v, np.arange(1, len(v) + 1) / len(v), color=col, lw=1.3, where="post", label=lab)
        for p_ in (p2, p97): ae.plot([p_, p_], [0, 1], color=col, lw=0.5, ls=":")
        ae.scatter([p2, p97], [0.025, 0.975], color=col, s=10, zorder=4)
        # influence ranking
        d = loo - b; o = np.argsort(-np.abs(d))[:8]; names = t["names"]
        ys = np.arange(8) + r * 9.2
        ai.hlines(ys, 0, d[o], color=col, lw=1.1); ai.scatter(d[o], ys, c=d[o], cmap=cm, norm=norm, s=16, ec=col, lw=0.6, zorder=3)
        tick_y += list(ys); tick_l += [names[k].split("/")[-1][:20] for k in o]; tick_c += [col] * 8
        ai.text(0.47, ys[0] - 0.95, lab, ha="right", va="center", fontsize=C.f(5.0), color=col, fontweight="bold")
        out[tag] = dict(share=share, p2=p2, p97=p97, top=[names[k] for k in o])
    ax.axvline(0, color=C.INK, lw=0.8); ax.set_ylim(1.55, -0.55); ax.set_xlim(-6.5, 3.5); ax.set_yticks([])
    ax.set_xlabel("same-month coefficient (points)")
    h = [plt.Rectangle((0, 0), 1, 1, fc="#888888", alpha=0.45, label="bootstrap draws (999)"), plt.Rectangle((0, 0), 1, 1, fc="white", ec="#555555", label="IQR, median; whisker 2.5-97.5%"),
         plt.Line2D([], [], color=C.ORANGE, marker="o", lw=1.4, label="jackknife 95% CI"), plt.Line2D([], [], ls="", marker="o", color=cm(0.85), ms=3, label="leave-one-root-out"),
         plt.Rectangle((0, 0), 1, 1, fc="#2B6CB0", alpha=0.12, label="90% jackknife bound")]
    ax.legend(handles=h, loc="upper left", bbox_to_anchor=(0.0, -0.17), ncol=2, fontsize=C.f(4.4), frameon=False)
    C.head(ax, "e", "Resampling and influence", x=-0.02)
    ae.axvline(0, color=C.INK, lw=0.8); ae.set_xlim(-6.5, 3.5); ae.set_ylim(0, 1.02); ae.set_xlabel("bootstrap draw (points)"); ae.set_ylabel("ECDF")
    ae.legend(loc="upper left", fontsize=C.f(4.6)); ae.set_title("Bootstrap distribution", fontsize=C.f(6.4), fontweight="bold", pad=4)
    ai.axvline(0, color=C.INK, lw=0.8); ai.set_xlim(-0.5, 0.5); ai.set_ylim(17.5, -1.8); ai.set_yticks(tick_y); ai.set_yticklabels(tick_l, fontsize=C.f(4.4))
    for tt, cc in zip(ai.get_yticklabels(), tick_c): tt.set_color(cc)
    ai.tick_params(axis="y", length=0)
    ai.set_xlabel("shift when root removed (points)"); ai.set_title("Most influential roots", fontsize=C.f(6.4), fontweight="bold", pad=4)
    return out


def main():
    C.PANEL_DIR = OUT8; C.PANEL_MAN = OUT8 / "panels"; OUT8.mkdir(parents=True, exist_ok=True)
    C.standalone()
    res = RB.compute(); store = {}
    ins = [data.RES / "exp04_revision2/revision2.csv", style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary.csv", style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary_S2.csv"]
    m = C.export_panel("v8_fig5e", C.DOUBLE, 2.7, lambda fig, r: store.__setitem__("o", panel(fig, r, res)), script=SCRIPT, inputs=ins)
    C.combined()
    return m, store["o"]


if __name__ == "__main__":
    m, o = main(); print(m["height_in"], m["all_artists_inside_canvas"], m["min_font_pt"], m["text_overlaps"][:4]); print({k: (round(v["share"], 3), round(v["p2"], 2), round(v["p97"], 2)) for k, v in o.items()})
