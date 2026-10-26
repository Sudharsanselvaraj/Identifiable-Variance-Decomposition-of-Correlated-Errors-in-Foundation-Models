"""FE3: unadjusted agreement on wrong options by release gap and relation (primary sample).

Top: ECDFs of the pair outcome a_ij (same wrong option when both are wrong) for same-root and different-root
pairs, one column per gap bin. Bottom: raw mean difference (same minus different root) per bin with
delete-one-root jackknife 95% intervals. Descriptive; not adjusted for accuracy. Bins with few same-root pairs
are marked.
Run: python -m analysis.figures.fe3_distributions
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data, stats, style
from .style import COL2, plt

FIG_ID = "FE3_distributions"
BIN_LABELS = ["0", "1-2", "3-5", "6-11", ">=12"]


def compute(pop="primary"):
    d = data.pairs(pop)
    X, y, i, j, rid = d["X"], d["y"], d["i"], d["j"], d["rid"]
    names = d["names"]
    G = int(rid.max() + 1)
    gb = np.full(len(y), 4)
    for k, n in enumerate(["gap0", "gap1_2", "gap3_5", "gap6_11"]):
        gb[X[:, names.index(n)] == 1] = k
    same = X[:, names.index("same_root")] == 1
    rows = []
    for k in range(5):
        row = {"bin": BIN_LABELS[k]}
        for rel, m in (("same", same), ("diff", ~same)):
            sel = (gb == k) & m
            mean, se, n = stats.group_mean_jackknife(y[sel], rid[i][sel], rid[j][sel], G)
            row.update({f"{rel}_n": n, f"{rel}_mean": mean, f"{rel}_se": se})
        rows.append(row)
    tab = pd.DataFrame(rows)
    # difference with jackknife over roots (joint deletion)
    diffs = []
    for k in range(4):
        ssel, dsel = (gb == k) & same, (gb == k) & ~same
        if ssel.sum() < 2:
            diffs.append((np.nan, np.nan)); continue
        est = y[ssel].mean() - y[dsel].mean()
        loo = []
        for g in range(G):
            ms = ssel & ~((rid[i] == g) | (rid[j] == g))
            md = dsel & ~((rid[i] == g) | (rid[j] == g))
            if ms.sum() == 0:
                continue
            loo.append(y[ms].mean() - y[md].mean())
        loo = np.array(loo)
        Gk = len(loo)
        se = np.sqrt((Gk - 1) / Gk * ((loo - loo.mean()) ** 2).sum())
        diffs.append((est, se))
    tab["diff"] = [d_[0] for d_ in diffs] + [np.nan]
    tab["diff_se"] = [d_[1] for d_ in diffs] + [np.nan]
    return tab, y, gb, same


def draw(tab, y, gb, same):
    style.apply()
    fig = plt.figure(figsize=(COL2, 3.7))
    gs = fig.add_gridspec(2, 5, height_ratios=[1.25, 1], hspace=0.5, wspace=0.12, left=0.07, right=0.99, top=0.92, bottom=0.14)
    for k in range(5):
        ax = fig.add_subplot(gs[0, k])
        for rel, col, m in (("diff", style.DIFF, ~same), ("same", style.SAME, same)):
            v = np.sort(y[(gb == k) & m])
            if len(v):
                ax.step(v, np.arange(1, len(v) + 1) / len(v), where="post", color=col, lw=1.1 if rel == "diff" else 1.0)
                if len(v) < 100:
                    ax.plot(v, np.arange(1, len(v) + 1) / len(v), "|", color=col, ms=3, alpha=0.7)
        ax.axvline(1 / 3, color=style.GREY, lw=0.5, ls=":")
        ax.set_xlim(0.1, 1.0); ax.set_ylim(0, 1.02)
        ax.set_title(f"gap {BIN_LABELS[k]} mo.\nn = {tab['same_n'][k]:,} same, {tab['diff_n'][k]:,} diff.", fontsize=6)
        ax.set_xlabel("$a_{ij}$")
        if k == 0:
            ax.set_ylabel("Empirical CDF")
            style.panel(ax, "a", x=-0.38, y=1.12)
        else:
            ax.set_yticklabels([])
        if k == 4:
            ax.text(0.97, 0.06, "one same-root\npair only", ha="right", fontsize=5.3, color=style.SAME)
    ax = fig.add_subplot(gs[1, :])
    x = np.arange(4)
    est = tab["diff"].to_numpy()[:4] * 100
    se = tab["diff_se"].to_numpy()[:4] * 100
    flag = tab["same_n"].to_numpy()[:4] < 100
    for xi, e, s_, f in zip(x, est, se, flag):
        ax.errorbar(xi, e, yerr=1.96 * s_, fmt="o", color=style.SAME, mfc="white" if f else style.SAME, capsize=2, ms=4, lw=0.9)
        ax.text(xi + 0.08, e + 1.96 * s_ + 0.8, f"{e:+.1f}", fontsize=6)
    ax.set_xticks(x); ax.set_xticklabels([f"gap {b} mo.\n{int(n):,} same-root pairs" for b, n in zip(BIN_LABELS[:4], tab["same_n"][:4])])
    ax.set_ylabel("Mean agreement, same minus\ndifferent root (points)")
    ax.set_ylim(0, 50)
    ax.axhline(0, color=style.INK, lw=0.5)
    ax.set_title("Unadjusted difference with delete-one-root jackknife 95% interval; open marker: fewer than 100 same-root pairs", loc="left", pad=6, fontsize=6.6)
    style.panel(ax, "b", x=-0.055)
    fig.legend(handles=[plt.Line2D([], [], color=style.SAME, label="same-root pairs"), plt.Line2D([], [], color=style.DIFF, label="different-root pairs"),
                        plt.Line2D([], [], color=style.GREY, ls=":", label="1/3 (uniform over wrong options)")],
               loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.005), fontsize=6)
    return fig


def main():
    tab, y, gb, same = compute()
    tab.to_csv(style.DATA_OUT / "fe3_gap_agreement.csv", index=False)
    fig = draw(tab, y, gb, same)
    style.save(fig, FIG_ID, inputs=[data.need(data.RES / "exp04_final" / "outcome_audit.csv"), style.DATA_OUT / "fe3_gap_agreement.csv"],
               script="analysis/figures/fe3_distributions.py", method="descriptive ECDF; delete-one-root jackknife of mean difference")
    return tab


if __name__ == "__main__":
    print(main())
