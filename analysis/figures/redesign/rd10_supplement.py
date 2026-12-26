"""Round-10: four supplementary figures redrawn in the round-6 reference style (common6), at the author's request
(22 Dec 2026). Data and numbers are unchanged; only the drawing differs.

  V10_flow        <- scripts/make_runpod_audit.py::fig_flow     (counts recomputed from the same coverage files)
  V10_accuracy    <- analysis/figures/fe4_accuracy.py           (same compute(); density-coloured scatter)
  V10_influence   <- scripts/make_advanced_figures_v2.py::fig_v2_influence_inference (same CSVs)
  V10_definition  <- analysis/figures/redesign/rd_p_definition.py (same HYPOTHETICAL toy data)

Panel (c) of V10_influence: since 23 Dec 2026 computed from delete_one_root.csv and the primary roster (the earlier
hard-coded shares mixed two ranking rules).
Run: python -m analysis.figures.redesign.rd10_supplement
"""
from __future__ import annotations

import importlib.util
import json
import re
from itertools import combinations

import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch, Rectangle

from .. import style
from ..style import plt
from . import common6 as C
from . import rd_p_definition as P

OUT = style.OUT / "redesign_v10"
OUT.mkdir(parents=True, exist_ok=True)
ROOT = style.ROOT
RES = ROOT / "results"


def save(fig, name, inputs, **extra):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    man = {"figure_id": name, "script": "analysis/figures/redesign/rd10_supplement.py", "style": "common6 (round 6 reference style)",
           "inputs": [{"path": str(p.relative_to(ROOT)), "sha256": style.sha256(p)} for p in inputs], "git_commit": style.git_commit(), **extra}
    (OUT / f"{name}.manifest.json").write_text(json.dumps(man, indent=2, default=str) + "\n")


