"""Round-7 Fig. 6: lineage evidence (estimates with intervals, robustness, heterogeneity, dose-response, influence, inference).

Every plotted value is read from a committed result file; nothing is re-estimated here.
(a) forest of the shared-root coefficient: the 12 pre-specified analyses (prereg_12.csv, model-level 95% CI as pre-specified; jackknife
    95% CI added where inference_audit.csv has it), then post hoc checks with jackknife 95% CIs (fe8_checks.csv, R7.csv, R9.csv,
    item_null.csv, revision2.csv); the model without accuracy terms is a different estimand and is drawn apart;
(b) per-root coefficients (fe6_per_root.csv, 63 roots) ranked, marker area ~ same-root pairs, model-level 95% CI only for roots with
    >= 10 pairs, with the pair-weighted (13.3), random-effects (R8) and unweighted (R8) estimands as reference lines;
(c) per-subject coefficients for the 57 MMLU subjects (per_subject.csv), ranked, coloured by MMLU category, model-level 95% CI;
(d) dose-response: tree distance and relation type across roots (revision2.csv) and within roots (R8.csv), jackknife 95% CI;
(e) influence: the 351 delete-one-root estimates (delete_one_root.csv) and leave-k-roots-out (fe2_leave_k.csv);
(f) interval ladder: 3 variance estimators x 4 samples (inference_audit.csv) plus the root-bootstrap percentile interval (R10.csv);
(g) share of the jackknife variance by root: drawn by rd6_inference.panel_c, unchanged.
Run: python -m analysis.figures.redesign.rd7_lineage
"""
from __future__ import annotations

import importlib.util
import json

import numpy as np
import pandas as pd

from .. import data, style
from . import common6 as C
from . import rd6_inference as R6I
from .common6 import plt

OUT7 = style.OUT / "redesign_v7"
SCRIPT = "analysis/figures/redesign/rd7_lineage.py"
P, X, H = "#2B6CB0", "#F08A24", "#8E44AD"      # pre-specified / exploratory / post hoc (common6 convention)
Z = 1.959964


def mmlu_category():
    spec = importlib.util.spec_from_file_location("mf", style.ROOT / "scripts" / "make_exp04_figures.py")
    src = open(spec.origin).read()
    i = src.index("MMLU_CATEGORY = {"); j = src.index("\n\n", i)
    ns = {}
    exec(src[i:j], ns)                     # the dict literal only; no plotting code is executed
    return ns["MMLU_CATEGORY"]


