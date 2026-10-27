"""Pilot-style redesign of Fig. 4: how pairs, predictors and the outcome are built. HYPOTHETICAL toy data (7 rows, ten
items, six models, three roots): no empirical result. Every number in the figure is computed from the toy answers below.

(a) lineage-and-time schematic; (b) item-by-model answer grid (wrong cells filled; key on top);
(c) pairwise outcome matrix a_ij = same wrong option / jointly wrong items, with root and month annotation tracks and same-root cells outlined;
(d) the regression design rows: one row per pair with s_ij, release-gap bin, accuracy sum, absolute accuracy difference and the outcome.
Run: python -m analysis.figures.redesign.rd_p_definition
"""
from __future__ import annotations

from itertools import combinations

import numpy as np
from matplotlib.patches import Rectangle

from .. import style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_P_definition"
KEY = "BADCABCDAB"
MODELS = {"A1": "BCBCDACADD", "A2": "BCBADACBAD", "A3": "ACBCDACDAB", "B1": "CDBCCACDBB", "B2": "CDBCCACDAA", "C1": "BADDACBDCB"}
ROOT = {"A1": "A", "A2": "A", "A3": "A", "B1": "B", "B2": "B", "C1": "C"}
MONTH = {"A1": 4, "A2": 6, "A3": 10, "B1": 6, "B2": 10, "C1": 18}
OKABE = {"A": "#D55E00", "B": "#0072B2", "C": "#009E73", "D": "#CC79A7"}
RCOL = {"A": "#D55E00", "B": "#0072B2", "C": "#009E73"}
BINS = [(0, 0, "0"), (1, 2, "1-2"), (3, 5, "3-5"), (6, 11, "6-11"), (12, 99, ">=12")]


def acc(m): return sum(a == k for a, k in zip(MODELS[m], KEY)) / len(KEY)


def pair_stats(m1, m2):
    a, b = MODELS[m1], MODELS[m2]
    joint = [k for k in range(len(KEY)) if a[k] != KEY[k] and b[k] != KEY[k]]
    same = [k for k in joint if a[k] == b[k]]
    gap = abs(MONTH[m1] - MONTH[m2])
    return dict(joint=joint, same=same, a=len(same) / len(joint) if joint else np.nan, s=int(ROOT[m1] == ROOT[m2]), gap=gap,
                bin=next(i for i, (lo, hi, _) in enumerate(BINS) if lo <= gap <= hi), asum=acc(m1) + acc(m2), adiff=abs(acc(m1) - acc(m2)))


