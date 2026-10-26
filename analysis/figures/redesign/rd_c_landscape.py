"""Redesign C (Fig. 3): pairwise agreement landscape and its lineage block structure. Descriptive.

(a) the 590 x 590 matrix of the pair outcome a_ij sorted by accuracy, with a root track on both axes;
(b) block means for the seven roots with most models and all other models (diagonal = within root);
(c) within-root mean against the mean with models outside the root, with delete-one-model jackknife intervals
    of the difference over all 590 models;
(d) ECDFs of a_ij within each large root against the pooled different-root pairs.
Not adjusted for accuracy or release gap; pairs are not independent observations.
Run: python -m analysis.figures.redesign.rd_c_landscape
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .. import data, style
from ..style import COL2, plt

OUTDIR = style.OUT / "redesign_v3"
FIG_ID = "RD_C_agreement_landscape"
ROOT_COL = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#7A5C99"]
ROOT_LS = ["-", "--", "-.", ":", "-", "--", "-."]


def matrix():
    d = data.pairs("primary")
    N = len(d["pop"])
    A = np.full((N, N), np.nan)
    A[d["i"], d["j"]] = d["y"]
    A[d["j"], d["i"]] = d["y"]
    return d, A


def compute():
    d, A = matrix()
    rid, acc = d["rid"], np.asarray(d["acc"])
    N = len(rid)
    same = rid[d["i"]] == rid[d["j"]]
    counts = pd.Series(rid[d["i"]][same]).value_counts()
    top = counts.index[:7].tolist()
    members = [np.flatnonzero(rid == g) for g in top]
    names = [str(d["group_name"].iloc[g]).split("/")[-1] for g in top]
    others = np.flatnonzero(~np.isin(rid, top))
    groups = members + [others]
    labels = names + [f"all other models ({len(others)})"]
    K = len(groups)
    M = np.full((K, K), np.nan)
    Npair = np.zeros((K, K), int)
    for a in range(K):
        for b in range(K):
            sub = A[np.ix_(groups[a], groups[b])]
            if a == b:
                iu = np.triu_indices(len(groups[a]), 1)
                v = sub[iu]
            else:
                v = sub.ravel()
            v = v[np.isfinite(v)]
            M[a, b] = v.mean() if len(v) else np.nan
            Npair[a, b] = len(v)
    # within vs outside, jackknife over all models
    rows = []
    for r_, mem in enumerate(members):
        out = np.setdiff1d(np.arange(N), mem)
        def stat(drop=None):
            keep_in = mem if drop is None else mem[mem != drop]
            keep_out = out if drop is None else out[out != drop]
            if len(keep_in) < 2:
                return np.nan, np.nan
            w = A[np.ix_(keep_in, keep_in)][np.triu_indices(len(keep_in), 1)]
            bsel = A[np.ix_(keep_in, keep_out)].ravel()
            return np.nanmean(w), np.nanmean(bsel)
        w0, b0 = stat()
        loo = np.array([stat(k) for k in range(N)])
        diff_loo = loo[:, 0] - loo[:, 1]
        ok = np.isfinite(diff_loo)
        Nk = ok.sum()
        diff = w0 - b0
        se = np.sqrt((Nk - 1) / Nk * np.nansum((diff_loo[ok] - diff_loo[ok].mean()) ** 2))
        rows.append({"root": names[r_], "models": len(mem), "within_pairs": len(mem) * (len(mem) - 1) // 2, "within_mean": w0, "outside_mean": b0, "diff": diff, "diff_se": se})
    tab = pd.DataFrame(rows)
    cdf = {"diff_pairs": A[np.triu_indices(N, 1)][~(rid[np.triu_indices(N, 1)[0]] == rid[np.triu_indices(N, 1)[1]]) & np.isfinite(A[np.triu_indices(N, 1)])]}
    return d, A, groups, labels, M, Npair, tab, cdf, members, names


def draw(d, A, groups, labels, M, Npair, tab, cdf, members, names):
    style.apply()
    N = A.shape[0]
    acc = np.asarray(d["acc"])
    order = np.argsort(acc)
    rid = d["rid"]
    fig = plt.figure(figsize=(COL2, 5.3))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.1, 1.0, 1.0], height_ratios=[1.0, 1.0], hspace=0.62, wspace=0.6, left=0.08, right=0.985, top=0.93, bottom=0.11)
    # (a) accuracy-sorted matrix with root track
    sub = gs[:, 0].subgridspec(2, 2, width_ratios=[0.04, 1], height_ratios=[0.04, 1], hspace=0.02, wspace=0.02)
    ax = fig.add_subplot(sub[1, 1])
    Ao = A[np.ix_(order, order)]
    lo, hi = np.nanpercentile(A, [1, 99])
    cm = plt.get_cmap("viridis").copy(); cm.set_bad("white")
    im = ax.imshow(np.ma.masked_invalid(Ao), cmap=cm, vmin=lo, vmax=hi, aspect="auto", interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    track = np.full((N, 3), 1.0)
    for r_, mem in enumerate(members):
        rgb = plt.matplotlib.colors.to_rgb(ROOT_COL[r_])
        for m in mem:
            pos = np.where(order == m)[0][0]
            track[pos] = rgb
    axt = fig.add_subplot(sub[0, 1]); axt.imshow(track[None, :, :], aspect="auto"); axt.axis("off")
    axl = fig.add_subplot(sub[1, 0]); axl.imshow(track[:, None, :], aspect="auto"); axl.axis("off")
    cax = fig.add_axes([0.1, 0.045, 0.17, 0.012])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", extend="both"); cb.set_label(f"$a_{{ij}}$ (1st-99th percentile: {lo:.2f}-{hi:.2f})", fontsize=5.6); cb.ax.tick_params(labelsize=5)
    fig.text(0.08, 0.955, "a", fontsize=8.5, fontweight="bold")
    fig.text(0.1, 0.955, "590 models by accuracy; track = 7 largest roots", fontsize=6.2)
    # (b) block means
    ax = fig.add_subplot(gs[0, 1])
    K = len(labels)
    im2 = ax.imshow(M * 100, cmap="viridis", vmin=lo * 100, vmax=hi * 100)
    for a in range(K):
        for b in range(K):
            ax.text(b, a, f"{M[a, b]*100:.0f}", ha="center", va="center", fontsize=5.2, color="white" if M[a, b] * 100 < (lo + hi) * 50 else "black")
    for a in range(K):
        ax.add_patch(plt.Rectangle((a - 0.5, a - 0.5), 1, 1, fill=False, ec="white", lw=0.9))
    ax.set_xticks(range(K)); ax.set_yticks(range(K))
    short = [n.replace("Meta-", "").replace("-v0.", " v0.").replace("Mixtral-8x7B", "Mixtral") for n in names] + ["others"]
    ax.set_xticklabels(short, rotation=60, ha="right", fontsize=5); ax.set_yticklabels(short, fontsize=5)
    ax.set_title("Block means of $a_{ij}$ (points)", loc="left", pad=4, fontsize=6.6)
    style.panel(ax, "b", x=-0.42, y=1.06)
    # (c) within vs outside
    ax = fig.add_subplot(gs[0, 2])
    y = np.arange(len(tab))[::-1]
    for yy, r in zip(y, tab.itertuples()):
        ax.plot([r.outside_mean * 100, r.within_mean * 100], [yy, yy], color=style.GREY, lw=0.8)
        ax.plot(r.outside_mean * 100, yy, "o", color=style.DIFF, ms=3.6)
        ax.plot(r.within_mean * 100, yy, "s", color=style.SAME, ms=3.6)
        ax.text(max(r.within_mean, r.outside_mean) * 100 + 1.5, yy, f"{r.diff*100:+.0f} [{(r.diff-1.96*r.diff_se)*100:+.0f}, {(r.diff+1.96*r.diff_se)*100:+.0f}]", va="center", fontsize=4.8)
    ax.set_yticks(y); ax.set_yticklabels([f"{r.root} ({r.models})" for r in tab.itertuples()], fontsize=5)
    ax.set_xlim(30, 125); ax.set_xticks([40, 60, 80, 100]); ax.set_xlabel("mean $a_{ij}$ (points)", fontsize=6)
    ax.set_title("Within root vs with models outside", loc="left", pad=4, fontsize=6.6)
    ax.legend(handles=[plt.Line2D([], [], marker="s", ls="", color=style.SAME, ms=3.4, label="within root"), plt.Line2D([], [], marker="o", ls="", color=style.DIFF, ms=3.4, label="with outside models")],
              loc="upper center", fontsize=5, ncol=2, bbox_to_anchor=(0.45, -0.17))
    style.panel(ax, "c", x=-0.75, y=1.06)
    # (d) ECDFs
    ax = fig.add_subplot(gs[1, 1:])
    v = np.sort(cdf["diff_pairs"]); ax.step(v, np.arange(1, len(v) + 1) / len(v), color=style.GREY, lw=2.2, alpha=0.8, label=f"all different-root pairs (n = {len(v):,})")
    for r_, mem in enumerate(members):
        w = A[np.ix_(mem, mem)][np.triu_indices(len(mem), 1)]
        w = np.sort(w[np.isfinite(w)])
        ax.step(w, np.arange(1, len(w) + 1) / len(w), color=ROOT_COL[r_], ls=ROOT_LS[r_], lw=1.0, label=f"{names[r_]} within (n = {len(w)})")
    ax.axvline(1 / 3, color=style.GREY, lw=0.5, ls=":")
    ax.set_xlim(0.1, 1.0); ax.set_ylim(0, 1.02)
    ax.set_xlabel("pair outcome $a_{ij}$"); ax.set_ylabel("empirical CDF")
    ax.legend(loc="upper left", fontsize=5, ncol=1, bbox_to_anchor=(0.0, 0.98))
    ax.set_title("Distribution of agreement within each large root", loc="left", pad=4, fontsize=6.6)
    style.panel(ax, "d", x=-0.1, y=1.06)
    return fig


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    res = compute()
    d, A, groups, labels, M, Npair, tab, cdf, members, names = res
    tab.to_csv(OUTDIR / "data" / "rd_c_within_vs_outside.csv", index=False)
    pd.DataFrame(M, index=labels, columns=labels).to_csv(OUTDIR / "data" / "rd_c_block_means.csv")
    pd.DataFrame(Npair, index=labels, columns=labels).to_csv(OUTDIR / "data" / "rd_c_block_pairs.csv")
    fig = draw(*res)
    fig.savefig(OUTDIR / f"{FIG_ID}.pdf", bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUTDIR / f"{FIG_ID}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    man = {"figure_id": FIG_ID, "script": "analysis/figures/redesign/rd_c_landscape.py", "status": "generated; review pending",
           "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in
                      (OUTDIR / "data" / "rd_c_within_vs_outside.csv", OUTDIR / "data" / "rd_c_block_means.csv", OUTDIR / "data" / "rd_c_block_pairs.csv")],
           "git_commit": style.git_commit()}
    (OUTDIR / f"{FIG_ID}.manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    return tab


if __name__ == "__main__":
    print(main())
