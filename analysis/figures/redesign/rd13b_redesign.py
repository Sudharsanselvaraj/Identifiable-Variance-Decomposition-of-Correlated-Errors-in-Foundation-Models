"""Round-13b: new designs for S9, S12 and S17-S22 of the LatAm supplement (22 Dec 2026).

  V13_spec       S9   specification plane (shared-root x same-month) with marginals; choice strips   (results/figures/data/fe7_specs.csv)
  V13_tree       S12  within-root agreement matrices of the seven largest roots, models ordered by upload month (prepared('primary'))
  V13_influence2 S17  delete-one-root plane with marginals; leave-k-out bands; check forest              (same five files as rd_t_influence)
  V13_hetero     S18  per-root funnel; root-group forest; subject caterpillar with group cells          (rd_a_cells.csv, rd_a_groups.csv, fe6_per_root.csv)
  V13_flow       S19  per-model lifelines; stage funnel; planned GPU-minutes                             (rd10_supplement.flow_counts / flow_models)
  V13_integrity  S20  option shares as 100% bars; slopegraph of the two accuracies; scores per item       (make_runpod_audit.jsonl_integrity)
  V13_design     S21  G3 dumbbells; precision bullet chart; profile with acceptance band                  (g3_report.md, precision_gate/summary.csv, REML profile)
  V13_flow2      S22  model counts by stage on a log scale; composition of the frozen samples              (model_flow.csv, sample_exclusions.csv)

Every plotted or printed number is read from these files or recomputed by the same functions as before; nothing is summarised further
except the counts printed on bars. Run: python -m analysis.figures.redesign.rd13b_redesign [name ...]
"""
from __future__ import annotations

import importlib.util
import sys

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import FancyArrowPatch, Patch, Rectangle

from ..style import plt
from . import common6 as C
from . import rd11_supplement as R11
from .rd12_all import band, title_above
from .rd13_redesign import DONE, save

RES, ROOT, W, Z = R11.RES, R11.ROOT, R11.W, R11.Z
DATA = RES / "figures/data"
V3 = RES / "figures/redesign_v3/data"
short = lambda r: str(r).split("/")[-1]  # noqa: E731


