"""Round-6 Fig. 1 (reference style): research design and identification framework. Reconstruction from committed files.

Same content and inputs as rd_n_study_design.py (model_flow.csv, sample_exclusions.csv, inference_audit.csv, git commit times, pair data):
(a) Sankey flow drawn to scale (box and ribbon heights proportional to model counts) for each sampling rule, with every logged loss
    peeling off to a labelled sink; (b) commit-time chart of the analysis plan, amendments and later analyses; (c) primary pairs by
    release-gap bin and relation (log scale); (d) estimation and uncertainty methods in the order they were added, coloured by status.
Run: python -m analysis.figures.redesign.rd6_study_design
"""
from __future__ import annotations

import numpy as np
from matplotlib.patches import Polygon, Rectangle

from .. import data
from . import common6 as C
from .common6 import plt
from .rd_n_study_design import COMMITS, t_of

FIG_ID = "R6_study_design"


def ribbon(ax, x0, x1, a0, b0, a1, b1, colour, alpha=0.38):
    xs = np.linspace(x0, x1, 40); s = (1 - np.cos(np.pi * (xs - x0) / (x1 - x0))) / 2
    top = a0 + (a1 - a0) * s; bot = b0 + (b1 - b0) * s
    ax.add_patch(Polygon(np.c_[np.r_[xs, xs[::-1]], np.r_[top, bot[::-1]]], fc=colour, ec="none", alpha=alpha, zorder=1))


def flow_row(ax, y_top, counts, losses, colour, rule, nroot, k):
    """One sampling rule: leaderboard bar -> eligible -> frozen -> validated, losses to sinks below the stream."""
    xs = [0.35, 3.05, 5.75, 8.45]; w = 0.42
    n0 = counts[0]
    # leaderboard bar: eligible part on top, the rest grey
    ax.add_patch(Rectangle((xs[0], y_top - n0 * k), w, n0 * k, fc="#C8C8C8", ec=C.INK, lw=0.6, zorder=2))
    ax.add_patch(Rectangle((xs[0], y_top - counts[1] * k), w, counts[1] * k, fc=colour, ec=C.INK, lw=0.6, zorder=3))
    ax.text(xs[0] + w + 0.08, y_top - (n0 * k + counts[1] * k) / 2, f"not eligible: {n0 - counts[1]:,}\n({100 * (n0 - counts[1]) / n0:.1f}%; lineage rules,\nmerges, undated models)",
            ha="left", va="center", fontsize=5.0, color="#555555", zorder=4)
    ax.text(xs[0] + w + 0.06, y_top - counts[1] * k / 2, f"{counts[1]:,} ({100 * counts[1] / n0:.1f}%)", fontsize=5.2, va="center",
            color=colour, fontweight="bold")
    for s in range(1, 4):
        ax.add_patch(Rectangle((xs[s], y_top - counts[s] * k), w, counts[s] * k, fc=colour, ec=C.INK, lw=0.6, zorder=3))
        ax.text(xs[s] + w / 2, y_top + 0.035, f"{counts[s]:,}", ha="center", va="bottom", fontsize=6.4, fontweight="bold", color=colour)
    # main stream and losses
    for s in range(1, 4):
        a = xs[s - 1] + w; b = xs[s]
        n_in = counts[s - 1] if s > 1 else counts[1]
        ribbon(ax, a, b, y_top, y_top - counts[s] * k, y_top, y_top - counts[s] * k, colour)
        if s > 1:
            lost = n_in - counts[s]
            sink_y = y_top - counts[s - 1] * k - 0.16
            xm = (a + b) / 2 + 0.25
            ribbon(ax, a, xm, y_top - counts[s] * k, y_top - n_in * k, sink_y + lost * k, sink_y, "#9A9A9A", alpha=0.55)
            ax.add_patch(Rectangle((xm, sink_y), 0.07, max(lost * k, 0.004), fc="#6E6E6E", ec="none", zorder=3))
            ax.text(xm + 0.12, sink_y + lost * k / 2, losses[s - 2], fontsize=4.8, va="center", color="#444444")
    ax.text(xs[3] + w + 0.12, y_top - counts[3] * k / 2, f"{rule}\n{counts[3]:,} models\n{nroot} roots", fontsize=5.6, va="center",
            fontweight="bold", color=colour)


