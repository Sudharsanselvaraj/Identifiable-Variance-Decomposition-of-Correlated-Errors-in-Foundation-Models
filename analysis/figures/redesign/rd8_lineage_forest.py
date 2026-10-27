"""Round-8 Fig. 6a: shared-root coefficient across analyses as an annotated "multiverse" forest. Same rows as rd7_lineage.forest_rows()
(every value read from committed result files; nothing re-estimated). Additions are arithmetic on those rows only:
difference from the primary estimate, interval width relative to the primary model-level interval, a kernel density of the point
estimates (all rows except the different estimand), (the pair-count column of the earlier version was dropped as the least informative, audit item A-12).
Run: python -m analysis.figures.redesign.rd8_lineage_forest
"""
from __future__ import annotations

import numpy as np
from matplotlib.colors import TwoSlopeNorm
from matplotlib.patches import FancyBboxPatch, Rectangle
from scipy.stats import gaussian_kde

from .. import data, style
from . import common6 as C
from .common6 import plt
from .rd7_lineage import forest_rows
from .rd8_coefplots import OUT8

SCRIPT = "analysis/figures/redesign/rd8_lineage_forest.py"
GROUPS = [("Pre-specified", "#1F5FAD", lambda r: r["kind"] == "P"),
          ("Influence and uploader", "#7B3FA0", lambda r: r["label"] in ("omit the two largest roots", "control for same uploader", "exclude same-uploader same-root pairs")),
          ("Item set (MMLU-Redux)", "#B5651D", lambda r: r["label"].startswith("MMLU-Redux")),
          ("Accuracy control", "#1E7B5A", lambda r: r["label"].startswith(("quadratic", "accuracy"))),
          ("Item difficulty", "#B0306A", lambda r: r["label"].startswith(("pair x item", "item-difficulty"))),
          ("Timing and data quality", "#5A6A1E", lambda r: r["label"] in ("root release month as timing measure", "without degenerate models, clusters collapsed", "config-consistent models only")),
          ("Different estimand", "#6E6E6E", lambda r: r["kind"] == "E")]
SHAPE = {"P": "o", "H": "s", "E": "D"}


def grouped():
    rows = forest_rows(); out = []
    for g, col, f in GROUPS:
        sel = [r for r in rows if f(r)]
        assert sel, g
        out.append((g, col, sel))
    assert sum(len(s) for _, _, s in out) == len(rows)               # every row in exactly one group
    return out