def forest_rows():
    """Rows for panel (a): (label, est, lo, hi, kind, ci_type, extra) in points."""
    pre = data.csv("exp04_final/prereg_12.csv").query("term == 'same_root'")
    inf = data.csv("exp04_final/inference_audit.csv").query("term == 'same_root' and inference == 'delete-one-root jackknife'").set_index("population")
    lab = {"primary": "primary", "primary_strict": "primary, strict", "primary_S1position": "primary, S1", "primary_S2acc0.3": "primary, S2",
           "primary_S1position_S2acc0.3": "primary, S1 + S2", "primary_strict_S1position_S2acc0.3": "primary, strict + S1 + S2",
           "expanded": "expanded", "expanded_strict": "expanded, strict", "expanded_S1position": "expanded, S1", "expanded_S2acc0.3": "expanded, S2",
           "expanded_S1position_S2acc0.3": "expanded, S1 + S2", "expanded_strict_S1position_S2acc0.3": "expanded, strict + S1 + S2"}
    jk = {"primary": "primary", "primary_S2acc0.3": "primary_S2", "expanded": "expanded", "expanded_S2acc0.3": "expanded_S2"}
    rows = []
    for r in pre.itertuples():
        j = inf.loc[jk[r.analysis]] if r.analysis in jk else None
        rows.append(dict(label=lab[r.analysis], est=100 * r.estimate, lo=100 * r.ci_low, hi=100 * r.ci_high, kind="P",
                         jlo=None if j is None else 100 * j.ci_low, jhi=None if j is None else 100 * j.ci_high, n=int(r.pairs)))
    fe8 = data.csv("../results/figures/data/fe8_checks.csv".replace("../results/", "")) if False else pd.read_csv(style.DATA_OUT / "fe8_checks.csv")
    for r in fe8.itertuples():
        if r.check.startswith("Full primary"):
            continue
        rows.append(dict(label=r.check.replace("Omit the two roots with most same-root pairs", "omit the two largest roots").replace("Control for same uploader", "control for same uploader")
                         .replace("Exclude same-root pairs by one uploader", "exclude same-uploader same-root pairs").replace("MMLU-Redux: ", "MMLU-Redux: "),
                         est=100 * r.estimate, lo=100 * r.lo, hi=100 * r.hi, kind="H", jlo=None, jhi=None, n=None))
    r7 = data.csv("exp04_revision3/R7.csv").query("sample == 'primary' and term == 'same_root'")
    for name in ("quadratic accuracy surface", "accuracy cells: deciles (55 cells)", "accuracy cells: 20 bins (210 cells)", "accuracy-matched pairs (|diff| <= 0.02) + decile cells"):
        r = r7[r7.analysis == name].iloc[0]
        rows.append(dict(label=name.replace("accuracy-matched pairs (|diff| <= 0.02) + decile cells", "accuracy-matched pairs (|diff| <= 0.02)"),
                         est=100 * r.estimate, lo=100 * r.ci95_low, hi=100 * r.ci95_high, kind="H", jlo=None, jhi=None, n=int(r.pairs)))
    r9 = data.csv("exp04_revision3/R9.csv").query("sample == 'primary' and term == 'same_root'")
    r = r9[r9.analysis == "pair x item model with item fixed effects"].iloc[0]
    rows.append(dict(label="pair x item model, item fixed effects", est=100 * r.estimate, lo=100 * r.ci95_low, hi=100 * r.ci95_high, kind="H", jlo=None, jhi=None, n=None))
    nl = data.csv("exp04_item_null/item_null.csv").query("population == 'primary' and term == 'same_root'")
    for key, lab_ in (("N1a", "item-difficulty null N1a"), ("N1b", "item-difficulty null N1b")):
        r = nl[nl.outcome.str.startswith(key)].iloc[0]
        rows.append(dict(label=lab_, est=100 * r.estimate, lo=100 * (r.estimate - Z * r.se_jackknife), hi=100 * (r.estimate + Z * r.se_jackknife), kind="H", jlo=None, jhi=None, n=None))
    rv = data.csv("exp04_revision2/revision2.csv").query("population == 'primary' and term == 'same_root'")
    for name, lab_ in (("root release month in place of upload month", "root release month as timing measure"),
                       ("data quality: both", "without degenerate models, clusters collapsed"),
                       ("without models whose config contradicts the card", "config-consistent models only")):
        r = rv[rv.analysis == name].iloc[0]
        rows.append(dict(label=lab_, est=100 * r.estimate, lo=100 * r.ci95_low, hi=100 * r.ci95_high, kind="H", jlo=None, jhi=None, n=None))
    raw = r7[r7.analysis == "no accuracy terms (total association)"].iloc[0]
    rows.append(dict(label="no accuracy terms (different estimand)", est=100 * raw.estimate, lo=100 * raw.ci95_low, hi=100 * raw.ci95_high, kind="E", jlo=None, jhi=None, n=None))
    return rows


