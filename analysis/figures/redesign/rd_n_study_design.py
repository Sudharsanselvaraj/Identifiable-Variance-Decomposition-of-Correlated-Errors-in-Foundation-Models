"""Pilot-style redesign of Fig. 1 (reconstruction; the original generator is not in the repository).

(a) quantitative sample flow (ribbon widths proportional to model counts, read from model_flow.csv / sample_exclusions.csv): leaderboard -> eligible -> frozen
    -> validated for the primary and expanded rules, with logged exclusions;
(b) analysis timeline on 9 October 2026 built from git commit times: when each plan item, amendment and result file was committed relative to the first pair
    outcome (shaded: before any pair outcome), with the analyses added afterwards;
(c) pair structure of the primary sample by release-gap bin (same-root vs different-root pairs, log scale) and the predictors/outcome summary;
(d) model and uncertainty ladder: the primary estimate and the interval methods in the order they were added (status-coded).
Run: python -m analysis.figures.redesign.rd_n_study_design
"""
from __future__ import annotations

import datetime as dt
import subprocess

import numpy as np
import pandas as pd
from matplotlib.patches import Polygon, Rectangle

from .. import data, style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_N_study_design"
NAVY, TEAL, ORANGE, POST = style.PRE, style.EXPL, "#E69F00", style.POST
COMMITS = [("plan", "898c223", "Plan: Eq. 2, SEs, sample rules"), ("amend2", "6ef5daa", "Amendment 2: cap 40"),
           ("amend3", "e233fc5", "Amendment 3: S1, S2"), ("results", "679c5b7", "12 analyses (first outcomes)"),
           ("audit", "a008920", "Jackknife, root SEs, WLS"), ("post1", "639d885", "Item-difficulty nulls"), ("post2", "bf1f047", "Root release, bootstrap")]


def t_of(h):
    out = subprocess.run(["git", "-C", str(style.ROOT), "log", "-1", "--format=%aI", h], capture_output=True, text=True, check=True).stdout.strip()
    return dt.datetime.fromisoformat(out)


def ribbon(ax, x0, x1, y0a, y0b, y1a, y1b, color, alpha=0.45):
    xs = np.linspace(x0, x1, 30); s = (1 - np.cos(np.pi * (xs - x0) / (x1 - x0))) / 2
    top = y0a + (y1a - y0a) * s; bot = y0b + (y1b - y0b) * s
    ax.add_patch(Polygon(np.c_[np.r_[xs, xs[::-1]], np.r_[top, bot[::-1]]], fc=color, ec="none", alpha=alpha))


