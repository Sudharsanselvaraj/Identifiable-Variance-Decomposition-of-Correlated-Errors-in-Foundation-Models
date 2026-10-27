"""Redesign of Fig. 4: operational definition of the predictors and the pairwise outcome. A methods figure with a worked
toy example (hypothetical models and answers; no empirical result). Every number in the figure is computed from the toy data below.
Run: python -m analysis.figures.redesign.rd_h_definition
"""
from __future__ import annotations

from itertools import combinations

import numpy as np
from matplotlib.patches import Rectangle, FancyArrowPatch

from .. import style
from ..style import COL2, plt
from .common4 import save4

FIG_ID = "RD_H_outcome_definition"
KEY = "BADCABCD"
MODELS = {"A1": "BCBCDACA", "A2": "BCBADACB", "A3": "ACBCDACD", "B2": "CDBCCACD"}
ROOT = {"A1": "A", "A2": "A", "A3": "A", "B2": "B"}
MONTH = {"A1": 4, "A2": 6, "A3": 10, "B2": 10}
ROOT_MONTH = {"A": 0, "B": 6}
OKABE = {"A": "#D55E00", "B": "#0072B2", "C": "#009E73", "D": "#CC79A7"}
GAP_BINS = [(0, 0, "0"), (1, 2, "1-2"), (3, 5, "3-5"), (6, 11, "6-11"), (12, 99, ">=12")]


def pair_stats(m1, m2):
    a, b = MODELS[m1], MODELS[m2]
    joint = [k for k in range(len(KEY)) if a[k] != KEY[k] and b[k] != KEY[k]]
    same = [k for k in joint if a[k] == b[k]]
    gap = abs(MONTH[m1] - MONTH[m2])
    gbin = next(l for lo, hi, l in GAP_BINS if lo <= gap <= hi)
    return dict(joint=joint, same=same, a=len(same) / len(joint) if joint else np.nan, s=int(ROOT[m1] == ROOT[m2]), gap=gap, bin=gbin)