def panel_a(fig, region, rows):
    ax = fig.add_subplot(region)
    y = 0; yt, yl, cols = [], [], []
    for k, r in enumerate(rows):
        if k and rows[k - 1]["kind"] != r["kind"]:
            y += 0.7
        col = {"P": P, "H": H, "E": C.GREY}[r["kind"]]
        ax.plot([r["lo"], r["hi"]], [y, y], color=col, lw=1.0, solid_capstyle="butt", zorder=2)
        if r["jlo"] is not None:
            ax.plot([r["jlo"], r["jhi"]], [y, y], color=col, lw=2.8, alpha=0.35, solid_capstyle="butt", zorder=1)
        ax.plot(r["est"], y, "D" if r["kind"] == "E" else "o", color=col, ms=3.6, mec="white", mew=0.5, zorder=3)
        if r["n"]:
            ax.text(1.005, y, f"{r['n']:,}", transform=ax.get_yaxis_transform(), fontsize=C.f(4.8), va="center", ha="left", color="#555555")
        yt.append(y); yl.append(r["label"]); cols.append(col); y += 1
    pri = rows[0]["est"]
    ax.axvline(pri, color=P, lw=0.7, ls="--", zorder=0); ax.axvline(0, color=C.INK, lw=0.6)
    ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=C.f(4.9)); ax.set_ylim(y - 0.4, -0.6)
    for t, c in zip(ax.get_yticklabels(), cols): t.set_color(c)
    ax.set_xlim(0, 33); ax.set_xlabel("shared-root coefficient (points), 95% CI")
    ax.text(1.005, -1.0, "pairs", transform=ax.get_yaxis_transform(), fontsize=C.f(4.8), va="center", ha="left", color="#555555")
    h = [plt.Line2D([], [], color=P, marker="o", lw=1.0, ms=3.5, label="pre-specified"),
         plt.Line2D([], [], color=H, marker="o", lw=1.0, ms=3.5, label="post hoc"),
         plt.Line2D([], [], color=C.GREY, marker="D", lw=1.0, ms=3.5, label="different estimand")]
    ax.legend(handles=h, loc="center right", bbox_to_anchor=(0.995, 0.6), fontsize=C.f(4.8))
    ax.text(0.99, 0.985, "pre-specified: thin = model-level CI (as planned),\nshaded = jackknife CI; post hoc: jackknife CI", transform=ax.transAxes, ha="right", va="top", fontsize=C.f(4.4), color="#444444")
    C.head(ax, "a", "Shared-root coefficient across analyses", x=-0.02)


def panel_b(fig, region):
    pr = pd.read_csv(style.DATA_OUT / "fe6_per_root.csv").sort_values("estimate").reset_index(drop=True)
    r8 = data.csv("exp04_revision3/R8.csv"); pri = data.csv("exp04_final/prereg_12.csv").query("analysis == 'primary' and term == 'same_root'").estimate.iloc[0]
    re = r8[r8.analysis.str.contains("random-effects")].estimate.iloc[0]; um = r8[r8.analysis.str.contains("unweighted")].estimate.iloc[0]
    ax = fig.add_subplot(region); x = np.arange(len(pr))
    big = pr.pairs >= 10
    for i_, r in pr[big].iterrows():
        ax.plot([i_, i_], [100 * (r.estimate - Z * r.se), 100 * (r.estimate + Z * r.se)], color=P, lw=0.8, zorder=2)
    ax.scatter(x, 100 * pr.estimate, s=4 + 60 * np.sqrt(pr.pairs / pr.pairs.max()), color=np.where(big, P, "#B0B0B0"), ec="white", lw=0.3, zorder=3)
    for v, c, ls, lab in ((pri, P, "--", f"pair-weighted {100 * pri:.1f}"), (re, H, "-.", f"random effects {100 * re:.1f}"), (um, C.GREY, ":", f"unweighted {100 * um:.1f}")):
        ax.axhline(100 * v, color=c, lw=0.9, ls=ls, label=lab)
    ax.axhline(0, color=C.INK, lw=0.6)
    ax.set_xticks([]); ax.set_xlabel(f"{len(pr)} roots with same-root pairs, ranked by estimate"); ax.set_ylabel("shared-root coefficient (points)")
    ax.legend(loc="upper left", fontsize=C.f(4.8))
    C.statbox(ax, f"blue: {int(big.sum())} roots with >= 10 pairs\n(model-level 95% CI)\ngrey: < 10 pairs, no interval\narea ~ same-root pairs", loc="lower right", fs=4.8)
    C.head(ax, "b", "Per-root coefficients", x=-0.02)


