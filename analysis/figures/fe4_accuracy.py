"""FE4: agreement on wrong options along the accuracy axis, by relation (descriptive; primary population).

Pair outcome a_ij against the pair's accuracy sum: hexbin density of all pairs, with binned means (deciles of the
accuracy sum within each sample) and delete-one-root jackknife 95% intervals for same-root and different-root
pairs. Left: all primary models; right: models with accuracy >= 0.30 (S2). Bottom: same-root pairs per bin.
Binned means are not a regression and not adjusted for the release gap; bins with fewer than 50 same-root pairs
are drawn open.
Run: python -m analysis.figures.fe4_accuracy
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data, stats, style
from .style import COL2, plt

FIG_ID = "FE4_accuracy"
SAMPLES = (("primary", None, "All primary models"), ("primary", 0.30, "Models with accuracy >= 0.30 (S2)"))


def compute(pop, min_acc, nbins=10):
    d = data.pairs(pop, min_acc)
    X, y, i, j, rid = d["X"], d["y"], d["i"], d["j"], d["rid"]
    names = d["names"]
    G = int(rid.max() + 1)
    a = X[:, names.index("acc_sum")]
    same = X[:, names.index("same_root")] == 1
    edges = np.quantile(a, np.linspace(0, 1, nbins + 1))
    b = np.clip(np.digitize(a, edges[1:-1]), 0, nbins - 1)
    rows = []
    for k in range(nbins):
        row = {"bin": k, "lo": edges[k], "hi": edges[k + 1], "center": a[b == k].mean()}
        for rel, m in (("same", same), ("diff", ~same)):
            sel = (b == k) & m
            mean, se, n = stats.group_mean_jackknife(y[sel], rid[i][sel], rid[j][sel], G)
            row.update({f"{rel}_n": n, f"{rel}_mean": mean, f"{rel}_se": se})
        rows.append(row)
    return pd.DataFrame(rows), a, y, same


def draw(res):
    style.apply()
    fig = plt.figure(figsize=(COL2, 4.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[3.2, 1], hspace=0.12, wspace=0.22, left=0.075, right=0.985, top=0.93, bottom=0.09)
    for c, (pop, ma, title) in enumerate(SAMPLES):
        tab, a, y, same = res[c]
        ax = fig.add_subplot(gs[0, c])
        hb = ax.hexbin(a, y, gridsize=55, bins="log", cmap="Greys", mincnt=1, linewidths=0, extent=(a.min(), a.max(), 0.1, 1.0), alpha=0.9)
        for rel, col, mk, dx in (("diff", style.DIFF, "o", -0.004), ("same", style.SAME, "s", 0.004)):
            x = tab["center"].to_numpy() + dx
            m = tab[f"{rel}_mean"].to_numpy()
            se = tab[f"{rel}_se"].to_numpy()
            n = tab[f"{rel}_n"].to_numpy()
            for xi, mi, si, ni in zip(x, m, se, n):
                if not np.isfinite(mi) or ni < 5:
                    continue
                openm = rel == "same" and ni < 50
                ax.errorbar(xi, mi, yerr=1.96 * si if np.isfinite(si) else None, fmt=mk, ms=3.8, color=col, mfc="white" if openm else col, lw=0.9, capsize=1.5, zorder=4)
            ax.plot(x[n >= 5], m[n >= 5], "-", color=col, lw=0.6, alpha=0.7, zorder=3)
        ax.axhline(1 / 3, color=style.GREY, lw=0.5, ls=":")
        ax.set_ylim(0.1, 1.0)
        ax.tick_params(labelbottom=False)
        ax.set_title(f"{title}: {len(y):,} pairs", loc="left", pad=6)
        ax.set_ylabel("Agreement on wrong options, $a_{ij}$") if c == 0 else ax.set_yticklabels([])
        style.panel(ax, "ab"[c], x=-0.1 if c == 0 else -0.04)
        ax2 = fig.add_subplot(gs[1, c], sharex=ax)
        ax2.bar(tab["center"], tab["same_n"], width=(tab["hi"] - tab["lo"]) * 0.8, color=style.SAME, alpha=0.9)
        for xi, ni in zip(tab["center"], tab["same_n"]):
            ax2.text(xi, ni + 6, f"{int(ni)}", ha="center", fontsize=4.8)
        ax2.set_ylabel("Same-root\npairs") if c == 0 else None
        ax2.set_xlabel("Accuracy sum of the pair (decile centers)")
        ax2.set_ylim(0, max(tab["same_n"].max() * 1.2, 10))
    fig.legend(handles=[plt.Line2D([], [], marker="s", color=style.SAME, ls="-", ms=4, label="same-root, binned mean (jackknife 95% CI; open: < 50 pairs)"),
                        plt.Line2D([], [], marker="o", color=style.DIFF, ls="-", ms=4, label="different-root, binned mean"),
                        plt.Line2D([], [], color=style.GREY, ls=":", label="1/3: uniform over wrong options")],
               loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.01), fontsize=5.8)
    return fig


def main():
    res = []
    for pop, ma, _ in SAMPLES:
        tab, a, y, same = compute(pop, ma)
        tab.to_csv(style.DATA_OUT / f"fe4_bins_{pop}{'_S2' if ma else ''}.csv", index=False)
        res.append((tab, a, y, same))
    fig = draw(res)
    style.save(fig, FIG_ID, inputs=[style.DATA_OUT / "fe4_bins_primary.csv", style.DATA_OUT / "fe4_bins_primary_S2.csv"],
               script="analysis/figures/fe4_accuracy.py", method="hexbin; decile-binned means with delete-one-root jackknife")
    return res[0][0]


if __name__ == "__main__":
    print(main())
