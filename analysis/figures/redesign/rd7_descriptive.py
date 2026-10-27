"""Round-7 descriptive panels for Fig. 4 (same data and drawing code as rd6_gap_patterns; only redundant content removed).

Fig. 4c of round 6 (decile matrix) is dropped: the same percentiles are shown by gap bin and relation in the new 4d (i)-(ii).
The new 4c is round-6 4d (tertile x gap means and the same-minus-different difference with jackknife half-widths), relettered.
The new 4d is round-6 4e without column (iv) (median difference without an interval, which repeats 4c with less information).
panel_e3 below is rd6_gap_patterns.panel_e with the fourth column and its legend entry removed and the panel letter changed; nothing else.
Run: python -m analysis.figures.redesign.rd7_descriptive
"""
from __future__ import annotations

import numpy as np

from .. import style
from . import common6 as C
from . import rd6_gap_patterns as G
from .common6 import plt
from .rd7_lineage import OUT7

BINS = G.BINS
QS, QCOL, QMK = G.QS, G.QCOL, G.QMK
SCRIPT = "analysis/figures/redesign/rd7_descriptive.py"


def panel_e3(fig, ctx, region):
    """(e) grid: rows = accuracy-sum tertiles; columns = (i) percentiles of a_ij by gap bin, different-root pairs; (ii) the same for
    same-root pairs; (iii) pairs per bin (log) with the same-root share as an inset; (iv) same-root minus different-root median.
    Cells with fewer than 20 pairs are not drawn."""
    d, X, y, i, j, names, mon, gap, same, gb, cells, cuts, tl = (ctx[k] for k in ('d', 'X', 'y', 'i', 'j', 'names', 'mon', 'gap', 'same', 'gb', 'cells', 'cuts', 'tl'))
    tb = np.digitize(X[:, names.index("acc_sum")], cuts)
    sub = region.subgridspec(3, 3, hspace=0.12, wspace=0.62)
    xs = np.arange(5)
    def pct(t, m):
        out = np.full((5, len(QS)), np.nan); n = np.zeros(5, int)
        for k in range(5):
            v = y[(gb == k) & (tb == t) & m]; n[k] = len(v)
            if len(v) >= 20: out[k] = np.percentile(v, QS)
        return out, n
    rowname = ["lowest", "middle", "highest"]
    for t in range(3):
        Pd, nd = pct(t, ~same); Ps, ns = pct(t, same)
        for c in range(3):
            a_ = fig.add_subplot(sub[t, c]); a_.set_xlim(-0.3, 4.3); a_.set_xticks(xs)
            a_.set_xticklabels(BINS if t == 2 else [], fontsize=C.f(5.2))
            if c < 2:
                P = Pd if c == 0 else Ps
                for q in range(len(QS)):
                    ok = np.isfinite(P[:, q])
                    a_.plot(xs[ok], P[ok, q], color=QCOL[q], marker=QMK[q], ms=3.0, mec="white", mew=0.4, lw=1.2, label=f"P{QS[q]}" if (t == 0 and c == 0) else None)
                a_.axhline(1 / 3, color=C.GREY, lw=0.6, ls=":"); a_.set_ylim(0.1, 1.0)
                a_.set_ylabel(f"{rowname[t]} tertile\n$a_{{ij}}$" if c == 0 else "$a_{ij}$", fontsize=C.f(5.6))
            elif c == 2:
                a_.plot(xs, np.maximum(nd, 0.8), color=C.BLUE, marker="o", ms=3.0, mec="white", mew=0.4, lw=1.2, label="different root" if t == 0 else None)
                a_.plot(xs, np.maximum(ns, 0.8), color=C.RED, marker="s", ms=3.0, mec="white", mew=0.4, lw=1.2, label="same root" if t == 0 else None)
                a_.set_yscale("log"); a_.set_ylim(0.6, 1e5); a_.set_ylabel("pairs (log)", fontsize=C.f(5.6))
                share = 100 * ns / np.maximum(ns + nd, 1); tw = a_.twinx()
                tw.plot(xs, share, color=C.RED, marker="s", ms=3.0, mfc="white", mew=0.8, lw=1.0, ls="--", label="same-root share (right axis)" if t == 0 else None)
                tw.set_ylim(0, 12); tw.grid(False); tw.tick_params(labelsize=C.f(5.2)); tw.set_ylabel("share (%)", fontsize=C.f(5.2), color=C.RED, labelpad=1)
            else:
                dm = Ps[:, 2] - Pd[:, 2]; ok = np.isfinite(dm)
                a_.axhline(0, color=C.INK, lw=0.7)
                a_.plot(xs[ok], 100 * dm[ok], color=C.PURPLE, marker="D", ms=3.0, mec="white", mew=0.4, lw=1.3, label="same minus different (median)" if t == 0 else None)
                a_.set_ylim(-5, 45); a_.set_ylabel("points", fontsize=C.f(5.6))
            a_.tick_params(labelsize=C.f(5.2))
            if t == 2:
                a_.set_xlabel("release gap (months)", fontsize=C.f(5.6))
                a_.text(0.5, -0.62, ["(i) different root: percentiles", "(ii) same root: percentiles", "(iii) pairs per bin", "(iv) median difference"][c],
                        transform=a_.transAxes, ha="center", va="top", fontsize=C.f(6.2), fontweight="bold") if False else a_.set_title(["(i) different root: percentiles", "(ii) same root: percentiles", "(iii) pairs per bin", "(iv) median difference"][c], fontsize=C.f(6.2), fontweight="bold", y=-0.62)
            if t == 0 and c == 0:
                a_.text(-0.45, 1.12, "d", transform=a_.transAxes, fontsize=C.f(10.5), fontweight="bold", va="bottom")
    h = [plt.Line2D([], [], color=QCOL[q], marker=QMK[q], ms=3.5, lw=1.2, label=f"P{QS[q]}") for q in range(len(QS))]
    h += [plt.Line2D([], [], color=C.BLUE, marker="o", ms=3.5, lw=1.2, label="different root"), plt.Line2D([], [], color=C.RED, marker="s", ms=3.5, lw=1.2, label="same root"),
          plt.Line2D([], [], color=C.RED, marker="s", mfc="white", ms=3.5, lw=1.0, ls="--", label="same-root share (%)"),
          ]
    top = fig.axes[-12].get_position() if len(fig.axes) >= 12 else None
    fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, sub[0, 0].get_position(fig).y1 + 0.01), ncol=9, fontsize=C.f(5.0),
               handletextpad=0.3, columnspacing=0.8, frameon=True)


