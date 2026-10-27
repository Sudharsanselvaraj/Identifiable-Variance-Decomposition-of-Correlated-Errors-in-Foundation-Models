"""Pilot-style redesign of Fig. 9: lineage-distance dose-response and whether it holds inside roots (post hoc, exploratory).

(a) contrasts against different-root pairs (revision2.csv; jackknife 95% CI) next to the same classes contrasted within roots
    (R8.csv, root fixed effects, reference = distance 3+ or the more distant relation): dots only, no connecting line;
(b) per-root matrix of raw mean agreement by tree distance (1, 2, 3+), masked where a class has < 10 pairs, with pair counts;
(c) per-root raw difference, mean at distance 1 minus mean at 3+, for roots with >= 10 pairs in both classes (descriptive; no interval);
(d) composition: share of each of the 12 roots with most same-root pairs' pairs by distance class.
Run: python -m analysis.figures.redesign.rd_s_dose
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import data, style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_S_dose"
MINN = 10


def short(r): return r.split("/")[-1]


def draw():
    style.apply()
    r2 = data.csv("exp04_revision2/revision2.csv"); r8 = data.csv("exp04_revision3/R8.csv")
    pr = pd.read_csv(style.ROOT / "results/figures/redesign_v3/data/rd_e_per_root.csv")
    pr = pr[(pr.n1 + pr.n2 + pr.n3) > 0].copy(); pr["tot"] = pr.n1 + pr.n2 + pr.n3
    fig = plt.figure(figsize=(6.4, 6.8))
    G = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.15, 0.8], hspace=0.5, wspace=0.42, left=0.12, right=0.975, top=0.955, bottom=0.06)
    # (a)
    sub = G[0, :].subgridspec(1, 2, wspace=0.08)
    items = [("distance 1", "tree distance", "distance 1"), ("distance 2", "tree distance", "distance 2"), ("distance 3+", "tree distance", "distance 3+"), ("ancestor-descendant", "relation type", "ancestor-descendant"), ("siblings", "relation type", "siblings")]
    for c, (ttl, src) in enumerate((("vs different-root pairs (pooled across roots)", r2), ("within roots (root fixed effects; reference: farther)", r8))):
        ax = fig.add_subplot(sub[c])
        for k, (lab, key, term) in enumerate(items):
            rows = src[src.analysis.str.contains(key if c == 0 else key.replace("relation type", "relation")) & (src.term == term) & (src["population"] == "primary" if "population" in src else src["sample"] == "primary")]
            if not len(rows): continue
            r = rows.iloc[0]; lo, hi = r["ci95_low"], r["ci95_high"]
            col = style.SAME if k < 3 else style.PRE
            ax.plot([100 * lo, 100 * hi], [k, k], color=col, lw=2.6, solid_capstyle="butt"); ax.plot(100 * r.estimate, k, "o", color="white", mec=col, ms=4.6, mew=1.1)
            ax.text(100 * hi + 0.6, k, f"{100 * r.estimate:.1f} [{100 * lo:.1f}, {100 * hi:.1f}]", fontsize=4.7, va="center")
        if c == 1: ax.text(0.3, 2, "reference class", fontsize=4.6, color=style.GREY, va="center")
        ax.set_ylim(4.6, -0.6); ax.axvline(0, color=style.INK, lw=0.6); ax.set_xlim(-2, 30 if c == 0 else 14)
        ax.set_yticks(range(5) if c == 0 else []); ax.set_yticklabels([i[0] for i in items] if c == 0 else [], fontsize=5)
        ax.axhline(2.5, color="#DDD", lw=0.5); ax.set_xlabel("contrast (points of agreement)", fontsize=5)
        ax.set_title(ttl, loc="left", fontsize=5.4, pad=3)
        if c == 0: style.panel(ax, "a", x=-0.38, y=1.08)
    # (b)
    ax = fig.add_subplot(G[1, 0]); elig = pr[(pr[["n1", "n2", "n3"]] >= MINN).any(axis=1)].sort_values("tot", ascending=False).head(14).reset_index(drop=True)
    M = elig[["mean1", "mean2", "mean3"]].to_numpy(float); N = elig[["n1", "n2", "n3"]].to_numpy(float); M = np.where(N >= MINN, M, np.nan)
    im = ax.imshow(M, cmap="YlOrRd", vmin=np.nanmin(M) - 0.02, vmax=1, aspect="auto"); ax.set_facecolor("#F0F0F0")
    for i in range(M.shape[0]):
        for j in range(3):
            if np.isnan(M[i, j]): ax.text(j, i, f"n={int(N[i, j])}\nmasked", ha="center", va="center", fontsize=3.6, color=style.GREY)
            else: ax.text(j, i, f"{M[i, j]:.2f}\nn={int(N[i, j])}", ha="center", va="center", fontsize=4, color="white" if M[i, j] > 0.8 else "black")
    ax.set_xticks(range(3)); ax.set_xticklabels(["distance 1", "distance 2", "distance 3+"], fontsize=5); ax.set_yticks(range(len(elig))); ax.set_yticklabels([short(r)[:20] for r in elig.root], fontsize=4.6)
    ax.set_title(f"Raw mean agreement by distance within roots (cells with < {MINN} pairs masked)", loc="left", fontsize=5.2, pad=3); style.panel(ax, "b", x=-0.62, y=1.06)
    # (c)
    ax = fig.add_subplot(G[1, 1]); both = elig[(elig.n1 >= MINN) & (elig.n3 >= MINN)].copy(); both["d"] = 100 * (both.mean1 - both.mean3); both = both.sort_values("d")
    for k, (_, r) in enumerate(both.iterrows()):
        ax.plot([0, r.d], [k, k], color="#BBB", lw=0.8); ax.plot(r.d, k, "o", color=style.SAME, ms=min(8, 2 + (r.n1 + r.n3) ** 0.5 / 3))
        ax.text(r.d + 1.3, k, f"{r.d:.1f}  (n1={int(r.n1)}, n3+={int(r.n3)})", fontsize=4.4, va="center")
    ax.axvline(0, color=style.INK, lw=0.6); ax.set_yticks(range(len(both))); ax.set_yticklabels([short(r)[:18] for r in both.root], fontsize=4.6); ax.set_xlim(-2, 24)
    ax.set_xlabel("raw mean agreement, distance 1 minus 3+ (points); no interval", fontsize=4.8)
    ax.set_title("Is the gradient inside every eligible root?", loc="left", fontsize=5.2, pad=3); style.panel(ax, "c", x=-0.42, y=1.06)
    # (d)
    ax = fig.add_subplot(G[2, :]); top = pr.sort_values("tot", ascending=False).head(14).reset_index(drop=True); left = np.zeros(len(top))
    for k, (col, lab, c) in enumerate((("n1", "distance 1", style.SAME), ("n2", "distance 2", "#E69F00"), ("n3", "distance 3+", "#BFBFBF"))):
        v = 100 * top[col] / top.tot; ax.barh(range(len(top)), v, left=left, color=c, label=lab, height=0.75); left += v.to_numpy()
    for i, r in top.iterrows(): ax.text(101, i, f"{int(r.tot):,} pairs", fontsize=4.4, va="center")
    ax.set_yticks(range(len(top))); ax.set_yticklabels([short(r)[:22] for r in top.root], fontsize=4.4); ax.invert_yaxis(); ax.set_xlim(0, 112); ax.set_xlabel("share of the root's same-root pairs (%)", fontsize=5)
    ax.legend(fontsize=4.6, ncol=3, loc="lower center", bbox_to_anchor=(0.45, 1.0), frameon=False); style.panel(ax, "d", x=-0.17, y=1.12)
    ax.set_title("Pairs by distance in the 14 roots with most same-root pairs", loc="left", fontsize=5.2, pad=14)
    return fig, elig, both


def main():
    fig, elig, both = draw()
    save5(fig, FIG_ID, "analysis/figures/redesign/rd_s_dose.py", [data.RES / "exp04_revision2/revision2.csv", data.RES / "exp04_revision3/R8.csv", style.ROOT / "results/figures/redesign_v3/data/rd_e_per_root.csv"], note="post hoc, exploratory", n_roots_matrix=int(len(elig)), n_roots_gradient=int(len(both)), min_pairs_per_class=MINN)


if __name__ == "__main__":
    main()