def draw():
    C.apply()
    flow = data.csv("exp04_final/model_flow.csv"); ex = data.csv("exp04_final/sample_exclusions.csv").set_index("category")
    N = lambda r, c: int(flow.loc[r, c])
    dp = data.pairs("primary"); de = data.pairs("expanded")
    X, y, nm = dp["X"], dp["y"], dp["names"]
    fig = plt.figure(figsize=(7.16, 7.35))
    G = fig.add_gridspec(3, 2, height_ratios=[1.18, 1.0, 0.56], width_ratios=[1.3, 1.0], hspace=0.33, wspace=0.26,
                         left=0.075, right=0.985, top=0.955, bottom=0.03)
    # (a) Sankey
    ax = fig.add_subplot(G[0, :]); ax.set_xlim(-0.45, 10.6); ax.set_ylim(-0.05, 2.5); ax.axis("off")
    k = 0.80 / 6896
    for y_top, rule, col, rows, d_ in ((2.06, "primary", C.BLUE, [0, 1, 3, 4], dp), (0.98, "expanded", C.GREEN, [0, 2, 3, 4], de)):
        counts = [N(r, rule) for r in rows]
        cap = counts[1] - counts[2]
        losses = [f"cap 40 per root: -{cap:,}",
                  f"failed validation: -{counts[2] - counts[3]}\n(no complete run {int(ex.loc['no_complete_run', rule])}, "
                  f"repo missing {int(ex.loc['repo_missing', rule])},\nschema error {int(ex.loc['schema_error', rule])}; not replaced)"]
        flow_row(ax, y_top, counts, losses, col, rule, int(d_["rid"].max() + 1), k)
    for x, lab in ((0.75, "Leaderboard v1\n(6,896 models, de-duplicated)"), (3.26, "Eligible\n(lineage rules, dated)"),
                   (5.96, "Frozen sample\n(SHA-256, before download)"), (8.66, "Validated\n(item-level check)")):
        ax.text(x, 2.5, lab, ha="center", va="top", fontsize=5.8, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc="#F2F2F2", ec="#B5B5B5", lw=0.5))
    ax.text(0.35, -0.04, f"Both rules start from the same leaderboard; heights are drawn to one scale. Strict subset (root verified pretrained): "
            f"{N(5, 'primary')} primary, {N(5, 'expanded')} expanded.", fontsize=5.2, color="#444444", va="bottom")
    fig.text(0.004, 0.958, "a", fontsize=10.5, fontweight="bold", va="top", ha="left")
    # (b) commit-time chart
    ax = fig.add_subplot(G[1, 0])
    ts = [(key, t_of(h), lab) for key, h, lab in COMMITS]
    t0 = ts[0][1].replace(hour=11, minute=0); tt = lambda t: (t - t0).total_seconds() / 3600
    first = tt(ts[3][1])
    ax.axvspan(0, first, color="#E3EEF9", zorder=0); ax.axvspan(first, 13.2, color="#FCEBD9", zorder=0)
    for k_, (key, t, lab) in enumerate(ts):
        x = tt(t)
        c = C.PRE if (x <= first and key != "results") else (C.EXPL if key in ("results", "audit") else C.POST)
        ax.barh(k_, x, height=0.62, color=c, alpha=0.85, ec=C.INK, lw=0.5, zorder=3)
        ax.scatter(x, k_, s=34, color="white", ec=c, lw=1.4, zorder=4)
        if x > 5.5:
            ax.text(x - 0.3, k_, f"{lab}  ({t.strftime('%H:%M')})", fontsize=5.1, va="center", ha="right", color="white", fontweight="bold", zorder=5)
        else:
            ax.text(x + 0.25, k_, f"{lab}  ({t.strftime('%H:%M')})", fontsize=5.1, va="center", zorder=5)
    ax.set_ylim(len(ts) - 0.4, -1.15); ax.set_xlim(0, 13.2); ax.set_yticks(range(len(ts))); ax.set_yticklabels([f"#{n + 1}" for n in range(len(ts))], fontsize=5.6)
    ax.text(first / 2, -0.78, "before any pair outcome", ha="center", fontsize=5.6, color=C.PRE, fontweight="bold")
    ax.text((first + 13.2) / 2, -0.78, "after the first results", ha="center", fontsize=5.6, color="#B5651D", fontweight="bold")
    ax.set_xlabel("hours after 11:00 on 9 Oct 2026 (git commit times)")
    ax.legend(handles=[Rectangle((0, 0), 1, 1, fc=c, ec=C.INK, lw=0.5, label=l) for c, l in
                       ((C.PRE, "fixed before outcomes"), (C.EXPL, "with main results"), (C.POST, "post hoc"))],
              loc="upper right", bbox_to_anchor=(1.0, 0.86), fontsize=5.2)
    C.head(ax, "b", "Analysis timeline (repository commits, not a registration)", x=-0.06)
    # (c) pairs by bin
    ax = fig.add_subplot(G[1, 1])
    gb = np.full(len(y), 4)
    for k_, n in enumerate(["gap0", "gap1_2", "gap3_5", "gap6_11"]): gb[X[:, nm.index(n)] == 1] = k_
    same = X[:, nm.index("same_root")] == 1
    dpair = [int(((gb == k_) & ~same).sum()) for k_ in range(5)]; spair = [int(((gb == k_) & same).sum()) for k_ in range(5)]
    xx = np.arange(5)
    ax.bar(xx - 0.2, dpair, 0.4, color=C.DIFF, ec=C.INK, lw=0.5, label=f"different root ({sum(dpair):,})", zorder=3)
    ax.bar(xx + 0.2, np.maximum(spair, 0.8), 0.4, color=C.SAME, ec=C.INK, lw=0.5, label=f"same root ({sum(spair):,})", zorder=3)
    ax.set_yscale("log"); ax.set_ylim(0.5, 4e6)
    for k_ in range(5):
        ax.text(k_ - 0.2, dpair[k_] * 1.35, f"{dpair[k_]:,}", fontsize=4.7, ha="center", rotation=90, va="bottom", color=C.DIFF, fontweight="bold")
        ax.text(k_ + 0.2, max(spair[k_], 0.8) * 1.35, f"{spair[k_]:,}", fontsize=4.7, ha="center", rotation=90, va="bottom", color=C.SAME, fontweight="bold")
    ax.set_xticks(xx); ax.set_xticklabels(["0", "1-2", "3-5", "6-11", ">=12"]); ax.set_xlabel("release-gap bin (months)"); ax.set_ylabel("pairs (log scale)")
    ax.legend(loc="upper right", fontsize=5.4)
    C.head(ax, "c", f"Primary pairs: {len(y):,}", x=-0.14)
    # (d) estimation ladder
    ax = fig.add_subplot(G[2, :]); ax.set_xlim(0, 10); ax.set_ylim(0, 1); ax.axis("off")
    inf = data.csv("exp04_final/inference_audit.csv")
    est = float(inf[(inf.population == "primary") & (inf.term == "same_root")].estimate.iloc[0]) * 100
    steps = [("Primary model", f"Eq. 2, OLS on pairs\nshared-root coefficient {est:.1f} points", C.PRE, False),
             ("Model-level dyadic SEs", "pre-specified\npairs sharing a model are dependent", C.PRE, False),
             ("Root-level dyadic SEs\n+ jackknife over roots", "run with the main results\n(exploratory)", C.EXPL, True),
             ("Root bootstrap, permutation,\nt reference", "post hoc: few informative roots\n(effective clusters 2.1)", C.POST, True),
             ("Sensitivity sets", "specifications, leave-roots-out,\nestimands (post hoc)", C.POST, True)]
    w = 1.74
    for k_, (t, s, c, dash) in enumerate(steps):
        x = 0.08 + k_ * 1.99
        C.node(ax, x, 0.16, w, 0.66, t, s, c, dashed=dash, fs=5.4, sfs=4.8)
        if k_ < 4:
            ax.annotate("", xy=(x + 1.99 - 0.02, 0.49), xytext=(x + w + 0.03, 0.49), arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.35", lw=1.3, color="#555555"))
    ax.text(0.0, 0.99, "d", fontsize=10.5, fontweight="bold", va="top")
    ax.text(5.0, 0.99, "Estimation and uncertainty, in the order the methods were added", fontsize=7.2, fontweight="bold", va="top", ha="center")
    ax.text(5.0, 0.02, "solid border: fixed before any pair outcome;  dashed border: added after (orange: with the main results; purple: post hoc). "
            "Amendment 3 (S1, S2) was motivated by per-model accuracies seen while downloading.", fontsize=5.0, color="#444444", ha="center")
    return fig


def main():
    save6_inputs = [data.RES / "exp04_final/model_flow.csv", data.RES / "exp04_final/sample_exclusions.csv", data.RES / "exp04_final/inference_audit.csv"]
    C.save6(draw(), FIG_ID, "analysis/figures/redesign/rd6_study_design.py", save6_inputs, note="reconstruction; same content as RD_N")


if __name__ == "__main__":
    main()
