"""Redesign of Fig. 8: dependence and uncertainty of the shared-root coefficient. Post hoc except the model-level interval.

(a, b) bootstrap distribution of the estimator over resampled roots (999 draws, seed 20261026) with the interval of each
method drawn beneath it: model-level dyadic, root-level dyadic, delete-one-root jackknife (normal and t), root bootstrap percentile;
(c) who drives the jackknife variance: top ten roots by variance share, with their share of same-root pairs;
(d) cumulative concentration (Lorenz) with the effective number of clusters;
(e) estimate after removing the k roots with most same-root pairs;
(f) three different estimands: pair-weighted, random-effects over roots with >= 10 pairs, unweighted mean over all roots with same-root pairs.
Sensitivity to single roots (c, e) is not a confidence interval.
Run: python -m analysis.figures.redesign.rd_i_inference   (needs results/figures/data/fe2_bootstrap_*.csv from FE2)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import data, fe2_inference, stats, style
from ..style import COL2, plt
from .common4 import save4

FIG_ID = "RD_I_dependence_uncertainty"
POPS = ("primary", "expanded")


def draw():
    style.apply()
    res = fe2_inference.compute()
    r8 = data.csv("exp04_revision3/R8.csv")
    fig = plt.figure(figsize=(COL2, 6.0))
    gs = fig.add_gridspec(3, 6, height_ratios=[1.75, 1.0, 1.0], hspace=0.58, wspace=1.5, left=0.085, right=0.93, top=0.955, bottom=0.075)
    cols = style.METHOD
    for c, pop in enumerate(POPS):
        r = res[pop]
        sub = gs[0, c * 3:(c + 1) * 3].subgridspec(2, 1, height_ratios=[1.0, 0.8], hspace=0.08)
        ax = fig.add_subplot(sub[0]); axi = fig.add_subplot(sub[1], sharex=ax)
        reps = r["reps"] * 100
        ax.hist(reps, bins=36, color=style.LIGHT, edgecolor="white", lw=0.3)
        b = r["b"] * 100
        from scipy.stats import t as tdist
        q = tdist.ppf(0.975, r["df"])
        ivs = [("model-dyadic", b - 196 * r["se_model"], b + 196 * r["se_model"], "model-dyadic"),
               ("root-dyadic", b - 196 * r["se_root"], b + 196 * r["se_root"], "root-dyadic"),
               ("jackknife, normal", b - 196 * r["se_jk"], b + 196 * r["se_jk"], "jackknife (normal)"),
               (f"jackknife, t ({r['df']} df)", b - 100 * q * r["se_jk"], b + 100 * q * r["se_jk"], "jackknife (t, 62 df)"),
               ("root bootstrap (percentile)", *np.percentile(reps, [2.5, 97.5]), "root bootstrap")]
        for k, (nm, lo, hi, key) in enumerate(ivs):
            y = len(ivs) - 1 - k
            axi.plot([lo, hi], [y, y], color=cols[key], lw=2.2, solid_capstyle="butt")
            axi.plot([b], [y], "|", color=cols[key], ms=6)
            axi.text(lo - 0.2, y, f"{nm}  [{lo:.1f}, {hi:.1f}]", fontsize=4.8, va="center", ha="right")
        for a_ in (ax, axi):
            a_.axvline(b, color=style.INK, lw=0.6)
        axi.set_yticks([]); axi.set_ylim(-0.6, len(ivs) - 0.4); axi.spines["left"].set_visible(False)
        ax.tick_params(labelbottom=False); ax.set_ylabel("bootstrap draws" if c == 0 else "")
        axi.set_xlabel("shared-root coefficient (points); intervals are 95%", fontsize=6.2)
        ax.set_title(f"{pop.capitalize()} sample: {b:.1f} points", loc="left", pad=4, fontsize=6.8)
        style.panel(ax, "ab"[c], x=-0.2 if c == 0 else -0.12, y=1.08)
    # (c) variance share
    rp = res["primary"]
    order = rp["contrib_order"][:10]
    pairs = np.array([int(rp["per_root"].get(g, 0)) for g in range(rp["G"])], float)
    ax = fig.add_subplot(gs[1, 0:3])
    y = np.arange(len(order))[::-1]
    ax.barh(y + 0.19, rp["share"][order] * 100, 0.36, color=style.SAME, label="share of jackknife variance")
    ax.barh(y - 0.19, pairs[order] / pairs.sum() * 100, 0.36, color=style.DIFF, label="share of same-root pairs")
    ax.set_yticks(y); ax.set_yticklabels([rp["names"][g].split("/")[-1] for g in order], fontsize=5.2)
    ax.set_xlabel("percent (primary sample)", fontsize=6.4); ax.legend(fontsize=5.2, loc="lower right")
    ax.set_title("Which roots carry the jackknife variance", loc="left", pad=4, fontsize=6.8)
    style.panel(ax, "c", x=-0.34, y=1.08)
    # (d) Lorenz
    ax = fig.add_subplot(gs[1, 3:6])
    o = rp["contrib_order"]
    xs = np.r_[0, np.cumsum(pairs[o]) / pairs.sum()] * 100; ys = np.r_[0, np.cumsum(rp["share"][o])] * 100
    ax.plot([0, 100], [0, 100], color=style.GREY, lw=0.6, ls="--")
    ax.plot(xs, ys, color=style.SAME, lw=1.2)
    eff = 1 / (rp["share"] ** 2).sum()
    ax.text(97, 8, f"effective clusters\n1 / sum of squared shares\n= {eff:.1f} (primary), {1/(res['expanded']['share']**2).sum():.1f} (expanded)", ha="right", fontsize=5.3)
    ax.set_xlabel("cumulative share of same-root pairs (%)", fontsize=6.4); ax.set_ylabel("cumulative share of variance (%)", fontsize=6.4)
    ax.set_title("Concentration (roots ordered by variance share)", loc="left", pad=4, fontsize=6.8)
    style.panel(ax, "d", x=-0.22, y=1.08)
    # (e) leave-k
    ax = fig.add_subplot(gs[2, 0:3])
    for n_, pop in enumerate(POPS):
        lk = res[pop]["leave"]
        ks = np.array([e["k"] for e in lk]) + (n_ - 0.5) * 0.3
        est = np.array([e["estimate"] for e in lk]) * 100; se = np.array([e["se"] for e in lk]) * 196
        ax.errorbar(ks, est, yerr=se, fmt="o" if n_ == 0 else "s", ms=3.4, color=style.SAMPLE[pop], capsize=1.8, lw=0.9, label=pop)
    ax.set_xticks(range(6)); ax.set_xlabel("k roots with most same-root pairs removed (with all their pairs)", fontsize=6.2)
    ax.set_ylabel("coefficient (points)", fontsize=6.4); ax.legend(fontsize=5.3, loc="upper left")
    ax.set_title("Removing the most influential roots", loc="left", pad=4, fontsize=6.8)
    ax.axhline(rp["b"] * 100, color=style.GREY, lw=0.5, ls=":")
    style.panel(ax, "e", x=-0.22, y=1.08)
    # (f) estimands
    ax = fig.add_subplot(gs[2, 3:6])
    re_ = r8[r8.analysis.str.startswith("per-root coefficients, random-effects")].iloc[0]
    un = r8[r8.analysis.str.startswith("per-root coefficients, unweighted")].iloc[0]
    items = [("pair-weighted\n(pairs equal)", rp["b"], rp["b"] - 1.96 * rp["se_jk"], rp["b"] + 1.96 * rp["se_jk"], f"jackknife; {rp['same_pairs']:,} pairs"),
             (f"root-weighted: random\neffects ({int(re_.roots)} roots)", re_.estimate, re_.ci95_low, re_.ci95_high, "model-level dyadic SEs"),
             (f"root-weighted: mean over\nall {int(un.roots)} roots", un.estimate, un.ci95_low, un.ci95_high, "SE of the mean across roots")]
    for k, (lab, e, lo, hi, note) in enumerate(items):
        yy = 2 - k
        ax.errorbar(e * 100, yy, xerr=[[(e - lo) * 100], [(hi - e) * 100]], fmt="o", ms=4, color=style.PRE if k == 0 else style.EXPL, lw=1.0, capsize=2)
        ax.text(hi * 100 + 1, yy, f"{e*100:.1f}  ({note})", fontsize=4.9, va="center")
    ax.set_yticks([2, 1, 0]); ax.set_yticklabels([i[0] for i in items], fontsize=5.2); ax.set_ylim(-0.6, 2.6); ax.set_xlim(5, 52)
    ax.set_xlabel("coefficient (points; 95% CI)", fontsize=6.4)
    ax.set_title("Three different estimands (not interchangeable)", loc="left", pad=4, fontsize=6.8)
    style.panel(ax, "f", x=-0.42, y=1.08)
    return fig, res


def main():
    fig, res = draw()
    save4(fig, FIG_ID, "analysis/figures/redesign/rd_i_inference.py",
          [data.RES / "exp04_final/inference_audit.csv", data.RES / "exp04_revision3/R8.csv", style.DATA_OUT / "fe2_bootstrap_primary.csv", style.DATA_OUT / "fe2_bootstrap_expanded.csv"], seed=fe2_inference.SEED)


if __name__ == "__main__":
    main()
