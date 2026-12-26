"""Round-11, batch 1: five early supplementary figures redrawn in the IEEE Access panel style (common6), at the
author's request (22 Dec 2026). Data and numbers are unchanged; only the drawing differs.

  V11_precision  <- scripts/make_exp04_figures.py::fig_precision   (results/precision_gate/*.csv)
  V11_gate       <- scripts/make_exp04_figures.py::fig_gate        (results/pair_gate_audit/*.csv)
  V11_forest     <- scripts/make_exp04_figures.py::fig_forest      (results/exp04_final/prereg_12.csv)
  V11_outcomes   <- scripts/make_exp04_figures.py::fig_outcomes    (results/exp04_final/outcome_audit.csv)
  V11_controls   <- scripts/make_exp04_figures.py::fig_controls    (results/exp04_final/exploratory_E1_E2.csv)

Every plotted number is read from the CSVs above; none is computed anew except interval half-widths (Z * SE, as before).
Run: python -m analysis.figures.redesign.rd11_supplement
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.transforms import blended_transform_factory

from .. import style
from ..style import plt
from . import common6 as C

OUT = style.OUT / "redesign_v11"
OUT.mkdir(parents=True, exist_ok=True)
ROOT = style.ROOT
RES = ROOT / "results"
Z = 1.959964
W = 7.0                                     # full supplement width (in)
SAMPLES = {"primary": "Primary", "primary_S2": "Primary, acc ≥ 0.30",
           "expanded": "Expanded", "expanded_S2": "Expanded, acc ≥ 0.30"}


def save(fig, name, inputs, **extra):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    man = {"figure_id": name, "script": "analysis/figures/redesign/rd11_supplement.py", "style": "common6 (round 6 reference style)",
           "inputs": [{"path": str(p.relative_to(ROOT)), "sha256": style.sha256(p)} for p in inputs], "git_commit": style.git_commit(), **extra}
    (OUT / f"{name}.manifest.json").write_text(json.dumps(man, indent=2, default=str) + "\n")


def zero(ax, horizontal=False):
    (ax.axhline if horizontal else ax.axvline)(0, color=C.INK, lw=0.7, zorder=1)


def cols(ax, rows, ys, x0=1.03, fs=5.6, header=None):
    """Text columns to the right of an axis: rows is a list of tuples of strings, one per y."""
    tr = blended_transform_factory(ax.transAxes, ax.transData)
    for y, r in zip(ys, rows):
        x = x0
        for k, s in enumerate(r):
            ax.text(x, y, s, transform=tr, fontsize=C.f(fs), va="center", ha="left", clip_on=False,
                    family="DejaVu Sans Mono" if k == 0 else None)
            x += 0.30 if k == 0 else 0.16
    if header:
        x = x0
        for k, s in enumerate(header):
            ax.text(x, 1.01, s, transform=ax.transAxes, fontsize=C.f(fs), va="bottom", ha="left", fontweight="bold", clip_on=False)
            x += 0.30 if k == 0 else 0.16


# ------------------------------------------------------------------ S1 precision of the variance decomposition
def precision():
    f1, f2 = RES / "precision_gate/family_scaling.csv", RES / "precision_gate/summary.csv"
    sc, obs = pd.read_csv(f1), pd.read_csv(f2).set_index("design")
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.6), gridspec_kw=dict(width_ratios=[1.55, 1], wspace=0.42))
    a.axhspan(0.10, 0.35, color=C.RED, alpha=0.06, zorder=0)
    a.text(1, 0.335, "fails precision target", color=C.RED, fontsize=C.f(5.8), va="top", style="italic")
    sty = {8: (C.TEAL, "s", "--"), 14: (C.BLUE, "o", "-")}
    for (E, M), g in sc.groupby(["E", "M"]):
        c, mk, ls = sty[E]
        y = g[["worst_family", "worst_era"]].max(axis=1)
        a.fill_between(g.F, g[["worst_family", "worst_era"]].min(axis=1), y, color=c, alpha=0.15, lw=0)
        a.plot(g.F, y, marker=mk, ms=3.6, color=c, ls=ls, mec="white", mew=0.5,
               label=f"{E} release quarters, {M} models/family")
    tab = {"obs16": "16", "sel22": "22", "sweep_F6_E8_M5": "30", "sweep_F7_E8_M6": "42", "cand47": "47"}
    o = obs.loc[list(tab)]
    a.scatter(o.families, o.worst_share_rmse_mc, marker="X", s=34, color=C.ORANGE, ec=C.INK, lw=0.4, zorder=5,
              label="candidate designs (label: models)")
    offs = {"obs16": (-8, 2), "sel22": (7, 3), "sweep_F6_E8_M5": (-9, 7), "cand47": (-10, -5), "sweep_F7_E8_M6": (9, -6)}
    for k, r in o.iterrows():
        a.annotate(tab[k], (r.families, r.worst_share_rmse_mc), xytext=offs[k], textcoords="offset points", fontsize=C.f(6),
                   color=C.ORANGE, fontweight="bold", va="center", ha="right" if offs[k][0] < 0 else "left",
                   arrowprops=dict(arrowstyle="-", color=C.ORANGE, lw=0.5, shrinkA=0, shrinkB=2))
    a.axhline(0.10, color=C.RED, ls="--", lw=0.9)
    a.text(sc.F.max(), 0.094, "target RMSE 0.10", color=C.RED, ha="right", va="top", fontsize=C.f(6))
    a.set(xlabel="Number of families (lineage levels)", ylabel="Worst-case RMSE of a variance share", ylim=(0, 0.34), xlim=(-2, 63))
    a.legend(loc="upper right", bbox_to_anchor=(1, 0.86), fontsize=C.f(5.6))
    C.head(a, "a", "Precision against design size")
    # (b) candidate designs ranked
    o = o.sort_values("worst_share_rmse_mc")
    y = np.arange(len(o))
    bars = b.barh(y, o.worst_share_rmse_mc, color=C.ORANGE, ec=C.INK, lw=0.5, height=0.62, hatch="///", alpha=0.85)
    b.axvline(0.10, color=C.RED, ls="--", lw=0.9)
    for yy, (k, r) in zip(y, o.iterrows()):
        b.text(r.worst_share_rmse_mc + 0.006, yy, f"{r.worst_share_rmse_mc:.3f}",
               va="center", fontsize=C.f(5.8))
    b.set_yticks(y, [f"{tab[k]} models, {int(r.families)} fam." for k, r in o.iterrows()])
    b.set(xlim=(0, 0.36), ylim=(-0.6, len(o) - 0.2), xlabel="Worst-case RMSE of a variance share")
    b.grid(axis="y", visible=False)
    C.head(b, "b", "Candidate designs")
    b.text(0.103, len(o) - 0.45, "target", color=C.RED, fontsize=C.f(5.8), va="center")
    save(fig, "V11_precision", [f1, f2])


# ------------------------------------------------------------------ S2 simulation gate audit
def gate():
    files = [("primary_cap15", "Primary, cap 15"), ("primary_cap40", "Primary, cap 40 (chosen)"),
             ("primary_cap1000", "Primary, uncapped"), ("expanded_cap40", "Expanded, cap 40")]
    paths = [RES / f"pair_gate_audit/{k}.csv" for k, _ in files]
    aud = {k: pd.read_csv(p, keep_default_na=False) for (k, _), p in zip(files, paths)}
    fig, axes = plt.subplots(1, 3, figsize=(W, 2.75), gridspec_kw=dict(width_ratios=[1, 1.5, 1.3], wspace=0.28))
    off = np.linspace(-0.27, 0.27, len(files))
    colours, marks = [C.TEAL, C.BLUE, C.GREY, C.ORANGE], ["o", "D", "s", "^"]

    def pts(ax, r, xs, k, label=None):
        ax.errorbar(xs + off[k], 100 * r.rate, yerr=[100 * (r.rate - r.ci_low), 100 * (r.ci_high - r.rate)], fmt=marks[k],
                    ms=3.6, color=colours[k], lw=0.9, capsize=1.6, mec=C.INK if k == 1 else colours[k], mew=0.4,
                    label=label, mfc="white" if k != 1 else colours[k])

    def groups(ax, spans):
        tr = blended_transform_factory(ax.transData, ax.transAxes)
        for i, (lo, hi, t) in enumerate(spans):
            if i: ax.axvline(lo - 0.5, color=C.GREY, lw=0.7)
            ax.text((lo + hi) / 2, 0.97, t, ha="center", va="top", fontsize=C.f(5.6), transform=tr, fontweight="bold", color=C.GREY)

    ax = axes[0]
    terms = ["same_root", "gap0", "gap1_2"]
    groups(ax, [(0, 2, "coefficient tested")])
    ax.axhspan(10, 16, color=C.RED, alpha=0.07, zorder=0)
    for k, (f, lab) in enumerate(files):
        pts(ax, aud[f][aud[f].truth == "null"].set_index("term").loc[terms], np.arange(3), k, lab)
    ax.axhline(10, color=C.RED, ls="--", lw=0.9); ax.axhline(5, color=C.GREY, lw=0.6, ls=":")
    ax.text(2.45, 10.3, "10% criterion", color=C.RED, fontsize=C.f(5.8), ha="right", va="bottom")
    ax.text(2.45, 4.7, "nominal 5%", color=C.GREY, fontsize=C.f(5.6), ha="right", va="top")
    ax.set_xticks(range(3), ["root", "0 mo", "1–2 mo"]); ax.set(ylabel="Rejection rate (%)", ylim=(0, 16))
    C.head(ax, "a", "Null: false rejection")

    ax = axes[1]
    groups(ax, [(0, 2, "root coef., era λ"), (3, 5, "month coef., lineage λ")])
    ax.axhspan(10, 18, color=C.RED, alpha=0.07, zorder=0)
    labs, xs = [], 0
    for lam in ("0.03", "0.05", "0.1"):
        for k, (f, _) in enumerate(files):
            a = aud[f]; pts(ax, a[(a.truth == f"era_{lam}") & (a.term == "same_root")], np.array([xs]), k)
        labs.append(f"{float(lam):.2f}"); xs += 1
    for lam in ("0.03", "0.05", "0.1"):
        for k, (f, _) in enumerate(files):
            a = aud[f]; r = a[(a.truth == f"lineage_{lam}") & a.term.isin(["gap0", "gap1_2"])]
            pts(ax, r.loc[[r.rate.idxmax()]], np.array([xs]), k)
        labs.append(f"{float(lam):.2f}"); xs += 1
    ax.axhline(10, color=C.RED, ls="--", lw=0.9)
    a = aud["primary_cap40"]; worst = a[(a.truth == "era_0.1") & (a.term == "same_root")].iloc[0]
    ax.annotate(f"{100 * worst.rate:.1f}% > 10%", (2 + off[1], 100 * worst.rate), (0.9, 14.0), fontsize=C.f(6), color=C.RED,
                fontweight="bold", ha="center", arrowprops=dict(arrowstyle="->", color=C.RED, lw=0.7))
    ax.set_xticks(range(xs), labs); ax.set(ylim=(0, 18), xlabel="effect size λ")
    C.head(ax, "b", "Leakage between contrasts")

    ax = axes[2]
    groups(ax, [(0, 1, "root coef., lineage λ"), (2, 3, "0-mo coef., era λ")])
    ax.axhspan(0, 80, color=C.RED, alpha=0.05, zorder=0)
    labs, xs = [], 0
    for term, truth in (("same_root", "lineage"), ("gap0", "era")):
        for lam in ("0.03", "0.05"):
            for k, (f, _) in enumerate(files):
                a = aud[f]; pts(ax, a[(a.truth == f"{truth}_{lam}") & (a.term == term)], np.array([xs]), k)
            labs.append(f"{float(lam):.2f}"); xs += 1
    ax.axhline(80, color=C.RED, ls="--", lw=0.9)
    ax.text(3.45, 77, "80% criterion", color=C.RED, fontsize=C.f(5.8), ha="right", va="top")
    ax.set_xticks(range(xs), labs); ax.set(ylim=(0, 112), xlabel="effect size λ")
    C.head(ax, "c", "Power")
    for ax in axes:
        ax.set_xlim(-0.5, len(ax.get_xticks()) - 0.5); ax.grid(axis="x", visible=False)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.02), fontsize=C.f(5.8))
    save(fig, "V11_gate", paths)


# ------------------------------------------------------------------ S4 the twelve pre-specified analyses
PRETTY = {"": "baseline", "strict": "strict root", "S1position": "S1 option-distribution", "S2acc0.3": "S2 acc ≥ 0.30",
          "S1position_S2acc0.3": "S1 + S2", "strict_S1position_S2acc0.3": "strict + S1 + S2"}


def forest():
    p = RES / "exp04_final/prereg_12.csv"
    pre = pd.read_csv(p)
    order = list(dict.fromkeys(pre.analysis))
    yy = np.arange(len(order))[::-1] + np.array([0.7 if s.startswith("primary") else 0 for s in order])
    fig, axes = plt.subplots(1, 2, figsize=(W, 3.0), sharey=True, gridspec_kw=dict(wspace=0.62))
    for ax, t, title, c, xl in zip(axes, ("same_root", "gap0"), ("Shared root", "Same upload month"), (C.RED, C.BLUE),
                                   ((-0.01, 0.16), (-0.04, 0.03))):
        d = pre[pre.term == t].set_index("analysis").loc[order]
        ax.axhspan(yy[5] - 0.45, yy[0] + 0.45, color=C.PANEL_BG, zorder=0)
        base = d.loc["primary" if True else None]
        ax.axvspan(base.ci_low, base.ci_high, color=c, alpha=0.10, zorder=0)
        ax.axvline(base.estimate, color=c, ls="--", lw=0.8)
        for k, s in enumerate(order):
            b = s in ("primary", "expanded"); r = d.loc[s]
            ax.errorbar(r.estimate, yy[k], xerr=[[r.estimate - r.ci_low], [r.ci_high - r.estimate]], fmt="D" if b else "o",
                        ms=4.4 if b else 3.6, color=c, mfc=c if b else "white", mec=C.INK if b else c, mew=0.5, lw=1.0, capsize=1.8)
            ax.text(1.02, yy[k], f"{r.estimate:+.3f} [{r.ci_low:+.3f}, {r.ci_high:+.3f}]", fontsize=C.f(5.2), va="center",
                    ha="left", color=C.INK, transform=blended_transform_factory(ax.transAxes, ax.transData), clip_on=False)
        ax.text(1.02, yy[0] + 0.85, "estimate [95% CI]", fontsize=C.f(5.2), fontweight="bold", va="center", ha="left",
                transform=blended_transform_factory(ax.transAxes, ax.transData), clip_on=False)
        zero(ax)
        ax.set(xlim=xl, xlabel="Coefficient (95% CI, model-level dyadic)")
        ax.grid(axis="y", visible=False)
        C.head(ax, "a" if t == "same_root" else "b", title)
    axes[0].set_yticks(yy, [PRETTY[s.partition("_")[2]] for s in order])
    axes[0].set_ylim(yy[-1] - 0.6, yy[0] + 1.0)
    for lab, y in (("PRIMARY (590 models)", yy[0] + 0.62), ("EXPANDED (928 models)", yy[6] + 0.62)):
        axes[0].text(-0.005, y, lab, fontsize=C.f(5.8), fontweight="bold", color=C.GREY, va="center")
    h = [Line2D([], [], marker="D", color=C.GREY, mec=C.INK, ls="", ms=4.4, label="baseline specification"),
         Line2D([], [], marker="o", color=C.GREY, mfc="white", ls="", ms=3.6, label="pre-specified sensitivity analysis"),
         Patch(fc=C.GREY, alpha=0.2, label="primary 95% CI")]
    fig.legend(handles=h, loc="upper center", ncol=3, bbox_to_anchor=(0.55, 1.05), fontsize=C.f(5.8))
    save(fig, "V11_forest", [p])


# ------------------------------------------------------------------ S5 outcome and weighting variants
def outcomes():
    p = RES / "exp04_final/outcome_audit.csv"
    o = pd.read_csv(p)
    variants = [("primary outcome, OLS (pre-registered)", "Pre-specified"), ("WLS, weight = jointly-wrong items", "WLS, jointly wrong"),
                ("agreement minus position-based chance (exploratory)", "Minus option chance"),
                ("phi of error indicators (secondary)", "Phi of errors")]
    fig, axes = plt.subplots(1, 2, figsize=(W * 0.78, 2.4), sharey=True, gridspec_kw=dict(wspace=0.1))
    y = np.arange(len(variants))[::-1].astype(float); y[-1] -= 0.4
    for ax, t, title, xl in zip(axes, ("same_root", "gap0"), ("Shared root", "Same upload month"), ((0, 0.2), (-0.03, 0.04))):
        ax.axhspan(y[-1] - 0.45, y[-1] + 0.45, color="#F3F3F3", zorder=0)
        for pop, dy, c, mfc in (("primary", 0.13, C.RED if t == "same_root" else C.BLUE, None), ("expanded", -0.13, C.GREY, "white")):
            d = o[(o.population == pop) & (o.term == t)].set_index("variant").loc[[v for v, _ in variants]]
            ax.errorbar(d.estimate, y + dy, xerr=[d.estimate - d.ci_low, d.ci_high - d.estimate], fmt="o", ms=3.6, color=c,
                        mfc=mfc or c, mec=C.INK if mfc is None else c, mew=0.4, lw=1.0, capsize=1.6, label=pop.capitalize())
        zero(ax); ax.set(xlim=xl, xlabel="Coefficient (95% CI)"); ax.grid(axis="y", visible=False)
        C.head(ax, "a" if t == "same_root" else "b", title)
    axes[0].set_yticks(y, [v for _, v in variants])
    axes[0].text(0.197, y[-1] + 0.3, "correlation scale", fontsize=C.f(5.4), color=C.GREY, ha="right", style="italic")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=2, bbox_to_anchor=(0.6, 1.07), fontsize=C.f(5.8))
    save(fig, "V11_outcomes", [p])


# ------------------------------------------------------------------ S7 size and architecture controls
def controls():
    p = RES / "exp04_final/exploratory_E1_E2.csv"
    e = pd.read_csv(p).set_index("population")
    pops = list(SAMPLES)
    spec = [("same_root (model-cl)", "shared root (pre-specified terms + S1)", C.RED, "o", None),
            ("same_root +size/arch", "shared root (+ size, architecture)", C.RED, "o", "white"),
            ("same_arch", "same architecture", C.GREY, "s", None)]

    def parse(s):
        est, se = s.replace("(", "").replace(")", "").split(); return float(est), float(se)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(W * 0.82, 2.3), gridspec_kw=dict(width_ratios=[2.2, 1], wspace=0.06), sharey=True)
    y = np.arange(len(pops))[::-1].astype(float)
    for i in range(len(pops)):
        if i % 2 == 0:
            for a in (ax, bx): a.axhspan(y[i] - 0.5, y[i] + 0.5, color=C.PANEL_BG, zorder=0)
    for k, (col, lab, c, mk, mfc) in enumerate(spec):
        v = np.array([parse(e.loc[q, col]) for q in pops])
        ax.errorbar(v[:, 0], y + 0.24 - 0.24 * k, xerr=Z * v[:, 1], fmt=mk, ms=3.8, color=c, mfc=mfc or c,
                    mec=C.INK if mfc is None else c, mew=0.4, lw=1.0, capsize=1.6, label=lab)
    zero(ax); ax.set(xlim=(-0.01, 0.16), xlabel="Coefficient (95% CI, model-level dyadic)")
    ax.set_yticks(y, [SAMPLES[q] for q in pops]); ax.grid(axis="y", visible=False)
    C.head(ax, "a", "Lineage contrast with size and architecture")
    n = np.array([int(e.loc[q, "models"]) for q in pops])
    bx.barh(y, n, color=C.GREY, alpha=0.75, ec=C.INK, lw=0.5, height=0.5, hatch="\\\\\\")
    for yy, v in zip(y, n):
        bx.text(v + 15, yy, str(v), va="center", ha="left", fontsize=C.f(5.8))
    bx.set(xlim=(0, 1150), xlabel="Models in sample"); bx.grid(axis="y", visible=False)
    C.head(bx, "b", "Sample size")
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.1), fontsize=C.f(5.6))
    save(fig, "V11_controls", [p])


# ================================================================== batch 2 (22 Dec 2026)
#   V11_itemnull   <- scripts/make_advanced_figures_v2.py::fig_v2_item_null        (results/exp04_item_null/item_null.csv)
#   V11_surface    <- scripts/make_advanced_figures_v2.py::fig_v2_agreement_surface (scripts/run_exp04_final.py::prepared)
#   V11_detection  <- scripts/make_exp04_figures.py::fig_detection                 (results/exp04_heterogeneity/*)
#   V11_clustered  <- scripts/make_advanced_figures_v2.py::fig_v2_clustered_agreement (prepared('primary'))
import sys as _sys
_sys.path.insert(0, str(ROOT / "scripts")); _sys.path.insert(0, str(ROOT / "src"))


def _prepared():
    from run_exp04_final import prepared
    return prepared("primary")


def itemnull():
    p = RES / "exp04_item_null/item_null.csv"
    n = pd.read_csv(p)
    outs = [("pre-registered: same-wrong agreement", "Pre-specified agreement"),
            ("N1a: minus item distractor null (all models)", "N1a: minus distractor null\n(all-model background)"),
            ("N1b: minus item distractor null (roots weighted equally)", "N1b: minus distractor null\n(roots weighted equally)"),
            ("N2: excess co-failure over Rasch null (per item)", "N2: co-failure over\nRasch null")]
    pops = [("primary", "Primary (590 models)", C.RED, "o", None, 0.22), ("primary_S2", "Primary, acc ≥ 0.30 (343)", C.ORANGE, "s", "white", 0.0),
            ("expanded", "Expanded (928 models)", C.BLUE, "^", "white", -0.22)]
    fig, axes = plt.subplots(1, 3, figsize=(W, 2.9), gridspec_kw=dict(width_ratios=[1, 1, 0.8], wspace=0.12))
    yb = np.arange(len(outs))[::-1].astype(float)
    for ax, term, title, xl, L in ((axes[0], "same_root", "Shared-root coefficient", (-1, 16), "a"),
                                   (axes[1], "gap0", "Same-month coefficient", (-3.5, 2.0), "b")):
        for i in range(len(outs)):
            if i % 2 == 0: ax.axhspan(yb[i] - 0.5, yb[i] + 0.5, color=C.PANEL_BG, zorder=0)
        for k, (o, _) in enumerate(outs):
            for pc, plab, c, mk, mfc, dy in pops:
                r = n[(n.population == pc) & (n.outcome == o) & (n.term == term)]
                if not len(r): continue
                r = r.iloc[0]
                ax.errorbar(100 * r.estimate, yb[k] + dy, xerr=[[100 * (r.estimate - r.ci_low)], [100 * (r.ci_high - r.estimate)]], fmt=mk,
                            ms=3.8, color=c, mfc=mfc or c, mec=C.INK if mfc is None else c, mew=0.4, lw=1.0, capsize=1.6,
                            label=plab if k == 0 else None)
        zero(ax); ax.set(xlim=xl, ylim=(-0.5, len(outs) - 0.5), xlabel="Coefficient (points, 95% CI)"); ax.grid(axis="y", visible=False)
        C.head(ax, L, title)
    axes[0].set_yticks(yb, [l for _, l in outs]); axes[1].set_yticks(yb, [])
    ax = axes[2]
    for k, (o, _) in enumerate(outs[:3]):
        m = n[(n.outcome == o) & (n.term == "same_root")].set_index("population").outcome_mean
        for j, (pc, plab, c, mk, mfc, dy) in enumerate(pops):
            ax.barh(yb[k] + dy, m[pc], height=0.2, color=c, alpha=0.8 if mfc is None else 0.45, ec=C.INK, lw=0.4,
                    hatch=None if mfc is None else "///")
    ax.set(xlim=(-0.02, 0.85), ylim=(-0.5, len(outs) - 0.5), xlabel="Mean outcome over pairs"); ax.set_yticks(yb, [])
    ax.text(0.4, yb[3], "not shown\n(per-item scale)", ha="center", va="center", fontsize=C.f(5.6), color=C.GREY, style="italic")
    zero(ax); ax.grid(axis="y", visible=False)
    C.head(ax, "c", "Outcome level")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=3, bbox_to_anchor=(0.55, 1.07), fontsize=C.f(5.8))
    save(fig, "V11_itemnull", [p])


def surface():
    d = _prepared()
    s, g, y = d["X"][:, 6], d["X"][:, 7], d["y"]
    same = d["X"][:, 1] == 1
    fig = plt.figure(figsize=(W, 3.1))
    gs = fig.add_gridspec(2, 5, width_ratios=[1, 0.18, 0.12, 1, 0.18], height_ratios=[0.22, 1], wspace=0.05, hspace=0.05)
    for col, x, xl, xlab, L, title in ((0, s, (0.4, 1.65), "Accuracy sum (acc$_i$ + acc$_j$)", "a", "Against the accuracy sum"),
                                       (3, g, (-0.02, 0.6), "Accuracy difference |acc$_i$ − acc$_j$|", "b", "Against the accuracy difference")):
        ax = fig.add_subplot(gs[1, col]); top = fig.add_subplot(gs[0, col], sharex=ax); rt = fig.add_subplot(gs[1, col + 1], sharey=ax)
        sc = C.density_scatter(ax, x[~same], y[~same], cmap="Blues", s=1.2, extent=(*xl, 0.1, 1.02))
        ax.scatter(x[same], y[same], s=2.2, color=C.RED, alpha=0.55, lw=0, rasterized=True, label=f"same root (n = {same.sum():,})")
        ax.axhline(1 / 3, color=C.INK, ls=":", lw=0.8)
        ax.set(xlim=xl, ylim=(0.1, 1.02), xlabel=xlab)
        if col == 0: ax.set_ylabel("Same-wrong-option agreement $a_{ij}$")
        else: plt.setp(ax.get_yticklabels(), visible=False)
        bins = np.linspace(*xl, 40)
        for m, c in ((~same, C.BLUE), (same, C.RED)):
            top.hist(x[m], bins=bins, density=True, color=c, alpha=0.45, histtype="stepfilled", lw=0)
            rt.hist(y[m], bins=np.linspace(0.1, 1.02, 40), density=True, color=c, alpha=0.45, histtype="stepfilled", lw=0, orientation="horizontal")
        for a_ in (top, rt):
            a_.tick_params(labelbottom=False, labelleft=False, length=0); a_.grid(False)
        C.head(top, L, title, y=1.04)
        if col == 0:
            ax.legend(handles=[Line2D([], [], marker="o", ls="", color=C.BLUE, ms=3, label=f"different root (n = {(~same).sum():,}; shade: density)"),
                               Line2D([], [], marker="o", ls="", color=C.RED, ms=3, label=f"same root (n = {same.sum():,})"),
                               Line2D([], [], color=C.INK, ls=":", label="1/3")], loc="lower right", fontsize=C.f(5.4))
    save(fig, "V11_surface", [ROOT / "scripts/run_exp04_final.py"])


def detection():
    from scipy.stats import rankdata
    fi = RES / "exp04_heterogeneity/info.json"
    info = json.loads(fi.read_text())["detection"]
    d = _prepared()
    same = d["rid"][d["i"]] == d["rid"][d["j"]]
    keep = [k for k, nm in enumerate(d["names"]) if nm != "same_root"]
    resid = d["y"] - d["X"][:, keep] @ np.linalg.lstsq(d["X"][:, keep], d["y"], rcond=None)[0]

    def roc(score):
        o = np.argsort(-score, kind="stable"); lab = same[o]
        tpr = np.concatenate([[0], np.cumsum(lab) / lab.sum()]); fpr = np.concatenate([[0], np.cumsum(~lab) / (~lab).sum()])
        r = rankdata(score); n1, n0 = same.sum(), (~same).sum()
        return fpr, tpr, (r[same].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
    fig, axes = plt.subplots(1, 3, figsize=(W, 2.5), gridspec_kw=dict(width_ratios=[1, 1, 0.9], wspace=0.3))
    files = []
    for ax, fn, xl, title, L in ((axes[0], "agreement_hist.csv", "Agreement $a_{ij}$", "Raw agreement", "a"),
                                 (axes[1], "residual_hist.csv", "Agreement net of accuracy and gap", "Adjusted agreement", "b")):
        files.append(RES / "exp04_heterogeneity" / fn)
        h = pd.read_csv(files[-1]); w = h.bin_low.diff().iloc[1]
        for col, c, lab in (("different_root", C.BLUE, "different root"), ("same_root", C.RED, "same root")):
            dens = h[col] / h[col].sum() / w
            ax.fill_between(h.bin_low + w, dens, step="pre", color=c, alpha=0.3, lw=0)
            ax.step(h.bin_low + w, dens, where="pre", color=c, lw=1.1, label=lab)
        ax.set(xlabel=xl, ylabel="Density" if L == "a" else None); ax.set_ylim(bottom=0)
        C.head(ax, L, title)
    axes[0].legend(loc="upper left", fontsize=C.f(5.8))
    ax = axes[2]
    for score, c, ls, lab, key in ((d["y"], C.GREY, "--", "raw", "auc_raw"), (resid, C.RED, "-", "adjusted", "auc_net_of_accuracy_and_gap")):
        fpr, tpr, a_ = roc(score)
        assert abs(a_ - info[key]) < 1e-9, key
        ax.plot(fpr, tpr, color=c, ls=ls, lw=1.3, label=f"{lab}, AUC {a_:.2f}")
    ax.plot([0, 1], [0, 1], color=C.GREY, lw=0.7, ls=":")
    ax.set(xlim=(0, 1), ylim=(0, 1.01), xlabel="False-positive rate", ylabel="True-positive rate"); ax.set_aspect("equal")
    ax.legend(loc="lower right", fontsize=C.f(5.8))
    C.head(ax, "c", "ROC: is the pair same-root?")
    save(fig, "V11_detection", files + [fi])


def clustered():
    from scipy.cluster.hierarchy import dendrogram, linkage
    from scipy.spatial.distance import squareform
    import importlib.util
    spec = importlib.util.spec_from_file_location("mav2", ROOT / "scripts/make_advanced_figures_v2.py")
    mv = importlib.util.module_from_spec(spec); spec.loader.exec_module(mv); C.combined()
    d = _prepared(); pop = d["pop"]
    top7 = list(pop["root"].value_counts().index[:7])
    sub = pop[pop["root"].isin(top7)].index.to_numpy()
    M = np.full((len(pop), len(pop)), np.nan); M[d["i"], d["j"]] = d["y"]; M[d["j"], d["i"]] = d["y"]; np.fill_diagonal(M, 1.0)
    S = M[np.ix_(sub, sub)]; D = np.clip(1 - S, 0, 1); np.fill_diagonal(D, 0)
    Zl = linkage(squareform(D, checks=False), method="ward"); order = dendrogram(Zl, no_plot=True)["leaves"]
    osub = sub[order]; OM = S[np.ix_(order, order)]
    within, between = [], []
    for r in top7:
        rm = pop.index[pop.root == r].to_numpy()
        a_, b_ = np.isin(d["i"], rm), np.isin(d["j"], rm)
        within.append(d["y"][a_ & b_].mean()); between.append(d["y"][a_ ^ b_].mean())
    fig = plt.figure(figsize=(W, 4.0))
    gs = fig.add_gridspec(2, 4, width_ratios=[0.05, 0.05, 1.25, 0.8], height_ratios=[0.18, 1], wspace=0.04, hspace=0.03)
    fig.subplots_adjust(wspace=0.22)
    axd = fig.add_subplot(gs[0, 2]); axm = fig.add_subplot(gs[1, 2]); axr = fig.add_subplot(gs[1, 0]); axa = fig.add_subplot(gs[1, 1])
    axb = fig.add_subplot(gs[1, 3])
    dendrogram(Zl, ax=axd, color_threshold=0, above_threshold_color=C.INK, no_labels=True); axd.axis("off")
    cols = C.CAT[:7]
    from matplotlib.colors import ListedColormap
    ri = np.array([top7.index(pop.loc[k, "root"]) for k in osub])
    axr.imshow(ri[:, None], aspect="auto", cmap=ListedColormap(cols), vmin=-0.5, vmax=6.5, interpolation="nearest")
    axa.imshow(d["acc"][osub][:, None], aspect="auto", cmap="Greys", vmin=0.25, vmax=0.85, interpolation="nearest")
    for a_, lab in ((axr, "root"), (axa, "acc.")):
        a_.set_xticks([0], [lab], rotation=90, fontsize=C.f(5.6)); a_.set_yticks([]); a_.grid(False)
    im = axm.imshow(OM, cmap="YlGnBu", vmin=0.25, vmax=0.85, interpolation="nearest")
    axm.set_xticks([]); axm.set_yticks([]); axm.grid(False)
    axm.set_xlabel(f"{len(sub)} models of the seven largest roots, Ward-clustered", labelpad=2)
    C.head(axd, "a", "Clustered agreement matrix", y=0.9)
    cax = axm.inset_axes([0.15, -0.13, 0.7, 0.025]); cb = fig.colorbar(im, cax=cax, orientation="horizontal")
    cb.set_label("$a_{ij}$", fontsize=C.f(6)); cb.ax.tick_params(labelsize=C.f(5.6))
    y_ = np.arange(7)[::-1]
    axb.barh(y_ + 0.17, 100 * np.array(within), height=0.32, color=cols, ec=C.INK, lw=0.5, label="within root")
    axb.barh(y_ - 0.17, 100 * np.array(between), height=0.32, color=cols, alpha=0.35, ec=C.INK, lw=0.5, hatch="///", label="with other roots")
    for yy, w_, b_ in zip(y_, within, between):
        axb.text(100 * w_ + 1, yy + 0.17, f"{100 * w_:.1f}", va="center", fontsize=C.f(5.6), fontweight="bold")
        axb.text(100 * b_ + 1, yy - 0.17, f"{100 * b_:.1f}", va="center", fontsize=C.f(5.6))
    axb.axvline(100 / 3, color=C.INK, ls=":", lw=0.8)
    axb.set_yticks(y_, [mv.clean_root(r) for r in top7]); axb.yaxis.tick_right(); axb.set(xlim=(0, 100), xlabel="Mean agreement (%)")
    axb.grid(axis="y", visible=False)
    axb.legend(handles=[Patch(fc=C.GREY, ec=C.INK, label="within root"), Patch(fc=C.GREY, alpha=0.35, hatch="///", ec=C.INK, label="with other roots")],
               loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=C.f(5.6))
    C.head(axb, "b", "Within and between roots", x=0.06)
    save(fig, "V11_clustered", [ROOT / "scripts/run_exp04_final.py"])


def main2():
    C.combined()
    itemnull(); surface(); detection(); clustered()


# ================================================================== batch 3 (22 Dec 2026)
# These five figures already carry the right content; they are re-rendered from their own scripts under the
# common6 style (Arial, boxed axes, dashed grid, bold centred panel titles). Data and drawing code are unchanged.
#   V11_spec       <- analysis/figures/redesign/rd_q_spec_landscape.py
#   V11_dose       <- analysis/figures/redesign/rd_s_dose.py
#   V11_influence2 <- analysis/figures/redesign/rd_t_influence.py
#   V11_tree       <- scripts/make_advanced_figures_v2.py::fig_v2_lineage_time_tree
#   V11_subject    <- scripts/make_advanced_figures_v2.py::fig_v2_subject_root_heatmap
def restyle(fig, scale=1.15):
    for ax in fig.axes:
        if not ax.axison or ax.get_label() == "<colorbar>":
            continue
        has_ticks = len(ax.get_xticks()) or len(ax.get_yticks())
        if has_ticks and any(s.get_visible() for s in ax.spines.values()):
            for s in ax.spines.values():
                s.set_visible(True); s.set_linewidth(0.8); s.set_color(C.INK)
        t = ax.title
        if t.get_text():
            t.set_fontweight("bold"); t.set_fontsize(t.get_fontsize() * scale)
        for lab in (ax.xaxis.label, ax.yaxis.label):
            lab.set_fontsize(lab.get_fontsize() * scale)
    for txt in fig.findobj(match=lambda o: hasattr(o, "get_fontweight") and hasattr(o, "set_fontfamily")):
        try:
            txt.set_fontfamily("Arial")
        except Exception:
            pass
    return fig


def _rerender(mod_name, fig_id, inputs):
    import importlib
    m = importlib.import_module(f"analysis.figures.redesign.{mod_name}")
    old = style.apply
    style.apply = C.combined
    try:
        out = m.draw()
    finally:
        style.apply = old
    fig = out[0] if isinstance(out, tuple) else out
    save(restyle(fig), fig_id, inputs, source=f"analysis/figures/redesign/{mod_name}.py (re-rendered under common6)")


def _v2(fn_name, fig_id, inputs):
    import importlib.util
    spec = importlib.util.spec_from_file_location("mav2b", ROOT / "scripts/make_advanced_figures_v2.py")
    mv = importlib.util.module_from_spec(spec); spec.loader.exec_module(mv)
    C.combined()
    fix = {"fig_v2_lineage_time_tree": _fix_tree, "fig_v2_subject_root_heatmap": _fix_subject, "fig_v2_sample_flow": _fix_flow}.get(fn_name, lambda f: f)
    mv.save_fig = lambda fig, name: save(fix(restyle(fig)), fig_id, inputs, source=f"scripts/make_advanced_figures_v2.py::{fn_name} (re-rendered under common6)")
    getattr(mv, fn_name)()


def _fix_tree(fig):
    for ax in fig.axes:
        if "agreement" in ax.xaxis.label.get_text() and "arcs" in ax.xaxis.label.get_text():
            ax.xaxis.set_label_position("top"); ax.xaxis.set_ticks_position("top")
            ax.xaxis.label.set_fontsize(6.5); ax.tick_params(labelsize=6)
    return fig


def _fix_flow(fig):
    for ax in fig.axes:
        for txt in ax.texts:
            txt.set_fontsize(txt.get_fontsize() * 0.84)
    return fig


def _fix_subject(fig):
    for ax in fig.axes:
        # 23 Dec 2026 (review fix): the cells are raw within-root agreement; nothing is subtracted
        if ax.get_title().startswith("Lineage excess agreement"):
            ax.title.set_text("Within-root agreement across 57 subjects and the 7 largest roots (%)")
        for txt in ax.texts:
            if txt.get_text() == "b" and txt.get_fontweight() in ("bold", 700):
                x, y = txt.get_position(); txt.set_position((x + 0.12, y + 0.12))
    return fig


def main3():
    _rerender("rd_q_spec_landscape", "V11_spec", [RES / "figures/data/fe7_specs.csv", RES / "exp04_final/prereg_12.csv"])
    _rerender("rd_s_dose", "V11_dose", [RES / "exp04_revision2/revision2.csv", RES / "exp04_revision3/R8.csv"])
    _rerender("rd_t_influence", "V11_influence2", [RES / "exp04_heterogeneity/delete_one_root.csv", RES / "exp04_final/inference_audit.csv",
                                                   RES / "exp04_audit_followup/followup.csv", RES / "exp04_revision3/R12.csv"])
    _v2("fig_v2_lineage_time_tree", "V11_tree", [ROOT / "scripts/run_exp04_final.py"])
    _v2("fig_v2_subject_root_heatmap", "V11_subject", [ROOT / "scripts/run_exp04_final.py"])


# ================================================================== batch 4 (22 Dec 2026): same re-rendering as batch 3
#   V11_hetero     <- analysis/figures/redesign/rd_k_heterogeneity.py
#   V11_integrity  <- scripts/make_runpod_audit.py::fig_integrity
#   V11_design     <- scripts/make_runpod_audit.py::fig_design
#   V11_flow2      <- scripts/make_advanced_figures_v2.py::fig_v2_sample_flow
def main4():
    import importlib.util
    from matplotlib.figure import Figure
    _rerender("rd_k_heterogeneity", "V11_hetero", [RES / "exp04_heterogeneity/delete_one_root.csv"])
    spec = importlib.util.spec_from_file_location("rpa2", ROOT / "scripts/make_runpod_audit.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    mvp, manifest, plan, cost, res, lb = m.load()
    integ, info = m.jsonl_integrity(res)
    rem = m.reml_diagnostics(m.design_rank(), res)
    pg = pd.read_csv(RES / "precision_gate/summary.csv"); g3 = m.parse_g3()
    orig = Figure.savefig
    target = {}
    def grab(self, *a, **k):
        Figure.savefig = orig
        try:
            save(restyle(self), target["id"], target["inputs"], source=target["src"])
        finally:
            Figure.savefig = grab
    Figure.savefig = grab
    try:
        C.combined()
        target.update(id="V11_integrity", inputs=[ROOT / "scripts/make_runpod_audit.py"], src="scripts/make_runpod_audit.py::fig_integrity (re-rendered under common6)")
        m.fig_integrity(integ, info)
        C.combined()
        target.update(id="V11_design", inputs=[RES / "precision_gate/summary.csv"], src="scripts/make_runpod_audit.py::fig_design (re-rendered under common6)")
        m.fig_design(g3, pg, rem)
    finally:
        Figure.savefig = orig
    _v2("fig_v2_sample_flow", "V11_flow2", [ROOT / "scripts/run_exp04_final.py"])


def main():
    C.combined()
    precision(); gate(); forest(); outcomes(); controls()


if __name__ == "__main__":
    import sys
    main4() if "--batch4" in sys.argv else main3() if "--batch3" in sys.argv else main2() if "--batch2" in sys.argv else main()