def panel_c(fig, region):
    ps = data.csv("exp04_heterogeneity/per_subject.csv").sort_values("same_root").reset_index(drop=True)
    cat = mmlu_category(); colmap = {"STEM": C.BLUE, "humanities": C.RED, "social sciences": C.GREEN, "other": C.ORANGE}
    pri = data.csv("exp04_final/prereg_12.csv").query("analysis == 'primary' and term == 'same_root'").estimate.iloc[0]
    ax = fig.add_subplot(region); x = np.arange(len(ps))
    cs = [colmap[cat[s]] for s in ps.subject]
    ax.vlines(x, 100 * (ps.same_root - Z * ps.same_root_se), 100 * (ps.same_root + Z * ps.same_root_se), colors=cs, lw=0.8, zorder=2)
    ax.scatter(x, 100 * ps.same_root, c=cs, s=10, ec="white", lw=0.3, zorder=3)
    ax.axhline(100 * pri, color=P, lw=0.8, ls="--"); ax.axhline(0, color=C.INK, lw=0.6)
    ax.set_xticks(x); ax.set_xticklabels([s.replace("_", " ") for s in ps.subject], rotation=90, fontsize=C.f(3.9))
    for t, c in zip(ax.get_xticklabels(), cs): t.set_color(c)
    ax.set_xlim(-0.8, len(ps) - 0.2); ax.set_ylabel("points")
    ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=c, label=k) for k, c in colmap.items()] + [plt.Line2D([], [], color=P, ls="--", label=f"all subjects {100 * pri:.1f}")],
              loc="upper left", ncol=5, fontsize=C.f(4.8))
    lo = int((ps.same_root - Z * ps.same_root_se > 0).sum())
    C.statbox(ax, f"{len(ps)} subjects; {lo} intervals exclude 0", loc="lower right", fs=4.8)
    C.head(ax, "c", "Per-subject coefficients (57 MMLU subjects)", x=-0.02)


def panel_d(fig, region):
    rv = data.csv("exp04_revision2/revision2.csv").query("population == 'primary'"); r8 = data.csv("exp04_revision3/R8.csv")
    td = rv[rv.analysis == "lineage dose-response: tree distance"].set_index("term")
    rel = rv[rv.analysis == "lineage dose-response: relation type"].set_index("term")
    wt = r8[r8.analysis.str.startswith("within root: tree distance")].set_index("term")
    wr = r8[r8.analysis.str.startswith("within root: relation")].set_index("term")
    ax = fig.add_subplot(region)
    groups = [("across roots: tree distance (ref. different root)", [("1", td.loc["distance 1"]), ("2", td.loc["distance 2"]), ("3+", td.loc["distance 3+"])], P, "o"),
              ("across roots: relation (ref. different root)", [("anc.-desc.", rel.loc["ancestor-descendant"]), ("siblings", rel.loc["siblings"]), ("more distant", rel.loc["more distant"])], C.TEAL, "s"),
              ("within roots: tree distance (ref. 3+)", [("1", wt.loc["distance 1"]), ("2", wt.loc["distance 2"])], H, "^"),
              ("within roots: relation (ref. more distant)", [("anc.-desc.", wr.loc["ancestor-descendant"]), ("siblings", wr.loc["siblings"])], C.PINK, "v")]
    y = 0; yt, yl = [], []
    for g, items, col, mk in groups:
        ax.text(23.5, y - 0.75, g, fontsize=C.f(4.6), color=col, fontweight="bold", va="bottom", ha="right")
        for lab, r in items:
            ax.plot([100 * r.ci95_low, 100 * r.ci95_high], [y, y], color=col, lw=1.1)
            ax.plot(100 * r.estimate, y, mk, color=col, ms=3.8, mec="white", mew=0.5)
            ax.text(100 * r.ci95_high + 0.4, y, f"{100 * r.estimate:.1f}", fontsize=C.f(4.6), va="center")
            yt.append(y); yl.append(lab); y += 1
        y += 1.3
    ax.axvline(0, color=C.INK, lw=0.6)
    ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=C.f(4.9)); ax.set_ylim(y - 1.0, -1.6); ax.set_xlim(-1, 24)
    ax.set_xlabel("coefficient (points), jackknife 95% CI")
    C.head(ax, "d", "Dose-response (post hoc)", x=-0.02)


