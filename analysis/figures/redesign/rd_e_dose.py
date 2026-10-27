"""Redesign E (Fig. 9): lineage-distance dose-response and whether it holds within roots. Post hoc, exploratory.

Tree distance = number of declared-parent steps between two models of one root (from the lineage graph used in
scripts/run_exp04_revision2.py). Panels:
(a) contrasts against different-root pairs by distance and by relation class (committed results: revision2.csv,
    delete-one-root jackknife intervals; points only, no connecting line: the classes are ordered but unequally spaced);
(b) composition: share of each root's same-root pairs at distance 1, 2, 3+ (small roots dominate short distances);
(c) within-root contrasts, distance 1 and 2 versus 3+, one fit per root, distance dummies only (the pre-specified controls make these small fits ill-conditioned), for the five
    roots with >= 10 pairs in each class, plus the pooled fixed-effects estimate from R8 (model-level dyadic SEs for the
    per-root fits; jackknife for the pooled one); (d) raw mean agreement by distance within those roots.
Run: python -m analysis.figures.redesign.rd_e_dose
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .. import data, stats, style
from ..style import COL2, plt

OUTDIR = style.OUT / "redesign_v3"
FIG_ID = "RD_E_lineage_distance"
MIN_CLASS = 10
LAB = ["distance 1\n(parent-child)", "distance 2", "distance 3+"]


def compute():
    from run_exp04_revision2 import chain, graph
    hub, node, parent, multi = graph()
    d = data.pairs("primary")
    pop, X, y, i, j, rid = d["pop"], d["X"], d["y"].astype(np.float64), d["i"], d["j"], d["rid"]
    names = d["names"]
    N = len(pop)
    ch = [chain(m, node, parent, multi, hub)[0] for m in pop.model]
    sr = rid[i] == rid[j]
    dist = np.full(len(i), -1)
    for k in np.flatnonzero(sr):
        a, b = ch[i[k]], ch[j[k]]
        c = next(n for n in a if n in b)
        dist[k] = a.index(c) + b.index(c)
    dcl = np.where(sr, np.minimum(dist, 3), -1)          # 0 same repository, 1, 2, 3 = 3+
    roots = pd.Series(rid[i][sr]).value_counts().index.tolist()
    ctrl = [k for k, n in enumerate(names) if n not in ("const", "same_root")]
    rows = []
    for g in roots:
        m = sr & (rid[i] == g) & (dcl >= 1)
        cnt = {c: int((m & (dcl == c)).sum()) for c in (1, 2, 3)}
        row = {"root": str(d["group_name"].iloc[g]), "n1": cnt[1], "n2": cnt[2], "n3": cnt[3],
               "mean1": y[m & (dcl == 1)].mean() if cnt[1] else np.nan, "mean2": y[m & (dcl == 2)].mean() if cnt[2] else np.nan,
               "mean3": y[m & (dcl == 3)].mean() if cnt[3] else np.nan}
        if min(cnt.values()) >= MIN_CLASS:
            Z = np.column_stack([np.ones(m.sum()), (dcl[m] == 1), (dcl[m] == 2)]).astype(float)   # no controls: with them the per-root fits are ill-conditioned (few models per root)
            keep = np.abs(Z - Z.mean(0)).sum(0) > 0
            keep[0] = True
            Zk = Z[:, keep]
            try:
                b, se = stats.ols_twoway(Zk, y[m], i[m], j[m], N)
                pos = np.cumsum(keep) - 1
                row.update({"b1": b[pos[1]], "se1": se[pos[1]], "b2": b[pos[2]], "se2": se[pos[2]]})
            except np.linalg.LinAlgError:
                pass
        rows.append(row)
    per_root = pd.DataFrame(rows)
    share = per_root[["root", "n1", "n2", "n3"]].copy()
    return per_root, share, (dist, sr, rid, i, j)


def draw(per_root, share):
    style.apply()
    r2 = data.csv("exp04_revision2/revision2.csv")
    r2 = r2[(r2.population == "primary")]
    tdist = r2[r2.analysis == "lineage dose-response: tree distance"].set_index("term")
    trel = r2[r2.analysis == "lineage dose-response: relation type"].set_index("term")
    r8 = data.csv("exp04_revision3/R8.csv")
    fe = r8[r8.analysis == "within root: tree distance (ref. 3+)"].set_index("term")
    fig = plt.figure(figsize=(COL2, 5.2))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.0, 1.15, 1.15], height_ratios=[1, 1.05], hspace=0.8, wspace=0.62, left=0.1, right=0.985, top=0.93, bottom=0.1)
    ax = fig.add_subplot(gs[0, 0])
    items = [("distance 1", tdist), ("distance 2", tdist), ("distance 3+", tdist), ("ancestor-descendant", trel), ("siblings", trel), ("more distant", trel)]
    ylab = ["distance 1", "distance 2", "distance 3+", "ancestor-\ndescendant", "siblings", "more distant"]
    ypos = [5, 4, 3, 1.6, 0.6, -0.4]
    for (t, tab), yy in zip(items, ypos):
        r = tab.loc[t]
        ax.errorbar(r.estimate * 100, yy, xerr=[[(r.estimate - r.ci95_low) * 100], [(r.ci95_high - r.estimate) * 100]], fmt="o" if tab is tdist else "s", ms=3.6, color=style.SAME, lw=0.9, capsize=1.5)
        ax.text(r.ci95_high * 100 + 1, yy, f"n={int(r.pairs):,}", fontsize=4.8, va="center")
    ax.axhline(2.3, color=style.LIGHT, lw=0.5)
    ax.set_yticks(ypos); ax.set_yticklabels(ylab, fontsize=5.4); ax.set_ylim(-1, 5.7)
    ax.set_xlim(8, 28); ax.axvline(13.29, color=style.GREY, lw=0.5, ls=":")
    ax.set_xlabel("vs different-root pairs (points;\njackknife 95% CI; dotted: 13.3)", fontsize=6)
    ax.set_title("Across roots (post hoc)", loc="left", pad=4, fontsize=6.6)
    style.panel(ax, "a", x=-0.55, y=1.08)
    ax = fig.add_subplot(gs[0, 1])
    big = share[share[["n1", "n2", "n3"]].sum(1) >= 40].reset_index(drop=True)
    small = share[share[["n1", "n2", "n3"]].sum(1) < 40][["n1", "n2", "n3"]].sum()
    rowsn = [(r.root.split("/")[-1], np.array([r.n1, r.n2, r.n3], float)) for r in big.itertuples()] + [(f"{(share[['n1','n2','n3']].sum(1) < 40).sum()} smaller roots", small.to_numpy(float))]
    cols = ["#FDBF6F", "#E08214", "#8C510A"]
    for yy, (nm, v) in enumerate(rowsn[::-1]):
        tot = v.sum(); left = 0
        for c, val in enumerate(v):
            ax.barh(yy, val / tot * 100, left=left, color=cols[c], height=0.7, edgecolor="white", lw=0.3)
            if val / tot > 0.12:
                ax.text(left + val / tot * 50, yy, f"{int(val)}", ha="center", va="center", fontsize=4.8, color="white" if c == 2 else "black")
            left += val / tot * 100
    ax.set_yticks(range(len(rowsn))); ax.set_yticklabels([r[0] for r in rowsn[::-1]], fontsize=5.2)
    ax.set_xlim(0, 100); ax.set_xlabel("share of the root's same-root pairs (%)", fontsize=6)
    ax.set_title("Composition by distance", loc="left", pad=4, fontsize=6.6)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in cols], labels=["dist. 1", "dist. 2", "dist. 3+"], fontsize=4.9, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.17))
    style.panel(ax, "b", x=-0.62, y=1.08)
    ax = fig.add_subplot(gs[0, 2])
    ok = per_root.dropna(subset=["b1"]).reset_index(drop=True)
    yy = np.arange(len(ok))[::-1] + 2.0
    for yv, r in zip(yy, ok.itertuples()):
        ax.plot(r.b1 * 100, yv + 0.12, "o", ms=3.8, color=style.PRE)
        ax.plot(r.b2 * 100, yv - 0.12, "s", ms=3.8, color=style.EXPL)
    for yv, t, mk, col in ((1.0, "distance 1", "o", style.PRE), (0.5, "distance 2", "s", style.EXPL)):
        r = fe.loc[t]
        ax.errorbar(r.estimate * 100, yv - 0.25 if mk == "s" else yv + 0.25, xerr=[[(r.estimate - r.ci95_low) * 100], [(r.ci95_high - r.estimate) * 100]], fmt=mk, ms=4.2, color=col, mfc="white", lw=1.0, capsize=1.6)
    ax.axvline(0, color=style.INK, lw=0.5); ax.axhline(1.7, color=style.LIGHT, lw=0.5)
    ax.set_yticks(list(yy) + [0.75]); ax.set_yticklabels([r.root.split("/")[-1] for r in ok.itertuples()] + ["all roots,\nroot FE (open)"], fontsize=5.0)
    ax.set_xlim(-4, 14)
    ax.set_xlabel("vs distance 3+ within the root (points)\nroots: raw-mean differences, no interval;\nopen markers: pooled, jackknife 95% CI", fontsize=5.6)
    ax.set_title("Within each root", loc="left", pad=4, fontsize=6.6)
    ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=style.PRE, ms=3.2, label="distance 1"), plt.Line2D([], [], marker="s", ls="", color=style.EXPL, ms=3.2, label="distance 2")],
              fontsize=5, loc="upper center", bbox_to_anchor=(0.5, -0.38), ncol=2)
    style.panel(ax, "c", x=-0.62, y=1.08)
    ax = fig.add_subplot(gs[1, :])
    r5 = ok
    x0 = np.arange(len(r5))
    for c, (col, lab) in enumerate((("mean1", "distance 1"), ("mean2", "distance 2"), ("mean3", "distance 3+"))):
        for k, r in enumerate(r5.itertuples()):
            nn = getattr(r, f"n{c+1}")
            ax.plot(k + (c - 1) * 0.22, getattr(r, col) * 100, "o", ms=2.5 + 5.5 * (nn / 520) ** 0.5, color=cols[c], mec="k", mew=0.4, label=lab if k == 0 else None)
    ax.set_xticks(x0); ax.set_xticklabels([f"{r.root.split('/')[-1]}\n(n = {r.n1}/{r.n2}/{r.n3})" for r in r5.itertuples()], fontsize=5.5)
    ax.set_ylabel("mean $a_{ij}$ (points)")
    ax.set_title("Raw mean agreement by tree distance within each root (marker area ~ pairs; n = distance 1/2/3+)", loc="left", pad=4, fontsize=6.6)
    ax.legend(fontsize=5.2, ncol=3, loc="upper right")
    ax.set_ylim(40, 95)
    style.panel(ax, "d", x=-0.07, y=1.08)
    return fig


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    per_root, share, _ = compute()
    per_root.to_csv(OUTDIR / "data" / "rd_e_per_root.csv", index=False)
    fig = draw(per_root, share)
    fig.savefig(OUTDIR / f"{FIG_ID}.pdf", bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUTDIR / f"{FIG_ID}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    man = {"figure_id": FIG_ID, "script": "analysis/figures/redesign/rd_e_dose.py", "status": "generated; review pending",
           "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in
                      (OUTDIR / "data" / "rd_e_per_root.csv", data.RES / "exp04_revision2/revision2.csv", data.RES / "exp04_revision3/R8.csv")],
           "git_commit": style.git_commit()}
    (OUTDIR / f"{FIG_ID}.manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    return per_root


if __name__ == "__main__":
    t = main(); print(t.round(3).to_string())