# ------------------------------------------------------------------ 1. execution flow (RunPod audit)
def flow_counts():
    spec = importlib.util.spec_from_file_location("rpa", ROOT / "scripts/make_runpod_audit.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    mvp, manifest, plan, cost, res, lb = m.load()
    integ, _ = m.jsonl_integrity(res)
    mac = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", (ROOT / "paper/tables/runpod_numbers.tex").read_text()))
    miss = set(manifest.full_name) - set(res.full_name)
    c = {"cand": len(mvp), "roster": int(mvp.kept.sum()), "manifest": len(manifest), "imp": int((plan.fidelity == "imputed").sum()),
         "imp_done": 0, "rows": len(res), "bf16": int((res.fidelity == "bf16").sum()), "four": int((res.fidelity == "4bit").sum()),
         "jsonl": len(list(m.SAMPLES.glob("*.jsonl"))), "failed": int((integ.n_distinct_predicted == 1).sum()), "valid": 0,
         "missing": len(miss), "nf4_plan": int((plan.fidelity == "4bit").sum()),
         "nf4_done": int(((plan.fidelity == "4bit") & plan.full_name.isin(res.full_name)).sum()),
         "min": mac["rpMin"], "unrun": mac["rpUnrunMin"], "pct": mac["rpUnrunPct"]}
    # must agree with the macros the paper prints
    for k, mk in (("cand", "rpCand"), ("roster", "rpRoster"), ("manifest", "rpManifest"), ("imp", "rpImpute"), ("rows", "rpRows"),
                  ("bf16", "rpBf"), ("four", "rpFour"), ("failed", "rpFailed"), ("missing", "rpMissing")):
        assert str(c[k]) == mac[mk], (k, c[k], mac[mk])
    return c, [m.COV / "minimum_valid_population.csv", m.COV / "a100_full_subset.csv", m.COV / "trait_definition.csv",
               ROOT / "datasets/phase2_eval_results.csv", ROOT / "paper/tables/runpod_numbers.tex"]


def flow_models():
    """Per-model status of the 20 manifest models and the 2 imputation-only models (same files as flow_counts)."""
    spec = importlib.util.spec_from_file_location("rpa", ROOT / "scripts/make_runpod_audit.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    mvp, manifest, plan, cost, res, lb = m.load()
    integ = m.jsonl_integrity(res)[0].set_index("full_name")
    pl = plan.set_index("full_name")
    names = list(manifest.full_name) + [n for n in pl.index[pl.fidelity == "imputed"] if n not in set(manifest.full_name)]
    rows = []
    for n in names:
        rec = n in set(res.full_name)
        rows.append({"model": n, "family": pl.family.get(n, ""), "fid": pl.fidelity.get(n, ""), "manifest": n in set(manifest.full_name),
                     "recorded": rec, "jsonl": rec, "distinct": int(integ.n_distinct_predicted.get(n, 0)) if rec else 0,
                     "minutes": float(cost.est_minutes_single_gpu.get(n, np.nan))})
    return pd.DataFrame(rows), [m.COV / "gpu_cost_estimate.csv"]


def flow():
    c, inputs = flow_counts()
    M, extra = flow_models()
    C.combined()
    fig = plt.figure(figsize=(7.16, 4.7))
    g = fig.add_gridspec(2, 2, height_ratios=[0.8, 1.05], width_ratios=[2.35, 1], hspace=0.34, wspace=0.28,
                         left=0.02, right=0.985, top=0.95, bottom=0.07)
    # (a) flow, compact
    ax = fig.add_subplot(g[0, :]); ax.set_xlim(0, 100); ax.set_ylim(4, 54); ax.axis("off")
    C.head(ax, "a", "Planned versus executed evaluation of the earlier per-model design", x=0.0, y=0.98, fs=6.8)
    ax.add_patch(FancyBboxPatch((0.3, 8), 53.5, 40, boxstyle="round,pad=0,rounding_size=1", fc=C.PANEL_BG, ec="#B7CDE3", lw=0.6))
    ax.add_patch(FancyBboxPatch((55, 8), 44.7, 40, boxstyle="round,pad=0,rounding_size=1", fc="#FBEFEC", ec="#E7C1B9", lw=0.6))
    ax.text(1.2, 45.3, "TARGET POPULATION (design)", fontsize=5.2, fontweight="bold", color=C.PRE)
    ax.text(56, 45.3, "EXECUTION POPULATION (what exists)", fontsize=5.2, fontweight="bold", color=C.RED)
    for x, tl in ((8.5, "candidates"), (26, "G3 selection"), (44, "planned run"), (66, "recorded"), (88, "integrity check")):
        ax.text(x, 50.5, tl, ha="center", fontsize=5.4, fontweight="bold", color="#555555")
    N = lambda x, y, w, h, tt, s, col, **k: C.node(ax, x, y, w, h, tt, s, col, fs=6.2, sfs=4.7, **k)
    N(2, 28, 13, 12, str(c["cand"]), "candidate\nmodels", C.PRE)
    N(19.5, 28, 13, 12, str(c["roster"]), "G3-selected\nroster", C.PRE)
    N(19.5, 13, 13, 9, str(c["cand"] - c["roster"]), "not selected", C.GREY, dashed=True, light=True)
    N(37, 30, 14, 11, str(c["manifest"]), "planned GPU\nmanifest", C.PRE)
    N(37, 13, 14, 11, str(c["imp"]), "imputation only\n(no GPU)", C.PRE, dashed=True, light=True)
    N(58, 33, 16, 9, str(c["rows"]), f"result rows ({c['bf16']} bf16, {c['four']} 4-bit)", "#555555")
    N(58, 21.5, 16, 9, str(c["missing"]), f"never run (NF4 {c['nf4_done']}/{c['nf4_plan']})", C.GREY, dashed=True, light=True)
    N(58, 10, 16, 9, f"{c['imp_done']} of {c['imp']}", "imputations run", C.GREY, dashed=True, light=True)
    N(79, 33, 19, 9, str(c["jsonl"]), "per-question JSONL files", "#555555")
    N(79, 21.5, 19, 9, f"{c['failed']} failed", "constant option A", C.RED)
    N(79, 10, 19, 9, str(c["valid"]), "validated measurements", C.RED, dashed=True, light=True)

    def arr(p, q, col=C.INK, ls="-"):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=6, lw=0.8, color=col, ls=ls, shrinkA=1, shrinkB=1))
    arr((15, 34), (19.5, 34)); arr((32.5, 35), (37, 36)); arr((32.5, 31), (37, 20)); arr((51, 37.5), (58, 37.5))
    arr((51, 34), (58, 26)); arr((51, 18), (58, 14.5)); arr((74, 37.5), (79, 37.5))
    arr((88.5, 33), (88.5, 30.5), C.RED); arr((88.5, 21.5), (88.5, 19), C.RED, "--")
    ax.text(27, 5.2, f"Planned compute {c['min']} GPU-min; {c['unrun']} min ({c['pct']}%) belong to the {c['missing']} models never run.",
            ha="center", fontsize=5.0, color=C.INK)
    ax.text(77, 5.2, "A file on disk does not imply a valid measurement.", ha="center", fontsize=5.0, style="italic", color=C.RED)
    # (b) per-model status strip
    bx = fig.add_subplot(g[1, 0])
    cols = ["plan", "result row", "JSONL file", "item check\n(distinct answers)", "validated"]
    S = np.zeros((len(M), len(cols))); L = [[""] * len(cols) for _ in range(len(M))]
    for r, row in M.iterrows():
        v = [1 if row.manifest else 0.5, 1 if row.recorded else 0, 1 if row.jsonl else 0, (3 if row.distinct == 1 else 2) if row.jsonl else 0, 3 if row.jsonl else 0]
        S[r] = v
        L[r] = ["GPU" if row.manifest else "imput.", "yes" if row.recorded else "none", "yes" if row.jsonl else "none",
                (f"fail ({row.distinct})" if row.distinct == 1 else f"pass ({row.distinct})") if row.jsonl else "--", "no" if row.jsonl else "--"]
    from matplotlib.colors import ListedColormap, BoundaryNorm
    cm = ListedColormap(["#F2F2F2", "#9FC2E7", C.PRE, "#7DBF7D", C.RED])
    C.heat(bx, S, cmap=cm, norm=BoundaryNorm([-0.25, 0.25, 0.75, 1.5, 2.5, 3.5], 5), labels=L, fs=4.3, lw=0.7)
    bx.set_xticks(range(len(cols)), cols, fontsize=5.0); bx.xaxis.tick_top()
    bx.set_yticks(range(len(M)), [f"{n} ({fd})" for n, fd in zip(M.model, M.fid)], fontsize=4.4)
    C.head(bx, "b", "Status of each planned model", pad=14, fs=6.6)
    # side column: planned GPU-minutes
    from mpl_toolkits.axes_grid1 import make_axes_locatable
    sx = make_axes_locatable(bx).append_axes("right", size="28%", pad=0.04, sharey=bx)
    mins = M.minutes.fillna(0).to_numpy(); colr = [C.GREY if not rec else "#555555" for rec in M.recorded]
    sx.barh(range(len(M)), mins, color=colr, height=0.7, zorder=3)
    for k, (v, rec) in enumerate(zip(mins, M.recorded)):
        if v > 0:
            sx.text(v + 2, k, f"{v:.0f}", va="center", fontsize=4.0, color=INKC if rec else C.GREY)
    sx.tick_params(labelleft=False, labelsize=4.6); sx.set_xlabel("planned GPU-min", fontsize=5.0); sx.grid(axis="y", visible=False)
    sx.set_xlim(0, mins.max() * 1.35)
    # (c) attrition
    cx = fig.add_subplot(g[1, 1])
    stages = [("candidates", c["cand"], C.PRE), ("selected", c["roster"], C.PRE), ("manifest", c["manifest"], C.PRE),
              ("rows recorded", c["rows"], "#555555"), ("JSONL files", c["jsonl"], "#555555"), ("passed check", c["jsonl"] - c["failed"], C.RED),
              ("validated", c["valid"], C.RED)]
    y = np.arange(len(stages))[::-1]
    for k, (yi, (lab, v, col)) in enumerate(zip(y, stages)):
        cx.barh(yi, v, color=col, ec="white", height=0.62, zorder=3, hatch="////" if col == C.RED else None)
        prev = stages[k - 1][1] if k else None
        cx.text(v + 0.8, yi, f"{v}" + (f"  (−{prev - v})" if prev is not None and prev > v else ""), va="center", fontsize=4.8, color=col, fontweight="bold")
    cx.set_yticks(y, [s[0] for s in stages], fontsize=5.0); cx.set_xlim(0, c["cand"] * 1.4); cx.set_xlabel("models", fontsize=5.4)
    cx.tick_params(labelsize=5.0); cx.grid(axis="y", visible=False)
    C.head(cx, "c", "Attrition by stage", fs=6.6)
    save(fig, "V10_flow", inputs + extra, counts=c)


