"""Round-9 remediation figures (audit items A-01, A-02). Supersedes the rd8 versions of Figs. 5d, 5e and 6f; rd8 files are untouched.

A-01: every bootstrap quantity in Figs. 5e and 6f comes from ONE run: results/exp04_bootstrap_unified/ (seed 20261010, B = 999, the
      R10 procedure; reproduces R10.csv exactly for primary and expanded, see summary.json). The earlier panels mixed that run (box)
      with the figure pipeline's seed-20261026 draws (violin).
A-02: Fig. 5d gains the pre-specified secondary outcome (phi) and the WLS outcome, from exp04_final/outcome_audit.csv. Those rows use the
      model-level dyadic 95% CI (the jackknife was not computed for them) and exist only for the primary and expanded samples; phi is on a
      correlation scale, so it has its own axis. Accuracy-matched pairs (R13) were already in the figure.
Run: python -m analysis.figures.redesign.rd9_remediation
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from .. import data, style
from . import common6 as C
from . import rd7_timing as T
from . import rd8_resampling as RS
from . import rd_b_timing as RB
from .common6 import plt
from .rd8_coefplots import HIGHLIGHT, METH, SAMP, crossbar, star

OUT9 = style.OUT / "redesign_v9"
UNI = data.RES / "exp04_bootstrap_unified"
SCRIPT = "analysis/figures/redesign/rd9_remediation.py"
SEEDTXT = "seed 20261010"


def unified():
    summ = json.loads((UNI / "summary.json").read_text())
    draws = {lab: pd.read_csv(UNI / f"draws_{lab}.csv") for lab in ("primary", "expanded", "primary_S2")}
    return summ, draws


def outcome_rows():
    """Same-month WLS and phi coefficients: estimates from outcome_audit.csv, 95% delete-one-root jackknife intervals from
    results/exp04_bootstrap_unified/outcome_jackknife.csv (analysis.figures.jackknife_outcomes; its estimates equal outcome_audit.csv)."""
    jk = pd.read_csv(data.RES / "exp04_bootstrap_unified" / "outcome_jackknife.csv").query("term == 'gap0'").set_index(["population", "outcome"])
    return {pop: {k: jk.loc[(pop, k)] for k in ("wls", "phi")} for pop in ("primary", "expanded")}


def panel_5d(fig, region):
    df, eq = T.forest_table(); oc = outcome_rows()
    order = [T.SHORT[k] for k, _ in T.SPECS] + ["accuracy-matched pairs", "root release month instead", "joint model: upload month", "joint model: root release month"]
    sub = region.subgridspec(1, 2, width_ratios=[11.6, 1.7], wspace=0.07)
    ax = fig.add_subplot(sub[0]); axp = fig.add_subplot(sub[1]); w = 0.19
    labels = order + ["WLS outcome*"]
    ax.axvspan(-0.5, 0.5, color=HIGHLIGHT, zorder=0, lw=0)
    for i, row in enumerate(labels):
        for k, smp in enumerate(T.SAMPLES):
            x = i + (k - 1.5) * w; fc, ec, h, _ = SAMP[smp]
            if row == "WLS outcome*":
                if smp not in oc: continue
                r = oc[smp]["wls"]; est, lo, hi = 100 * r.estimate, 100 * r.ci_low, 100 * r.ci_high
            else:
                r = df[(df["sample"] == smp) & (df.row == row)].iloc[0]; est, lo, hi = r.est, r.lo, r.hi
            crossbar(ax, x, est, lo, hi, w * 0.86, fc, ec, h)
            if lo > 0 or hi < 0: star(ax, x, hi + 0.15, ec)
    ax.axhline(0, color=C.INK, lw=0.9, zorder=2)
    ax.axvline(len(T.SPECS) - 0.5, color="#888888", lw=0.8, ls="--"); ax.axvline(len(order) - 0.5, color="#888888", lw=0.8, ls="--")
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, rotation=40, ha="right", fontsize=C.f(5.4))
    for t in ax.get_xticklabels():
        pre = t.get_text().startswith("pre-specified"); t.set_color("#1E7B1E" if pre else "#5E2C82"); t.set_fontweight("bold" if pre else "normal")
    ax.set_xlim(-0.6, len(labels) - 0.4); ax.set_ylim(-9, 11); ax.set_ylabel("same-month coefficient (points)"); ax.grid(axis="x", visible=False)
    ax.text(len(T.SPECS) - 0.55, 10.6, "added checks →", fontsize=C.f(5.0), color="#555555", va="top", ha="right")
    ax.text(-0.45, 10.6, "pre-\nspecified", fontsize=C.f(5.0), color="#1E7B1E", va="top", fontweight="bold")
    
    # phi on its own (correlation) scale: pre-specified secondary outcome, jackknife 95% CI
    axp.axvspan(-0.5, 0.5, color=HIGHLIGHT, zorder=0, lw=0)
    for k, smp in enumerate(("primary", "expanded")):
        r = oc[smp]["phi"]; fc, ec, h, _ = SAMP[smp]; x = (k - 0.5) * 0.4
        crossbar(axp, x, r.estimate, r.ci_low, r.ci_high, 0.34, fc, ec, h)
        if r.ci_low > 0 or r.ci_high < 0: star(axp, x, r.ci_high + 0.001, ec)
    axp.axhline(0, color=C.INK, lw=0.9); axp.set_xlim(-0.55, 0.55); axp.set_xticks([0]); axp.set_xticklabels(["phi*\n(pre-spec.\nsecondary)"], fontsize=C.f(5.2), color="#1E7B1E", fontweight="bold")
    axp.set_ylim(-0.012, 0.038); axp.set_ylabel("phi coefficient (correlation scale)", fontsize=C.f(5.2)); axp.yaxis.set_label_position("right"); axp.yaxis.tick_right()
    axp.grid(axis="x", visible=False)
    h = [Patch(fc=SAMP[s][0], ec=SAMP[s][1], hatch=SAMP[s][2], label=f"{SAMP[s][3]} (90% bound ±{eq[s]:.1f})") for s in T.SAMPLES]
    ax.legend(handles=h, loc="lower center", bbox_to_anchor=(0.58, 1.01), ncol=4, fontsize=C.f(5.2), frameon=True, handlelength=2.2, handleheight=1.2)
    ax.text(-0.04, 1.12, "d", transform=ax.transAxes, fontsize=C.f(10.5), fontweight="bold", ha="right", va="bottom")
    ax.set_title("Same-month coefficient across specifications, samples and outcomes", fontsize=C.f(7.0), fontweight="bold", pad=24, x=0.58)
    return dict(wls={k: float(v["wls"].estimate) for k, v in oc.items()}, phi={k: float(v["phi"].estimate) for k, v in oc.items()})


def panel_6f(fig, region):
    inf = data.csv("exp04_final/inference_audit.csv"); summ, draws = unified()
    bt = pd.DataFrame([dict(sample=lab, term=t, estimate=v["estimate"], ci95_low=v["ci95_low"], ci95_high=v["ci95_high"])
                       for lab in ("primary", "expanded", "primary_S2") for t, v in summ[lab].items() if isinstance(v, dict)])
    d1 = data.csv("exp04_heterogeneity/delete_one_root.csv")
    sub = region.subgridspec(1, 2, wspace=0.62); w = 0.2
    for c, (term, ttl, yl) in enumerate((("same_root", "Shared-root coefficient", (7, 24)), ("gap0", "Same-month coefficient", (-4.6, 3.2)))):
        ax = fig.add_subplot(sub[c]); ax.axvspan(-0.5, 0.5, color=HIGHLIGHT, zorder=0, lw=0)
        for i, (pop, pl) in enumerate((("primary", "primary"), ("primary_S2", "primary, S2"), ("expanded", "expanded"), ("expanded_S2", "expanded, S2"))):
            base = inf[(inf.population == pop) & (inf.term == term)].set_index("inference"); ref = base.loc[METH[0][0]]
            for k, (key, lab, fc, ec, h) in enumerate(METH):
                x = i + (k - 1.5) * w
                if key == "bootstrap":
                    b = bt[(bt["sample"] == pop) & (bt.term == term)]
                    if b.empty: continue
                    lo, hi, e = b.ci95_low.iloc[0], b.ci95_high.iloc[0], b.estimate.iloc[0]
                    v = ax.violinplot([100 * draws[pop][term].to_numpy()], positions=[x], widths=w * 1.5, showextrema=False)
                    for bd in v["bodies"]: bd.set_facecolor(fc); bd.set_edgecolor(ec); bd.set_alpha(0.35); bd.set_zorder(2)
                else:
                    r = base.loc[key]; lo, hi, e = r.ci_low, r.ci_high, r.estimate
                crossbar(ax, x, 100 * e, 100 * lo, 100 * hi, w * 0.82, fc, ec, h)
                if k: ax.text(x, 100 * hi + (0.35 if term == "same_root" else 0.12), f"x{(hi - lo) / (ref.ci_high - ref.ci_low):.2f}", ha="center", va="bottom", fontsize=C.f(4.0), rotation=90, color=ec)
            if pop == "primary":
                v = ax.violinplot([100 * d1[term].to_numpy()], positions=[i + 1.5 * w + 0.2], widths=0.2, showextrema=False)
                for bd in v["bodies"]: bd.set_facecolor("#BBBBBB"); bd.set_edgecolor("#555555"); bd.set_alpha(0.7)
        if term == "gap0": ax.axhline(0, color=C.INK, lw=0.9, zorder=2)
        ax.set_xticks(range(4)); ax.set_xticklabels(["primary", "primary, S2", "expanded", "expanded, S2"], fontsize=C.f(5.8)); ax.get_xticklabels()[0].set_fontweight("bold")
        ax.set_ylim(*yl); ax.grid(axis="x", visible=False); ax.set_xlim(-0.55, 3.55); ax.set_ylabel("points" if c == 0 else ""); ax.set_title(ttl, fontsize=C.f(6.8), fontweight="bold", pad=3)
        if c == 0: ax.text(-0.06, 1.17, "f", transform=ax.transAxes, fontsize=C.f(10.5), fontweight="bold", ha="right", va="bottom")
    h = [Patch(fc=fc, ec=ec, hatch=hh, label=lab.replace("\n", " ")) for _, lab, fc, ec, hh in METH] + [Patch(fc="#BBBBBB", ec="#555555", label="351 delete-one-root estimates")]
    fig.axes[-2].legend(handles=h, loc="lower left", bbox_to_anchor=(0.0, 1.1), ncol=3, fontsize=C.f(5.0), frameon=True, handlelength=2.0, handleheight=1.1, borderaxespad=0)


def resampling(fig, region):
    res = RB.compute(); summ, draws = unified()
    for tag, lab in (("primary", "primary"), ("primary_S2", "primary_S2")):
        res[tag]["reps"] = draws[lab]["gap0"].to_numpy()               # unified draws replace the seed-20261026 draws
    return RS.panel(fig, region, res)


def main():
    C.PANEL_DIR = OUT9; C.PANEL_MAN = OUT9 / "panels"; OUT9.mkdir(parents=True, exist_ok=True)
    C.standalone()
    ins5 = [style.DATA_OUT / "fe5_gap0_specs.csv", data.RES / "exp04_revision3/R13.csv", data.RES / "exp04_revision2/revision2.csv", data.RES / "exp04_final/outcome_audit.csv", data.RES / "exp04_bootstrap_unified/outcome_jackknife.csv"]
    uni = [UNI / "summary.json"] + [UNI / f"draws_{k}.csv" for k in ("primary", "expanded", "primary_S2")]
    ins6 = uni + [data.RES / "exp04_final/inference_audit.csv", data.RES / "exp04_heterogeneity/delete_one_root.csv"]
    ins5e = uni + [data.RES / "exp04_revision2/revision2.csv"]
    store = {}
    m = [C.export_panel("v9_fig5d", C.DOUBLE, 3.1, lambda fig, r: store.__setitem__("d", panel_5d(fig, r)), script=SCRIPT, inputs=ins5),
         C.export_panel("v9_fig5e", C.DOUBLE, 2.7, resampling, script=SCRIPT, inputs=ins5e),
         C.export_panel("v9_fig6f", C.DOUBLE, 2.6, panel_6f, script=SCRIPT, inputs=ins6)]
    C.combined()
    return m


if __name__ == "__main__":
    for x in main():
        print(x["panel"], x["height_in"], x["all_artists_inside_canvas"], x["min_font_pt"], [o for o in x["text_overlaps"] if "mathdefault" not in o[0]][:3])
