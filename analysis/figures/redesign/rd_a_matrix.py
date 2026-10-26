"""Redesign A: lineage heterogeneity matrix (root group x MMLU subject). Post hoc, exploratory.

For every MMLU subject the pre-specified pair model is refitted on the subject's items (pairs with >= 10 jointly
wrong items in that subject, as in scripts/run_exp04_heterogeneity.py) with the shared-root indicator split into
one indicator per root group (the 7 roots with most same-root pairs, and all other multi-model roots pooled).
Model-level dyadic standard errors, as in the source analysis (known to be too narrow). A control fit with a
single shared-root indicator reproduces results/exp04_heterogeneity/per_subject.csv.
Run: python -m analysis.figures.redesign.rd_a_matrix
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import data, stats, style
from ..style import COL2, plt

OUTDIR = style.OUT / "redesign_v3"
FIG_ID = "RD_A_heterogeneity_matrix"
MIN_JOINT, MIN_CELL = 10, 20
CAT_COL = {"STEM": "#0072B2", "humanities": "#D55E00", "social sciences": "#009E73", "other": "#7F7F7F"}


def compute():
    import run_exp04_heterogeneity as H
    from lineage_era.ollb import analysis as A
    from lineage_era.ollb.pair_gate import design, month_index
    d = data.pairs("primary")
    pop, pred, gold, acc, rid = d["pop"], d["pred"], d["gold"], d["acc"], d["rid"]
    N = len(pop)
    mon = month_index(pop.created_month)
    same_all = rid[d["i"]] == rid[d["j"]]
    counts = pd.Series(rid[d["i"]][same_all]).value_counts()
    top = counts.index[:7].tolist()
    groups = [(str(d["group_name"].iloc[g]).split("/")[-1], [g]) for g in top]
    other = [g for g in counts.index if g not in top]
    groups.append((f"{len(other)} other multi-model roots", other))
    items = np.load(A.answer_file(pop.model.iloc[0]))["item"]
    subj = np.array([str(it).split(":")[0] for it in items])
    rows = []
    for s in sorted(set(subj)):
        km = subj == s
        si, sj, sy, snb = A.pair_outcomes(pred[:, km], gold[km])
        keep = snb >= MIN_JOINT
        si, sj, sy = si[keep], sj[keep], sy[keep]
        X, names = design(si, sj, rid, mon, acc)
        k = names.index("same_root")
        # control fit (single indicator)
        b1, se1 = stats.ols_twoway(X, sy, si, sj, N)
        # split fit
        cols = []
        for _, gs in groups:
            cols.append(((rid[si] == rid[sj]) & np.isin(rid[si], gs)).astype(float))
        present = [n_ for n_, c in enumerate(cols) if c.sum() > 0]    # a group with no pair in this subject has no column
        Xg = np.column_stack([X[:, :k]] + [cols[n_] for n_ in present] + [X[:, k + 1:]])
        bg, seg = stats.ols_twoway(Xg, sy, si, sj, N)
        row = {"subject": s, "items": int(km.sum()), "pairs": int(keep.sum()), "pooled": b1[k], "pooled_se": se1[k]}
        for n_, c in enumerate(cols):
            row[f"est_{n_}"] = bg[k + present.index(n_)] if n_ in present else np.nan
            row[f"se_{n_}"] = seg[k + present.index(n_)] if n_ in present else np.nan
            row[f"n_{n_}"] = int(c.sum())
        rows.append(row)
    # full-sample fit with the same group split
    X, y, i, j = d["X"], d["y"], d["i"], d["j"]
    k = d["names"].index("same_root")
    cols = [((rid[i] == rid[j]) & np.isin(rid[i], gs)).astype(float) for _, gs in groups]
    Xg = np.column_stack([X[:, :k]] + cols + [X[:, k + 1:]])
    bg, seg = stats.ols_twoway(Xg, y, i, j, N)
    full = pd.DataFrame({"group": [g[0] for g in groups], "estimate": bg[k:k + len(groups)], "se": seg[k:k + len(groups)],
                         "same_root_pairs": [int(c.sum()) for c in cols], "roots": [len(g[1]) for g in groups]})
    return pd.DataFrame(rows), full


def draw(df, full, overall, pool):
    import make_exp04_figures as M          # sets its own rcParams on import: reset afterwards
    plt.rcdefaults()
    style.apply()
    dom = df.subject.map(M.MMLU_CATEGORY)
    order = df.sort_values("pooled").index.tolist()
    df = df.loc[order].reset_index(drop=True)
    dom = dom.loc[order].reset_index(drop=True)
    G = len(full)
    E = np.array([df[f"est_{g}"] for g in range(G)]) * 100
    S = np.array([df[f"se_{g}"] for g in range(G)]) * 100
    Nn = np.array([df[f"n_{g}"] for g in range(G)])
    mask = Nn < MIN_CELL
    fig = plt.figure(figsize=(COL2, 4.7))
    gs = fig.add_gridspec(3, 3, height_ratios=[0.85, 0.1, 3.0], width_ratios=[1.5, 0.5, 5.6], hspace=0.05, wspace=0.06,
                          left=0.205, right=0.93, top=0.95, bottom=0.12)
    ax = fig.add_subplot(gs[2, 2])
    cm = plt.get_cmap("viridis").copy(); cm.set_bad("#EDEDED")
    im = ax.imshow(np.ma.array(E, mask=mask), aspect="auto", cmap=cm, vmin=0, vmax=40, interpolation="nearest")
    for g in range(G):
        for c in range(len(df)):
            if mask[g, c]:
                ax.plot(c, g, "x", color="#9A9A9A", ms=2.4, mew=0.5)
            elif E[g, c] - 1.96 * S[g, c] <= 0:
                ax.plot(c, g, "o", mfc="none", mec="white", ms=3.2, mew=0.7)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xlabel("57 MMLU subjects, ordered by the all-roots estimate (left lowest)")
    axt = fig.add_subplot(gs[1, 2], sharex=ax)
    for c in range(len(df)):
        axt.add_patch(plt.Rectangle((c - 0.5, 0), 1, 1, color=CAT_COL[dom[c]], lw=0))
    axt.set_xlim(-0.5, len(df) - 0.5); axt.set_ylim(0, 1); axt.axis("off")
    axm = fig.add_subplot(gs[0, 2], sharex=ax)
    axm.errorbar(np.arange(len(df)), df.pooled * 100, yerr=1.96 * df.pooled_se * 100, fmt="o", ms=2.2, color=style.INK, lw=0.5)
    axm.axhline(overall * 100, color=style.GREY, lw=0.6, ls=":")
    axm.set_ylabel("All roots\n(points)", fontsize=6)
    axm.tick_params(labelbottom=False, bottom=False)
    axm.spines["bottom"].set_visible(False)
    style.panel(axm, "b", x=-0.03, y=1.0)
    axf = fig.add_subplot(gs[2, 0])
    y = np.arange(G)
    axf.errorbar(full.estimate * 100, y, xerr=1.96 * full.se * 100, fmt="s", ms=3.4, color=style.SAME, lw=0.9, capsize=1.6)
    axf.axvline(overall * 100, color=style.GREY, lw=0.6, ls=":")
    axf.set_yticks(y)
    axf.set_yticklabels([f"{l}" for l in full.group], fontsize=5.8)
    axf.spines["top"].set_visible(False); axf.spines["right"].set_visible(False)
    axf.set_xlabel("Coefficient, all items\n(points, 95% CI)", fontsize=6.2)
    axf.set_xlim(0, 45)
    axf.set_ylim(G - 0.5, -0.5)
    axf.tick_params(axis="y", length=0)
    style.panel(axf, "a", x=-1.05, y=1.0)
    axn = fig.add_subplot(gs[2, 1])
    axn.barh(y, full.same_root_pairs, color=style.LIGHT, edgecolor=style.GREY, lw=0.4, height=0.7)
    axn.set_xscale("log"); axn.set_xlim(8, 3000); axn.set_yticks([]); axn.set_ylim(G - 0.5, -0.5)
    for g in range(G):
        axn.text(full.same_root_pairs[g] * 1.15, g, f"{int(full.same_root_pairs[g]):,}", va="center", fontsize=5)
    axn.set_xlabel("same-root pairs", fontsize=6.2); axn.set_xticks([10, 100, 1000]); axn.set_xticklabels(["10", "100", "1k"])
    axn.spines["left"].set_visible(False)
    ax.set_ylim(G - 0.5, -0.5)
    cax = fig.add_axes([0.945, 0.12, 0.011, 0.5])
    cb = fig.colorbar(im, cax=cax); cb.set_label("Shared-root coefficient (points)", fontsize=6); cb.ax.tick_params(labelsize=5.5)
    fig.legend(handles=[plt.Line2D([], [], marker="s", ls="", color=c, ms=4, label=k) for k, c in CAT_COL.items()] +
               [plt.Line2D([], [], marker="o", mfc="none", mec="k", ls="", ms=4, label="95% CI includes 0 (model-level)"),
                plt.Line2D([], [], marker="x", ls="", color="#9A9A9A", ms=3.5, label=f"< {MIN_CELL} same-root pairs (masked)")],
               loc="lower center", ncol=6, fontsize=5.6, bbox_to_anchor=(0.55, 0.0), columnspacing=1.1, handletextpad=0.3)
    return fig


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    cache = OUTDIR / "data" / "rd_a_cells.csv"
    cache_full = OUTDIR / "data" / "rd_a_groups.csv"
    if cache.exists() and cache_full.exists():
        df, full = pd.read_csv(cache), pd.read_csv(cache_full)
    else:
        df, full = compute()
        df.to_csv(cache, index=False); full.to_csv(cache_full, index=False)
    inf = data.csv("exp04_final/inference_audit.csv")
    overall = float(inf[(inf.population == "primary") & (inf.term == "same_root")].estimate.iloc[0])
    fig = draw(df, full, overall, None)
    pdf = OUTDIR / f"{FIG_ID}.pdf"
    fig.savefig(pdf, bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUTDIR / f"{FIG_ID}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    import json
    man = {"figure_id": FIG_ID, "script": "analysis/figures/redesign/rd_a_matrix.py", "status": "generated; review pending",
           "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in
                      (cache, cache_full, data.RES / "exp04_heterogeneity/per_subject.csv", data.RES / "exp04_final/inference_audit.csv")],
           "git_commit": style.git_commit(), "min_cell_pairs": MIN_CELL, "min_joint_wrong": MIN_JOINT}
    (OUTDIR / f"{FIG_ID}.manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    return df, full


if __name__ == "__main__":
    df, full = main()
    print(full)
