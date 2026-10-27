"""Round-7 Fig. 5 panels: release-timing evidence as estimates with intervals. Every value is read from a committed file.

(d) forest of the same-month coefficient (pairs uploaded in the same Hub month vs 12 or more months apart, points), one column per sample
    (primary, primary S2, expanded, expanded S2); rows: the 7 specifications of fe5_gap0_specs.csv (jackknife 95% CI; first row
    pre-specified), accuracy-matched pairs (R13.csv, decile cells), root release month in place of upload month and the joint model
    with both timing measures (revision2.csv); shaded band: +-90% equivalence bound of the pre-specified model (revision2.csv,
    equivalence_bound_90), the bounds quoted in the text. The model without accuracy terms is a different estimand (8.6-10.2 points)
    and is listed in the caption, not drawn, so the scale stays readable. Replaces the round-6 heatmap (5d) and bars (5f).
(b) standardised mean differences of accuracy sum and |accuracy difference| between each gap bin and the >= 12-month reference group,
    primary and S2, as a dot plot (computed from the pair data exactly as in rd6_timing.panel_b). Replaces the round-6 bars.
Run: python -m analysis.figures.redesign.rd7_timing
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import data, style
from ..fe5_timing import SAMPLES, SPECS
from . import common6 as C
from . import rd_b_timing as RB
from .common6 import plt
from .rd7_lineage import OUT7, P, H

SCRIPT = "analysis/figures/redesign/rd7_timing.py"
BINS = ["0", "1-2", "3-5", "6-11"]
SLAB = {"primary": "primary", "primary_S2": "primary, S2", "expanded": "expanded", "expanded_S2": "expanded, S2"}
SHORT = {"pre-specified (linear acc_sum, absdiff)": "pre-specified (linear accuracy)", "accuracy cells (10x10 deciles)": "accuracy-cell fixed effects",
         "restricted to reference-group 5-95% accuracy box": "reference-group accuracy range", "reference = 6-11 months (>=12 dropped)": "reference = 6-11 months",
         "overlap-weighted gap0 vs >=12 (weights fixed in jackknife)": "overlap weighting", "pre-specified + same-uploader indicator": "+ same-uploader indicator",
         "different-root pairs only": "different-root pairs only"}


def forest_table():
    specs = pd.read_csv(style.DATA_OUT / "fe5_gap0_specs.csv")
    r13 = data.csv("exp04_revision3/R13.csv").query("term == 'gap0' and analysis == 'accuracy-matched pairs + decile cells (R7)'")
    rv = data.csv("exp04_revision2/revision2.csv")
    rows = []
    for smp in SAMPLES:
        for k, (key, _) in enumerate(SPECS):
            q = specs[(specs["sample"] == smp) & (specs["spec"] == key)].iloc[0]
            rows.append(dict(sample=smp, row=SHORT[key], est=q.estimate_pts, lo=q.ci95_low_pts, hi=q.ci95_high_pts, kind="P" if k == 0 else "H", n=int(q.pairs)))
        m = r13[r13["sample"] == smp].iloc[0]
        rows.append(dict(sample=smp, row="accuracy-matched pairs", est=100 * m.estimate, lo=100 * m.ci95_low, hi=100 * m.ci95_high, kind="H", n=None))
        rr = rv[(rv.population == smp) & (rv.analysis == "root release month in place of upload month") & (rv.term == "gap0")].iloc[0]
        rows.append(dict(sample=smp, row="root release month instead", est=100 * rr.estimate, lo=100 * rr.ci95_low, hi=100 * rr.ci95_high, kind="H", n=None))
        jt = rv[(rv.population == smp) & (rv.analysis == "upload month and root release month together")].set_index("term")
        for t, lab in (("gap0", "joint model: upload month"), ("root_gap0", "joint model: root release month")):
            rows.append(dict(sample=smp, row=lab, est=100 * jt.loc[t].estimate, lo=100 * jt.loc[t].ci95_low, hi=100 * jt.loc[t].ci95_high, kind="H", n=None))
    df = pd.DataFrame(rows)
    eq = rv[(rv.analysis == "pre-registered model") & (rv.term == "gap0")].set_index("population").equivalence_bound_90 * 100
    return df, eq


def panel_d(fig, region):
    df, eq = forest_table()
    order = [SHORT[k] for k, _ in SPECS if k != "no accuracy terms"] + ["accuracy-matched pairs", "root release month instead", "joint model: upload month", "joint model: root release month"]
    sub = region.subgridspec(1, 4, wspace=0.06)
    for c, smp in enumerate(SAMPLES):
        ax = fig.add_subplot(sub[c]); d = df[df["sample"] == smp].set_index("row").loc[order]
        ax.axvspan(-eq[smp], eq[smp], color="#DDE8F3", zorder=0, lw=0)
        ax.axvline(0, color=C.INK, lw=0.7)
        for y, (lab, r) in enumerate(d.iterrows()):
            col = P if r.kind == "P" else H
            excl = r.lo > 0 or r.hi < 0
            ax.plot([r.lo, r.hi], [y, y], color=col, lw=1.2, solid_capstyle="butt")
            ax.plot(r.est, y, "o", color=col if excl else "white", mec=col, mew=0.9, ms=3.6, zorder=3)
        ax.axhline(len(SPECS) - 0.5, color="#999999", lw=0.5, ls="--")
        ax.set_ylim(len(order) - 0.4, -0.6); ax.set_xlim(-6, 6.5); ax.set_xticks([-4, -2, 0, 2, 4, 6])
        ax.set_yticks(range(len(order))); ax.set_yticklabels(order if c == 0 else [], fontsize=C.f(5.0))
        if c == 0:
            for t in ax.get_yticklabels(): t.set_color(P if t.get_text().startswith("pre-specified") else H)
        ax.set_title(f"{SLAB[smp]} (bound ±{eq[smp]:.1f})", fontsize=C.f(5.6), pad=3)
        ax.set_xlabel("points", fontsize=C.f(5.6))
        if c == 0:
            ax.text(-0.02, 1.08, "d", transform=ax.transAxes, fontsize=C.f(10.5), fontweight="bold", ha="right", va="bottom")
    fig.axes[-4].text(2.09, 1.12, "Same-month coefficient across specifications (jackknife 95% CI)", transform=fig.axes[-4].transAxes, ha="center", va="bottom",
                      fontsize=C.f(6.6), fontweight="bold")
    h = [plt.Line2D([], [], color=P, marker="o", lw=1.2, ms=3.5, label="pre-specified"), plt.Line2D([], [], color=H, marker="o", lw=1.2, ms=3.5, label="post hoc"),
         plt.Line2D([], [], color=H, marker="o", mfc="white", lw=1.2, ms=3.5, label="interval includes 0"),
         plt.Rectangle((0, 0), 1, 1, fc="#DDE8F3", label="90% jackknife bounds (pre-specified model)")]
    fig.axes[-4].legend(handles=h, loc="upper left", bbox_to_anchor=(0.0, -0.21), ncol=4, fontsize=C.f(4.8), frameon=False, borderaxespad=0)
    return df, eq


def panel_b(fig, region):
    ax = fig.add_subplot(region)
    ax.axvspan(-0.25, 0.25, color="#E6E6E6", zorder=0, lw=0); ax.axvline(0, color=C.INK, lw=0.7)
    styles = {("acc_sum", "primary"): (C.BLUE, "o", "full"), ("acc_sum", "S2"): (C.BLUE, "o", "none"),
              ("acc_absdiff", "primary"): (C.GREEN, "s", "full"), ("acc_absdiff", "S2"): (C.GREEN, "s", "none")}
    off = {("acc_sum", "primary"): -0.27, ("acc_sum", "S2"): -0.09, ("acc_absdiff", "primary"): 0.09, ("acc_absdiff", "S2"): 0.27}
    out = []
    for tag, ma in (("primary", None), ("S2", 0.30)):
        dd = data.pairs("primary", ma); XX, nm = dd["X"], dd["names"]; g2 = RB.bin_of(dd)
        for cov in ("acc_sum", "acc_absdiff"):
            v = XX[:, nm.index(cov)]; ref = v[g2 == 4]
            smd = [(v[g2 == k].mean() - ref.mean()) / np.sqrt((v[g2 == k].var() + ref.var()) / 2) for k in range(4)]
            col, mk, fill = styles[(cov, tag)]
            ax.plot(smd, np.arange(4) + off[(cov, tag)], ls="none", marker=mk, ms=4.2, color=col, mfc=col if fill == "full" else "white", mew=1.0,
                    label=f"{'accuracy sum' if cov == 'acc_sum' else '|accuracy difference|'}, {tag}")
            for k, sv in enumerate(smd):
                ax.plot([0, sv], [k + off[(cov, tag)]] * 2, color=col, lw=0.5, alpha=0.5, zorder=1)
            out += [dict(sample=tag, covariate=cov, bin=BINS[k], smd=sv) for k, sv in enumerate(smd)]
    ax.set_yticks(range(4)); ax.set_yticklabels(BINS); ax.set_ylim(3.6, -0.75); ax.set_ylabel("gap bin (months) vs >= 12")
    ax.set_xlabel("standardised mean difference"); ax.set_xlim(-1.3, 1.6)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.24), ncol=2, fontsize=C.f(4.6), frameon=False)
    ax.text(0, -0.55, "|SMD| <= 0.25", ha="center", va="top", fontsize=C.f(4.6), color="#555555")
    C.head(ax, "b", "Covariate balance across gap bins", x=-0.02)
    return out


def main():
    C.PANEL_DIR = OUT7; C.PANEL_MAN = OUT7 / "panels"; OUT7.mkdir(parents=True, exist_ok=True)
    C.standalone()
    ins = [style.DATA_OUT / "fe5_gap0_specs.csv", data.RES / "exp04_revision3/R13.csv", data.RES / "exp04_revision2/revision2.csv"]
    store = {}
    m = [C.export_panel("v7_fig5d", C.DOUBLE, 3.1, lambda fig, r: store.__setitem__("d", panel_d(fig, r)), script=SCRIPT, inputs=ins),
         C.export_panel("v7_fig5b", C.SINGLE, 2.7, lambda fig, r: store.__setitem__("b", panel_b(fig, r)), script=SCRIPT, inputs=ins)]
    (OUT7 / "data").mkdir(exist_ok=True)
    store["d"][0].to_csv(OUT7 / "data" / "v7_fig5d_rows.csv", index=False)
    pd.DataFrame(store["b"]).to_csv(OUT7 / "data" / "v7_fig5b_smd.csv", index=False)
    C.combined()
    return m


if __name__ == "__main__":
    for x in main():
        print(x["panel"], round(x["width_in"], 2), x["height_in"], x["all_artists_inside_canvas"], x["min_font_pt"], x["text_overlaps"][:4])