INKC = "#333333"


def accuracy():
    from .. import fe4_accuracy as F
    res = [F.compute(pop, ma) for pop, ma, _ in F.SAMPLES]
    C.combined()
    fig = plt.figure(figsize=(7.16, 5.0))
    outer = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.03], wspace=0.2, left=0.07, right=0.94, top=0.93, bottom=0.1)
    for c, ((tab, a, y, same), (pop, ma, title)) in enumerate(zip(res, F.SAMPLES)):
        sg = outer[c].subgridspec(3, 2, height_ratios=[0.55, 3.0, 0.95], width_ratios=[4, 0.75], hspace=0.06, wspace=0.05)
        ax = fig.add_subplot(sg[1, 0]); top = fig.add_subplot(sg[0, 0], sharex=ax); rt = fig.add_subplot(sg[1, 1], sharey=ax)
        bot = fig.add_subplot(sg[2, 0], sharex=ax)
        sc = C.density_scatter(ax, a, y, s=0.8, extent=(a.min(), a.max(), 0.1, 1.0), alpha=0.75)
        for k in tab["lo"].to_numpy()[1:]:
            ax.axvline(k, color="white", lw=0.4, alpha=0.6, zorder=2)
        for rel, col, mk, dx in (("diff", C.DIFF, "o", -0.004), ("same", C.SAME, "s", 0.004)):
            x = tab["center"].to_numpy() + dx; m = tab[f"{rel}_mean"].to_numpy(); se = tab[f"{rel}_se"].to_numpy(); n = tab[f"{rel}_n"].to_numpy()
            ok = (n >= 5) & np.isfinite(m); b = ok & np.isfinite(se)
            ax.fill_between(x[b], (m - 1.96 * se)[b], (m + 1.96 * se)[b], color=col, alpha=0.16, lw=0, zorder=3)
            ax.plot(x[ok], m[ok], "-", color=col, lw=1.0, zorder=4)
            for xi, mi, si, ni in zip(x[ok], m[ok], se[ok], n[ok]):
                op = rel == "same" and ni < 50
                ax.errorbar(xi, mi, yerr=1.96 * si if np.isfinite(si) else None, fmt=mk, ms=3.2, color=col, mfc="white" if op else col,
                            mec=col if op else "white", mew=0.5, lw=0.7, capsize=1.2, zorder=5)
        ax.axhline(1 / 3, color=C.INK, lw=0.6, ls=":", zorder=4)
        ax.text(a.max(), 1 / 3 + 0.01, "1/3 (uniform)", ha="right", fontsize=4.6)
        ax.set_ylim(0.1, 1.0); ax.tick_params(labelbottom=False, labelsize=5.4)
        if c == 0:
            ax.set_ylabel("Agreement on wrong options, $a_{ij}$", fontsize=6.0)
        else:
            ax.tick_params(labelleft=False)
        # margins: accuracy-sum and outcome distributions by relation
        bins = np.linspace(a.min(), a.max(), 45)
        for m_, col in ((~same, C.DIFF), (same, C.SAME)):
            top.hist(a[m_], bins=bins, density=True, histtype="stepfilled", color=col, alpha=0.35, lw=0)
            top.hist(a[m_], bins=bins, density=True, histtype="step", color=col, lw=0.7)
            rt.hist(y[m_], bins=np.linspace(0.1, 1, 45), density=True, orientation="horizontal", histtype="stepfilled", color=col, alpha=0.35, lw=0)
            rt.hist(y[m_], bins=np.linspace(0.1, 1, 45), density=True, orientation="horizontal", histtype="step", color=col, lw=0.7)
        top.tick_params(labelbottom=False, labelleft=False, length=0); top.grid(False)
        rt.tick_params(labelleft=False, labelbottom=False, length=0); rt.grid(False)
        top.text(0.01, 0.92, "density, by relation", transform=top.transAxes, fontsize=4.4, va="top", color="#555555")
        C.head(top, "ab"[c], f"{title}: {len(y):,} pairs", fs=6.4, letter_fs=9)
        # bottom: same-root pairs per decile (bars) + same minus different (line, right axis)
        bot.bar(tab["center"], tab["same_n"], width=(tab["hi"] - tab["lo"]) * 0.82, color=C.SAME, alpha=0.75, ec="white", lw=0.4, zorder=3,
                hatch=["////" if v < 50 else None for v in tab["same_n"]])
        for xi, ni in zip(tab["center"], tab["same_n"]):
            bot.text(xi, ni + tab["same_n"].max() * 0.05, f"{int(ni)}", ha="center", fontsize=3.9)
        bot.set_ylim(0, tab["same_n"].max() * 1.35); bot.tick_params(labelsize=5.2)
        bot.set_xlabel("Accuracy sum of the pair (decile centres; white lines: decile edges)", fontsize=5.6)
        if c == 0:
            bot.set_ylabel("same-root\npairs", fontsize=5.4)
    C.cbar(fig, sc, cax=fig.add_subplot(outer[2]), label="pair density (scaled)", fs=5.4)
    fig.legend(handles=[Line2D([], [], marker="s", color=C.SAME, mec="white", ms=4, label="same root: decile mean, jackknife 95% CI (open, hatched: < 50 pairs)"),
                        Line2D([], [], marker="o", color=C.DIFF, mec="white", ms=4, label="different root: decile mean, jackknife 95% CI")],
               loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.005), fontsize=5.4)
    inp = [style.DATA_OUT / "fe4_bins_primary.csv", style.DATA_OUT / "fe4_bins_primary_S2.csv"]
    for (tab, *_), p in zip(res, inp):
        tab.to_csv(OUT / p.name, index=False)
    save(fig, "V10_accuracy", [OUT / p.name for p in inp], method="density-coloured scatter with marginal histograms; decile means with delete-one-root jackknife")


