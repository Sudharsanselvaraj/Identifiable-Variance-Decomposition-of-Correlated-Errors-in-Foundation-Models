"""Redesign B: identification and robustness of the same-month (release-gap) coefficient. Post hoc.

(a) support maps: for each gap bin, the share of the bin's pairs in cells of (accuracy sum, absolute accuracy
    difference); the box is the 5-95% range of the >= 12-month reference group in the same sample;
(b) the coefficient under seven specifications in four samples (Stage E; delete-one-root jackknife intervals);
(c) leave-one-root-out values of the coefficient (every root deleted in turn) for primary and S2;
(d) root-bootstrap distribution of the coefficient (999 draws, seed 20261026) with the jackknife interval.
Run: python -m analysis.figures.redesign.rd_b_timing
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .. import data, stats, style
from ..style import COL2, plt
from ..fe5_timing import SPECS, SAMPLES

OUTDIR = style.OUT / "redesign_v3"
FIG_ID = "RD_B_timing_identification"
B, SEED = 999, 20261026
BINS = ["0", "1-2", "3-5", "6-11", ">=12"]
SAMPLE_DEF = {"primary": ("primary", None), "primary_S2": ("primary", 0.30)}


def bin_of(d):
    names, X = d["names"], d["X"]
    b = np.full(len(X), 4)
    for k, n in enumerate(["gap0", "gap1_2", "gap3_5", "gap6_11"]):
        b[X[:, names.index(n)] == 1] = k
    return b


def compute():
    out = {}
    for tag, (pop, ma) in SAMPLE_DEF.items():
        d = data.pairs(pop, ma)
        X, y, i, j, rid = d["X"], d["y"], d["i"], d["j"], d["rid"]
        names = d["names"]
        k = names.index("gap0")
        gb = bin_of(d)
        asum, adiff = X[:, names.index("acc_sum")], X[:, names.index("acc_absdiff")]
        b = np.linalg.lstsq(X, y, rcond=None)[0][k]
        Bj = stats.jackknife_betas(X, y, rid, i, j)[:, k]
        se_j = float(stats.jackknife_se(Bj[:, None])[0])
        cache = OUTDIR / "data" / f"rd_b_bootstrap_{tag}.csv"
        if cache.exists():
            reps = pd.read_csv(cache)["gap0"].to_numpy()
        else:
            reps = stats.root_bootstrap(d, k, B, SEED)
            pd.DataFrame({"gap0": reps}).to_csv(cache, index=False)
        # support grids
        ex, ey = np.linspace(0.3, 1.7, 36), np.linspace(0.0, 0.7, 29)
        grids = []
        for kk in range(5):
            m = gb == kk
            H, _, _ = np.histogram2d(asum[m], adiff[m], bins=[ex, ey])
            grids.append(H / max(m.sum(), 1))
        ref = gb == 4
        box = (np.percentile(asum[ref], [5, 95]), np.percentile(adiff[ref], [5, 95]))
        names_r = [str(d["group_name"].iloc[g]) for g in range(int(rid.max()) + 1)]
        out[tag] = dict(b=float(b), se_j=se_j, loo=Bj, reps=reps, grids=grids, box=box, ex=ex, ey=ey, n=[int((gb == kk).sum()) for kk in range(5)],
                        names=names_r, n_pairs=int(len(y)))
    return out


def draw(res, specs):
    style.apply()
    fig = plt.figure(figsize=(COL2, 6.2))
    outer = fig.add_gridspec(2, 1, height_ratios=[1.0, 0.95], hspace=0.38, left=0.16, right=0.985, top=0.95, bottom=0.1)
    top = outer[0].subgridspec(2, 6, width_ratios=[1, 1, 1, 1, 1, 0.07], hspace=0.28, wspace=0.12)
    vmax = max(g.max() for t in res.values() for g in t["grids"])
    for r, (tag, title) in enumerate((("primary", "All primary models"), ("primary_S2", "Accuracy >= 0.30 (S2)"))):
        t = res[tag]
        for c in range(5):
            ax = fig.add_subplot(top[r, c])
            im = ax.imshow(t["grids"][c].T, origin="lower", aspect="auto", cmap="viridis",
                           extent=(t["ex"][0], t["ex"][-1], t["ey"][0], t["ey"][-1]), norm=plt.matplotlib.colors.PowerNorm(0.5, vmin=0, vmax=vmax))
            (x0, x1), (y0, y1) = t["box"]
            ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="white", lw=0.8, ls="--"))
            ax.set_xlim(0.3, 1.7); ax.set_ylim(0, 0.7)
            ax.set_xticks([0.5, 1.0, 1.5]); ax.set_yticks([0, 0.3, 0.6])
            if r == 0:
                ax.set_title(f"gap {BINS[c]} mo.", fontsize=6.5, pad=3)
                ax.tick_params(labelbottom=False)
            else:
                ax.set_xlabel("accuracy sum", fontsize=6)
            if c == 0:
                ax.set_ylabel(f"{title}\nabs. accuracy diff.", fontsize=6)
            else:
                ax.tick_params(labelleft=False)
            ax.text(0.97, 0.95, f"n = {t['n'][c]:,}", transform=ax.transAxes, ha="right", va="top", fontsize=5.2, color="white")
            if r == 0 and c == 0:
                style.panel(ax, "a", x=-0.42, y=1.2)
        if r == 0:
            cax = fig.add_subplot(top[:, 5])
            cb = fig.colorbar(im, cax=cax); cb.set_label("share of the bin's pairs per cell", fontsize=5.8); cb.ax.tick_params(labelsize=5)
    bot = outer[1].subgridspec(1, 4, width_ratios=[1.2, 0.95, 0.95, 0.9], wspace=0.7)
    # (b) specifications
    ax = fig.add_subplot(bot[0, 0])
    nS = len(SPECS)
    ypos = np.arange(nS)[::-1]
    offs = {"primary": 0.27, "primary_S2": 0.09, "expanded": -0.09, "expanded_S2": -0.27}
    for smp in SAMPLES:
        for (key, lab), y0 in zip(SPECS, ypos):
            r_ = specs[(specs["sample"] == smp) & (specs["spec"] == key)].iloc[0]
            filled = smp in ("primary", "expanded")
            ax.errorbar(r_.estimate_pts, y0 + offs[smp], xerr=[[r_.estimate_pts - r_.ci95_low_pts], [r_.ci95_high_pts - r_.estimate_pts]],
                        fmt="o" if filled else "s", ms=2.8, color=style.SAMPLE[smp], mfc=style.SAMPLE[smp] if filled else "white", lw=0.7, capsize=0)
    ax.axvline(0, color=style.INK, lw=0.5)
    SHORT = ["pre-specified (linear)", "accuracy cells", "ref.-group accuracy range", "reference = 6-11 mo.", "overlap weighting", "+ same-uploader", "different-root only"]
    ax.set_yticks(ypos); ax.set_yticklabels(SHORT, fontsize=5.4)
    ax.set_xlim(-5, 5)
    ax.set_xlabel("Same-month coefficient (points;\njackknife 95% CI; axis clipped at +/-5)", fontsize=6)
    ax.text(0.0, -0.29, "overlap weighting: S2 intervals clipped (-8.1, +6.1)", transform=ax.transAxes, fontsize=5, color=style.GREY)
    ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=style.SAMPLE["primary"], ms=3, label="primary"),
                       plt.Line2D([], [], marker="s", mfc="white", ls="", color=style.SAMPLE["primary_S2"], ms=3, label="primary, S2"),
                       plt.Line2D([], [], marker="o", ls="", color=style.SAMPLE["expanded"], ms=3, label="expanded"),
                       plt.Line2D([], [], marker="s", mfc="white", ls="", color=style.SAMPLE["expanded_S2"], ms=3, label="expanded, S2")],
              loc="upper center", bbox_to_anchor=(0.5, -0.36), ncol=2, fontsize=5, columnspacing=0.8, handletextpad=0.2)
    style.panel(ax, "b", x=-0.38, y=1.12)
    # (c) leave-one-root-out
    ax = fig.add_subplot(bot[0, 1])
    for row, tag in enumerate(("primary", "primary_S2")):
        t = res[tag]
        delta = (t["loo"] - t["b"]) * 100
        order = np.argsort(delta)
        v = delta[order]
        ax.plot(np.arange(len(v)) / (len(v) - 1), v, "o", ms=1.6, color=style.SAMPLE[tag], label=f"{tag.replace('_S2', ', S2')} (estimate {t['b']*100:+.2f})")
        big = np.argsort(np.abs(delta))[::-1][0]
        pos = np.where(order == big)[0][0] / (len(v) - 1)
        ax.annotate(t["names"][big].split("/")[-1], (pos, delta[big]), xytext=(0.35, delta[big] * (0.8 if row == 0 else 0.9)),
                    fontsize=5, arrowprops=dict(arrowstyle="-", lw=0.4, color=style.GREY))
    ax.axhline(0, color=style.INK, lw=0.5)
    ax.set_xlabel("roots ordered by the change (rank share)", fontsize=6)
    ax.set_ylabel("Change in coefficient when\nthe root is removed (points)", fontsize=6.2)
    ax.set_title("Leave-one-root-out", loc="left", pad=4, fontsize=6.8)
    ax.legend(loc="upper left", fontsize=5, bbox_to_anchor=(0.0, 0.98))
    style.panel(ax, "c", x=-0.3, y=1.12)
    # (d) bootstrap
    ax = fig.add_subplot(bot[0, 2])
    for row, tag in enumerate(("primary", "primary_S2")):
        t = res[tag]
        reps = t["reps"] * 100
        parts = ax.violinplot(reps, positions=[row], vert=False, widths=0.75, showextrema=False)
        for pc in parts["bodies"]:
            pc.set_facecolor(style.SAMPLE[tag]); pc.set_alpha(0.55); pc.set_edgecolor("none")
        q = np.percentile(reps, [2.5, 50, 97.5])
        ax.plot(q[[0, 2]], [row - 0.38] * 2, color=style.INK, lw=1.0)
        ax.plot([q[1]], [row - 0.38], "|", color=style.INK, ms=5)
        j_lo, j_hi = (t["b"] - 1.96 * t["se_j"]) * 100, (t["b"] + 1.96 * t["se_j"]) * 100
        ax.plot([j_lo, j_hi], [row + 0.38] * 2, color=style.SAME, lw=1.0)
        ax.plot([t["b"] * 100], [row + 0.38], "o", color=style.SAME, ms=2.6)
    ax.axvline(0, color=style.INK, lw=0.5)
    ax.set_yticks([0, 1]); ax.set_yticklabels(["primary", "primary, S2"], fontsize=6)
    ax.set_ylim(1.7, -0.7)
    ax.set_xlabel("Same-month coefficient (points)", fontsize=6)
    ax.set_title("Root bootstrap (999 draws)", loc="left", pad=4, fontsize=6.8)
    ax.text(0.99, 0.02, "black: bootstrap 2.5-50-97.5%\norange: estimate and jackknife 95% CI", transform=ax.transAxes, ha="right", va="bottom", fontsize=4.9)
    style.panel(ax, "d", x=-0.3, y=1.12)
    # (e) joint upload-month and root-release-month model, read from the authoritative table
    ax = fig.add_subplot(bot[0, 3])
    rv = pd.read_csv(data.RES / "exp04_revision2/revision2.csv")
    j = rv[(rv.analysis == "upload month and root release month together") & (rv.population == "primary")].set_index("term")
    terms = [("gap0", "upload gap 0", style.PRE), ("root_gap0", "root-release gap 0", style.EXPL)]
    for k, (t_, lab, col) in enumerate(terms):
        r_ = j.loc[t_]
        ax.errorbar(r_.estimate * 100, 1 - k, xerr=[[(r_.estimate - r_.ci95_low) * 100], [(r_.ci95_high - r_.estimate) * 100]], fmt="o", ms=4, color=col, lw=1.0, capsize=2)
        ax.text(r_.estimate * 100, 1 - k + 0.22, f"{r_.estimate*100:+.2f}\n[{r_.ci95_low*100:+.2f}, {r_.ci95_high*100:+.2f}]", fontsize=4.9, ha="center", va="bottom")
    ax.axvline(0, color=style.INK, lw=0.5); ax.set_yticks([1, 0]); ax.set_yticklabels([t[1] for t in terms], fontsize=5.4); ax.set_ylim(-0.7, 1.8)
    ax.set_xlim(-5, 6); ax.set_ylim(-0.7, 2.0); ax.set_xlabel("joint model, primary\n(points; jackknife 95% CI)", fontsize=5.8)
    ax.set_title("Both timing measures\nentered together", loc="left", pad=4, fontsize=6.4)
    ax.text(0.0, -0.3, "collinear indicators: opposite\nsigns = one signal split in two", transform=ax.transAxes, fontsize=4.8, color=style.GREY, va="top")
    style.panel(ax, "e", x=-0.45, y=1.12)
    return fig


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    (OUTDIR / "data").mkdir(exist_ok=True)
    res = compute()
    specs = pd.read_csv(style.DATA_OUT / "fe5_gap0_specs.csv")
    summ = {t: {"estimate_pts": v["b"] * 100, "se_jackknife_pts": v["se_j"] * 100, "boot_ci_pts": list(np.percentile(v["reps"], [2.5, 97.5]) * 100),
                "loo_min_pts": float(v["loo"].min() * 100), "loo_max_pts": float(v["loo"].max() * 100), "pairs": v["n_pairs"], "bin_pairs": v["n"],
                "ref_box": [list(map(float, v["box"][0])), list(map(float, v["box"][1]))]} for t, v in res.items()}
    (OUTDIR / "data" / "rd_b_summary.json").write_text(json.dumps(summ, indent=2))
    fig = draw(res, specs)
    pdf = OUTDIR / f"{FIG_ID}.pdf"
    fig.savefig(pdf, bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUTDIR / f"{FIG_ID}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    man = {"figure_id": FIG_ID, "script": "analysis/figures/redesign/rd_b_timing.py", "status": "generated; review pending", "seed": SEED, "bootstrap_draws": B,
           "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in
                      (style.DATA_OUT / "fe5_gap0_specs.csv", OUTDIR / "data" / "rd_b_bootstrap_primary.csv", OUTDIR / "data" / "rd_b_bootstrap_primary_S2.csv", OUTDIR / "data" / "rd_b_summary.json")],
           "git_commit": style.git_commit()}
    (OUTDIR / f"{FIG_ID}.manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    return summ


if __name__ == "__main__":
    print(json.dumps(main(), indent=1)[:1500])