def draw():
    style.apply()
    flow = data.csv("exp04_final/model_flow.csv"); ex = data.csv("exp04_final/sample_exclusions.csv").set_index("category")
    N = lambda r, c: float(flow.loc[r, c])
    dp = data.pairs("primary"); de = data.pairs("expanded")
    X, y = dp["X"], dp["y"]; nm = dp["names"]
    fig = plt.figure(figsize=(6.9, 7.6))
    G = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.1, 0.75], width_ratios=[1.35, 1.0], hspace=0.38, wspace=0.28, left=0.06, right=0.975, top=0.965, bottom=0.045)
    # (a) flow ribbons
    ax = fig.add_subplot(G[0, :]); ax.set_xlim(0, 10); ax.set_ylim(0, 1.12); ax.axis("off")
    stages = [(0.7, "Leaderboard v1\n(de-duplicated)"), (3.6, "Eligible\n(lineage rules, dated)"), (6.3, "Frozen sample\n(cap 40 per root, SHA-256)"), (9.0, "Validated\n(analysed)")]
    scale = 0.80 / 6896.0
    def col(ymid, n, x, color):
        h = max(n * scale, 0.004); ax.add_patch(Rectangle((x - 0.13, ymid - h / 2), 0.26, h, fc=color, ec="none")); return ymid - h / 2, ymid + h / 2
    top = 0.97; bar_lo = top - 6896 * scale
    ax.add_patch(Rectangle((0.57, bar_lo), 0.26, 0.80, fc="#C9C9C9", ec="none"))
    ax.text(0.7, top + 0.02, "6,896 models", ha="center", fontsize=5, color="#444")
    yp, ye = 0.78, 0.40
    src = {"primary": (top - int(N(1, "primary")) * scale, top), "expanded": (top - (int(N(1, "primary")) + int(N(2, "expanded"))) * scale, top - int(N(1, "primary")) * scale)}
    cfg = (("primary", NAVY, yp, [1, 3, 4]), ("expanded", TEAL, ye, [2, 3, 4]))
    for nm_, color, ymid, rows in cfg:
        s0, s1 = src[nm_]; ax.add_patch(Rectangle((0.57, s0), 0.26, s1 - s0, fc=color, ec="none"))
        prev = None
        for r, x in zip(rows, [3.6, 6.3, 9.0]):
            n = N(r, nm_); lo, hi = col(ymid, n, x, color)
            ax.text(x, hi + 0.02, f"{int(n):,}", ha="center", fontsize=5.4, color=color, fontweight="bold")
            if prev is None: ribbon(ax, 0.83, x - 0.13, s0, s1, lo, hi, color, alpha=0.30)
            else: ribbon(ax, prev[0] + 0.13, x - 0.13, prev[1], prev[2], lo, hi, color)
            prev = (x, lo, hi)
        nroot = int((dp if nm_ == "primary" else de)["rid"].max() + 1)
        ax.text(9.35, ymid, f"{nm_}\n{int(N(4, nm_)):,} models,\n{nroot} roots", fontsize=5, va="center", color=color)
        ax.text(7.65, ymid - 0.13, f"lost after freezing: no complete run {int(ex.loc['no_complete_run', nm_])},\nrepo missing {int(ex.loc['repo_missing', nm_])}, schema error {int(ex.loc['schema_error', nm_])}", fontsize=4.2, color=color, ha="center", va="top")
    ax.text(0.7, 0.02, "two sampling rules applied to one leaderboard", fontsize=4.4, color="#444", ha="left")
    ax.text(3.6, 0.02, f"strict subset (root verified pretrained): {int(N(5,'primary'))} primary, {int(N(5,'expanded'))} expanded", fontsize=4.4, color="#444")
    ax.text(2.1, 1.07, "lineage resolution,\nmerges and undated\nmodels excluded", fontsize=4.3, color="#666", ha="center", va="top")
    ax.text(4.95, 1.07, "frozen before any\nprediction download", fontsize=4.3, color="#666", ha="center", va="top")
    ax.text(7.65, 1.07, "item-level validation:\nfailures logged,\nnot replaced", fontsize=4.3, color="#666", ha="center", va="top")
    fig.text(0.06, 0.965, "a", fontsize=9, fontweight="bold")
    # (b) timeline
    ax = fig.add_subplot(G[1, 0])
    ts = [(k, t_of(h), lab) for k, h, lab in COMMITS]
    t0 = ts[0][1].replace(hour=11, minute=0); tt = lambda t: (t - t0).total_seconds() / 3600
    first_out = tt(ts[3][1])
    ax.axvspan(0, first_out, color="#EEF2F8", zorder=0); ax.axvspan(first_out, 14, color="#FBF0E0", zorder=0)
    ax.text(first_out / 2, 6.55, "before any pair outcome", ha="center", fontsize=5, color=NAVY); ax.text((first_out + 14) / 2, 6.55, "after the first results", ha="center", fontsize=5, color="#B07A12")
    for k, (key, t, lab) in enumerate(ts):
        x = tt(t); c = NAVY if x <= first_out and key != "results" else (ORANGE if key in ("results", "audit") else POST)
        ax.plot([x, x], [k, 0], color=c, lw=0.5, ls=":"); ax.plot(x, k, "o", color=c, ms=5, zorder=3)
        ax.text(x + 0.12, k, f"{lab}  ({t.strftime('%H:%M')})", fontsize=4.6, va="center")
    ax.set_ylim(6.9, -0.6); ax.set_xlim(0, 14); ax.set_yticks([])
    ax.set_xlabel("hours after 11:00, 9 Oct 2026 (git commit times; not an external registration)", fontsize=4.6)
    ax.set_title("Analysis timeline", loc="left", fontsize=5.8, pad=3); style.panel(ax, "b", x=-0.03, y=1.07)
    # (c) pair structure
    ax = fig.add_subplot(G[1, 1])
    gb = np.full(len(y), 4)
    for k, n in enumerate(["gap0", "gap1_2", "gap3_5", "gap6_11"]): gb[X[:, nm.index(n)] == 1] = k
    same = X[:, nm.index("same_root")] == 1
    dpair = [int(((gb == k) & ~same).sum()) for k in range(5)]; spair = [int(((gb == k) & same).sum()) for k in range(5)]
    xx = np.arange(5); ax.bar(xx - 0.2, dpair, 0.38, color=style.DIFF); ax.bar(xx + 0.2, np.maximum(spair, 0.8), 0.38, color=style.SAME); ax.set_yscale("log"); ax.set_ylim(0.5, 3e6)
    for k in range(5):
        ax.text(k - 0.2, dpair[k] * 1.3, f"{dpair[k]:,}", fontsize=3.8, ha="center", color=style.DIFF, rotation=90, va="bottom"); ax.text(k + 0.2, max(spair[k], 0.8) * 1.3, f"{spair[k]:,}", fontsize=3.8, ha="center", color=style.SAME, rotation=90, va="bottom")
    ax.set_xticks(xx); ax.set_xticklabels(["0", "1-2", "3-5", "6-11", ">=12"], fontsize=5); ax.set_xlabel("release-gap bin (months)", fontsize=5.4); ax.set_ylabel("pairs (log)", fontsize=5.4)
    ax.set_title(f"Primary pairs: {len(y):,} (same root {int(same.sum()):,})", loc="left", fontsize=5.6, pad=3); style.panel(ax, "c", x=-0.22, y=1.07)
    # (d) ladder
    ax = fig.add_subplot(G[2, :]); ax.set_xlim(0, 10); ax.set_ylim(0, 1); ax.axis("off")
    inf = data.csv("exp04_final/inference_audit.csv"); est = float(inf[(inf.population == "primary") & (inf.term == "same_root")].estimate.iloc[0]) * 100
    steps = [("Primary model\nEq. 2 (OLS on pairs)", f"shared-root coefficient\n{est:.1f} points", NAVY, "-", "#EEF2F8"),
             ("Model-level dyadic SEs\n(pre-specified)", "pairs sharing a model\nare dependent", NAVY, "-", "#EEF2F8"),
             ("Root-level dyadic SEs,\njackknife over roots", "added with the main\nresults (exploratory)", ORANGE, "--", "#FFF6E5"),
             ("Root bootstrap,\npermutation, t reference", "post hoc: few informative\nroots (effective clusters 2.1)", POST, ":", "#F8EAF2"),
             ("Sensitivity sets", "specifications, leave-roots-out,\nestimands (post hoc)", POST, ":", "#F8EAF2")]
    w = 1.78
    for k, (t, s, c, ls, fc) in enumerate(steps):
        x = 0.1 + k * 1.96
        ax.add_patch(Rectangle((x, 0.28), w, 0.58, fc=fc, ec=c, ls=ls, lw=0.9)); ax.text(x + w / 2, 0.68, t, ha="center", va="center", fontsize=4.9, fontweight="bold"); ax.text(x + w / 2, 0.42, s, ha="center", va="center", fontsize=4.5)
        if k < 4: ax.annotate("", xy=(x + 1.96, 0.57), xytext=(x + w, 0.57), arrowprops=dict(arrowstyle="-|>", lw=0.7, color="#666"))
    ax.text(0.1, 0.12, "solid navy: fixed before any pair outcome; dashed orange: run with the main results, not in the plan; dotted purple: post hoc. Amendment 3 (S1, S2) was motivated by per-model accuracies seen while downloading.", fontsize=4.4, color="#555")
    ax.text(0.1, 0.96, "Estimation and uncertainty, in the order the methods were added", fontsize=5.8, va="top"); style.panel(ax, "d", x=0.0, y=1.0)
    return fig


def main():
    fig = draw()
    save5(fig, FIG_ID, "analysis/figures/redesign/rd_n_study_design.py", [data.RES / "exp04_final/model_flow.csv", data.RES / "exp04_final/sample_exclusions.csv", data.RES / "exp04_final/inference_audit.csv"], note="reconstruction")


if __name__ == "__main__":
    main()