def draw():
    style.apply()
    names = list(MODELS); n = len(KEY)
    fig = plt.figure(figsize=(6.9, 6.7))
    G = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.25], width_ratios=[1.0, 1.1], hspace=0.28, wspace=0.12, left=0.03, right=0.985, top=0.95, bottom=0.03)
    fig.text(0.03, 0.985, "Hypothetical example: invented models and answers, not data from the study", fontsize=5.6, color=style.SAME, va="top")
    # (a)
    ax = fig.add_subplot(G[0, 0]); ax.set_xlim(-1, 19.5); ax.set_ylim(-0.7, 3.9); ax.axis("off")
    ys = {"A": 2.8, "B": 1.6, "C": 0.4}
    for r, y in ys.items():
        ax.plot([0, 19], [y, y], color="#E3E3E3", lw=0.8, zorder=0); ax.text(-0.9, y, f"root {r}", fontsize=5.8, color=RCOL[r], fontweight="bold", va="center")
    for m in names:
        r = ROOT[m]; ax.plot(MONTH[m], ys[r], "o", color=RCOL[r], ms=6, mec="white", zorder=3); ax.text(MONTH[m], ys[r] + 0.18, f"{m} ({acc(m):.1f})", fontsize=4.6, ha="center", va="bottom")
    ax.plot([3, 3], [ys["A"], ys["A"]], alpha=0)
    st = pair_stats("A1", "A3"); ax.annotate("", xy=(MONTH["A3"], 3.45), xytext=(MONTH["A1"], 3.45), arrowprops=dict(arrowstyle="<->", color=style.INK, lw=0.7))
    ax.text(7, 3.52, f"A1-A3: $s_{{ij}}$={st['s']}, gap {st['gap']} mo.", ha="center", fontsize=4.9)
    st = pair_stats("A3", "B2"); ax.plot([MONTH["A3"]] * 2, [ys["B"] + 0.3, ys["A"]], color=style.GREY, lw=0.7, ls=":")
    ax.text(MONTH["A3"] + 0.4, 2.1, f"A3-B2: $s_{{ij}}$={st['s']}, gap {st['gap']} mo.", fontsize=4.9, color=style.GREY)
    st = pair_stats("A1", "C1"); ax.annotate("", xy=(MONTH["C1"], 0.0), xytext=(MONTH["A1"], 0.0), arrowprops=dict(arrowstyle="<->", color=style.GREY, lw=0.7))
    ax.text(11, -0.1, f"A1-C1: $s_{{ij}}$={st['s']}, gap {st['gap']} mo. (bin >= 12)", ha="center", va="top", fontsize=4.9, color=style.GREY)
    ax.set_title("Lineage root and release month", loc="left", fontsize=5.8, pad=1); style.panel(ax, "a", x=-0.02, y=1.08)
    # (b)
    ax = fig.add_subplot(G[0, 1]); ax.set_xlim(-1.4, n); ax.set_ylim(-0.7, 7.2); ax.axis("off")
    rows = ["key"] + names; yp = {r: 6.2 - 0.9 * k - (0.3 if k else 0) for k, r in enumerate(rows)}
    for k in range(n): ax.text(k, 6.95, f"Q{k+1}", ha="center", fontsize=4.8, color=style.GREY)
    for r in rows:
        ax.text(-0.65, yp[r], r, ha="right", va="center", fontsize=5.8, fontweight="bold", color=RCOL.get(ROOT.get(r, ""), style.INK))
        seq = KEY if r == "key" else MODELS[r]
        for k, ch in enumerate(seq):
            wrong = r != "key" and ch != KEY[k]
            ax.add_patch(Rectangle((k - 0.42, yp[r] - 0.36), 0.84, 0.72, fc=OKABE[ch] if (wrong or r == "key") else "#EFEFEF", ec="none", alpha=0.85 if wrong else (1 if r == "key" else 1)))
            ax.text(k, yp[r], ch, ha="center", va="center", fontsize=5.6, color="white" if (wrong or r == "key") else style.GREY, fontweight="bold")
    ax.text(-1.3, -0.5, "coloured = wrong option (key on top); grey = correct. A pair is scored only on items where both models are wrong.", fontsize=4.6, color=style.INK)
    ax.set_title("Item-by-model answers", loc="left", fontsize=5.8, pad=1); style.panel(ax, "b", x=-0.02, y=1.08)
    # (c)
    sub = G[1, 0].subgridspec(2, 2, height_ratios=[0.07, 1], width_ratios=[0.07, 1], hspace=0.03, wspace=0.03)
    ac = fig.add_subplot(sub[1, 1]); ar = fig.add_subplot(sub[0, 1]); al = fig.add_subplot(sub[1, 0])
    order = sorted(names, key=lambda m: (ROOT[m], MONTH[m]))
    A = np.full((6, 6), np.nan)
    for i, m1 in enumerate(order):
        for j, m2 in enumerate(order):
            if i > j: A[i, j] = pair_stats(m1, m2)["a"]
    im = ac.imshow(A, cmap="YlOrRd", vmin=0, vmax=1, aspect="auto")
    for i, m1 in enumerate(order):
        for j, m2 in enumerate(order):
            if i > j:
                st = pair_stats(m1, m2); ac.text(j, i, f"{len(st['same'])}/{len(st['joint'])}\n{st['a']:.2f}", ha="center", va="center", fontsize=4.6, color="white" if st["a"] > 0.7 else "black")
                if st["s"]: ac.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fc="none", ec=style.INK, lw=1.3))
    ac.set_xticks(range(6)); ac.set_xticklabels([f"{m}\n{MONTH[m]}" for m in order], fontsize=4.6); ac.set_yticks([])
    ac.xaxis.tick_bottom(); ac.set_xticks(np.arange(-.5, 6), minor=True); ac.set_yticks(np.arange(-.5, 6), minor=True); ac.grid(which="minor", color="white", lw=0.8); ac.tick_params(which="minor", length=0)
    for s in ac.spines.values(): s.set_visible(False)
    ar.imshow([[list(map(float, plt.matplotlib.colors.to_rgb(RCOL[ROOT[m]]))) for m in order]], aspect="auto"); ar.axis("off")
    al.imshow([[list(map(float, plt.matplotlib.colors.to_rgb(RCOL[ROOT[m]])))] for m in order], aspect="auto"); al.axis("off")
    for i, m in enumerate(order): al.text(0, i, m, ha="center", va="center", fontsize=5, color="white", fontweight="bold")
    ac.set_title("", fontsize=1); ar.set_title("Outcome $a_{ij}$ (cell: same wrong / jointly wrong, ratio); outlined = same root;\nbars and labels: root colour and release month", loc="left", fontsize=4.6, pad=2)
    style.panel(ar, "c", x=-0.12, y=4.6)
    # (d)
    ax = fig.add_subplot(G[1, 1]); ax.axis("off")
    prs = list(combinations(order, 2)); R = len(prs)
    cols = ["same\nroot", "gap\n0", "1-2", "3-5", "6-11", ">=12", "acc.\nsum", "|acc.\ndiff|", "$a_{ij}$"]
    ax.set_xlim(-2.6, len(cols) + 0.3); ax.set_ylim(R + 1.2, -2.4)
    for c, h in enumerate(cols): ax.text(c + 0.5, -0.8, h, ha="center", va="center", fontsize=4.6, fontweight="bold")
    ax.text(0.0, -1.9, "predictors:", fontsize=4.4, color=style.GREY); ax.text(1.0, -1.9, "release-gap bin (months)", fontsize=4.4, color=style.GREY); ax.text(8.5, -1.9, "outcome", fontsize=4.4, color=style.SAME, ha="center")
    for r, (m1, m2) in enumerate(prs):
        st = pair_stats(m1, m2); ax.text(-0.1, r + 0.5, f"{m1}-{m2}", ha="right", va="center", fontsize=4.6)
        vals = [st["s"]] + [int(st["bin"] == b) for b in range(5)]
        for c, v in enumerate(vals): ax.add_patch(Rectangle((c + 0.04, r + 0.04), 0.92, 0.92, fc=(style.SAME if c == 0 else style.DIFF) if v else "#F1F1F1", ec="none", alpha=0.9)); ax.text(c + 0.5, r + 0.5, str(v), ha="center", va="center", fontsize=4.4, color="white" if v else style.GREY)
        for c, v in ((6, st["asum"]), (7, st["adiff"])): ax.add_patch(Rectangle((c + 0.04, r + 0.04), 0.92, 0.92, fc=plt.cm.Greens(0.15 + 0.5 * v / 2 if c == 6 else 0.15 + 0.5 * v), ec="none")); ax.text(c + 0.5, r + 0.5, f"{v:.1f}", ha="center", va="center", fontsize=4.4)
        ax.add_patch(Rectangle((8.04, r + 0.04), 0.92, 0.92, fc=plt.cm.YlOrRd(st["a"] if not np.isnan(st["a"]) else 0), ec="none")); ax.text(8.5, r + 0.5, "NA" if np.isnan(st["a"]) else f"{st['a']:.2f}", ha="center", va="center", fontsize=4.4, color="white" if (not np.isnan(st["a"]) and st["a"] > 0.7) else "black")
    ax.text(-2.5, R + 0.45, "Eq. 2: $a_{ij}$ regressed on seven predictor columns (the >= 12 bin is the reference); one row per pair, so rows that share a model\nare dependent and the study clusters on models and roots.", fontsize=4.4, va="top", color=style.INK)
    ax.set_title("Regression rows (15 pairs of the toy example)", loc="left", fontsize=5.8, pad=1); style.panel(ax, "d", x=-0.02, y=1.08)
    return fig


def main():
    save5(draw(), FIG_ID, "analysis/figures/redesign/rd_p_definition.py", [], note="hypothetical", toy_key=KEY, toy_models=MODELS)


if __name__ == "__main__":
    main()