def panel(fig, region):
    gr = grouped(); pri = gr[0][2][0]; ref_w = pri["hi"] - pri["lo"]
    sub = region.subgridspec(2, 6, height_ratios=[0.12, 1], width_ratios=[0.012, 0.5, 1.05, 0.13, 0.19, 0.085], hspace=0.03, wspace=0.05)
    ax = fig.add_subplot(sub[1, 2]); top = fig.add_subplot(sub[0, 2], sharex=ax)
    axg = fig.add_subplot(sub[1, 0], sharey=ax); axl = fig.add_subplot(sub[1, 1], sharey=ax); axd = fig.add_subplot(sub[1, 3], sharey=ax)
    axw = fig.add_subplot(sub[1, 4], sharey=ax); axs = fig.add_subplot(sub[1, 5], sharey=ax)
    y = 0; ys, recs = [], []
    for gi, (g, col, sel) in enumerate(gr):
        axl.text(0.0, y - 0.05, g, ha="left", va="center", fontsize=C.f(5.2), color=col, fontweight="bold")
        y += 0.95; y0 = y
        for r in sel:
            ys.append(y); recs.append((r, col)); y += 1
        for a in (ax, axd, axw, axs, axl):
            if gi % 2 == 0: a.axhspan(y0 - 1.45, y - 0.5, color="#F3F6FA", zorder=0, lw=0)
        axg.add_patch(Rectangle((0, y0 - 1.45), 1, y - y0 + 0.95, fc=col, ec="none"))
        y += 0.5
    n = y - 0.5
    ax.axvspan(pri["jlo"], pri["jhi"], color="#1F5FAD", alpha=0.08, zorder=0, lw=0)
    ax.axvline(pri["est"], color="#1F5FAD", lw=0.8, ls="--", zorder=1); ax.axvline(0, color=C.INK, lw=0.6)
    for yy, (r, col) in zip(ys, recs):
        if r.get("jlo") is not None and not np.isnan(r["jlo"]):
            ax.plot([r["jlo"], r["jhi"]], [yy, yy], color=col, lw=3.4, alpha=0.25, solid_capstyle="round", zorder=2)
        ax.plot([r["lo"], r["hi"]], [yy, yy], color=col, lw=1.2, solid_capstyle="butt", zorder=3)
        for xv in (r["lo"], r["hi"]): ax.plot([xv, xv], [yy - 0.18, yy + 0.18], color=col, lw=0.8, zorder=3)
        ax.scatter(r["est"], yy, marker=SHAPE[r["kind"]], s=24, color=col, ec="white", lw=0.6, zorder=4)
        axl.text(0.97, yy, r["label"].replace(" (all others kept)", "").replace("MMLU-Redux: ", "").replace("exclude same-uploader same-root pairs", "exclude same-uploader pairs").replace("without degenerate models, clusters collapsed", "degenerate models removed, clusters collapsed").replace(" (different estimand)", "").replace("items annotated correct only", "annotated correct only").replace("accuracy-matched pairs (|diff| <= 0.02)", "matched pairs (|accuracy diff.| <= 0.02)").replace("degenerate models removed, clusters collapsed", "degenerate removed, clusters merged").replace("root release month as timing measure", "root release month as timing"), ha="right", va="center", fontsize=C.f(4.6), color=col)
    ax.set_yticks([]); ax.set_ylim(n - 0.3, -0.7); ax.set_xlim(0, 33); ax.set_xlabel("shared-root coefficient (points), 95% interval")
    est = np.array([r["est"] for r, _ in recs if r["kind"] != "E"]); xs = np.linspace(0, 33, 400); kd = gaussian_kde(est)(xs)
    top.fill_between(xs, 0, kd, color="#1F5FAD", alpha=0.25, lw=0); top.plot(xs, kd, color="#1F5FAD", lw=1.0)
    top.plot(est, np.full(len(est), kd.max() * 0.06), "|", color="#1F5FAD", ms=4, mew=0.6)
    top.axvline(pri["est"], color="#1F5FAD", lw=0.8, ls="--"); top.set_ylim(0, kd.max() * 1.15); top.axis("off")
    top.text(0.99, 0.9, f"{len(est)} estimates: {est.min():.1f} to {est.max():.1f} points", transform=top.transAxes, ha="right", va="top", fontsize=C.f(4.8), color="#1F5FAD")
    for a in (axg, axl):
        a.set_xlim(0, 1); a.axis("off")
    d = np.array([r["est"] - pri["est"] for r, _ in recs]); norm = TwoSlopeNorm(vcenter=0, vmin=-4, vmax=4); cm = plt.get_cmap("RdBu_r")
    wr = np.array([(r["hi"] - r["lo"]) / ref_w for r, _ in recs])
    for yy, dv, w_, (r, col) in zip(ys, d, wr, recs):
        rgba = cm(norm(np.clip(dv, -4, 4))); axd.add_patch(Rectangle((0.05, yy - 0.42), 0.9, 0.84, fc=rgba, ec="white", lw=0.6))
        axd.text(0.5, yy, f"{dv:+.1f}", ha="center", va="center", fontsize=C.f(4.4), color="white" if abs(dv) > 2.5 else C.INK)
        axw.barh(yy, w_, height=0.62, color=col, alpha=0.75, lw=0)
        axw.text(w_ + 0.06, yy, f"{w_:.1f}", va="center", fontsize=C.f(4.1), color="#444444")
        axs.add_patch(FancyBboxPatch((0.04, yy - 0.36), 0.92, 0.72, boxstyle="round,pad=0,rounding_size=0.25", fc={"P": "#1F5FAD", "H": "#7B3FA0", "E": "#6E6E6E"}[r["kind"]], ec="none"))
        axs.text(0.5, yy, {"P": "P", "H": "H", "E": "E"}[r["kind"]], ha="center", va="center", fontsize=C.f(4.4), color="white", fontweight="bold")
    for a, ttl in ((axd, "Δ vs\nprimary"), (axw, "interval width\n(x primary)"), (axs, "status")):
        a.set_title(ttl, fontsize=C.f(4.9), pad=2); a.tick_params(labelleft=False, left=False)
    axd.set_xlim(0, 1); axd.set_xticks([]); axs.set_xlim(0, 1); axs.set_xticks([])
    axw.set_xlim(0, 3.3); axw.set_xticks([0, 1, 2, 3]); axw.axvline(1, color=C.INK, lw=0.5, ls=":")
    for a in (axd, axs): a.grid(False)
    for a in (axd, axw, axs):
        for sp in a.spines.values(): sp.set_visible(False)
    h = [plt.Line2D([], [], color="#1F5FAD", marker="o", lw=1.2, ms=4, label="P pre-specified: thin = model-level 95% CI (planned), shaded = jackknife"),
         plt.Line2D([], [], color="#7B3FA0", marker="s", lw=1.2, ms=4, label="H post hoc: jackknife 95% CI"),
         plt.Line2D([], [], color="#6E6E6E", marker="D", lw=1.2, ms=4, label="E different estimand"),
         plt.Rectangle((0, 0), 1, 1, fc="#1F5FAD", alpha=0.15, label="primary jackknife interval")]
    ax.legend(handles=h, loc="upper center", bbox_to_anchor=(0.35, -0.11), ncol=2, fontsize=C.f(4.5), frameon=False)
    top.text(-0.5, 1.0, "a", transform=top.transAxes, fontsize=C.f(10.5), fontweight="bold", ha="right", va="top")
    top.set_title(f"Shared-root coefficient across {len(recs)} analyses", fontsize=C.f(7.2), fontweight="bold", pad=2)
    return recs


def main():
    C.PANEL_DIR = OUT8; C.PANEL_MAN = OUT8 / "panels"; OUT8.mkdir(parents=True, exist_ok=True)
    C.standalone()
    ins = [data.RES / p for p in ("exp04_final/prereg_12.csv", "exp04_final/inference_audit.csv", "exp04_revision3/R7.csv", "exp04_revision3/R9.csv",
                                  "exp04_item_null/item_null.csv", "exp04_revision2/revision2.csv")] + [style.DATA_OUT / "fe8_checks.csv"]
    m = C.export_panel("v8_fig6a", C.DOUBLE, 4.35, panel, script=SCRIPT, inputs=ins)
    C.combined()
    return m


if __name__ == "__main__":
    x = main(); print(x["panel"], x["height_in"], x["all_artists_inside_canvas"], x["min_font_pt"], x["text_overlaps"][:4])