def _rpa():
    spec = importlib.util.spec_from_file_location("rpa13", ROOT / "scripts/make_runpod_audit.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def marg(fig, sub, main_pos):
    """main axis with top and right marginal axes inside a subgridspec cell."""
    g = sub.subgridspec(2, 2, width_ratios=[1, 0.22], height_ratios=[0.22, 1], wspace=0.04, hspace=0.04)
    ax = fig.add_subplot(g[1, 0]); top = fig.add_subplot(g[0, 0], sharex=ax); rgt = fig.add_subplot(g[1, 1], sharey=ax)
    for a in (top, rgt):
        a.grid(False)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    top.tick_params(labelbottom=False, left=False, labelleft=False); rgt.tick_params(labelleft=False, bottom=False, labelbottom=False)
    top.spines["left"].set_visible(False); rgt.spines["bottom"].set_visible(False)
    return ax, top, rgt


# ------------------------------------------------------------------ S9
def spec():
    p = DATA / "fe7_specs.csv"; d = pd.read_csv(p)
    acc_col = {"none": C.GREY, "linear": C.BLUE, "quadratic": C.ORANGE, "cells": C.GREEN, "matched": C.PURPLE}
    fig = plt.figure(figsize=(W, 7.0))
    G = fig.add_gridspec(2, 1, height_ratios=[1.15, 1], hspace=0.28)
    ax, top, rgt = marg(fig, G[0], None)
    for _, r in d.iterrows():
        c = acc_col[r.acc]
        ax.add_patch(Rectangle((100 * r.sr_lo, 100 * r.g0 - 0.035), 100 * (r.sr_hi - r.sr_lo), 0.07, color=c, alpha=0.18, lw=0, zorder=1))
        ax.add_patch(Rectangle((100 * r.sr - 0.06, 100 * r.g0_lo), 0.12, 100 * (r.g0_hi - r.g0_lo), color=c, alpha=0.18, lw=0, zorder=1))
    for (samp, mk) in (("primary", "o"), ("expanded", "^")):
        s = d[d["sample"] == samp]
        ax.scatter(100 * s.sr, 100 * s.g0, c=[acc_col[a] for a in s.acc], marker=mk, s=46,
                   ec=[C.INK if st.startswith("fixed") else "white" for st in s.status], lw=[1.3 if st.startswith("fixed") else 0.6 for st in s.status], zorder=4)
    ax.axhline(0, color=C.INK, lw=0.8); ax.set(xlabel="shared-root coefficient (points)", ylabel="same-month coefficient (points)")
    for k, (col, a) in enumerate((("sr", top), ("g0", rgt))):
        v = 100 * d[col]
        bins = np.linspace(v.min(), v.max(), 18)
        if col == "sr":
            a.hist(v, bins=bins, color=C.RED, alpha=0.75, ec="white")
        else:
            a.hist(v, bins=bins, color=C.BLUE, alpha=0.75, ec="white", orientation="horizontal")
    C.head(top, "a", f"All {len(d)} recorded specifications in the plane of the two coefficients", fs=8)
    h = [plt.Line2D([], [], marker="s", ls="", color=c, ms=7, label=f"accuracy control: {k}") for k, c in acc_col.items()]
    h += [plt.Line2D([], [], marker="o", ls="", mfc="white", mec=C.INK, ms=7, label="primary"), plt.Line2D([], [], marker="^", ls="", mfc="white", mec=C.INK, ms=7, label="expanded"),
          plt.Line2D([], [], marker="o", ls="", mfc=C.GREY, mec=C.INK, mew=1.4, ms=7, label="fixed before pair outcomes")]
    ax.legend(handles=h, loc="upper left", ncol=2, fontsize=C.f(5.6))
    # (b) choice strips
    dims = [("sample", "sample"), ("S2", "accuracy ≥ 0.30 (S2)"), ("strict", "strict root rule"), ("S1", "position rule (S1)"),
            ("acc", "accuracy control"), ("items", "item set"), ("se", "standard error"), ("status", "status")]
    rows = []
    for col, lab in dims:
        for lv in d[col].astype(str).unique():
            rows.append((lab, col, lv))
    gb = G[1].subgridspec(1, 2, wspace=0.05)
    rng = np.random.default_rng(0)
    for k, (val, title, col_) in enumerate((("sr", "Shared root", C.RED), ("g0", "Same month", C.BLUE))):
        bx = fig.add_subplot(gb[k])
        y = 0; yt, yl = [], []; prev = None
        for lab, col, lv in rows:
            if prev is not None and lab != prev:
                y += 0.6
            sel = d[d[col].astype(str) == lv]
            if (len(yt) and lab != prev) or not len(yt):
                if k == 0:
                    bx.text(0.01, y - 0.55, lab, transform=plt.matplotlib.transforms.blended_transform_factory(bx.transAxes, bx.transData),
                            ha="left", va="center", fontsize=C.f(5.8), color=C.INK, fontweight="bold")
            bx.scatter(100 * sel[val], y + rng.uniform(-0.18, 0.18, len(sel)), s=16, color=col_, alpha=0.7, ec="white", lw=0.3, zorder=3)
            yt.append(y); yl.append(f"{lv} ({len(sel)})"); prev = lab; y += 1
        bx.set_ylim(y, -1.1); bx.axvline(0, color=C.INK, lw=0.7); bx.grid(axis="y", visible=False)
        bx.set_yticks(yt, yl if k == 0 else [], fontsize=C.f(5.8))
        bx.set_xlabel(f"{title.lower()} coefficient (points)")
        C.head(bx, "b" if k == 0 else "", f"{title}: every specification, by choice", fs=7.4)
    title_above(fig, "Specification landscape: 52 recorded specifications (post hoc)")
    save(fig, "V13_spec", [p])


# ------------------------------------------------------------------ S12
def tree():
    d = R11._prepared(); pop = d["pop"].reset_index(drop=True)
    vc = pop.root.value_counts(); top7 = list(vc.index[:7])
    per = pd.PeriodIndex(pop["created_month"], freq="M"); mi = (per.year * 12 + per.month).to_numpy()
    mmin, mmax = mi[pop.root.isin(top7).to_numpy()].min(), mi[pop.root.isin(top7).to_numpy()].max()
    I, J, Y = np.asarray(d["i"]), np.asarray(d["j"]), np.asarray(d["y"])
    same = pop.root.to_numpy()[I] == pop.root.to_numpy()[J]
    mats = {}
    for r in top7:
        idx = pop.index[pop.root == r].to_numpy(); idx = idx[np.lexsort((pop.model.to_numpy()[idx], mi[idx]))]
        pos = {m: k for k, m in enumerate(idx)}; M = np.full((len(idx), len(idx)), np.nan)
        for a, b, v in zip(I[same], J[same], Y[same]):
            if a in pos and b in pos:
                M[pos[a], pos[b]] = M[pos[b], pos[a]] = v
        mats[r] = (idx, M)
    allv = np.concatenate([m[~np.isnan(m)] for _, m in mats.values()])
    norm = Normalize(np.floor(allv.min() * 10) / 10, np.ceil(allv.max() * 10) / 10)
    mnorm = Normalize(mmin, mmax); mcm = plt.get_cmap("cividis")
    fig = plt.figure(figsize=(W, 4.4))
    G = fig.add_gridspec(2, 4, hspace=0.32, wspace=0.28)
    for k, r in enumerate(top7):
        ax = fig.add_subplot(G[k // 4, k % 4]); idx, M = mats[r]; n = len(idx)
        im = ax.imshow(M, cmap="magma", norm=norm, interpolation="nearest", extent=(0, n, n, 0))
        for side in ("top", "left"):
            for q, m in enumerate(idx):
                col = mcm(mnorm(mi[m]))
                if side == "top":
                    ax.add_patch(Rectangle((q, -0.07 * n), 1, 0.055 * n, color=col, clip_on=False, lw=0))
                else:
                    ax.add_patch(Rectangle((-0.07 * n, q), 0.055 * n, 1, color=col, clip_on=False, lw=0))
        ax.set_xticks([]); ax.set_yticks([]); ax.set_xlim(0, n); ax.set_ylim(n, 0); ax.grid(False)
        ax.set_title(f"{short(r)}\n{n} models, {int(np.isfinite(M).sum() // 2)} pairs", fontsize=C.f(6.2), fontweight="bold", pad=9)
    lax = fig.add_subplot(G[1, 3]); lax.axis("off")
    cax = lax.inset_axes([0.05, 0.62, 0.9, 0.09]); cb = fig.colorbar(im, cax=cax, orientation="horizontal")
    cb.set_label("agreement on wrong options $a_{ij}$", fontsize=C.f(6))
    mx = lax.inset_axes([0.05, 0.22, 0.9, 0.09]); months = np.arange(mmin, mmax + 1)
    mx.imshow(months[None], cmap=mcm, norm=mnorm, aspect="auto", extent=(mmin - 0.5, mmax + 0.5, 0, 1))
    ticks = months[::3]; mx.set_xticks(ticks, [f"{(t - 1) // 12}-{(t - 1) % 12 + 1:02d}" for t in ticks], fontsize=C.f(5.4)); mx.set_yticks([])
    mx.set_xlabel("upload month (strips along each matrix)", fontsize=C.f(6))
    title_above(fig, "Agreement within the seven largest roots, models ordered by upload month (primary, descriptive)")
    save(fig, "V13_tree", [ROOT / "scripts/run_exp04_final.py"], note="prepared('primary'); same-root pairs of the seven roots with most models")


# ------------------------------------------------------------------ S17
def influence2():
    from .. import data
    d = data.csv("exp04_heterogeneity/delete_one_root.csv"); inf = data.csv("exp04_final/inference_audit.csv")
    full = inf[(inf.population == "primary") & (inf.term == "same_root") & inf.inference.str.contains("jackknife")].iloc[0]
    fullg = inf[(inf.population == "primary") & (inf.term == "gap0") & inf.inference.str.contains("jackknife")].iloc[0]
    lk = pd.read_csv(DATA / "fe2_leave_k.csv"); fu = data.csv("exp04_audit_followup/followup.csv"); r12 = data.csv("exp04_revision3/R12.csv")
    fig = plt.figure(figsize=(W, 7.6))
    G = fig.add_gridspec(2, 2, height_ratios=[1, 1.05], width_ratios=[1.15, 1], hspace=0.38, wspace=0.28)
    ax, top, rgt = marg(fig, G[0, 0], None)
    dev = np.hypot(100 * (d.same_root - full.estimate), 100 * (d.gap0 - fullg.estimate))
    sc = ax.scatter(100 * d.same_root, 100 * d.gap0, c=dev, cmap="magma_r", s=18, ec="white", lw=0.3, zorder=3)
    ax.axvline(100 * full.estimate, color=C.RED, lw=0.9, ls="--"); ax.axhline(100 * fullg.estimate, color=C.BLUE, lw=0.9, ls="--")
    ax.plot(100 * full.estimate, 100 * fullg.estimate, "*", ms=13, color="white", mec=C.INK, zorder=5)
    for i in dev.sort_values(ascending=False).head(4).index:
        ax.annotate(short(d.root[i])[:18], (100 * d.same_root[i], 100 * d.gap0[i]), xytext=(-8, -10) if d.same_root[i] > full.estimate else (8, -12), textcoords="offset points", ha="right" if d.same_root[i] > full.estimate else "left", fontsize=C.f(5.6),
                    arrowprops=dict(arrowstyle="-", lw=0.5, color=C.GREY))
    ax.set(xlabel="shared-root coefficient without the root", ylabel="same-month coefficient without the root")
    top.hist(100 * d.same_root, bins=40, color=C.RED, alpha=0.75); top.axvline(100 * full.estimate, color=C.RED, lw=0.9, ls="--")
    rgt.hist(100 * d.gap0, bins=40, color=C.BLUE, alpha=0.75, orientation="horizontal"); rgt.axhline(100 * fullg.estimate, color=C.BLUE, lw=0.9, ls="--")
    C.head(top, "a", f"Delete one root ({len(d)} roots)", fs=7.6, pad=6)
    C.statbox(ax, f"star: full sample ({100 * full.estimate:.1f}, {100 * fullg.estimate:.2f})\njackknife 95% CIs [{100 * full.ci_low:.1f}, {100 * full.ci_high:.1f}]\nand [{100 * fullg.ci_low:.1f}, {100 * fullg.ci_high:.1f}] are wider than the axes",
              loc="lower right", fs=5.6)
    # (b) leave-k
    gb = G[0, 1].subgridspec(2, 1, height_ratios=[1, 0.38], hspace=0.08)
    bx = fig.add_subplot(gb[0]); px = fig.add_subplot(gb[1], sharex=bx)
    for pop, col, dx in (("primary", C.RED, -0.13), ("expanded", C.BLUE, 0.13)):
        t = lk[lk.population == pop]
        for _, r in t.iterrows():
            band(bx, 100 * r.estimate, 100 * (r.estimate - Z * r.se), 100 * (r.estimate + Z * r.se), r.k + dx, col, False, 0.2)
        bx.plot(t.k + dx, 100 * t.estimate, "-o", color=col, ms=5.5, mec="white", zorder=4, label=pop)
        px.bar(t.k + dx, t.same_root_pairs, width=0.24, color=col, alpha=0.8)
    bx.legend(loc="upper left"); bx.set_ylabel("shared-root coef. (points)"); bx.tick_params(labelbottom=False); bx.grid(axis="x", visible=False)
    px.set_yscale("log"); px.set_ylabel("same-root\npairs", fontsize=C.f(6)); px.set_xlabel("k largest roots removed"); px.grid(axis="x", visible=False)
    px.set_xticks(range(6))
    order = {pp: [short(x) for x in lk[lk.population == pp].dropped.dropna().iloc[-1].split(";")] for pp in ("primary", "expanded")}
    px.text(0.0, -0.62, "removed in order. primary: " + ", ".join(order["primary"]) + "\nexpanded: " + ", ".join(order["expanded"]),
            transform=px.transAxes, ha="left", va="top", fontsize=C.f(5.0), color=C.GREY)
    C.head(bx, "b", "Removing the largest roots", fs=7.6)
    # (c) checks forest
    cx = fig.add_subplot(G[1, :])
    rows = []
    for samp in ("primary", "expanded"):
        for _, r in fu[(fu.term == "same_root") & (fu["sample"] == samp)].iterrows():
            rows.append((samp, r.check, r.estimate, r.ci_lo, r.ci_hi, C.RED if "pre-specified" in r.check else C.ORANGE))
    for _, r in r12[(r12["sample"] == "primary") & (r12.term == "same_root") & r12.inference.eq("jackknife")].iterrows():
        # 23 Dec 2026 (review fix): the result file labels the Redux set "(5,700)"; the exact count is 5,698
        # (results/exp04_revision3/info_R12.json: items in Redux, all flags), as in the text.
        rows.append(("primary, MMLU-Redux item sets", r.analysis.replace("(5,700)", "(5,698)"), r.estimate, r.ci95_low, r.ci95_high, C.PURPLE))
    y = 0; yt, yl = [], []; prev = None; starts = []
    for g, l, e, lo, hi, col in rows:
        if g != prev:
            if prev is not None: y += 0.9
            starts.append((g, y))
        band(cx, 100 * e, 100 * lo, 100 * hi, y, col, True, 0.55)
        cx.plot(100 * e, y, "o", color=col, ms=6, mec="white", zorder=4)
        cx.text(100 * hi + 0.25, y, f"{100 * e:.1f} [{100 * lo:.1f}, {100 * hi:.1f}]", va="center", fontsize=C.f(5.6))
        yt.append(y); yl.append(l if len(l) < 60 else l[:58] + "…"); prev = g; y += 1
    for k, (g, y0) in enumerate(starts):
        y1 = starts[k + 1][1] - 0.9 if k + 1 < len(starts) else y - 1
        if k % 2 == 0: cx.axhspan(y0 - 0.6, y1 + 0.6, color=C.PANEL_BG, zorder=0)
        cx.text(1.0, y0 - 0.15, g, transform=plt.matplotlib.transforms.blended_transform_factory(cx.transAxes, cx.transData), ha="right", va="center",
                fontsize=C.f(6.2), fontweight="bold", color=C.GREY)
    cx.axvline(100 * full.estimate, color=C.RED, lw=0.8, ls=":")
    cx.set_yticks(yt, yl, fontsize=C.f(5.8)); cx.set_ylim(y - 0.3, -1.0); cx.grid(axis="y", visible=False); cx.set_xlim(9.5, 22.5)
    cx.set_xlabel("shared-root coefficient (points), jackknife 95% CI")
    C.head(cx, "c", "Substantive checks (red: pre-specified model; orange: audit checks; purple: item sets)", fs=7.6)
    title_above(fig, "Influence of single roots and of data checks (post hoc)")
    save(fig, "V13_influence2", [RES / "exp04_heterogeneity/delete_one_root.csv", RES / "exp04_final/inference_audit.csv", DATA / "fe2_leave_k.csv",
                                 RES / "exp04_audit_followup/followup.csv", RES / "exp04_revision3/R12.csv"])


# ------------------------------------------------------------------ S18
def hetero():
    from .. import data
    from . import rd7_lineage as L
    cells = pd.read_csv(V3 / "rd_a_cells.csv"); groups = pd.read_csv(V3 / "rd_a_groups.csv"); pr = pd.read_csv(DATA / "fe6_per_root.csv")
    pri = data.csv("exp04_final/prereg_12.csv").query("analysis == 'primary' and term == 'same_root'").estimate.iloc[0]
    cat = L.mmlu_category(); colmap = {"STEM": C.BLUE, "humanities": C.RED, "social sciences": C.GREEN, "other": C.ORANGE}
    gcol = plt.get_cmap("tab10")
    fig = plt.figure(figsize=(W, 7.4))
    G = fig.add_gridspec(2, 2, height_ratios=[1, 1.15], width_ratios=[1, 1.1], hspace=0.42, wspace=0.42)
    # (a) funnel
    ax = fig.add_subplot(G[0, 0]); big = pr[pr.pairs >= 10]
    se = np.linspace(0, 1.05 * 100 * big.se.max(), 50)
    ax.fill_betweenx(se, 100 * pri - Z * se, 100 * pri + Z * se, color=C.PANEL_BG, zorder=0)
    ax.plot(100 * pri - Z * se, se, color=C.GREY, lw=0.8, ls="--"); ax.plot(100 * pri + Z * se, se, color=C.GREY, lw=0.8, ls="--")
    ax.axvline(100 * pri, color=C.RED, lw=1)
    s = ax.scatter(100 * big.estimate, 100 * big.se, s=20 + 300 * np.sqrt(big.pairs / big.pairs.max()), color=C.PURPLE, alpha=0.75, ec="white", lw=0.6, zorder=3)
    for (_, r), off in zip(big.nlargest(4, "pairs").iterrows(), ((30, -14), (30, 6), (-30, 18), (30, 14))):
        ax.annotate(short(r.root), (100 * r.estimate, 100 * r.se), xytext=off, textcoords="offset points", fontsize=C.f(5.6), ha="left" if off[0] > 0 else "right",
                    arrowprops=dict(arrowstyle="-", lw=0.5, color=C.GREY))
    ax.plot(100 * pr[pr.pairs < 10].estimate, np.full((pr.pairs < 10).sum(), 0), "|", color=C.GREY, ms=7, clip_on=False)
    ax.invert_yaxis(); ax.set(xlabel="shared-root coefficient (points)", ylabel="model-level SE (points)")
    C.head(ax, "a", f"Funnel: {len(big)} roots with ≥ 10 pairs", fs=7.6)
    C.statbox(ax, f"bubble area: same-root pairs\nred line: pair-weighted {100 * pri:.1f}; dashed: ±1.96 SE\nticks at top: {int((pr.pairs < 10).sum())} roots with < 10 pairs", loc="lower left", fs=5.6)
    # (b) group forest with pairs track
    gb = G[0, 1].subgridspec(1, 2, width_ratios=[1, 0.35], wspace=0.05)
    bx = fig.add_subplot(gb[0]); tx = fig.add_subplot(gb[1], sharey=bx)
    yy = np.arange(len(groups))
    for k, r in groups.iterrows():
        if k % 2 == 0: bx.axhspan(k - 0.5, k + 0.5, color=C.PANEL_BG, zorder=0)
        band(bx, 100 * r.estimate, 100 * (r.estimate - Z * r.se), 100 * (r.estimate + Z * r.se), k, gcol(k), True, 0.55)
        bx.plot(100 * r.estimate, k, "D", color=gcol(k), ms=6, mec="white", zorder=4)
        tx.barh(k, r.same_root_pairs, color=gcol(k), height=0.6); tx.text(r.same_root_pairs * 1.1, k, f"{int(r.same_root_pairs)}", va="center", fontsize=C.f(5.4))
    bx.axvline(100 * pri, color=C.RED, lw=0.9, ls="--")
    bx.set_yticks(yy, [g if len(g) < 22 else "56 other roots" for g in groups.group], fontsize=C.f(5.8)); bx.set_ylim(len(groups) - 0.5, -0.5)
    bx.grid(axis="y", visible=False); bx.set_xlabel("shared-root coef. (95% CI)")
    tx.set_xscale("log"); tx.tick_params(labelleft=False); tx.grid(axis="y", visible=False); tx.set_xlabel("pairs"); tx.set_xlim(10, 6000)
    C.head(bx, "b", "Root groups", fs=7.6)
    # (c) subject caterpillar with group cells
    cx = fig.add_subplot(G[1, :])
    c = cells.sort_values("pooled").reset_index(drop=True); x = np.arange(len(c)); masked = 0
    for k, r in c.iterrows():
        band(cx, 100 * r.pooled, 100 * (r.pooled - Z * r.pooled_se), 100 * (r.pooled + Z * r.pooled_se), k, colmap[cat[r.subject]], False, 0.62)
        for g in range(len(groups)):
            if r[f"n_{g}"] < 20:
                masked += 1; continue
            cx.plot(k + (g - 3.5) * 0.07, 100 * r[f"est_{g}"], ".", ms=3.6, color=gcol(g), alpha=0.85, zorder=3)
    cx.plot(x, 100 * c.pooled, "o", ms=4.5, color="white", mec=C.INK, mew=0.8, zorder=5)
    cx.axhline(0, color=C.INK, lw=0.7)
    cx.set_xticks(x, [s.replace("_", " ") for s in c.subject], rotation=90, fontsize=C.f(5.0)); cx.set_xlim(-0.8, len(c) - 0.2)
    for tl, s_ in zip(cx.get_xticklabels(), c.subject): tl.set_color(colmap[cat[s_]])
    cx.set_ylabel("shared-root coefficient (points)"); cx.grid(axis="x", visible=False)
    h = [Patch(color=v, label=k) for k, v in colmap.items()] + [plt.Line2D([], [], marker="o", ls="", mfc="white", mec=C.INK, label="all roots (95% CI band)")]
    h += [plt.Line2D([], [], marker=".", ls="", color=gcol(g), ms=8, label=n if len(n) < 20 else "56 other roots") for g, n in enumerate(groups.group)]
    cx.legend(handles=h, ncol=5, loc="upper left", fontsize=C.f(5.2), columnspacing=0.8)
    cx.set_ylim(cx.get_ylim()[0], cx.get_ylim()[1] * 1.42)
    C.head(cx, "c", f"57 subjects: all-roots estimate and root-group estimates ({masked} cells with < 20 pairs omitted)", fs=7.2)
    assert masked == 12, masked
    title_above(fig, "Heterogeneity of the lineage association across roots and subjects (primary, post hoc, exploratory)")
    save(fig, "V13_hetero", [V3 / "rd_a_cells.csv", V3 / "rd_a_groups.csv", DATA / "fe6_per_root.csv"])


# ------------------------------------------------------------------ S19
def flow():
    from . import rd10_supplement as R10
    c, inputs = R10.flow_counts(); M, extra = R10.flow_models(); C.apply()
    fig = plt.figure(figsize=(W, 5.6))
    G = fig.add_gridspec(1, 2, width_ratios=[1.55, 1], wspace=0.06)
    gl = G[0].subgridspec(1, 2, width_ratios=[1, 0.32], wspace=0.04)
    ax = fig.add_subplot(gl[0]); mx = fig.add_subplot(gl[1], sharey=ax)
    stages = ["planned", "result row", "JSONL file", "item check", "validated"]
    fcol = {"bf16": C.BLUE, "4bit": C.PURPLE, "imputed": C.GREY}
    n = len(M); yy = np.arange(n)
    for k, r in M.iterrows():
        reach = 0 if not r.recorded else (2 if r.distinct == 1 else 3)
        col = fcol.get(r.fid, C.GREY)
        if k % 2 == 0: ax.axhspan(k - 0.5, k + 0.5, color=C.PANEL_BG, zorder=0)
        ax.plot([0, reach], [k, k], color=col, lw=2.4, solid_capstyle="round", zorder=2)
        ax.scatter(range(reach + 1), [k] * (reach + 1), s=30, color=col, ec="white", lw=0.6, zorder=3,
                   marker="o" if r.manifest else "D")
        ax.plot(reach + 1, k, "x", color=C.RED, ms=6.5, mew=1.6, zorder=4)
        if r.recorded:
            ax.text(3.22, k, f"{r.distinct} distinct", fontsize=C.f(4.8), color=C.RED, ha="left", va="center")
    ax.set_xticks(range(5), stages, fontsize=C.f(6.2)); ax.xaxis.tick_top(); ax.set_xlim(-0.4, 4.4)
    ax.set_yticks(yy, M.model, fontsize=C.f(5.4)); ax.set_ylim(n - 0.5, -0.5); ax.grid(False)
    for xv in range(5): ax.axvline(xv, color="#DDDDDD", lw=0.6, zorder=1)
    mins = M.minutes.fillna(0).to_numpy()
    for k, (v, f, r) in enumerate(zip(mins, M.fid, M.recorded)):
        mx.barh(k, v, color=fcol.get(f, C.GREY), alpha=0.9 if r else 0.35, height=0.66)
    for k, v in enumerate(mins):
        if v > 0: mx.text(v + 2, k, f"{v:.0f}", va="center", fontsize=C.f(4.8))
    mx.tick_params(labelleft=False); mx.grid(axis="y", visible=False); mx.set_xlabel("planned GPU-min"); mx.set_xlim(0, mins.max() * 1.45)
    h = [plt.Line2D([], [], color=v, lw=2.4, label=k) for k, v in fcol.items()] + [plt.Line2D([], [], marker="x", ls="", color=C.RED, mew=1.6, label="stops here"),
                                                                                    plt.Line2D([], [], marker="D", ls="", color=C.GREY, label="imputation only")]
    ax.legend(handles=h, loc="upper left", bbox_to_anchor=(0, -0.01), ncol=3, fontsize=C.f(5.4), frameon=False)
    C.head(ax, "a", "Each planned model's path", fs=7.6, pad=18)
    # (b) funnel
    gr = G[1].subgridspec(2, 1, height_ratios=[1.35, 1], hspace=0.35)
    bx = fig.add_subplot(gr[0])
    st = [("candidates", c["cand"]), ("G3-selected", c["roster"]), ("GPU manifest", c["manifest"]), ("result rows", c["rows"]),
          ("JSONL files", c["jsonl"]), ("passed item check", c["jsonl"] - c["failed"]), ("validated", c["valid"])]
    cm = LinearSegmentedColormap.from_list("f", [C.BLUE, C.RED])
    for k, (lab, v) in enumerate(st):
        col = cm(k / (len(st) - 1))
        bx.barh(k, v, left=-v / 2, color=col, height=0.78)
        if k: bx.add_patch(plt.Polygon([(-st[k - 1][1] / 2, k - 1 + 0.39), (st[k - 1][1] / 2, k - 1 + 0.39), (v / 2, k - 0.39), (-v / 2, k - 0.39)], color=col, alpha=0.18, lw=0))
        bx.text(max(v / 2, 1) + 1.5, k, f"{v} {lab}" + (f" (−{st[k - 1][1] - v})" if k and st[k - 1][1] > v else ""), va="center", fontsize=C.f(6), fontweight="bold", color=col)
    bx.set_yticks([]); bx.set_ylim(len(st) - 0.5, -0.6); bx.set_xlim(-c["cand"] / 2 - 1, c["cand"] / 2 + 34)
    bx.set_xticks([]); bx.grid(False); [bx.spines[s].set_visible(False) for s in ("top", "right", "bottom", "left")]
    C.head(bx, "b", "Models at each stage", fs=7.6)
    # (c) planned compute
    cx = fig.add_subplot(gr[1])
    tot, un = float(c["min"].replace(",", "")), float(c["unrun"].replace(",", ""))
    cx.pie([tot - un, un], colors=[C.BLUE, "#E6E6E6"], startangle=90, counterclock=False, wedgeprops=dict(width=0.36, ec="white"))
    cx.text(0, 0.05, f"{c['pct']}%", ha="center", va="center", fontsize=C.f(9), fontweight="bold", color=C.INK)
    cx.text(0, -0.22, "never run", ha="center", fontsize=C.f(5.8), color=C.GREY)
    cx.text(1.3, 0.25, f"planned: {c['min']} GPU-min", fontsize=C.f(6), va="center")
    cx.text(1.3, -0.15, f"of which {c['unrun']} min belong\nto the {c['missing']} models never run", fontsize=C.f(6), va="center", color=C.GREY)
    cx.set_xlim(-1.1, 3.6); cx.set_aspect("equal")
    C.head(cx, "c", "Planned compute", fs=7.6)
    title_above(fig, "From planned models to validated measurements (earlier per-model design)")
    save(fig, "V13_flow", inputs + extra, counts=c)


# ------------------------------------------------------------------ S20
def integrity():
    m = _rpa(); _, _, _, _, res, _ = m.load(); d, info = m.jsonl_integrity(res); d = d.sort_values("csv_acc", ascending=False).reset_index(drop=True); C.apply()
    n = len(d); L = list(m.LETTERS)
    oc = [C.RED, C.BLUE, C.GREEN, C.ORANGE]
    fig = plt.figure(figsize=(W, 4.8))
    G = fig.add_gridspec(1, 3, width_ratios=[1.3, 1.25, 0.5], wspace=0.12)
    ax = fig.add_subplot(G[0]); yy = np.arange(n + 2)
    rows = [d[[f"frac_pred_{k}" for k in L]].to_numpy()[i] for i in range(n)] + [None, np.array(info["gold_share"])]
    for i, fr in enumerate(rows):
        if fr is None: continue
        left = 0
        for j, v in enumerate(fr):
            ax.barh(i, v, left=left, color=oc[j], height=0.7, ec="white", lw=0.4)
            if v > 0.12: ax.text(left + v / 2, i, f"{L[j]} {100 * v:.1f}%" if i == n + 1 else f"{L[j]} {100 * v:.0f}%", ha="center", va="center", fontsize=C.f(5.6), color="white", fontweight="bold")
            left += v
    ax.set_yticks(yy, list(d.full_name) + ["", "gold answers"], fontsize=C.f(5.6)); ax.set_ylim(n + 1.6, -0.6); ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", "25", "50", "75", "100%"]); ax.grid(axis="y", visible=False); ax.set_xlabel("share of items by predicted option")
    C.head(ax, "a", "Predicted option per file", fs=7.6)
    bx = fig.add_subplot(G[1])
    for i, r in d.iterrows():
        bx.plot([0, 1], [r.jsonl_accuracy, r.csv_acc], color=C.GREY, lw=0.8, alpha=0.7)
    bx.scatter(np.zeros(n), d.jsonl_accuracy, marker="s", s=40, color=C.RED, zorder=3, label="implied by the per-item file")
    bx.scatter(np.ones(n), d.csv_acc, s=34, color=C.BLUE, zorder=3, label="lm-eval aggregate (result CSV)")
    vals = d.csv_acc.to_numpy(); last = None
    for i in np.argsort(-vals):
        if vals[i] >= 0.26 and (last is None or last - vals[i] > 0.014):
            bx.text(1.05, vals[i], d.full_name[i], fontsize=C.f(4.8), va="center", color=C.GREY); last = vals[i]
    low = d[d.csv_acc < 0.26]
    bx.text(1.05, 0.243, f"{len(low)} files: {low.csv_acc.min():.3f}–{low.csv_acc.max():.3f}", fontsize=C.f(4.8), va="bottom", color=C.GREY)
    bx.axhline(info["gold_share"][0], color=C.RED, lw=0.8, ls=":"); bx.axhline(0.25, color=C.GREY, lw=0.8, ls=":")
    bx.text(-0.5, info["gold_share"][0] - 0.004, f"gold-A share {info['gold_share'][0]:.4f}", ha="left", va="top", fontsize=C.f(5.4), color=C.RED)
    bx.text(-0.5, 0.254, "chance 0.25", ha="left", va="bottom", fontsize=C.f(5.4), color=C.GREY)
    bx.set_xlim(-0.55, 1.75); bx.set_xticks([0, 1], ["per-item\nfile", "result\nCSV"]); bx.set_ylabel(""); bx.grid(axis="x", visible=False)
    bx.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), fontsize=C.f(5.4), ncol=1)
    C.head(bx, "b", "Two accuracies", fs=7.6)
    cx = fig.add_subplot(G[2]); lp = d.logprobs_per_item.astype(int)
    for i, v in enumerate(lp):
        for q in range(4):
            cx.add_patch(Rectangle((q + 0.08, i - 0.32), 0.84, 0.64, color=C.RED if q < v else "white", ec=C.RED, lw=0.6))
    cx.set_xlim(0, 4); cx.set_ylim(n + 1.6, -0.6); cx.set_yticks([]); cx.set_xticks([0.5, 1.5, 2.5, 3.5], ["1", "2", "3", "4"]); cx.grid(False)
    cx.set_xlabel("scores stored per item\n(filled) of 4 needed")
    C.head(cx, "c", "Scores", fs=7.6)
    title_above(fig, f"Per-item prediction audit: {n} files × {info['n_items']:,} MMLU items (artifact check, not model performance)")
    save(fig, "V13_integrity", [ROOT / "scripts/make_runpod_audit.py"])


# ------------------------------------------------------------------ S21
def design():
    m = _rpa(); _, _, _, _, res, _ = m.load(); rem = m.reml_diagnostics(m.design_rank(), res)
    pg = pd.read_csv(RES / "precision_gate/summary.csv"); g3 = m.parse_g3(); C.apply()
    fig = plt.figure(figsize=(W, 3.6))
    G = fig.add_gridspec(1, 3, width_ratios=[1.15, 1, 1.15], wspace=0.55)
    ax = fig.add_subplot(G[0]); cand = g3.dropna(subset=["bias_A_1000"]).reset_index(drop=True)
    seen, labs = {}, []
    for _, r in cand.iterrows():
        k = seen.get(r.n, 0); seen[r.n] = k + 1; labs.append(f"n={r.n} ({'ab'[k]})")
    ax.axvspan(0, 4, color="#EAF4EA", zorder=0); ax.axvspan(4, 5, color="#FFF4E0", zorder=0); ax.axvspan(5, 6.5, color="#FBE9E7", zorder=0)
    for i, r in cand.iterrows():
        a, b = abs(r.bias_A_1000), abs(r.bias_B_1000)
        ax.plot([a, b], [i, i], color=C.GREY, lw=1.6, zorder=2)
        ax.plot(a, i, "o", color=C.BLUE, ms=7, mec="white", zorder=3); ax.plot(b, i, "s", color="#8FA8C8", ms=6.5, mec="white", zorder=3)
        ax.text(1.03, i, "accepted" if r.passes else "rejected", transform=plt.matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData), ha="left", va="center", fontsize=C.f(5.6), color=C.GREEN if r.passes else C.RED, fontweight="bold")
    ax.set_yticks(range(len(cand)), labs, fontsize=C.f(5.8)); ax.set_ylim(len(cand) - 0.5, -0.5); ax.set_xlim(0, 6.5); ax.grid(axis="y", visible=False)
    ax.set_xlabel("|era-share bias| at 1000 reps (pp)")
    ax.text(2, len(cand) - 0.3, "within margin 4", ha="center", fontsize=C.f(5.2), color=C.GREEN); ax.text(5.75, len(cand) - 0.3, "over bar 5", ha="center", fontsize=C.f(5.2), color=C.RED)
    ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=C.BLUE, label="scenario A"), plt.Line2D([], [], marker="s", ls="", color="#8FA8C8", label="scenario B")],
              loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, fontsize=C.f(5.6))
    C.head(ax, "a", "G3 gate (simulated)", fs=7.6)
    bx = fig.add_subplot(G[1]); sel = pg.set_index("design").loc[["obs16", "sel22", "cand47"]]; lab = ["16 recorded", "22 selected", "47 candidates"]
    for i, (_, r) in enumerate(sel.iterrows()):
        bx.barh(i, 0.38, color="#F3F3F3", height=0.7); bx.barh(i, 0.10, color="#DCEFDC", height=0.7)
        bx.barh(i, r.worst_share_rmse_mc, color=C.RED if r.worst_share_rmse_mc > 0.10 else C.BLUE, height=0.32)
        bx.text(r.worst_share_rmse_mc + 0.008, i, f"{r.worst_share_rmse_mc:.2f}", va="center", fontsize=C.f(6.2), fontweight="bold")
        bx.text(0.37, i + 0.28, f"rank {int(r.fe_rank)} of {int(r.fe_p)}", ha="right", va="center", fontsize=C.f(5.2), color=C.GREY)
    bx.axvline(0.10, color=C.INK, lw=1.0, ls="--"); bx.text(0.102, -0.5, "0.10 bar", fontsize=C.f(5.4), va="bottom")
    bx.set_yticks(range(3), lab, fontsize=C.f(6)); bx.set_ylim(2.5, -0.65); bx.set_xlim(0, 0.38); bx.grid(axis="y", visible=False)
    bx.set_xlabel("worst-case RMSE of a share")
    C.head(bx, "b", "Precision gate (sim.)", fs=7.6)
    cx = fig.add_subplot(G[2]); g = np.array(rem["profile_grid_variance"]); cut = rem["profile_cutoff_95"]
    cx.axhspan(0, cut, color="#EAF4EA", zorder=0)
    for k, (nm, col) in enumerate((("family", C.BLUE), ("era", C.GREEN))):
        yv = np.array(rem["profile_drop"][nm]); cx.plot(g, yv, color=col, lw=1.8, label=f"{nm} variance"); cx.fill_between(g, yv, alpha=0.12, color=col)
    cx.axhline(cut, color=C.INK, lw=0.9, ls="--"); cx.text(g[0] * 1.3, cut + 0.1, f"95% profile cut-off ({cut:.2f})", fontsize=C.f(5.6))
    cx.text(g[0] * 1.3, cut / 2, "not rejected", fontsize=C.f(5.8), color=C.GREEN, style="italic", va="center")
    cx.set_xscale("log"); cx.set_xlim(g[0], g[-1]); cx.set_ylim(0, 4.2); cx.set_xlabel("variance component value"); cx.set_ylabel("drop in restricted log-lik.")
    cx.legend(loc="upper left", fontsize=C.f(5.6))
    C.head(cx, "c", "Profile, 16-model design", fs=7.6)
    title_above(fig, "Why the planned per-model design could not deliver variance shares", fs=9)
    save(fig, "V13_design", [RES / "precision_gate/summary.csv", ROOT / "scripts/make_runpod_audit.py"])