def draw():
    style.apply()
    fig = plt.figure(figsize=(COL2, 4.9))
    gs = fig.add_gridspec(2, 2, width_ratios=[0.95, 1.25], height_ratios=[1.0, 1.15], hspace=0.3, wspace=0.12, left=0.02, right=0.99, top=0.94, bottom=0.04)
    # (a) timeline
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(-0.5, 12.2); ax.set_ylim(-0.6, 3.6)
    ax.set_title("      Predictors: lineage root and release month", loc="left", pad=3, fontsize=7)
    pos = {}
    lanes = {"A": (2.7, "#D55E00"), "B": (0.9, "#0072B2")}
    for r, (y, col) in lanes.items():
        ax.plot([ROOT_MONTH[r], 12], [y, y], color="#E3E3E3", lw=0.8, zorder=0)
        ax.add_patch(Rectangle((ROOT_MONTH[r] - 0.28, y - 0.2), 0.56, 0.4, fc=col, ec="none", zorder=3))
        ax.text(ROOT_MONTH[r], y + 0.38, f"root {r}", fontsize=6, ha="center", color=col, fontweight="bold")
        pos[r] = (ROOT_MONTH[r], y)
    for m, mo in MONTH.items():
        r = ROOT[m]; y, col = lanes[r]
        yy = y + (0.0 if m != "A3" else 0.0)
        pos[m] = (mo, y)
        ax.plot(mo, y, "o", color=col, ms=6, zorder=4, mec="white", mew=0.6)
        ax.text(mo, y - 0.42, m, fontsize=6.2, ha="center")
        ax.add_patch(FancyArrowPatch((ROOT_MONTH[r] + 0.3, y + 0.0), (mo - 0.25, y + 0.0), arrowstyle="-|>", mutation_scale=5, color=col, lw=0.7, connectionstyle="arc3,rad=-0.25", zorder=2))
    ax.text(12.1, 3.45, "arcs: declared parent -> child (here every fine-tune names its root)", fontsize=4.9, color=style.GREY, ha="right", va="top")
    for (m1, m2), yy, col in ((("A1", "A2"), 1.85, style.INK), (("A3", "B2"), 0.0, style.GREY)):
        st = pair_stats(m1, m2)
        x1, x2 = MONTH[m1], MONTH[m2]
        ax.annotate("", xy=(x2, yy), xytext=(x1, yy), arrowprops=dict(arrowstyle="<->", color=col, lw=0.7))
        ax.text((x1 + x2) / 2, yy + 0.12, f"{m1}-{m2}: $s_{{ij}}$ = {st['s']}, gap {st['gap']} mo. (bin {st['bin']})", ha="center", fontsize=5.4, color=col)
    ax.axis("off")
    style.panel(ax, "a", x=-0.01, y=1.06)
    # (b) worked example grid
    ax = fig.add_subplot(gs[0, 1])
    n = len(KEY)
    ax.set_xlim(-2.9, n + 5.6); ax.set_ylim(-1.6, 6.6); ax.axis("off")
    ax.set_title("      Worked example: eight items, four hypothetical models", loc="left", pad=3, fontsize=7)
    names = ["key"] + list(MODELS)
    rows = {"key": KEY, **MODELS}
    ypos = {"key": 5.4, "A1": 4.2, "A2": 3.2, "A3": 1.5, "B2": 0.5}
    for k in range(n):
        ax.text(k, 6.2, f"Q{k+1}", ha="center", fontsize=5.5, color=style.GREY)
    for nm, y in ypos.items():
        ax.text(-0.75, y, "key" if nm == "key" else nm, ha="right", va="center", fontsize=6.4, fontweight="bold")
        for k, ch in enumerate(rows[nm]):
            wrong = nm != "key" and ch != KEY[k]
            ax.add_patch(Rectangle((k - 0.42, y - 0.38), 0.84, 0.76, fc="white" if wrong or nm == "key" else "#EFEFEF", ec=OKABE[ch] if (wrong or nm == "key") else "#D4D4D4", lw=1.0 if nm == "key" else 0.7))
            ax.text(k, y, ch, ha="center", va="center", fontsize=7, fontweight="bold" if (wrong or nm == "key") else "normal", color=OKABE[ch] if (wrong or nm == "key") else style.GREY)
    st = pair_stats("A1", "A2")
    for k in st["joint"]:
        ax.add_patch(Rectangle((k - 0.5, 2.75), 1.0, 2.0, fc="none", ec=style.INK, lw=0.8, ls="--"))
        ax.text(k, 2.55, "=" if k in st["same"] else "$\\neq$", ha="center", va="top", fontsize=7, color="#D55E00" if k in st["same"] else style.GREY, fontweight="bold")
    ax.text(n + 0.1, 3.8, f"A1 and A2 both wrong on {len(st['joint'])} items\n(dashed): denominator\nsame wrong option on {len(st['same'])}:\nnumerator\n$a_{{ij}}$ = {len(st['same'])}/{len(st['joint'])} = {st['a']:.2f}", fontsize=5.5, va="center", ha="left", linespacing=1.3)
    ax.text(n + 0.1, 0.6, "grey cell: correct answer,\nexcluded from $a_{ij}$\nitems either model got\nright do not enter", fontsize=5.3, va="center", ha="left", color=style.GREY, linespacing=1.3)
    ax.text(0, -0.75, "Items where both models are wrong are the only observations;\nthe outcome asks how often their wrong choices coincide (chance: 1/3 of three wrong options).", fontsize=5.4, ha="left", va="top", color=style.INK)
    style.panel(ax, "b", x=-0.01, y=1.06)
    # (c) pair table computed from the toy data
    ax = fig.add_subplot(gs[1, :])
    ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_title("      All six pairs of the example: predictors and outcome (computed from the toy answers)", loc="left", pad=3, fontsize=7)
    hdr = ["pair", "same root $s_{ij}$", "release gap (months)", "gap bin", "jointly wrong\nitems", "same wrong\noption", "outcome $a_{ij}$", "reading"]
    xs = [0.02, 0.12, 0.26, 0.40, 0.48, 0.60, 0.72, 0.82]
    for x, h in zip(xs, hdr):
        ax.text(x, 0.88, h, fontsize=5.6, fontweight="bold", va="center")
    ax.plot([0.01, 0.99], [0.8, 0.8], color=style.INK, lw=0.5)
    for r, (m1, m2) in enumerate(combinations(MODELS, 2)):
        st = pair_stats(m1, m2)
        y = 0.72 - r * 0.105
        vals = [f"{m1}-{m2}", str(st["s"]), str(st["gap"]), st["bin"], str(len(st["joint"])), str(len(st["same"])), f"{st['a']:.2f}" if len(st["joint"]) else "undefined",
                "same root" if st["s"] else "different root"]
        for x, v in zip(xs, vals):
            ax.text(x, y, v, fontsize=5.7, va="center", color=(style.SAME if (v == "same root") else style.INK))
        if r % 2 == 0:
            ax.add_patch(Rectangle((0.01, y - 0.05), 0.98, 0.1, fc="#F6F6F6", ec="none", zorder=0))
    ax.text(0.02, -0.04, "Regression (Eq. 2): $a_{ij}$ on $s_{ij}$, release-gap bins (reference: 12 or more months), accuracy sum and absolute difference; one row per pair, so pairs sharing a model are dependent and inference is clustered.", fontsize=5.5, va="bottom")
    style.panel(ax, "c", x=-0.002, y=1.06)
    return fig


def main():
    fig = draw()
    save4(fig, FIG_ID, "analysis/figures/redesign/rd_h_definition.py", [], toy_key=KEY, toy_models=MODELS)


if __name__ == "__main__":
    main()
