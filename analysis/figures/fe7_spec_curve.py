"""FE7: specification curve over every specification recorded in the three committed result files
(`prereg_12.csv`, `R7.csv`, `R12.csv`): 12 + 24 + 16 = 52 specifications, none excluded.

(a) shared-root coefficient and (b) same-month coefficient for the same specifications in the same order
(sorted by the shared-root estimate); (c) attribute matrix. Colour = analysis status; marker = standard-error type.
The specification space is the union of these files; it is not an exhaustive grid.
Run: python -m analysis.figures.fe7_spec_curve
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data, style
from .style import COL2, plt

FIG_ID = "FE7_spec_curve"
STATUS_COL = {"fixed before pair outcomes": style.PRE, "exploratory (SE added later)": style.EXPL, "post hoc": style.POST}
ROWS = [("sample", "primary"), ("sample", "expanded"), ("S2", "accuracy >= 0.30 (S2)"), ("strict", "strict lineage"), ("S1", "option-distribution control (S1)"),
        ("acc", "linear"), ("acc", "none"), ("acc", "quadratic"), ("acc", "cells"), ("acc", "matched"),
        ("items", "all items"), ("items", "Redux items only"), ("items", "Redux 'ok' only"), ("items", "flagged items removed"),
        ("se", "model-level"), ("se", "jackknife")]
ROW_LABEL = {("sample", "primary"): "Sample: primary", ("sample", "expanded"): "Sample: expanded", ("S2", "accuracy >= 0.30 (S2)"): "Models with accuracy >= 0.30",
             ("strict", "strict lineage"): "Strict lineage", ("S1", "option-distribution control (S1)"): "Option-distribution control (S1)",
             ("acc", "linear"): "Accuracy control: linear", ("acc", "none"): "Accuracy control: none", ("acc", "quadratic"): "Accuracy control: quadratic",
             ("acc", "cells"): "Accuracy control: cell effects", ("acc", "matched"): "Accuracy control: matched pairs",
             ("items", "all items"): "Items: all", ("items", "Redux items only"): "Items: MMLU-Redux subset", ("items", "Redux 'ok' only"): "Items: Redux annotated ok",
             ("items", "flagged items removed"): "Items: flagged removed", ("se", "model-level"): "SE: model-level dyadic", ("se", "jackknife"): "SE: delete-one-root jackknife"}


def build():
    specs = []
    p = data.csv("exp04_final/prereg_12.csv")
    for a, g in p.groupby("analysis"):
        sr, g0 = g[g.term == "same_root"].iloc[0], g[g.term == "gap0"].iloc[0]
        specs.append(dict(src="prereg_12", name=a, sr=sr.estimate, sr_lo=sr.ci_low, sr_hi=sr.ci_high, g0=g0.estimate, g0_lo=g0.ci_low, g0_hi=g0.ci_high,
                          sample="expanded" if a.startswith("expanded") else "primary", S2="S2" in a, strict="strict" in a, S1="S1" in a,
                          acc="linear", items="all items", se="model-level", status="fixed before pair outcomes"))
    r7 = data.csv("exp04_revision3/R7.csv")
    amap = {"pre-specified": "linear", "no accuracy": "none", "quadratic": "quadratic", "accuracy cells": "cells", "accuracy-matched": "matched"}
    for (an, smp), g in r7.groupby(["analysis", "sample"]):
        sr, g0 = g[g.term == "same_root"].iloc[0], g[g.term == "gap0"].iloc[0]
        acc = next(v for k, v in amap.items() if an.startswith(k))
        specs.append(dict(src="R7", name=f"{smp}: {an}", sr=sr.estimate, sr_lo=sr.ci95_low, sr_hi=sr.ci95_high, g0=g0.estimate, g0_lo=g0.ci95_low, g0_hi=g0.ci95_high,
                          sample="expanded" if smp.startswith("expanded") else "primary", S2=smp.endswith("S2"), strict=False, S1=False, acc=acc,
                          items="all items", se="jackknife", status="exploratory (SE added later)" if acc == "linear" else "post hoc"))
    r12 = data.csv("exp04_revision3/R12.csv")
    imap = {"all 14,042": "all items", "MMLU-Redux items only": "Redux items only", "MMLU-Redux items annotated ok": "Redux 'ok' only", "items flagged": "flagged items removed"}
    for (an, smp), g in r12.groupby(["analysis", "sample"]):
        sr, g0 = g[g.term == "same_root"].iloc[0], g[g.term == "gap0"].iloc[0]
        it = next(v for k, v in imap.items() if an.startswith(k))
        specs.append(dict(src="R12", name=f"{smp}: {an}", sr=sr.estimate, sr_lo=sr.ci95_low, sr_hi=sr.ci95_high, g0=g0.estimate, g0_lo=g0.ci95_low, g0_hi=g0.ci95_high,
                          sample="expanded" if smp.startswith("expanded") else "primary", S2=smp.endswith("S2"), strict=False, S1=False, acc="linear", items=it,
                          se="jackknife", status="exploratory (SE added later)" if it == "all items" else "post hoc"))
    df = pd.DataFrame(specs)
    return df.sort_values("sr").reset_index(drop=True)


def draw(df):
    style.apply()
    n = len(df)
    fig = plt.figure(figsize=(COL2, 4.9))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.1, 1.0, 1.9], hspace=0.12, left=0.2, right=0.985, top=0.93, bottom=0.07)
    x = np.arange(n)
    for r, (col, lo, hi, lab, letter) in enumerate((("sr", "sr_lo", "sr_hi", "Shared-root\ncoefficient (points)", "a"),
                                                    ("g0", "g0_lo", "g0_hi", "Same-month\ncoefficient (points)", "b"))):
        ax = fig.add_subplot(gs[r])
        for status, c in STATUS_COL.items():
            for se, mk in (("model-level", "o"), ("jackknife", "D")):
                m = (df.status == status) & (df.se == se)
                ax.errorbar(x[m], df.loc[m, col] * 100, yerr=[(df.loc[m, col] - df.loc[m, lo]) * 100, (df.loc[m, hi] - df.loc[m, col]) * 100],
                            fmt=mk, ms=2.8, color=c, lw=0.6, capsize=0)
        ax.axhline(0, color=style.INK, lw=0.4)
        if r == 0:
            prim = df.index[(df.src == "prereg_12") & (df.name == "primary")][0]
            ax.axhspan(df.loc[prim, "sr_lo"] * 100, df.loc[prim, "sr_hi"] * 100, color=style.LIGHT, zorder=0)
            ax.text(0.01, 0.95, "grey band: primary pre-specified model-level 95% CI", transform=ax.transAxes, fontsize=5.5, va="top")
        ax.set_ylabel(lab)
        ax.set_xlim(-1, n)
        ax.set_xticks([])
        style.panel(ax, letter, x=-0.15)
        if r == 0:
            handles = [plt.Line2D([], [], marker="s", ls="", color=c, ms=4, label=s) for s, c in STATUS_COL.items()] + \
                      [plt.Line2D([], [], marker="o", ls="", color=style.GREY, ms=3.5, label="model-level dyadic SE"),
                       plt.Line2D([], [], marker="D", ls="", color=style.GREY, ms=3.2, label="jackknife SE")]
            ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=5, columnspacing=1.0, fontsize=5.6)
    ax = fig.add_subplot(gs[2])
    for yi, (k, v) in enumerate(ROWS):
        yy = len(ROWS) - 1 - yi
        for xi in range(n):
            row = df.iloc[xi]
            on = {"sample": row.sample == v, "S2": row.S2, "strict": row.strict, "S1": row.S1, "acc": row.acc == v, "items": row["items"] == v, "se": row.se == v}[k] \
                if k != "sample" else (row["sample"] == v)
            ax.plot(xi, yy, "o", ms=2.6 if on else 1.2, color=STATUS_COL[row.status] if on else style.LIGHT, mew=0)
    ax.set_yticks(range(len(ROWS))); ax.set_yticklabels([ROW_LABEL[r] for r in ROWS][::-1], fontsize=5.6)
    ax.set_xlim(-1, n); ax.set_ylim(-0.7, len(ROWS) - 0.3)
    ax.set_xlabel(f"{n} recorded specifications, ordered by the shared-root estimate (no accuracy control = unadjusted estimand)")
    ax.spines["bottom"].set_visible(False)
    style.panel(ax, "c", x=-0.15)
    return fig


def main():
    df = build()
    df.to_csv(style.DATA_OUT / "fe7_specs.csv", index=False)
    fig = draw(df)
    style.save(fig, FIG_ID, inputs=[data.RES / "exp04_final/prereg_12.csv", data.RES / "exp04_revision3/R7.csv", data.RES / "exp04_revision3/R12.csv",
                                    style.DATA_OUT / "fe7_specs.csv"],
               script="analysis/figures/fe7_spec_curve.py", method="assembly of recorded coefficients; no refitting", extra={"n_specs": len(df)})
    return df


if __name__ == "__main__":
    d = main(); print(len(d), d.status.value_counts().to_dict())
