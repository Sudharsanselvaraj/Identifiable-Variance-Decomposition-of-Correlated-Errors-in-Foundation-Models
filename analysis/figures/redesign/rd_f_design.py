"""Redesign of Fig. 1: research design and identification framework (reconstruction; the original generator is not in the repository).

Every count is read from committed files (results/exp04_final/model_flow.csv, sample_exclusions.csv, inference_audit.csv via the
pair loader) and every time stamp from `git log` of the named commits. Nothing is typed in except labels.
Run: python -m analysis.figures.redesign.rd_f_design
"""
from __future__ import annotations

import subprocess

import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

from .. import data, style
from ..style import COL2, plt
from .common4 import OUT4, save4

FIG_ID = "RD_F_study_design"
NAVY, TEAL, ORANGE, GREY = style.PRE, style.EXPL, "#E69F00", style.GREY
COMMITS = {"plan": "898c223", "amend2": "6ef5daa", "amend3": "e233fc5", "results": "679c5b7", "audit": "a008920", "post1": "639d885", "post2": "bf1f047"}


def commit_time(h):
    return subprocess.run(["git", "-C", str(style.ROOT), "log", "-1", "--format=%ad", "--date=format:%d %b %H:%M", h], capture_output=True, text=True, check=True).stdout.strip()


def box(ax, x, y, w, h, text, fc="white", ec=NAVY, ls="-", lw=0.8, fs=5.8, bold=False, tc=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.012", fc=fc, ec=ec, ls=ls, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", color=tc or style.INK, linespacing=1.15)


