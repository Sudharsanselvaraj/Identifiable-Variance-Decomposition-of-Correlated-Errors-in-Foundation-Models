"""FE1: study overview from committed counts and frozen data (descriptive).

(a) sample flow for the primary and expanded populations (results/exp04_final/model_flow.csv, sample_exclusions.csv);
(b) accuracy distribution of analysed models with chance (0.25) and the S2 cutoff (0.30);
(c) multi-model roots by upload month (every root with >= 8 models individually, the other multi-model roots
pooled, singleton roots pooled) with a marginal bar of models per root.
Run: python -m analysis.figures.fe1_overview
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data, style
from .style import COL2, plt

FIG_ID = "FE1_overview"


def draw(flow, excl, pop):
    style.apply()
    fig = plt.figure(figsize=(COL2, 6.3))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.35], width_ratios=[1.05, 1], hspace=0.38, wspace=0.28, left=0.23, right=0.985, top=0.95, bottom=0.08)
    ax = fig.add_subplot(gs[0, 0])
    stages = [("v1 leaderboard models", flow.loc[0, "primary"], flow.loc[0, "expanded"]),
              ("eligible lineage + dated", flow.loc[1, "primary"], flow.loc[2, "expanded"]),
              ("frozen sample (cap 40/root)", flow.loc[3, "primary"], flow.loc[3, "expanded"]),
              ("validated answers (analysed)", flow.loc[4, "primary"], flow.loc[4, "expanded"]),
              ("root verified (strict)", flow.loc[5, "primary"], flow.loc[5, "expanded"])]
    y = np.arange(len(stages))[::-1]
    for dy, col, idx, lab in ((0.19, style.SAMPLE["primary"], 1, "primary"), (-0.19, style.SAMPLE["expanded"], 2, "expanded")):
        vals = np.array([s[idx] for s in stages])
        ax.plot(vals, y + dy, "o", ms=4.2, color=col, label=lab)
        for yy, v in zip(y + dy, vals):
            ax.text(v * 1.18, yy, f"{int(v):,}", va="center", fontsize=5.6)
    ax.set_xscale("log"); ax.set_xlim(400, 2.0e4); ax.grid(axis="x", color=style.LIGHT, lw=0.4)
    ax.set_yticks(y); ax.set_yticklabels([s[0] for s in stages])
    ax.set_xlabel("Models (log scale)")
    ax.legend(loc="lower right")
    ax.set_title("Sample flow", loc="left", pad=6)
    style.panel(ax, "a", x=-0.55)
    ax = fig.add_subplot(gs[0, 1])
    acc = pop["acc"]
    bins = np.linspace(0.2, 0.85, 40)
    ax.hist(acc, bins=bins, color=style.SAMPLE["primary"], alpha=0.85, label=f"primary (n = {len(acc)})")
    ax.axvline(0.25, color=style.GREY, lw=0.7, ls=":")
    ax.axvline(0.30, color=style.SAME, lw=0.8, ls="--")
    ax.text(0.246, ax.get_ylim()[1] * 0.93, "chance 0.25", fontsize=5.5, color=style.GREY, ha="right", va="top")
    ax.text(0.305, ax.get_ylim()[1] * 0.93, f"S2 cutoff 0.30\n{int((acc < 0.30).sum())} models below", fontsize=5.5, color=style.SAME, va="top")
    ax.plot(acc, np.full(len(acc), -1.5), "|", color=style.SAMPLE["primary"], ms=3, alpha=0.5, clip_on=False)
    ax.set_xlabel("MMLU accuracy of the model"); ax.set_ylabel("Models")
    ax.set_title("Accuracy distribution (analysed primary models)", loc="left", pad=6)
    style.panel(ax, "b", x=-0.14)
    ax = fig.add_subplot(gs[1, :])
    p = pop["frame"]
    months = pd.period_range(p.created_month.min(), p.created_month.max(), freq="M").astype(str)
    cnt = p.groupby("root").size().sort_values(ascending=False)
    top = cnt[cnt >= 8].index.tolist()
    multi = cnt[(cnt >= 2) & (cnt < 8)].index.tolist()
    single = cnt[cnt == 1].index.tolist()
    rows = [(r.split("/")[-1] + f" ({cnt[r]})", p[p.root == r]) for r in top]
    rows.append((f"{len(multi)} other multi-model roots ({int(cnt[multi].sum())})", p[p.root.isin(multi)]))
    rows.append((f"{len(single)} single-model roots ({len(single)})", p[p.root.isin(single)]))
    M = np.zeros((len(rows), len(months)))
    for r, (_, sub) in enumerate(rows):
        vc = sub.groupby("created_month").size()
        for m, v in vc.items():
            M[r, list(months).index(m)] = v
    im = ax.imshow(np.where(M > 0, M, np.nan), aspect="auto", cmap="viridis", norm=plt.matplotlib.colors.LogNorm(vmin=1, vmax=M.max()))
    for r in range(M.shape[0]):
        for c in range(M.shape[1]):
            if M[r, c] > 0:
                ax.text(c, r, f"{int(M[r, c])}", ha="center", va="center", fontsize=4.6, color="white" if M[r, c] < 12 else "black")
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=5.6)
    ax.set_xticks(range(0, len(months), 3)); ax.set_xticklabels([months[i] for i in range(0, len(months), 3)], rotation=60, fontsize=5.2)
    ax.set_xlabel("Hub upload month"); ax.spines[:].set_visible(False)
    cb = fig.colorbar(im, ax=ax, pad=0.01, fraction=0.025); cb.set_label("Models (log)", fontsize=5.5); cb.ax.tick_params(labelsize=5)
    ax.set_title("Roots by upload month (counts of analysed primary models; rows pooled as stated)", loc="left", pad=6)
    style.panel(ax, "c", x=-0.19)
    return fig


def main():
    flow = data.csv("exp04_final/model_flow.csv")
    excl = data.csv("exp04_final/sample_exclusions.csv")
    d = data.pairs("primary")
    pop = {"acc": np.asarray(d["acc"]), "frame": d["pop"]}
    fig = draw(flow, excl, pop)
    style.save(fig, FIG_ID, inputs=[data.RES / "exp04_final/model_flow.csv", data.RES / "exp04_final/sample_exclusions.csv"],
               script="analysis/figures/fe1_overview.py", method="descriptive counts")
    return flow


if __name__ == "__main__":
    print(main())