def relettered_d(fig, ctx, region):
    G.panel_d(fig, ctx, region)
    for a in fig.axes:
        if a.get_xlabel() == "release gap (months)": a.set_xlabel("")          # collided with the colour bars; moved to the header
        for t in a.texts:
            if t.get_text() == "d": t.set_text("c")
    for t in fig.texts:
        if t.get_text().startswith("Mean $a_{ij}$"): t.set_text(t.get_text().replace("and gap bin", "and release-gap bin in months (columns)"))


def main():
    C.PANEL_DIR = OUT7; C.PANEL_MAN = OUT7 / "panels"; OUT7.mkdir(parents=True, exist_ok=True)
    C.standalone()
    ctx = G.context()
    ins = [style.OUT / "redesign_v3" / "data" / "rd_d_cells.csv", style.OUT / "redesign_v3" / "data" / "rd_d_cuts.json"]
    out = [C.export_panel("v7_fig4c", C.DOUBLE, 2.8, lambda fig, r: relettered_d(fig, ctx, r), script=SCRIPT, inputs=ins),
           C.export_panel("v7_fig4d", C.DOUBLE, 4.0, lambda fig, r: panel_e3(fig, ctx, r), script=SCRIPT, inputs=ins)]
    C.combined()
    return out


if __name__ == "__main__":
    for x in main():
        print(x["panel"], round(x["width_in"], 2), x["height_in"], x["all_artists_inside_canvas"], x["min_font_pt"], x["text_overlaps"][:3])