def arrow(ax, p, q, color=GREY, ls="-", lw=0.8, rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=6, color=color, lw=lw, ls=ls, connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def group(ax, x, y, w, h, title, ec=GREY, ls="-"):
    ax.add_patch(Rectangle((x, y), w, h, fc="none", ec=ec, ls=ls, lw=0.7))
    ax.text(x + 0.006, y + h - 0.012, title, fontsize=6.3, fontweight="bold", va="top", color=ec if ec != GREY else style.INK)


def draw():
    style.apply()
    flow = data.csv("exp04_final/model_flow.csv")
    excl = data.csv("exp04_final/sample_exclusions.csv").set_index("category")
    d_p, d_e = data.pairs("primary"), data.pairs("expanded")
    n_pairs_p, n_pairs_e = len(d_p["y"]), len(d_e["y"])
    same_p = int((d_p["X"][:, d_p["names"].index("same_root")] == 1).sum())
    roots_p = int(d_p["rid"].max() + 1); roots_e = int(d_e["rid"].max() + 1)
    multi_p = int((np.bincount(d_p["rid"]) >= 2).sum())
    inf = data.csv("exp04_final/inference_audit.csv")
    est = float(inf[(inf.population == "primary") & (inf.term == "same_root")].estimate.iloc[0]) * 100
    t = {k: commit_time(v) for k, v in COMMITS.items()}
    f = lambda r, c: int(flow.loc[r, c])
    fig = plt.figure(figsize=(COL2, 5.6))
    ax = fig.add_axes([0.005, 0.005, 0.99, 0.99]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    # --- column headers
    for x, h in ((0.005, "1  Source and validation"), (0.265, "2  Samples"), (0.505, "3  Pairs and outcome"), (0.735, "4  Model and inference")):
        ax.text(x, 0.985, h, fontsize=7, fontweight="bold", va="top")
    # --- 1 source and validation
    box(ax, 0.01, 0.86, 0.225, 0.075, "Open LLM Leaderboard v1\nper-item MMLU predictions\n(14,042 items, 4 options)", ec=GREY, fs=5.6)
    box(ax, 0.01, 0.745, 0.225, 0.075, f"{f(0,'primary'):,} models (de-duplicated\ncontents table) + Hub model cards\nand configs", ec=GREY, fs=5.6)
    box(ax, 0.01, 0.615, 0.225, 0.095, "Lineage resolution\ndeclared parent chain to a root;\nexclude merges, undeclared parents,\nundated models", ec=NAVY, fs=5.5)
    box(ax, 0.01, 0.47, 0.225, 0.105, "Item-level validation\nreconstructed prediction vs stored\ncorrectness flag, every item; failures\nare logged, not replaced", ec=NAVY, fs=5.5)
    for y0, y1 in ((0.86, 0.82), (0.745, 0.71), (0.615, 0.575)):
        arrow(ax, (0.1225, y0), (0.1225, y1))
    # --- 2 samples
    group(ax, 0.26, 0.47, 0.235, 0.465, "Frozen samples (SHA-256, cap 40 / root)")
    box(ax, 0.268, 0.78, 0.105, 0.085, f"Primary rules\n{f(1,'primary'):,} eligible", ec=NAVY, fs=5.6)
    box(ax, 0.382, 0.78, 0.105, 0.085, f"Expanded rules\n{int(flow.loc[2,'expanded']):,} eligible", ec=TEAL, fs=5.6)
    box(ax, 0.268, 0.665, 0.105, 0.085, f"frozen\n{f(3,'primary')} models", ec=NAVY, fs=5.6)
    box(ax, 0.382, 0.665, 0.105, 0.085, f"frozen\n{f(3,'expanded')} models", ec=TEAL, fs=5.6)
    box(ax, 0.268, 0.55, 0.105, 0.085, f"validated\n{f(4,'primary')} models\n({roots_p} roots)", ec=NAVY, fs=5.6, fc="#EEF2F8", bold=True)
    box(ax, 0.382, 0.55, 0.105, 0.085, f"validated\n{f(4,'expanded')} models\n({roots_e} roots)", ec=TEAL, fs=5.6, fc="#E9F4F1", bold=True)
    for x in (0.3205, 0.4345):
        arrow(ax, (x, 0.78), (x, 0.75)); arrow(ax, (x, 0.665), (x, 0.635))
    ax.text(0.2675, 0.508, f"excluded and logged (primary/expanded):\nno complete run {excl.loc['no_complete_run','primary']}/{excl.loc['no_complete_run','expanded']}; repo missing {excl.loc['repo_missing','primary']}/{excl.loc['repo_missing','expanded']}; schema error {excl.loc['schema_error','primary']}/{excl.loc['schema_error','expanded']}", fontsize=4.9, color=GREY, va="center")
    arrow(ax, (0.235, 0.9), (0.26, 0.9), lw=0.6)
    arrow(ax, (0.235, 0.52), (0.26, 0.52), lw=0.6)
    # --- 3 pairs and outcome
    group(ax, 0.5, 0.47, 0.225, 0.465, "Pair construction")
    box(ax, 0.508, 0.78, 0.209, 0.085, f"All model pairs within a sample\nprimary {n_pairs_p:,}   expanded {n_pairs_e:,}", ec=NAVY, fs=5.5)
    box(ax, 0.508, 0.64, 0.209, 0.11, f"Outcome $a_{{ij}}$: share of jointly wrong\nitems on which both choose the same\nwrong option (Eq. 1); also phi (planned\nsecondary), CAPA (post hoc)", ec=NAVY, fs=5.4)
    box(ax, 0.508, 0.52, 0.209, 0.095, f"Predictors: shared root (s$_{{ij}}$; {same_p:,} same-root\npairs in {multi_p} roots), release-gap bins,\naccuracy sum and difference", ec=NAVY, fs=5.4)
    arrow(ax, (0.6125, 0.78), (0.6125, 0.75)); arrow(ax, (0.6125, 0.64), (0.6125, 0.615))
    arrow(ax, (0.495, 0.82), (0.508, 0.82), lw=0.7)
    # --- 4 model and inference
    group(ax, 0.735, 0.47, 0.26, 0.465, "Primary model and uncertainty")
    box(ax, 0.743, 0.78, 0.244, 0.085, f"OLS on pairs (Eq. 2):\nshared-root coefficient {est:.1f} points (primary)", ec=NAVY, fs=5.5, fc="#EEF2F8", bold=True)
    box(ax, 0.743, 0.665, 0.244, 0.085, "Model-level dyadic SEs\n(pre-specified)", ec=NAVY, fs=5.5)
    box(ax, 0.743, 0.55, 0.244, 0.095, "Root-level dyadic SEs, delete-one-root\njackknife, root bootstrap, permutation\n(added after the main results)", ec=ORANGE, ls="--", fs=5.3)
    arrow(ax, (0.865, 0.78), (0.865, 0.75)); arrow(ax, (0.865, 0.665), (0.865, 0.645))
    arrow(ax, (0.725, 0.82), (0.743, 0.82), lw=0.7)
    # --- analysis lanes (chips; times from git history)
    ax.text(0.005, 0.455, "Analyses by evidentiary status (times: git commits, 9 Oct 2026; the plan is versioned in the repository, not externally registered)", fontsize=6.4, fontweight="bold", va="center")
    T = t
    lanes = [
        (0.325, 0.105, "Fixed before any pair outcome", NAVY, "-", "#EEF2F8", [
            f"Plan {T['plan'][-5:]}\nEq. 2, model-level SEs,\nphi, simulation check", f"Amendment 2 {T['amend2'][-5:]}\npopulations,\ncap 40 per root",
            f"Amendment 3 {T['amend3'][-5:]}\nS1 option covariate, S2\n(accuracy $\\geq$ 0.30)*", f"12 analyses run {T['results'][-5:]}\n(primary/expanded x\nstrict x S1 x S2)"], 4),
        (0.215, 0.095, "Run with the main results; not in the plan", ORANGE, "--", "#FFF6E5", [
            "Root-level\ndyadic SEs", f"Delete-one-root\njackknife {T['audit'][-5:]}", "WLS by jointly\nwrong items", "Option-chance\noutcome", "Size and architecture\ncontrols"], 5),
        (0.045, 0.16, "Post hoc, after the main results were known", style.POST, ":", "#F8EAF2", [
            "No-accuracy\nmodel", f"Item-difficulty\nnulls {T['post1'][-5:]}", "CAPA and Rasch\noutcomes", "Root release\nmonth", "Flexible accuracy\ncontrols", "Bootstrap and\npermutation",
            "MMLU-Redux\nchecks", "Tree distance\n(planned, run late)", "Heterogeneity by\nroot and subject", "Timing support,\nspecification sets", "Simulation\nre-run", "Within-root\ndistance contrasts"], 6),
    ]
    for y0, h, title, col, ls, fc, chips, ncol in lanes:
        ax.add_patch(FancyBboxPatch((0.005, y0), 0.99, h, boxstyle="round,pad=0.0,rounding_size=0.008", fc=fc, ec=col, ls=ls, lw=0.9))
        ax.text(0.013, y0 + h - 0.008, title, fontsize=6.2, fontweight="bold", va="top", color=col)
        nrow = int(np.ceil(len(chips) / ncol))
        cw, ch = 0.99 / ncol - 0.012, (h - 0.03) / nrow - 0.008
        for k, txt in enumerate(chips):
            r, c = divmod(k, ncol)
            x = 0.011 + c * (0.99 / ncol)
            y = y0 + h - 0.026 - (r + 1) * ((h - 0.03) / nrow) + 0.004
            box(ax, x, y, cw, ch, txt, fc="white", ec=col, ls=ls, lw=0.6, fs=5.2)
    ax.text(0.005, 0.022, "* Amendment 3 was motivated by per-model accuracies seen while downloading, before any pair outcome was computed.\nNot done: replication on leaderboard v2 (access-gated); same-organisation predictor. The per-model decomposition of the earlier version is withdrawn (Supplement S1-S2).", fontsize=5.0, color=GREY, va="center", linespacing=1.3)
    return fig


def main():
    fig = draw()
    save4(fig, FIG_ID, "analysis/figures/redesign/rd_f_design.py",
          [data.RES / "exp04_final/model_flow.csv", data.RES / "exp04_final/sample_exclusions.csv", data.RES / "exp04_final/inference_audit.csv"],
          note="reconstruction: the original Fig. 1 generator is not in the repository")


if __name__ == "__main__":
    main()
