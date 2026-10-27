"""Redesign D (Fig. 5): raw agreement by release gap, stratified by the pair's accuracy sum. Descriptive, post hoc.

Raw agreement rises with accuracy and accuracy differs by gap bin (RD-B/FE5), so the unstratified gap profile mixes
two things. Pairs are split into tertiles of the accuracy sum (cut points from all primary pairs).
(a) heatmap: mean a_ij of different-root pairs by gap bin x accuracy tertile, with pair counts;
(b) the same for same-root pairs (cells with < 20 pairs masked);
(c) same-root minus different-root difference per cell with delete-one-root jackknife 95% intervals (cells with >= 20 same-root pairs);
(d) ECDFs of a_ij for same-root and different-root pairs in the top accuracy tertile, by gap bin.
Not adjusted for anything beyond the stratum; pairs are not independent.
Run: python -m analysis.figures.redesign.rd_d_gap_by_accuracy
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .. import data, stats, style
from ..style import COL2, plt

OUTDIR = style.OUT / "redesign_v3"
FIG_ID = "RD_D_gap_by_accuracy"
BINS = ["0", "1-2", "3-5", "6-11", ">=12"]
MIN_N = 20


def compute():
    d = data.pairs("primary")
    X, y, i, j, rid = d["X"], d["y"].astype(np.float64), d["i"], d["j"], d["rid"]
    names = d["names"]
    G = int(rid.max() + 1)
    gb = np.full(len(y), 4)
    for k, n in enumerate(["gap0", "gap1_2", "gap3_5", "gap6_11"]):
        gb[X[:, names.index(n)] == 1] = k
    a = X[:, names.index("acc_sum")]
    cuts = np.quantile(a, [1 / 3, 2 / 3])
    tb = np.digitize(a, cuts)
    same = X[:, names.index("same_root")] == 1
    rows = []
    for t in range(3):
        for k in range(5):
            row = {"tertile": t, "bin": k}
            for rel, m in (("same", same), ("diff", ~same)):
                sel = (gb == k) & (tb == t) & m
                mean, se, n = stats.group_mean_jackknife(y[sel], rid[i][sel], rid[j][sel], G)
                row.update({f"{rel}_n": n, f"{rel}_mean": mean, f"{rel}_se": se})
            ss, ds = (gb == k) & (tb == t) & same, (gb == k) & (tb == t) & ~same
            if ss.sum() >= MIN_N:
                est = y[ss].mean() - y[ds].mean()
                loo = []
                for g in range(G):
                    drop = (rid[i] == g) | (rid[j] == g)
                    ms, md = ss & ~drop, ds & ~drop
                    if ms.sum() and md.sum():
                        loo.append(y[ms].mean() - y[md].mean())
                loo = np.array(loo)
                row.update({"diff": est, "diff_se": float(np.sqrt((len(loo) - 1) / len(loo) * ((loo - loo.mean()) ** 2).sum()))})
            else:
                row.update({"diff": np.nan, "diff_se": np.nan})
            rows.append(row)
    return pd.DataFrame(rows), cuts, (y, gb, tb, same)


def draw(tab, cuts, raw):
    style.apply()
    y, gb, tb, same = raw
    tl = [f"acc. sum < {cuts[0]:.2f}", f"{cuts[0]:.2f}-{cuts[1]:.2f}", f"> {cuts[1]:.2f}"]
    fig = plt.figure(figsize=(COL2, 4.9))
    gs = fig.add_gridspec(2, 3, width_ratios=[1, 1, 1.15], height_ratios=[1, 1.05], hspace=0.75, wspace=0.42, left=0.08, right=0.985, top=0.93, bottom=0.11)
    def mat(col):
        M = np.full((3, 5), np.nan)
        for r in tab.itertuples():
            M[r.tertile, r.bin] = getattr(r, col)
        return M
    def heat(ax, col, ncol, title, letter, mask_small):
        M, N = mat(col) * 100, mat(ncol)
        if mask_small:
            M = np.where(N >= MIN_N, M, np.nan)
        cm = plt.get_cmap("viridis").copy(); cm.set_bad("#EDEDED")
        im = ax.imshow(np.ma.masked_invalid(M), cmap=cm, vmin=30, vmax=85, aspect="auto")
        for t in range(3):
            for k in range(5):
                if np.isfinite(M[t, k]):
                    ax.text(k, t, f"{M[t, k]:.0f}\n({int(N[t, k]):,})", ha="center", va="center", fontsize=4.9, color="white" if M[t, k] < 58 else "black")
                else:
                    ax.text(k, t, f"n = {int(N[t, k])}", ha="center", va="center", fontsize=4.6, color="#8A8A8A")
        ax.set_xticks(range(5)); ax.set_xticklabels(BINS, fontsize=5.5); ax.set_yticks(range(3)); ax.set_yticklabels(tl, fontsize=5.3)
        ax.set_xlabel("release gap (months)", fontsize=6)
        ax.set_title(title, loc="left", pad=4, fontsize=6.6)
        style.panel(ax, letter, x=-0.38, y=1.08)
        return im
    ax = fig.add_subplot(gs[0, 0]); im = heat(ax, "diff_mean", "diff_n", "Different-root pairs: mean $a_{ij}$ (n)", "a", False)
    ax = fig.add_subplot(gs[0, 1]); heat(ax, "same_mean", "same_n", "Same-root pairs: mean $a_{ij}$ (n)", "b", True)
    cax = fig.add_axes([0.08, 0.545, 0.3, 0.012]); cb = fig.colorbar(im, cax=cax, orientation="horizontal"); cb.set_label("mean agreement (points)", fontsize=5.6); cb.ax.tick_params(labelsize=5)
    ax = fig.add_subplot(gs[0, 2])
    for t, mk in zip(range(3), ["o", "s", "^"]):
        sub = tab[(tab.tertile == t) & tab["diff"].notna()]
        ax.errorbar(sub.bin + (t - 1) * 0.16, sub["diff"] * 100, yerr=1.96 * sub.diff_se * 100, fmt=mk, ms=3.4, color=plt.get_cmap("viridis")(0.15 + 0.35 * t), lw=0.8, capsize=1.4, label=tl[t])
    ax.set_xticks(range(5)); ax.set_xticklabels(BINS, fontsize=5.5); ax.set_xlim(-0.5, 4.5)
    ax.axhline(0, color=style.INK, lw=0.5)
    ax.set_xlabel("release gap (months); bars: jackknife 95% CI", fontsize=6); ax.set_ylabel("same minus different root (points)", fontsize=6)
    ax.set_title("Difference per cell (>= 20 same-root pairs)", loc="left", pad=4, fontsize=6.4)
    ax.legend(fontsize=5, loc="upper right", ncol=3, columnspacing=0.8, handletextpad=0.2); ax.set_ylim(-3, 62); style.panel(ax, "c", x=-0.28, y=1.08)
    ax = fig.add_subplot(gs[1, :])
    cmg = plt.get_cmap("magma")
    for k in range(5):
        for rel, ls in (("diff", "-"), ("same", "--")):
            sel = (gb == k) & (tb == 2) & (same if rel == "same" else ~same)
            v = np.sort(y[sel])
            if len(v) < 5:
                continue
            ax.step(v, np.arange(1, len(v) + 1) / len(v), color=cmg(0.12 + 0.17 * k), ls=ls, lw=1.0, label=f"gap {BINS[k]}: {rel}-root (n = {len(v):,})")
    ax.axvline(1 / 3, color=style.GREY, lw=0.5, ls=":")
    ax.set_xlim(0.1, 1.0); ax.set_ylim(0, 1.02); ax.set_xlabel("pair outcome $a_{ij}$"); ax.set_ylabel("empirical CDF")
    ax.set_title(f"Highest accuracy tertile ({tl[2]}): same-root (dashed) vs different-root (solid) by gap bin", loc="left", pad=4, fontsize=6.6)
    ax.legend(fontsize=4.9, ncol=2, loc="upper left", bbox_to_anchor=(0.0, 1.0)); ax.set_xlim(0.1, 1.0)
    style.panel(ax, "d", x=-0.06, y=1.06)
    return fig


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    tab, cuts, raw = compute()
    tab.to_csv(OUTDIR / "data" / "rd_d_cells.csv", index=False)
    json.dump({"cuts": cuts.tolist()}, open(OUTDIR / "data" / "rd_d_cuts.json", "w"))
    fig = draw(tab, cuts, raw)
    fig.savefig(OUTDIR / f"{FIG_ID}.pdf", bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUTDIR / f"{FIG_ID}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    man = {"figure_id": FIG_ID, "script": "analysis/figures/redesign/rd_d_gap_by_accuracy.py", "status": "generated; review pending",
           "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in (OUTDIR / "data" / "rd_d_cells.csv", OUTDIR / "data" / "rd_d_cuts.json")],
           "git_commit": style.git_commit()}
    (OUTDIR / f"{FIG_ID}.manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    return tab


if __name__ == "__main__":
    t = main(); print(t.round(3).to_string())