def influence():
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    from run_exp04_final import prepared
    d1r = pd.read_csv(RES / "exp04_heterogeneity/delete_one_root.csv")
    inf = pd.read_csv(RES / "exp04_final/inference_audit.csv")
    r10 = pd.read_csv(RES / "exp04_revision3/R10.csv")
    pop = prepared("primary")["pop"]
    vc = pop.root.value_counts()
    d1r["n_models"] = d1r.root.map(vc).fillna(1)
    d1r["pairs"] = d1r.n_models * (d1r.n_models - 1) / 2
    sel = lambda m: inf[(inf.population == "primary") & (inf.term == "same_root") & (inf.inference == m)].iloc[0]
    jk = sel("delete-one-root jackknife")
    est, lo, hi = jk.estimate * 100, jk.ci_low * 100, jk.ci_high * 100
    d1r["shift"] = d1r.same_root * 100 - est
    C.combined()
    fig = plt.figure(figsize=(7.16, 3.3))
    g = fig.add_gridspec(1, 3, width_ratios=[1.35, 1.25, 0.9], wspace=0.55, left=0.06, right=0.99, top=0.86, bottom=0.2)
    # (a) ranked lollipop of shifts for roots with >= 2 models, with histogram of all 351 shifts
    sa = g[0].subgridspec(1, 2, width_ratios=[4, 1], wspace=0.04)
    ax = fig.add_subplot(sa[0]); hx = fig.add_subplot(sa[1], sharey=ax)
    multi = d1r[d1r.n_models >= 2].sort_values("shift").reset_index(drop=True)
    cmap = plt.get_cmap("viridis"); nv = np.log10(multi.pairs)
    cols = cmap((nv - nv.min()) / (nv.max() - nv.min()))
    xk = np.arange(len(multi))
    ax.vlines(xk, 0, multi["shift"], color=cols, lw=0.8)
    sc = ax.scatter(xk, multi["shift"], s=np.clip(multi.pairs * 0.06, 4, 70), c=nv, cmap="viridis", ec="white", lw=0.3, zorder=3)
    ax.axhline(0, color=C.INK, lw=0.6); ax.axhspan(lo - est, hi - est, color=C.ORANGE, alpha=0.1, lw=0)
    for k in (0, len(multi) - 1):
        r = multi.iloc[k]
        ax.annotate(f"{r.root.split('/')[-1]}\n{r['shift']:+.2f}", (k, r["shift"]), xytext=(8 if k == 0 else -8, -10 if k == 0 else 4),
                    textcoords="offset points", ha="left" if k == 0 else "right", fontsize=4.6, fontweight="bold")
    ax.set_ylim(-1.5, 1.5); ax.set_xlabel(f"roots with ≥ 2 models, ranked (n = {len(multi)})", fontsize=5.6)
    ax.set_ylabel("shift in shared-root coefficient\nwhen root removed (pts)", fontsize=5.6); ax.tick_params(labelsize=5.2)
    ax.text(0.02, 0.97, "shaded: jackknife 95% CI\nminus full-sample estimate", transform=ax.transAxes, fontsize=4.4, va="top", color=C.ORANGE)
    hx.hist(d1r["shift"], bins=np.linspace(-1.5, 1.5, 61), orientation="horizontal", color=C.GREY, alpha=0.7)
    hx.set_xscale("log"); hx.tick_params(labelleft=False, labelsize=4.6); hx.set_xlabel("roots\n(all 351)", fontsize=5.0); hx.grid(False)
    C.head(ax, "a", "Leave-one-root-out shifts", fs=6.6)
    cb = fig.colorbar(sc, ax=[ax, hx], orientation="horizontal", fraction=0.04, pad=0.26, aspect=40)
    cb.set_label("log$_{10}$ same-root pairs of the removed root", fontsize=4.8); cb.ax.tick_params(labelsize=4.4)
    # (b) forest with columns
    sb = g[1].subgridspec(1, 3, width_ratios=[3, 0.8, 0.8], wspace=0.06)
    bx = fig.add_subplot(sb[0]); w1 = fig.add_subplot(sb[1], sharey=bx); w2 = fig.add_subplot(sb[2], sharey=bx)
    b = r10[(r10["sample"] == "primary") & r10.analysis.str.contains("bootstrap") & (r10.term == "same_root")].iloc[0]
    items = [(sel(code).estimate * 100, sel(code).ci_low * 100, sel(code).ci_high * 100, lab, col, mk, st) for code, lab, col, mk, st in
             [("model-dyadic (pre-registered)", "model dyadic", C.PRE, "o", "pre-spec."), ("root-dyadic", "root dyadic", C.GREY, "s", "explor."),
              ("delete-one-root jackknife", "root jackknife (main)", C.ORANGE, "^", "explor.")]]   # status as in the status table (23 Dec 2026)
    items.append((b.estimate * 100, b.ci95_low * 100, b.ci95_high * 100, "root cluster bootstrap", C.PURPLE, "D", "post hoc"))
    jw = hi - lo
    bx.axvspan(lo, hi, color=C.ORANGE, alpha=0.08, lw=0)
    for k, (e, l, h, lab, col, mk, st) in enumerate(items[::-1]):
        bx.errorbar(e, k, xerr=[[e - l], [h - e]], fmt=mk, color=col, mec="white", ms=4.5, lw=1.1, capsize=2, zorder=3)
        w1.barh(k, h - l, color=col, height=0.55, zorder=3); w1.text(h - l + 0.2, k, f"{h - l:.1f}", va="center", fontsize=4.6)
        w2.barh(k, (h - l) / jw, color=col, height=0.55, zorder=3, hatch="////" if (h - l) / jw > 1 else None, ec="white")
        w2.text((h - l) / jw + 0.05, k, f"×{(h - l) / jw:.2f}", va="center", fontsize=4.6)
        bx.text(9.3, k + 0.3, st, fontsize=4.2, color=C.PRE if st == "pre-spec." else C.POST, style="italic")
    bx.set_yticks(range(len(items)), [i[3] for i in items[::-1]], fontsize=5.2); bx.set_xlim(9, 21); bx.set_ylim(-0.6, len(items) - 0.4)
    bx.set_xlabel("shared-root coefficient (pts)", fontsize=5.6); bx.tick_params(labelsize=5.2)
    for w, lab, lim in ((w1, "width", 11), (w2, "vs main", 2.0)):
        w.tick_params(labelleft=False, labelsize=4.6); w.set_xlim(0, lim); w.set_title(lab, fontsize=5.2, pad=2); w.grid(axis="y", visible=False)
    w2.axvline(1, color=C.ORANGE, lw=0.6, ls="--")
    C.head(bx, "b", "95% intervals", fs=6.6)
    # (c) concentration with hatched bars
    cx = fig.add_subplot(g[2])
    # 23 Dec 2026 (review fix): computed from the result files instead of the shares hard-coded earlier, with one
    # ranking rule: roots ranked by their share of the jackknife variance (squared deviation of the delete-one-root
    # estimate), as in Section S6 and Fig. S39; for the same roots, the share of the 2,020 same-root pairs.
    vv = (d1r.same_root - d1r.same_root.mean()) ** 2
    order = d1r.assign(v=vv / vv.sum()).sort_values("v", ascending=False)
    ks = [1, 2, 5, 10, len(order)]
    cats = ["1", "2", "5", "10", f"all {len(order)}"]
    tot_pairs = order.pairs.sum()
    var = [100 * order.v.iloc[:k].sum() for k in ks]; prs = [100 * order.pairs.iloc[:k].sum() / tot_pairs for k in ks]
    xc = np.arange(len(cats))
    cx.bar(xc - 0.18, prs, width=0.36, color=C.PRE, alpha=0.85, ec="white", hatch="////", label="same-root pairs", zorder=2)
    cx.bar(xc + 0.18, var, width=0.36, color=C.ORANGE, alpha=0.85, ec="white", label="jackknife variance", zorder=2)
    cx.plot(xc + 0.18, var, "-", color=C.ORANGE, lw=0.8, zorder=3)
    for k in range(len(cats)):
        cx.text(k + 0.18, var[k] + 2, f"{var[k]:.0f}", ha="center", fontsize=4.4, color=C.ORANGE, fontweight="bold")
        cx.text(k - 0.18, prs[k] + 2, f"{prs[k]:.0f}", ha="center", fontsize=4.4, color=C.PRE, fontweight="bold")
    cx.set_xticks(xc, cats, fontsize=5.2); cx.set_ylim(0, 118); cx.set_ylabel("cumulative share (%)", fontsize=5.6)
    cx.set_xlabel("most influential roots included", fontsize=5.6); cx.tick_params(labelsize=5.2); cx.legend(loc="lower right", fontsize=4.6)
    C.head(cx, "c", "Concentration by root", fs=6.6)
    save(fig, "V10_influence", [RES / "exp04_heterogeneity/delete_one_root.csv", RES / "exp04_final/inference_audit.csv", RES / "exp04_revision3/R10.csv"],
         note="panel c shares copied from make_advanced_figures_v2.py (hard-coded there)")


