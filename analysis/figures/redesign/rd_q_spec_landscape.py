"""Pilot-style redesign of Fig. 6: specification landscape for the shared-root and same-month coefficients (post hoc).

All 52 specifications in `results/figures/data/fe7_specs.csv` (assembled from prereg_12.csv, R7.csv, R12.csv; one row per fit).
(a) shared-root coefficient, specifications sorted by size, 95% interval (SE type in the matrix); marginal histogram;
(b) same-month coefficient, same order, so a column is one specification in all panels; intervals that include zero are hollow;
(c) specification matrix: sample, accuracy cutoff S2, strict root rule, position rule S1, accuracy control, item set, SE type, analysis status.
The four no-accuracy specifications estimate the total association (a different estimand) and are drawn as diamonds.
Run: python -m analysis.figures.redesign.rd_q_spec_landscape
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import data, style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_Q_spec_landscape"
SC = {"fixed before pair outcomes": style.PRE, "exploratory (SE added later)": "#E69F00", "post hoc": style.POST}


def load():
    d = pd.read_csv(style.DATA_OUT / "fe7_specs.csv").sort_values("sr").reset_index(drop=True)
    return d


def draw():
    style.apply(); d = load(); n = len(d); x = np.arange(n)
    fig = plt.figure(figsize=(6.2, 7.4))
    G = fig.add_gridspec(3, 2, height_ratios=[1.25, 1.0, 1.9], width_ratios=[1.0, 0.16], hspace=0.07, wspace=0.03, left=0.2, right=0.975, top=0.955, bottom=0.075)
    for k, (col, lo, hi, lab, pan) in enumerate((("sr", "sr_lo", "sr_hi", "Shared-root coefficient (points)", "a"), ("g0", "g0_lo", "g0_hi", "Same-month coefficient (points)", "b"))):
        ax = fig.add_subplot(G[k, 0]); am = fig.add_subplot(G[k, 1], sharey=ax)
        for i, r in d.iterrows():
            c = SC[r.status]; nozero = not (r[lo] <= 0 <= r[hi]) if col == "g0" else True
            ax.plot([i, i], [100 * r[lo], 100 * r[hi]], color=c, lw=0.9, alpha=0.8, solid_capstyle="butt")
            ax.plot(i, 100 * r[col], "D" if r.acc == "none" else "o", ms=3.4 if r.acc != "none" else 3.8, mfc=c if nozero else "white", mec=c, mew=0.7, zorder=3)
        ax.axhline(0, color=style.INK, lw=0.6)
        pre = d[(d["sample"] == "primary") & (~d.S2) & (~d.strict) & (~d.S1) & (d.acc == "linear") & (d["items"] == "all items") & (d.se == "jackknife")]
        if len(pre) and col == "sr":
            i = pre.index[0]; ax.annotate("primary pre-specified\n(jackknife CI)", xy=(i, 100 * pre.iloc[0][hi]), xytext=(i, 100 * pre.iloc[0][hi] + (6 if col == "sr" else 2.2)), fontsize=4.6, ha="center", arrowprops=dict(arrowstyle="-", lw=0.4))
        ax.set_ylabel(lab, fontsize=5.4); ax.set_xlim(-1, n); ax.tick_params(labelbottom=False)
        am.hist(100 * d[col], bins=16, orientation="horizontal", color=style.GREY); am.tick_params(labelleft=False, labelbottom=(k == 1), labelsize=4.5)
        txt = f"range {100 * d[col].min():.1f} to {100 * d[col].max():.1f}" + (f"; {int(((d[lo] > 0) | (d[hi] < 0)).sum())}/{n} intervals exclude 0" if col == "g0" else f"; all {n} intervals exclude 0" if ((d[lo] > 0).all()) else "")
        ax.text(0.01, 0.97, txt, transform=ax.transAxes, fontsize=5, va="top")
        style.panel(ax, pan, x=-0.115, y=1.0)
    # matrix
    ax = fig.add_subplot(G[2, 0], sharex=fig.axes[0])
    rows = [("Sample", "primary", d["sample"] == "primary"), ("Sample", "expanded", d["sample"] == "expanded"),
            ("Accuracy cut", "S2 (acc >= 0.30)", d.S2), ("Root rule", "strict (root verified)", d.strict), ("Position", "S1 rule", d.S1),
            ("Accuracy control", "linear (pre-spec.)", d.acc == "linear"), ("Accuracy control", "accuracy cells", d.acc == "cells"), ("Accuracy control", "quadratic", d.acc == "quadratic"), ("Accuracy control", "matched", d.acc == "matched"), ("Accuracy control", "none (total assoc.)", d.acc == "none"),
            ("Items", "all items", d["items"] == "all items"), ("Items", "Redux only", d["items"] == "Redux items only"), ("Items", "Redux 'ok' only", d["items"] == "Redux 'ok' only"), ("Items", "flagged removed", d["items"] == "flagged items removed"),
            ("SE", "jackknife over roots", d.se == "jackknife"), ("SE", "model-level", d.se == "model-level"),
            ("Status", "fixed before outcomes", d.status == "fixed before pair outcomes"), ("Status", "SE added later", d.status == "exploratory (SE added later)"), ("Status", "post hoc", d.status == "post hoc")]
    ys = {}; y = 0; prev = None
    for g, lab, m in rows:
        if prev is not None and g != prev: y += 0.6
        ys[lab] = y; prev = g
        for i in np.where(m)[0]:
            c = style.INK
            if g == "Status": c = SC[d.status[i]]
            ax.plot(i, y, "s", ms=3.3, color=c, mew=0)
        ax.plot(x, [y] * n, "o", ms=0.8, color="#CFCFCF", zorder=0)
        ax.text(-1.8, y, lab, ha="right", va="center", fontsize=4.7)
        y += 1
    ax.set_ylim(y, -0.7); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    gy = {}
    for g, lab, m in rows: gy.setdefault(g, []).append(ys[lab])
    for g, v in gy.items(): ax.text(-23.5, np.mean(v), g, ha="right", va="center", fontsize=5.1, fontweight="bold")
    ax.set_xlabel("specification, sorted by shared-root coefficient (one column = one fit in all three panels)", fontsize=5.4)
    ax.set_xticks([]); ax.xaxis.set_visible(True); ax.tick_params(axis="x", length=0, labelbottom=False)
    style.panel(ax, "c", x=-0.115, y=1.0)
    fig.legend(handles=[plt.Line2D([], [], marker="o", color=c, ls="", ms=3.5, label=k) for k, c in SC.items()] + [plt.Line2D([], [], marker="D", color=style.INK, ls="", ms=3.5, label="no accuracy control (different estimand)"), plt.Line2D([], [], marker="o", mfc="white", mec=style.INK, ls="", ms=3.5, label="hollow: interval includes 0")], loc="lower center", ncol=3, fontsize=4.8, frameon=False, bbox_to_anchor=(0.6, 0.0))
    return fig


def main():
    save5(draw(), FIG_ID, "analysis/figures/redesign/rd_q_spec_landscape.py", [style.DATA_OUT / "fe7_specs.csv", data.RES / "exp04_final/prereg_12.csv"], note="post hoc sensitivity analyses")


if __name__ == "__main__":
    main()
