"""Round-8 restyle of the two coefficient figures (5d, 6f) in the author's reference style (grouped, category-coloured hatched boxes,
yellow highlight bands, bold coloured category labels, asterisks). Values are the same rows as rd7 (no new estimation).

Encoding (stated on each panel): a hatched box spans the 95% interval and the line inside marks the point estimate ("crossbar");
it is NOT an interquartile box, because most coefficients have only an estimate and an interval. Where real resampling draws exist
(root bootstrap: shared-root primary/expanded, same-month primary/primary S2; 351 delete-one-root refits for primary) their full
distribution is drawn as a violin behind the box. An asterisk marks an interval that excludes zero (no new test).
Run: python -m analysis.figures.redesign.rd8_coefplots
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.patches import Patch, Rectangle

from .. import data, style
from . import common6 as C
from . import rd7_timing as T
from .common6 import plt
from .rd7_lineage import OUT7

OUT8 = style.OUT / "redesign_v8"
SCRIPT = "analysis/figures/redesign/rd8_coefplots.py"
HIGHLIGHT = "#FFF4CC"
SAMP = {"primary": ("#7FD07F", "#1E7B1E", "////", "primary"), "primary_S2": ("#6FA8DC", "#1F4E8C", "xxxx", "primary, S2"),
        "expanded": ("#F08C8C", "#A31515", "....", "expanded"), "expanded_S2": ("#C9A0DC", "#5E2C82", "\\\\\\\\", "expanded, S2")}
METH = [("model-dyadic (pre-registered)", "model-level dyadic\n(pre-specified)", "#7FD07F", "#1E7B1E", "////"),
        ("root-dyadic", "root-level dyadic", "#6FA8DC", "#1F4E8C", "xxxx"),
        ("delete-one-root jackknife", "jackknife over roots", "#F08C8C", "#A31515", "...."),
        ("bootstrap", "root bootstrap\n(999 draws)", "#F6C26B", "#9A6100", "\\\\\\\\")]


def crossbar(ax, x, est, lo, hi, w, fc, ec, hatch, lw=1.1):
    ax.add_patch(Rectangle((x - w / 2, lo), w, hi - lo, fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=3))
    ax.plot([x - w / 2, x + w / 2], [est, est], color=ec, lw=1.6, zorder=4, solid_capstyle="butt")


def star(ax, x, y, col):
    ax.text(x, y, "*", ha="center", va="bottom", fontsize=C.f(8.5), color=col, fontweight="bold", zorder=5)


def panel_5d(fig, region):
    df, eq = T.forest_table()
    order = [T.SHORT[k] for k, _ in T.SPECS] + ["accuracy-matched pairs", "root release month instead", "joint model: upload month", "joint model: root release month"]
    ax = fig.add_subplot(region); w = 0.19
    ax.axvspan(-0.5, 0.5, color=HIGHLIGHT, zorder=0, lw=0)
    for i, row in enumerate(order):
        for k, smp in enumerate(T.SAMPLES):
            r = df[(df["sample"] == smp) & (df.row == row)].iloc[0]; fc, ec, h, _ = SAMP[smp]; x = i + (k - 1.5) * w
            crossbar(ax, x, r.est, r.lo, r.hi, w * 0.86, fc, ec, h)
            if r.lo > 0 or r.hi < 0: star(ax, x, r.hi + 0.15, ec)
    ax.axhline(0, color=C.INK, lw=0.9, zorder=2)
    ax.axvline(len(T.SPECS) - 0.5, color="#888888", lw=0.8, ls="--")
    ax.set_xticks(range(len(order))); ax.set_xticklabels(order, rotation=40, ha="right", fontsize=C.f(5.4))
    for t in ax.get_xticklabels():
        pre = t.get_text().startswith("pre-specified"); t.set_color("#1E7B1E" if pre else "#5E2C82"); t.set_fontweight("bold" if pre else "normal")
    ax.set_xlim(-0.6, len(order) - 0.4); ax.set_ylim(-9, 11); ax.set_ylabel("same-month coefficient (points)")
    ax.grid(axis="x", visible=False)
    ax.text(len(T.SPECS) - 0.55, 10.6, "added checks →", fontsize=C.f(5.0), color="#555555", va="top", ha="right")
    ax.text(-0.45, 10.6, "pre-\nspecified", fontsize=C.f(5.0), color="#1E7B1E", va="top", fontweight="bold")
    h = [Patch(fc=SAMP[s][0], ec=SAMP[s][1], hatch=SAMP[s][2], label=f"{SAMP[s][3]} (90% bound ±{eq[s]:.1f})") for s in T.SAMPLES]
    ax.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=4, fontsize=C.f(5.2), frameon=True, handlelength=2.2, handleheight=1.2)
    ax.text(0.995, 0.02, "box: 95% jackknife interval, line: estimate; * interval excludes 0", transform=ax.transAxes, ha="right", va="bottom", fontsize=C.f(4.8), color="#444444")
    ax.text(-0.04, 1.12, "d", transform=ax.transAxes, fontsize=C.f(10.5), fontweight="bold", ha="right", va="bottom")
    ax.set_title("Same-month coefficient across specifications and samples", fontsize=C.f(7.0), fontweight="bold", pad=24)
    return df


def panel_6f(fig, region):
    inf = data.csv("exp04_final/inference_audit.csv"); bt = data.csv("exp04_revision3/R10.csv").query("analysis == 'root cluster bootstrap (percentile)'")
    draws = {("same_root", "primary"): pd.read_csv(style.DATA_OUT / "fe2_bootstrap_primary.csv").same_root.to_numpy(),
             ("same_root", "expanded"): pd.read_csv(style.DATA_OUT / "fe2_bootstrap_expanded.csv").same_root.to_numpy(),
             ("gap0", "primary"): pd.read_csv(style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary.csv").gap0.to_numpy(),
             ("gap0", "primary_S2"): pd.read_csv(style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary_S2.csv").gap0.to_numpy()}
    d1 = data.csv("exp04_heterogeneity/delete_one_root.csv")
    sub = region.subgridspec(1, 2, wspace=0.16); w = 0.2; used = []
    for c, (term, ttl, yl) in enumerate((("same_root", "Shared-root coefficient", (7, 24)), ("gap0", "Same-month coefficient", (-4.6, 3.2)))):
        ax = fig.add_subplot(sub[c]); ax.axvspan(-0.5, 0.5, color=HIGHLIGHT, zorder=0, lw=0)
        for i, (pop, pl) in enumerate((("primary", "primary"), ("primary_S2", "primary, S2"), ("expanded", "expanded"), ("expanded_S2", "expanded, S2"))):
            base = inf[(inf.population == pop) & (inf.term == term)].set_index("inference"); ref = base.loc[METH[0][0]]
            for k, (key, lab, fc, ec, h) in enumerate(METH):
                x = i + (k - 1.5) * w
                if key == "bootstrap":
                    b = bt[(bt["sample"] == pop) & (bt.term == term)]
                    if not b.empty:
                        lo, hi, e = b.ci95_low.iloc[0], b.ci95_high.iloc[0], b.estimate.iloc[0]
                    elif (term, pop) in draws:                           # no summary row: percentile interval of the committed draws
                        lo, hi = np.percentile(draws[(term, pop)], [2.5, 97.5]); e = ref.estimate
                    else:
                        continue
                    if (term, pop) in draws:
                        v = ax.violinplot([100 * draws[(term, pop)]], positions=[x], widths=w * 1.5, showextrema=False)
                        for bd in v["bodies"]: bd.set_facecolor(fc); bd.set_edgecolor(ec); bd.set_alpha(0.35); bd.set_zorder(2)
                        used.append(f"bootstrap draws {term} {pop}")
                else:
                    r = base.loc[key]; lo, hi, e = r.ci_low, r.ci_high, r.estimate
                crossbar(ax, x, 100 * e, 100 * lo, 100 * hi, w * 0.82, fc, ec, h)
                if k: ax.text(x, 100 * hi + (0.35 if term == "same_root" else 0.12), f"x{(hi - lo) / (ref.ci_high - ref.ci_low):.2f}", ha="center", va="bottom",
                              fontsize=C.f(4.0), rotation=90, color=ec)
            if pop == "primary":
                xs = i + 1.5 * w + 0.2
                v = ax.violinplot([100 * d1[term].to_numpy()], positions=[xs], widths=0.2, showextrema=False)
                for bd in v["bodies"]: bd.set_facecolor("#BBBBBB"); bd.set_edgecolor("#555555"); bd.set_alpha(0.7)
        ax.axhline(0, color=C.INK, lw=0.9, zorder=2) if term == "gap0" else None
        ax.set_xticks(range(4)); ax.set_xticklabels(["primary", "primary, S2", "expanded", "expanded, S2"], fontsize=C.f(5.8))
        ax.get_xticklabels()[0].set_fontweight("bold"); ax.set_ylim(*yl); ax.grid(axis="x", visible=False); ax.set_xlim(-0.55, 3.55)
        ax.set_ylabel("points" if c == 0 else ""); ax.set_title(ttl, fontsize=C.f(6.8), fontweight="bold", pad=3)
        if c == 0:
            ax.text(-0.06, 1.17, "f", transform=ax.transAxes, fontsize=C.f(10.5), fontweight="bold", ha="right", va="bottom")
    h = [Patch(fc=fc, ec=ec, hatch=hh, label=lab.replace("\n", " ")) for _, lab, fc, ec, hh in METH] + [Patch(fc="#BBBBBB", ec="#555555", label="351 delete-one-root estimates")]
    fig.axes[-2].legend(handles=h, loc="lower left", bbox_to_anchor=(0.0, 1.1), ncol=3, fontsize=C.f(5.0), frameon=True, handlelength=2.0, handleheight=1.1, borderaxespad=0)
    # encoding note is in the caption (it collided with the S2 violin here)
    return used


def main():
    C.PANEL_DIR = OUT8; C.PANEL_MAN = OUT8 / "panels"; OUT8.mkdir(parents=True, exist_ok=True)
    C.standalone()
    ins5 = [style.DATA_OUT / "fe5_gap0_specs.csv", data.RES / "exp04_revision3/R13.csv", data.RES / "exp04_revision2/revision2.csv"]
    ins6 = [data.RES / "exp04_final/inference_audit.csv", data.RES / "exp04_revision3/R10.csv", style.DATA_OUT / "fe2_bootstrap_primary.csv", style.DATA_OUT / "fe2_bootstrap_expanded.csv",
            style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary.csv", style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary_S2.csv", data.RES / "exp04_heterogeneity/delete_one_root.csv"]
    out = [C.export_panel("v8_fig5d", C.DOUBLE, 3.1, panel_5d, script=SCRIPT, inputs=ins5),
           C.export_panel("v8_fig6f", C.DOUBLE, 2.6, panel_6f, script=SCRIPT, inputs=ins6)]
    C.combined()
    return out


if __name__ == "__main__":
    for x in main():
        print(x["panel"], round(x["width_in"], 2), x["height_in"], x["all_artists_inside_canvas"], x["min_font_pt"], x["text_overlaps"][:4])