def panel_e(fig, region):
    d1 = data.csv("exp04_heterogeneity/delete_one_root.csv"); lk = pd.read_csv(style.DATA_OUT / "fe2_leave_k.csv").query("population == 'primary'")
    inf = data.csv("exp04_final/inference_audit.csv").query("population == 'primary' and term == 'same_root' and inference == 'delete-one-root jackknife'").iloc[0]
    sub = region.subgridspec(2, 1, height_ratios=[1, 1], hspace=0.55)
    ax = fig.add_subplot(sub[0])
    v = np.sort(100 * d1.same_root.to_numpy())
    ax.axvspan(100 * inf.ci_low, 100 * inf.ci_high, color=P, alpha=0.12, lw=0, label="jackknife 95% CI")
    ax.plot(v, np.arange(1, len(v) + 1) / len(v), color=P, lw=1.3, drawstyle="steps-post", label=f"{len(v)} delete-one-root estimates")
    ax.axvline(100 * inf.estimate, color=P, lw=0.8, ls="--")
    ax.set_xlim(10, 17); ax.set_ylabel("ECDF"); ax.set_xlabel("shared-root coefficient (points)", labelpad=1)
    ax.legend(loc="upper left", fontsize=C.f(4.6))
    C.statbox(ax, f"range {v.min():.2f} to {v.max():.2f}", loc="lower right", fs=4.6)
    C.head(ax, "e", "Influence of roots", x=-0.02)
    ax = fig.add_subplot(sub[1])
    lk = lk.sort_values("k")
    ax.errorbar(lk.k, 100 * lk.estimate, yerr=Z * 100 * lk.se, fmt="o", color=H, ms=3.6, mec="white", capsize=2, lw=1.0)
    ax.axhline(100 * inf.estimate, color=P, lw=0.8, ls="--"); ax.axhline(0, color=C.INK, lw=0.6)
    ax.set_xticks(lk.k); ax.set_xlabel("largest roots removed (k)", labelpad=1); ax.set_ylabel("points"); ax.set_ylim(0, 30)
    for r in lk.itertuples():
        ax.text(r.k, 100 * (r.estimate + Z * r.se) + 1.0, f"{int(r.same_root_pairs):,}", ha="center", fontsize=C.f(4.2), color="#555555")
    ax.text(0.99, 0.04, "labels: same-root pairs left; 95% CI", transform=ax.transAxes, ha="right", fontsize=C.f(4.4), color="#555555")