def definition():
    C.combined()
    names = list(P.MODELS); n = len(P.KEY)
    order = sorted(names, key=lambda m: (P.ROOT[m], P.MONTH[m]))
    RC = {"A": C.RED, "B": C.BLUE, "C": C.GREEN}
    OPT = {"A": C.ORANGE, "B": C.BLUE, "C": C.GREEN, "D": C.PURPLE}
    fig = plt.figure(figsize=(7.16, 5.6))
    G = fig.add_gridspec(2, 2, height_ratios=[1, 1.35], width_ratios=[1, 1.15], hspace=0.55, wspace=0.3, left=0.05, right=0.97, top=0.92, bottom=0.05)
    fig.text(0.5, 0.988, "Hypothetical example: invented models and answers, not data from the study", ha="center", va="top",
             fontsize=5.6, color=C.RED, fontweight="bold", bbox=dict(boxstyle="round,pad=0.25", fc="#FDECEA", ec=C.RED, lw=0.5))
    # (a)
    ax = fig.add_subplot(G[0, 0]); ys = {"A": 2.6, "B": 1.5, "C": 0.4}
    for r, yv in ys.items():
        ax.axhspan(yv - 0.42, yv + 0.42, color=RC[r], alpha=0.08, lw=0)
    for m in names:
        r = P.ROOT[m]
        ax.scatter(P.MONTH[m], ys[r], s=24 + 90 * P.acc(m), color=RC[r], ec="white", lw=0.6, zorder=4)
        ax.text(P.MONTH[m], ys[r] + 0.2, f"{m}\n{P.acc(m):.1f}", ha="center", va="bottom", fontsize=4.4, fontweight="bold")
    for (m1, m2), yv, col in ((("A1", "A3"), 3.4, C.RED), (("A1", "C1"), -0.25, C.GREY)):
        st = P.pair_stats(m1, m2)
        ax.annotate("", (P.MONTH[m2], yv), (P.MONTH[m1], yv), arrowprops=dict(arrowstyle="<|-|>", color=col, lw=0.6, mutation_scale=5))
        ax.text((P.MONTH[m1] + P.MONTH[m2]) / 2, yv + (0.07 if yv > 1 else -0.07), f"{m1}–{m2}: $s_{{ij}}$={st['s']}, gap {st['gap']} mo.",
                ha="center", va="bottom" if yv > 1 else "top", fontsize=4.6, color=col)
    st = P.pair_stats("A3", "B2")
    ax.plot([P.MONTH["A3"]] * 2, [ys["B"], ys["A"]], color=C.GREY, ls=":", lw=0.8)
    ax.text(P.MONTH["A3"] + 0.4, 2.05, f"A3–B2: $s_{{ij}}$={st['s']}, gap {st['gap']}", fontsize=4.6, color=C.GREY)
    for k, (lo_, hi_, lab) in enumerate(P.BINS[1:]):
        pass
    ax.set_yticks(list(ys.values()), [f"root {r}" for r in ys], fontsize=5.4)
    for tk, r in zip(ax.get_yticklabels(), ys):
        tk.set_color(RC[r]); tk.set_fontweight("bold")
    ax.set_xlim(1, 20); ax.set_ylim(-0.75, 3.9); ax.set_xlabel("release month (marker area: accuracy)", fontsize=5.6); ax.tick_params(labelsize=5.2)
    C.head(ax, "a", "Lineage root and release month", fs=6.6)
    # (b) answer grid + summary columns
    sb = G[0, 1].subgridspec(1, 2, width_ratios=[10, 2.2], wspace=0.04)
    bx = fig.add_subplot(sb[0]); sx = fig.add_subplot(sb[1], sharey=bx); rows = ["key"] + order
    codes = {"A": 0, "B": 1, "C": 2, "D": 3}
    M = np.full((len(rows), n), np.nan); lab = [[""] * n for _ in rows]
    for r, nm in enumerate(rows):
        seq = P.KEY if nm == "key" else P.MODELS[nm]
        for k, ch in enumerate(seq):
            lab[r][k] = ch
            if nm == "key" or ch != P.KEY[k]:
                M[r, k] = codes[ch]
    from matplotlib.colors import ListedColormap, BoundaryNorm
    C.heat(bx, M, cmap=ListedColormap([OPT[o] for o in "ABCD"]), norm=BoundaryNorm(np.arange(-0.5, 4.5), 4), labels=lab, fs=4.8, lw=1.0)
    bx.axhline(0.5, color=C.INK, lw=1.2)
    bx.set_xticks(range(n), [f"Q{k + 1}" for k in range(n)], fontsize=4.8); bx.set_yticks(range(len(rows)), rows, fontsize=5.2)
    for tk, nm in zip(bx.get_yticklabels(), rows):
        tk.set_color(RC.get(P.ROOT.get(nm, ""), C.INK)); tk.set_fontweight("bold")
    S = np.full((len(rows), 2), np.nan); SL = [["", ""] for _ in rows]
    for r, nm in enumerate(rows[1:], 1):
        S[r] = [P.acc(nm), 1 - P.acc(nm)]; SL[r] = [f"{P.acc(nm):.1f}", f"{round((1 - P.acc(nm)) * n)}"]
    C.heat(sx, S, cmap="Greens", vmin=0, vmax=1.2, labels=SL, fs=4.6, lw=1.0, mask_colour="white")
    sx.set_xticks([0, 1], ["acc.", "wrong"], fontsize=4.6); sx.tick_params(labelleft=False, length=0)
    bx.text(0.0, -0.14, "coloured: wrong option chosen (top row: key); grey: correct, not scored", transform=bx.transAxes, fontsize=4.6)
    C.head(bx, "b", "Item-by-model answers", fs=6.6)
    # (c) outcome matrix with counts column
    sc_ = G[1, 0].subgridspec(1, 2, width_ratios=[6, 1.1], wspace=0.05)
    cx = fig.add_subplot(sc_[0]); nx = fig.add_subplot(sc_[1], sharey=cx)
    A = np.full((6, 6), np.nan); L = [[""] * 6 for _ in range(6)]
    for i, m1 in enumerate(order):
        for j, m2 in enumerate(order):
            if i > j:
                st = P.pair_stats(m1, m2); A[i, j] = st["a"]; L[i][j] = f"{len(st['same'])}/{len(st['joint'])}\n{st['a']:.2f}"
    im = C.heat(cx, A, cmap="YlOrRd", vmin=0, vmax=1, labels=L, fs=4.6, mask_colour="white", lw=1.0)
    for i, m1 in enumerate(order):
        for j, m2 in enumerate(order):
            if i > j and P.ROOT[m1] == P.ROOT[m2]:
                cx.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fc="none", ec=C.INK, lw=1.3, zorder=5))
    cx.set_xticks(range(6), [f"{m}\nm{P.MONTH[m]}" for m in order], fontsize=4.8); cx.set_yticks(range(6), order, fontsize=5.0)
    for tk, m in zip(cx.get_yticklabels(), order):
        tk.set_color(RC[P.ROOT[m]]); tk.set_fontweight("bold")
    # row summary: mean outcome with same-root and different-root partners
    for i, m in enumerate(order):
        sm = [P.pair_stats(m, o)["a"] for o in order if o != m and P.ROOT[o] == P.ROOT[m]]
        df = [P.pair_stats(m, o)["a"] for o in order if P.ROOT[o] != P.ROOT[m]]
        if sm:
            nx.plot(np.nanmean(sm), i, "s", color=C.SAME, ms=3.5, mec="white", mew=0.4)
        nx.plot(np.nanmean(df), i, "o", color=C.DIFF, ms=3.5, mec="white", mew=0.4)
    nx.set_xlim(-0.1, 1.1); nx.set_xticks([0, 1]); nx.tick_params(labelleft=False, labelsize=4.4)
    nx.set_title("row mean\n■ same ● diff.", fontsize=4.4, pad=2)
    C.cbar(fig, im, ax=[cx, nx], label="$a_{ij}$", fraction=0.04, pad=0.03, fs=5.0)
    C.head(cx, "c", "Pairwise outcome (outlined: same root)", fs=6.6)
    # (d) design matrix
    dx = fig.add_subplot(G[1, 1])
    prs = list(combinations(order, 2))
    cols = ["same\nroot", "gap 0", "1–2", "3–5", "6–11", "≥12\n(ref.)", "acc.\nsum", "|acc.\ndiff|", "$a_{ij}$"]
    D = np.zeros((len(prs), len(cols))); LB = [[""] * len(cols) for _ in prs]
    for r, (m1, m2) in enumerate(prs):
        st = P.pair_stats(m1, m2)
        v = [st["s"]] + [int(st["bin"] == b) for b in range(5)] + [st["asum"], st["adiff"], st["a"]]
        for k, x in enumerate(v):
            LB[r][k] = f"{x:.0f}" if k < 6 else ("NA" if np.isnan(x) else f"{x:.2f}" if k == 8 else f"{x:.1f}")
        D[r] = v
    Z = np.full_like(D, np.nan)
    Z[:, :6] = D[:, :6] * 0.55; Z[:, 6] = 0.1 + D[:, 6] / 2 * 0.25; Z[:, 7] = 0.1 + D[:, 7] * 0.25; Z[:, 8] = 0.6 + D[:, 8] * 0.4
    C.heat(dx, Z, cmap="Blues", vmin=0, vmax=1.1, labels=LB, fs=4.4, lw=0.8)
    dx.set_xticks(range(len(cols)), cols, fontsize=4.6); dx.xaxis.tick_top()
    dx.set_yticks(range(len(prs)), [f"{a}–{b}" for a, b in prs], fontsize=4.6)
    for k in (0.5, 5.5, 7.5):
        dx.axvline(k, color=C.INK, lw=0.9)
    for k, (tx, x0, x1) in enumerate((("lineage", -0.5, 0.5), ("release-gap bin (months)", 0.5, 5.5), ("accuracy", 5.5, 7.5), ("outcome", 7.5, 8.5))):
        dx.annotate("", (x1 - 0.05, -2.15), (x0 + 0.05, -2.15), xycoords="data", annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", color=[C.RED, C.BLUE, C.GREEN, C.ORANGE][k], lw=2.2))
        dx.text((x0 + x1) / 2, -2.45, tx, ha="center", va="bottom", fontsize=4.4, color=[C.RED, C.BLUE, C.GREEN, C.ORANGE][k], fontweight="bold",
                annotation_clip=False) if False else dx.text((x0 + x1) / 2, -2.4, tx, ha="center", va="bottom", fontsize=4.4,
                                                             color=[C.RED, C.BLUE, C.GREEN, C.ORANGE][k], fontweight="bold", clip_on=False)
    dx.text(0.0, -0.04, "Eq. (2): $a_{ij}$ regressed on the predictor columns; rows sharing a model are dependent, so the study clusters on models and roots.",
            transform=dx.transAxes, va="top", fontsize=4.4)
    C.head(dx, "d", "Regression rows (15 pairs)", pad=40, fs=6.6)
    save(fig, "V10_definition", [ROOT / "analysis/figures/redesign/rd_p_definition.py"], note="hypothetical toy data")


def main():
    flow(); accuracy(); influence(); definition()


if __name__ == "__main__":
    main()
