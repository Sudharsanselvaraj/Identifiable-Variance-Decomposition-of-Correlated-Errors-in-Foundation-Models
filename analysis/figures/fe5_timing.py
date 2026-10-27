"""FE5: identification and sensitivity of the release-gap (same-month) coefficient. Post hoc sensitivity set.

(a) pairs per gap bin, split same-root / different-root (primary sample);
(b) accuracy-sum distribution per gap bin for the primary sample and for models above 0.30 accuracy (S2);
(c) same-month coefficient under seven specifications in four samples (delete-one-root jackknife 95% CI).
Specifications and their definitions are in scripts/audit_stage_e_timing.py.
Run: python -m analysis.figures.fe5_timing
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data, style
from .style import COL2, plt

FIG_ID = "FE5_timing"
BINS = ["0", "1-2", "3-5", "6-11", ">=12"]
SPECS = [("pre-specified (linear acc_sum, absdiff)", "pre-specified (linear)"),
         ("accuracy cells (10x10 deciles)", "accuracy-cell fixed effects"),
         ("restricted to reference-group 5-95% accuracy box", "reference-group accuracy range only"),
         ("reference = 6-11 months (>=12 dropped)", "reference = 6-11 months"),
         ("overlap-weighted gap0 vs >=12 (weights fixed in jackknife)", "overlap weighting"),
         ("pre-specified + same-uploader indicator", "+ same-uploader indicator"),
         ("different-root pairs only", "different-root pairs only")]
SAMPLES = ["primary", "primary_S2", "expanded", "expanded_S2"]


def compute():
    import audit_stage_e_timing as E
    sup, rows = [], []
    for pop in ("primary", "expanded"):
        for ma in (None, 0.30):
            s, r = E.one(pop, ma)
            sup.append(s)
            rows.append(r)
    sup, rows = pd.concat(sup), pd.concat(rows)
    # accuracy sum per bin for panel (b)
    dist = {}
    for tag, ma in (("primary", None), ("primary_S2", 0.30)):
        d = data.pairs("primary", ma)
        gb = E.bin_of(d)
        asum = d["X"][:, d["names"].index("acc_sum")]
        dist[tag] = [np.percentile(asum[gb == k], [5, 25, 50, 75, 95]) for k in range(5)]
    return sup, rows, dist


def draw(sup, rows, dist):
    style.apply()
    fig = plt.figure(figsize=(COL2, 4.1))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.15], hspace=0.5, wspace=0.28, left=0.27, right=0.985, top=0.94, bottom=0.08)
    ax = fig.add_subplot(gs[0, 0])
    s = sup[sup["sample"] == "primary"].reset_index(drop=True)
    x = np.arange(5)
    ax.bar(x - 0.2, s["diff_root_pairs"], 0.38, color=style.DIFF, label="different-root pairs")
    ax.bar(x + 0.2, s["same_root_pairs"].clip(lower=0.8), 0.38, color=style.SAME, label="same-root pairs")
    for k in range(5):
        ax.text(k + 0.2, max(s["same_root_pairs"][k], 0.8) * 1.25, f"{int(s['same_root_pairs'][k]):,}", ha="center", fontsize=5.5, color=style.SAME)
        ax.text(k - 0.2, s["diff_root_pairs"][k] * 1.25, f"{int(s['diff_root_pairs'][k]):,}", ha="center", fontsize=5.5, color=style.DIFF)
    ax.set_yscale("log"); ax.set_ylim(0.5, 4e6)
    ax.set_xticks(x); ax.set_xticklabels(BINS)
    ax.set_xlabel("Release gap (months)"); ax.set_ylabel("Model pairs (log scale)")
    ax.legend(loc="upper left", ncol=1, bbox_to_anchor=(0.0, 1.0))
    ax.set_title("Primary sample: pairs per gap bin", loc="left", pad=6)
    style.panel(ax, "a", x=-0.2)
    ax = fig.add_subplot(gs[0, 1])
    for n_, (tag, col) in enumerate((("primary", style.SAMPLE["primary"]), ("primary_S2", style.SAMPLE["primary_S2"]))):
        q = np.array(dist[tag])
        xx = np.arange(5) + (n_ - 0.5) * 0.3
        ax.vlines(xx, q[:, 0], q[:, 4], color=col, lw=0.8)
        ax.vlines(xx, q[:, 1], q[:, 3], color=col, lw=3.2)
        ax.plot(xx, q[:, 2], "o" if n_ == 0 else "s", color="white", mec=col, ms=3.2, zorder=3, label="primary" if n_ == 0 else "primary, accuracy >= 0.30 (S2)")
    ax.set_xticks(range(5)); ax.set_xticklabels(BINS)
    ax.set_xlabel("Release gap (months)"); ax.set_ylabel("Accuracy sum of the pair")
    ax.set_ylim(0.4, 1.75)
    ax.legend(loc="upper right", ncol=1)
    ax.set_title("Pair accuracy sum by gap bin (5-95%, IQR, median)", loc="left", pad=6)
    style.panel(ax, "b", x=-0.14)
    ax = fig.add_subplot(gs[1, :])
    nS = len(SPECS)
    ypos = np.arange(nS)[::-1]
    offs = {"primary": 0.27, "primary_S2": 0.09, "expanded": -0.09, "expanded_S2": -0.27}
    mk = {"primary": "o", "primary_S2": "s", "expanded": "o", "expanded_S2": "s"}
    for smp in SAMPLES:
        for (key, lab), y0 in zip(SPECS, ypos):
            r = rows[(rows["sample"] == smp) & (rows["spec"] == key)]
            if r.empty:
                raise KeyError(f"missing spec row {key} for {smp}")
            r = r.iloc[0]
            filled = smp in ("primary", "expanded")
            ax.errorbar(r.estimate_pts, y0 + offs[smp], xerr=[[r.estimate_pts - r.ci95_low_pts], [r.ci95_high_pts - r.estimate_pts]],
                        fmt=mk[smp], ms=3.4, color=style.SAMPLE[smp], mfc=style.SAMPLE[smp] if filled else "white",
                        lw=0.8, capsize=1.5, label=smp.replace("_S2", ", accuracy >= 0.30") if y0 == ypos[0] else None)
    ax.axvline(0, color=style.INK, lw=0.5)
    ax.set_yticks(ypos); ax.set_yticklabels([l for _, l in SPECS])
    ax.set_xlabel("Same-month coefficient relative to >= 12 months (percentage points; delete-one-root jackknife 95% CI)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, columnspacing=1.5)
    ax.set_title("Same-month coefficient across specifications (post hoc; none selected)", loc="left", pad=16)
    style.panel(ax, "c", x=-0.36)
    return fig


def main():
    sup, rows, dist = compute()
    sup.to_csv(style.DATA_OUT / "fe5_gap_support.csv", index=False)
    rows.to_csv(style.DATA_OUT / "fe5_gap0_specs.csv", index=False)
    fig = draw(sup, rows, dist)
    style.save(fig, FIG_ID, inputs=[data.need(data.RES / "exp04_final" / "prereg_12.csv"), style.DATA_OUT / "fe5_gap_support.csv",
                                    style.DATA_OUT / "fe5_gap0_specs.csv"],
               script="analysis/figures/fe5_timing.py", method="OLS Eq.2 variants (scripts/audit_stage_e_timing.py); delete-one-root jackknife")
    return sup, rows


if __name__ == "__main__":
    main()