# ------------------------------------------------------------------ S22
def flow2():
    fl = pd.read_csv(RES / "exp04_final/model_flow.csv"); ex = pd.read_csv(RES / "exp04_final/sample_exclusions.csv").set_index("category")
    prim = [fl.primary[0], fl.primary[1], fl.primary[3], fl.primary[4], fl.primary[5]]
    expd = [fl.expanded[0], fl.expanded[2], fl.expanded[3], fl.expanded[4], fl.expanded[5]]
    for vals, s in ((prim, "primary"), (expd, "expanded")):
        assert vals[2] == ex[s].sum(), s
    stages = ["leaderboard\n(de-duplicated)", "lineage-eligible\n(declared root)", "frozen sample\n(≤ 40 per root)", "validated answers\n(analysed)", "strict subset\n(verified base)"]
    fig = plt.figure(figsize=(W, 3.9))
    G = fig.add_gridspec(1, 2, width_ratios=[1.6, 1], wspace=0.25)
    ax = fig.add_subplot(G[0]); x = np.arange(5)
    for vals, col, lab, dy in ((prim, C.BLUE, "primary", 0.84), (expd, C.TEAL, "expanded", 1.13)):
        ax.fill_between(x, 1, vals, color=col, alpha=0.12, step=None)
        ax.plot(x, vals, "-o", color=col, lw=2.2, ms=8, mec="white", label=lab, zorder=3)
        for k, v in enumerate(vals):
            if k == 0 and lab == "expanded": continue
            ax.text(k, v * dy if k else v * 1.3, f"{int(v):,}", ha="center", va="bottom" if dy > 1 or k == 0 else "top", fontsize=C.f(6.4), color=col, fontweight="bold")
    ax.set_yscale("log"); ax.set_ylim(300, 15000); ax.set_xticks(x, stages, fontsize=C.f(5.8)); ax.set_xlim(-0.35, 4.35)
    ax.set_ylabel("models (log scale)"); ax.legend(loc="upper right"); ax.grid(axis="x", visible=False)
    C.head(ax, "a", "Models remaining at each stage", fs=7.6)
    bx = fig.add_subplot(G[1])
    parts = [("validated, strict", lambda s, v: v[4], C.BLUE), ("validated, not strict", lambda s, v: v[3] - v[4], "#9DC3E6"),
             ("no complete run", lambda s, v: ex.loc["no_complete_run", s], C.ORANGE), ("repository missing", lambda s, v: ex.loc["repo_missing", s], C.RED),
             ("schema error", lambda s, v: ex.loc["schema_error", s], C.PURPLE)]
    for i, (s, v) in enumerate((("primary", prim), ("expanded", expd))):
        left = 0
        for lab, f, col in parts:
            w = float(f(s, v)); bx.barh(i, w, left=left, color=col, height=0.55, ec="white", lw=0.5, label=lab if i == 0 else None)
            if w / v[2] > 0.06: bx.text(left + w / 2, i, f"{int(w)}", ha="center", va="center", fontsize=C.f(6), color="white", fontweight="bold")
            left += w
        exc = int(v[2] - v[3]); bx.text(left + 15, i, f"{int(v[2])}\n({exc} excluded)", va="center", fontsize=C.f(5.8))
    bx.set_yticks([0, 1], ["primary", "expanded"]); bx.set_ylim(1.5, -1.5); bx.set_xlim(0, 1250); bx.grid(axis="y", visible=False)
    bx.set_xlabel("models in the frozen sample")
    bx.legend(loc="upper left", ncol=2, fontsize=C.f(5.4))
    C.head(bx, "b", "Fate of the frozen sample", fs=7.6)
    title_above(fig, "Sample attrition from the leaderboard to the analysed cohorts")
    save(fig, "V13_flow2", [RES / "exp04_final/model_flow.csv", RES / "exp04_final/sample_exclusions.csv"])


ALL = {"spec": spec, "tree": tree, "influence2": influence2, "hetero": hetero, "flow": flow, "integrity": integrity, "design": design, "flow2": flow2}

if __name__ == "__main__":
    C.FS, C.FLOOR = 1.15, 6.0
    C.apply()
    for k in (sys.argv[1:] or ALL):
        C.FS, C.FLOOR = 1.15, 6.0
        ALL[k]()
        plt.close("all")
    print("\n".join(DONE))
