"""Pilot-style redesign of Fig. 7: release-timing identification, support and robustness. Post hoc.

(a) support matrix: pairs per accuracy-sum decile x gap bin (primary sample), reference group (>= 12 months) at right, with column totals;
(b) overlap/balance: standardised difference of accuracy sum and of |accuracy difference| between each gap bin and the reference group, for the primary sample and
    for models above 0.30 accuracy (S2); |SMD| > 0.25 is the conventional imbalance flag;
(c) within-root support: same-root pairs per gap bin for each of the seven largest roots (heatmap, counts);
(d) estimate matrix: same-month coefficient (points) for seven specifications x four samples as a coloured, annotated matrix with jackknife 95% intervals;
    cells whose interval excludes zero are outlined; values read from results/figures/data/fe5_gap0_specs.csv (Stage E);
(e) distributions: leave-one-root-out values and root-bootstrap draws of the pre-specified coefficient, primary and S2 (cached draws from RD-B);
(f) joint model, upload and root-release months entered together, read from revision2.csv.
Run: python -m analysis.figures.redesign.rd_m_timing_identification
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .. import data, style
from ..fe5_timing import SPECS, SAMPLES
from ..style import plt
from .common5 import save5
from . import rd_b_timing as RB

FIG_ID = "RD_M_timing_identification"
BINS = ["0", "1-2", "3-5", "6-11", ">=12"]


def draw():
    style.apply()
    res = RB.compute()
    specs = pd.read_csv(style.DATA_OUT / "fe5_gap0_specs.csv")
    rv = pd.read_csv(data.RES / "exp04_revision2/revision2.csv")
    fig = plt.figure(figsize=(6.5, 8.0))
    G = fig.add_gridspec(3, 6, height_ratios=[1.0, 1.1, 1.0], hspace=0.7, wspace=1.2, left=0.13, right=0.97, top=0.965, bottom=0.05)
    d = data.pairs("primary")
    X, names = d["X"], d["names"]
    gb = RB.bin_of(d); asum = X[:, names.index("acc_sum")]; adiff = X[:, names.index("acc_absdiff")]
    same = X[:, names.index("same_root")] == 1; rid = d["rid"]; i, j = d["i"], d["j"]
    # (a) support matrix
    ax = fig.add_subplot(G[0, 0:3])
    dec = np.digitize(asum, np.quantile(asum, np.linspace(0, 1, 11)[1:-1]))
    C = np.zeros((10, 5), int)
    for k in range(5):
        C[:, k] = np.bincount(dec[gb == k], minlength=10)
    im = ax.imshow(C, aspect="auto", cmap="viridis", norm=plt.matplotlib.colors.LogNorm(vmin=max(C[C > 0].min(), 1), vmax=C.max()))
    for r in range(10):
        for c in range(5): ax.text(c, r, f"{C[r,c]:,}", ha="center", va="center", fontsize=4.1, color="white" if C[r, c] < C.max() / 6 else "black")
    ax.set_xticks(range(5)); ax.set_xticklabels([f"{b}\n({C[:,k].sum():,})" for k, b in enumerate(BINS)], fontsize=4.8)
    edges = np.quantile(asum, np.linspace(0, 1, 11)); ax.set_yticks(range(10)); ax.set_yticklabels([f"{edges[r]:.2f}-{edges[r+1]:.2f}" for r in range(10)], fontsize=4.2)
    ax.set_ylabel("accuracy-sum decile", fontsize=5.5); ax.set_xlabel("release-gap bin (pairs)", fontsize=5.5)
    ax.set_title("Support: pairs by accuracy-sum decile and gap bin", loc="left", fontsize=5.6, pad=3)
    style.panel(ax, "a", x=-0.3, y=1.08)
    # (b) balance
    ax = fig.add_subplot(G[0, 3:6])
    for n_, (tag, ma) in enumerate((("primary", None), ("primary, S2", 0.30))):
        dd = data.pairs("primary", ma); XX, nm = dd["X"], dd["names"]; g2 = RB.bin_of(dd)
        for cov, off, mk in (("acc_sum", 0.0, "o"), ("acc_absdiff", 0.0, "s")):
            v = XX[:, nm.index(cov)]; ref = v[g2 == 4]
            smd = [(v[g2 == k].mean() - ref.mean()) / np.sqrt((v[g2 == k].var() + ref.var()) / 2) for k in range(4)]
            ax.plot(np.arange(4) + (0.12 if n_ else -0.12), smd, ls="none", marker=mk, ms=4, mfc="white" if n_ else style.PRE, mec=style.PRE if cov == "acc_sum" else style.EXPL, color=style.PRE if cov == "acc_sum" else style.EXPL, label=f"{cov.replace('acc_absdiff','|accuracy diff.|').replace('acc_sum','accuracy sum')}, {tag}")
    ax.axhline(0, color="k", lw=0.5); ax.axhspan(-0.25, 0.25, color=style.LIGHT, zorder=0)
    ax.set_xticks(range(4)); ax.set_xticklabels(BINS[:4]); ax.set_xlabel("gap bin vs the reference group (>= 12 months)", fontsize=5.5); ax.set_ylabel("standardised mean difference", fontsize=5.5)
    ax.legend(fontsize=4.2, loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False, ncol=2)
    ax.set_title("Overlap: balance of the accuracy covariates (grey band: |SMD| <= 0.25)", loc="left", fontsize=5.4, pad=3)
    style.panel(ax, "b", x=-0.17, y=1.08)
    # (c) within-root support
    ax = fig.add_subplot(G[1, 0:2])
    cnt = pd.Series(rid[i][same]).value_counts().index[:7].tolist()
    W = np.array([[int(((gb == k) & same & (rid[i] == g)).sum()) for k in range(5)] for g in cnt])
    ax.imshow(np.where(W > 0, W, np.nan), aspect="auto", cmap="viridis", norm=plt.matplotlib.colors.LogNorm(vmin=1, vmax=W.max()))
    for r in range(7):
        for c in range(5): ax.text(c, r, str(W[r, c]), ha="center", va="center", fontsize=4.5, color="white" if 0 < W[r, c] < 40 else ("black" if W[r, c] else style.GREY))
    ax.set_xticks(range(5)); ax.set_xticklabels(BINS, fontsize=4.8); ax.set_yticks(range(7)); ax.set_yticklabels([str(d["group_name"].iloc[g]).split("/")[-1] for g in cnt], fontsize=4.5)
    ax.set_xlabel("release-gap bin", fontsize=5.5); ax.set_title("Within-root support:\nsame-root pairs per bin", loc="left", fontsize=5.4, pad=3)
    style.panel(ax, "c", x=-0.75, y=1.13)
    # (d) estimate matrix
    ax = fig.add_subplot(G[1, 3:6])
    M = np.zeros((len(SPECS), 4)); LO = M.copy(); HI = M.copy()
    for c, smp in enumerate(SAMPLES):
        for r, (key, lab) in enumerate(SPECS):
            q = specs[(specs["sample"] == smp) & (specs["spec"] == key)].iloc[0]
            M[r, c], LO[r, c], HI[r, c] = q.estimate_pts, q.ci95_low_pts, q.ci95_high_pts
    im = ax.imshow(M, aspect="auto", cmap="RdBu_r", vmin=-3, vmax=3)
    for r in range(M.shape[0]):
        for c in range(4):
            ax.text(c, r, f"{M[r,c]:+.2f}\n[{LO[r,c]:+.1f}, {HI[r,c]:+.1f}]", ha="center", va="center", fontsize=4.1)
            if LO[r, c] > 0 or HI[r, c] < 0: ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, fill=False, ec="k", lw=1.2))
    SHORT = ["pre-specified", "accuracy cells", "ref.-group range", "ref. = 6-11 mo.", "overlap weights", "+ uploader", "diff.-root only"]
    ax.set_yticks(range(len(SPECS))); ax.set_yticklabels(SHORT, fontsize=4.8); ax.set_xticks(range(4)); ax.set_xticklabels(["primary", "primary, S2", "expanded", "expanded, S2"], fontsize=5)
    ax.axhline(0.5, color="white", lw=2)
    ax.set_title("Same-month coefficient (points; jackknife 95% CI)\noutlined: interval excludes 0; colour clipped at ±3", loc="left", fontsize=5.3, pad=3)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01); cb.ax.tick_params(labelsize=4.5)
    style.panel(ax, "d", x=-0.28, y=1.08)
    # (e) distributions
    ax = fig.add_subplot(G[2, 0:4])
    for r, tag in enumerate(("primary", "primary_S2")):
        t = res[tag]; reps = t["reps"] * 100
        v = ax.violinplot(reps, positions=[r * 2 + 0.0], vert=False, widths=1.1, showextrema=False)
        for pc in v["bodies"]: pc.set_facecolor(style.SAMPLE[tag]); pc.set_alpha(0.5)
        delta = (t["loo"]) * 100
        ax.scatter(delta, np.full(len(delta), r * 2 + 0.75) + np.random.default_rng(r).uniform(-0.12, 0.12, len(delta)), s=1.5, color=style.SAMPLE[tag], alpha=0.6, lw=0)
        q = np.percentile(reps, [2.5, 50, 97.5]); ax.plot(q[[0, 2]], [r * 2 - 0.55] * 2, color="k", lw=1.0); ax.plot([q[1]], [r * 2 - 0.55], "|", color="k", ms=5)
        ax.plot([(t["b"] - 1.96 * t["se_j"]) * 100, (t["b"] + 1.96 * t["se_j"]) * 100], [r * 2 - 0.8] * 2, color=style.SAME, lw=1.0); ax.plot([t["b"] * 100], [r * 2 - 0.8], "o", color=style.SAME, ms=2.5)
    ax.axvline(0, color="k", lw=0.5); ax.set_yticks([0.1, 2.1]); ax.set_yticklabels(["primary\n(n = 351 roots)", "primary, S2\n(163 roots)"], fontsize=5)
    ax.set_xlabel("pre-specified same-month coefficient (points)", fontsize=5.6)
    ax.set_title("Resampling and influence: bootstrap density (999 draws; black 2.5-50-97.5%),\njackknife 95% CI (orange), one dot per leave-one-root-out estimate", loc="left", fontsize=4.9, pad=3)
    style.panel(ax, "e", x=-0.1, y=1.08)
    # (f) joint
    ax = fig.add_subplot(G[2, 4:6])
    j = rv[(rv.analysis == "upload month and root release month together") & (rv.population == "primary")].set_index("term")
    for k, (t_, lab, col) in enumerate((("gap0", "upload gap 0", style.PRE), ("root_gap0", "root-release gap 0", style.EXPL))):
        r_ = j.loc[t_]
        ax.errorbar(r_.estimate * 100, 1 - k, xerr=[[(r_.estimate - r_.ci95_low) * 100], [(r_.ci95_high - r_.estimate) * 100]], fmt="o", ms=4, color=col, lw=1.0, capsize=2)
        ax.text(r_.estimate * 100, 1 - k + 0.2, f"{r_.estimate*100:+.2f}\n[{r_.ci95_low*100:+.2f}, {r_.ci95_high*100:+.2f}]", fontsize=4.4, ha="center", va="bottom")
    ax.axvline(0, color="k", lw=0.5); ax.set_yticks([1, 0]); ax.set_yticklabels(["upload\ngap 0", "root-release\ngap 0"], fontsize=5); ax.set_ylim(-0.7, 1.9); ax.set_xlim(-5, 6)
    ax.set_xlabel("joint model, primary (points)", fontsize=5.4); ax.set_title("Both timing measures\ntogether (collinear)", loc="left", fontsize=5.3, pad=3)
    style.panel(ax, "f", x=-0.5, y=1.12)
    return fig


def main():
    fig = draw()
    save5(fig, FIG_ID, "analysis/figures/redesign/rd_m_timing_identification.py",
          [style.DATA_OUT / "fe5_gap0_specs.csv", data.RES / "exp04_revision2/revision2.csv", style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary.csv", style.OUT / "redesign_v3" / "data" / "rd_b_bootstrap_primary_S2.csv"])


if __name__ == "__main__":
    main()