def panel_f(fig, region):
    inf = data.csv("exp04_final/inference_audit.csv"); bt = data.csv("exp04_revision3/R10.csv").query("analysis == 'root cluster bootstrap (percentile)'")
    meth = [("model-dyadic (pre-registered)", "model-level dyadic (pre-specified)", P, "o"), ("root-dyadic", "root-level dyadic", X, "s"),
            ("delete-one-root jackknife", "jackknife over roots", H, "^"), ("bootstrap", "root bootstrap, percentile (999 draws)", C.GREEN, "D")]
    pops = [("primary", "primary"), ("primary_S2", "primary, S2"), ("expanded", "expanded"), ("expanded_S2", "expanded, S2")]
    sub = region.subgridspec(1, 2, wspace=0.08)
    for c, (term, ttl, xl) in enumerate((("same_root", "shared-root coefficient", (8, 21)), ("gap0", "same-month coefficient", (-4, 3)))):
        ax = fig.add_subplot(sub[c]); y = 0; yt = []
        for pop, pl in pops:
            base = inf[(inf.population == pop) & (inf.term == term)].set_index("inference"); ref = base.loc[meth[0][0]]
            ys = []
            for k, (key, ml, col, mk) in enumerate(meth):
                if key == "bootstrap":
                    b = bt[(bt["sample"] == pop) & (bt.term == term)]
                    if b.empty: continue
                    lo, hi, e = b.ci95_low.iloc[0], b.ci95_high.iloc[0], b.estimate.iloc[0]
                else:
                    r = base.loc[key]; lo, hi, e = r.ci_low, r.ci_high, r.estimate
                ax.plot([100 * lo, 100 * hi], [y, y], color=col, lw=1.4, solid_capstyle="butt"); ax.plot(100 * e, y, mk, color=col, ms=3.2, mec="white", mew=0.4)
                if k: ax.text(100 * hi + 0.15, y, f"x{(hi - lo) / (ref.ci_high - ref.ci_low):.2f}", fontsize=C.f(4.2), va="center", color=col)
                ys.append(y); y += 1
            yt.append(np.mean(ys)); y += 0.8
        ax.axvline(0, color=C.INK, lw=0.6); ax.set_xlim(*xl); ax.set_ylim(y - 0.6, -0.8)
        ax.set_yticks(yt); ax.set_yticklabels([p[1] for p in pops] if c == 0 else [])
        ax.set_xlabel("points, 95% interval"); ax.set_title(ttl, fontsize=C.f(6.0), pad=3)
        if c == 0:
            ax.legend(handles=[plt.Line2D([], [], color=col, marker=mk, lw=1.4, ms=3.2, label=ml) for _, ml, col, mk in meth], loc="lower left", ncol=4,
                      bbox_to_anchor=(0.0, 1.11), fontsize=C.f(4.6), frameon=False, borderaxespad=0)
            ax.text(-0.02, 1.02, "f", transform=ax.transAxes, fontsize=C.f(10.5), fontweight="bold", ha="right", va="bottom")
    fig.axes[-2].text(1.04, 1.36, "Uncertainty by dependence unit (x: width relative to the model-level interval)", transform=fig.axes[-2].transAxes, ha="center", va="bottom", fontsize=C.f(6.6), fontweight="bold")


def panel_g(fig, region):
    ctx = R6I.context()
    R6I.panel_c(fig, ctx, region)
    for t in fig.axes[0].texts:
        if t.get_text() == "c": t.set_text("g")


def main():
    C.PANEL_DIR = OUT7; C.PANEL_MAN = OUT7 / "panels"; OUT7.mkdir(parents=True, exist_ok=True)
    C.standalone()
    rows = forest_rows()
    ins = [data.RES / p for p in ("exp04_final/prereg_12.csv", "exp04_final/inference_audit.csv", "exp04_revision3/R7.csv", "exp04_revision3/R8.csv", "exp04_revision3/R9.csv",
                                  "exp04_revision3/R10.csv", "exp04_item_null/item_null.csv", "exp04_revision2/revision2.csv", "exp04_heterogeneity/per_subject.csv",
                                  "exp04_heterogeneity/delete_one_root.csv")] + [style.DATA_OUT / f for f in ("fe8_checks.csv", "fe6_per_root.csv", "fe2_leave_k.csv")]
    spec = [("v7_fig6a", C.DOUBLE, 4.3, lambda fig, r: panel_a(fig, r, rows)), ("v7_fig6b", C.SINGLE, 2.9, panel_b), ("v7_fig6c", C.DOUBLE, 2.6, panel_c),
            ("v7_fig6d", C.SINGLE, 3.2, panel_d), ("v7_fig6e", C.SINGLE, 3.4, panel_e), ("v7_fig6f", C.DOUBLE, 2.7, panel_f), ("v7_fig6g", C.SINGLE, 3.0, panel_g)]
    out = [C.export_panel(n, w, h, fn, script=SCRIPT, inputs=ins) for n, w, h, fn in spec]
    (OUT7 / "data").mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT7 / "data" / "v7_fig6a_rows.csv", index=False)
    C.combined()
    return out


if __name__ == "__main__":
    for m in main():
        print(m["panel"], round(m["width_in"], 2), m["height_in"], m["all_artists_inside_canvas"], m["min_font_pt"], m["text_overlaps"][:3])
