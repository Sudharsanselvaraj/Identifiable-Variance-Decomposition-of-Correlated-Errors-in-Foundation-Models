"""Round-12 pilot: two supplementary figures fully redesigned (not restyled) in the page-32+ reference style, at the author's
request (22 Dec 2026), to agree the look before the rest of the supplement is redrawn.

  V12_forest <- results/exp04_final/prereg_12.csv                 (Fig. S4, twelve analyses fixed before any pair outcome)
  V12_dose   <- results/exp04_revision2/revision2.csv, results/exp04_revision3/R8.csv,
                results/figures/redesign_v3/data/rd_e_per_root.csv (Fig. S16, lineage-distance dose-response; post hoc)

Every plotted number is read from these files. The interval shading draws the normal density implied by each stored SE,
so its 95% band is the stored interval; nothing else is computed except raw-mean masks (< 10 pairs), as before.
Run: python -m analysis.figures.redesign.rd12_pilot
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.colors import LogNorm, Normalize
from matplotlib.lines import Line2D
from scipy.stats import norm

from ..style import plt
from . import common6 as C
from .rd11_supplement import RES, ROOT, W, save as _save11, OUT as _OUT11

OUT = _OUT11.parent / "redesign_v12"
OUT.mkdir(parents=True, exist_ok=True)


def save(fig, name, inputs, **extra):
    import analysis.figures.redesign.rd11_supplement as R
    old = R.OUT; R.OUT = OUT
    try:
        _save11(fig, name, inputs, script="analysis/figures/redesign/rd12_pilot.py", **extra)
    finally:
        R.OUT = old


def gradient_ci(ax, est, se, y, colour, h=0.56, lo=None, hi=None, z=1.959964):
    """Horizontal interval drawn as the normal density implied by the SE, clipped at the 95% bounds."""
    lo = est - z * se if lo is None else lo; hi = est + z * se if hi is None else hi
    x = np.linspace(lo, hi, 160); a = norm.pdf((x - est) / se); a = 0.12 + 0.78 * a / a.max()
    rgba = np.zeros((1, len(x), 4)); rgba[..., :3] = plt.matplotlib.colors.to_rgb(colour); rgba[..., 3] = a
    ax.imshow(rgba, extent=(lo, hi, y - h / 2, y + h / 2), aspect="auto", interpolation="bilinear", zorder=2)
    ax.plot([lo, hi], [y - h / 2] * 2, color=colour, lw=0.4, alpha=0.6, zorder=2)
    ax.plot([lo, hi], [y + h / 2] * 2, color=colour, lw=0.4, alpha=0.6, zorder=2)


# ------------------------------------------------------------------ S4
SPEC = {"": "baseline", "strict": "strict root", "S1position": "+ S1 option covariate", "S2acc0.3": "S2: accuracy ≥ 0.30",
        "S1position_S2acc0.3": "S1 + S2", "strict_S1position_S2acc0.3": "strict + S1 + S2"}
MARK = {"": "D", "strict": "o", "S1position": "s", "S2acc0.3": "^", "S1position_S2acc0.3": "v", "strict_S1position_S2acc0.3": "P"}


def forest():
    p = RES / "exp04_final/prereg_12.csv"
    pre = pd.read_csv(p)
    order = list(dict.fromkeys(pre.analysis))
    sr = pre[pre.term == "same_root"].set_index("analysis").loc[order]
    g0 = pre[pre.term == "gap0"].set_index("analysis").loc[order]
    n = len(order); yy = np.arange(n)[::-1].astype(float); yy[:6] += 0.8          # gap between the two samples
    spec = [s.partition("_")[2] for s in order]; samp = [s.partition("_")[0] for s in order]
    SC = {"primary": C.RED, "expanded": C.BLUE}

    fig = plt.figure(figsize=(W, 6.3))
    fig.suptitle("Twelve analyses fixed before any pair outcome", fontsize=C.f(9), fontweight="bold", y=0.995)
    G = fig.add_gridspec(2, 5, width_ratios=[0.34, 0.34, 3.0, 3.0, 0.13], height_ratios=[1.0, 0.82],
                         wspace=0.08, hspace=0.42, left=0.20, right=0.93, top=0.90, bottom=0.07)
    tm, tp = fig.add_subplot(G[0, 0]), fig.add_subplot(G[0, 1])
    a, b, cax = fig.add_subplot(G[0, 2]), fig.add_subplot(G[0, 3]), fig.add_subplot(G[0, 4])

    # annotation tracks: models and pairs per analysis (reported counts)
    for ax, col, cm, lab, fmt in ((tm, "models", "Greens", "models", "{:.0f}"), (tp, "pairs", "Purples", "pairs (k)", "{:.0f}")):
        v = sr[col].to_numpy(float) / (1 if col == "models" else 1000)
        norm_ = Normalize(0, v.max() * 1.15)
        for y, val in zip(yy, v):
            c = plt.get_cmap(cm)(norm_(val))
            ax.add_patch(plt.Rectangle((0, y - 0.45), 1, 0.9, fc=c, ec="white", lw=0.8))
            ax.text(0.5, y, fmt.format(val), ha="center", va="center", fontsize=C.f(5.4),
                    color="white" if C.luminance(c) < 0.5 else C.INK)
        ax.set(xlim=(0, 1), ylim=(yy[-1] - 0.7, yy[0] + 0.9), xticks=[]); ax.grid(False)
        ax.set_title(lab, fontsize=C.f(5.8), fontweight="bold", rotation=90, va="bottom", pad=3)
        for s in ax.spines.values(): s.set_visible(False)
        ax.tick_params(left=False)
    tm.set_yticks(yy, [f"{SPEC[s]}" for s in spec], fontsize=C.f(6.4))
    tp.set_yticks([])
    for y0, lab, c in ((yy[0] + 0.62, "PRIMARY", C.RED), (yy[6] + 0.62, "EXPANDED", C.BLUE)):
        tm.text(-2.9, y0, lab, fontsize=C.f(6.4), fontweight="bold", color=c, va="center", ha="left", clip_on=False)

    # (a) shared root, (b) same month: gradient intervals; (b) markers coloured by p
    pn = LogNorm(1e-3, 1); pcm = plt.get_cmap("viridis")
    for ax, d, letter, title, xl in ((a, sr, "a", "Shared root", (0.095, 0.155)), (b, g0, "b", "Same upload month", (-0.032, 0.026))):
        for lo_, hi_ in ((yy[5] - 0.5, yy[0] + 0.5), (yy[11] - 0.5, yy[6] + 0.5)):
            ax.axhspan(lo_, hi_, color=C.PANEL_BG, zorder=0)
        for k, s in enumerate(order):
            r = d.loc[s]; c = SC[samp[k]]
            gradient_ci(ax, r.estimate, r.se, yy[k], c, lo=r.ci_low, hi=r.ci_high)
            fc = c if letter == "a" else pcm(pn(max(r.p, 1e-3)))
            ax.plot(r.estimate, yy[k], MARK[spec[k]], ms=6.2 if spec[k] == "" else 5.2, mfc=fc, mec="white" if letter == "a" else C.INK,
                    mew=0.7, zorder=4)
        for k0, c in ((0, C.RED), (6, C.BLUE)):
            ax.plot([d.iloc[k0].estimate] * 2, [yy[k0 + 5] - 0.5, yy[k0] + 0.5], ls="--", lw=0.8, color=c, zorder=3)
        if letter == "b":
            ax.axvline(0, color=C.INK, lw=0.9, zorder=3)
        ax.set(xlim=xl, ylim=(yy[-1] - 0.7, yy[0] + 0.9), yticks=[])
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("coefficient (agreement probability; 95% CI)", fontsize=C.f(6.6))
        C.head(ax, letter, title, fs=8)
    cb = C.cbar(fig, plt.cm.ScalarMappable(pn, pcm), cax=cax, label="p, same-month coefficient (log scale)")
    C.statbox(a, "dashed: baseline estimate\nshading: normal density of\nthe stored SE, cut at 95% CI", loc="upper left", fs=5.4)

    # (c) the two coefficients against each other
    c_ = fig.add_subplot(G[1, 2:4])
    c_.axhline(0, color=C.INK, lw=0.9)
    for k, s in enumerate(order):
        x, y = sr.loc[s], g0.loc[s]; col = SC[samp[k]]
        c_.errorbar(x.estimate, y.estimate, xerr=[[x.estimate - x.ci_low], [x.ci_high - x.estimate]],
                    yerr=[[y.estimate - y.ci_low], [y.ci_high - y.estimate]], fmt="none", ecolor=col, alpha=0.45, lw=0.9, capsize=1.6, zorder=2)
        c_.plot(x.estimate, y.estimate, MARK[spec[k]], ms=7 if spec[k] == "" else 6, mfc=col, mec="white", mew=0.8, zorder=4)
    c_.set(xlabel="shared-root coefficient", ylabel="same-month coefficient")
    C.head(c_, "c", "Both coefficients in each analysis", fs=8)
    h = [Line2D([], [], marker=MARK[k], ls="", color=C.GREY, mec="white", ms=6, label=v) for k, v in SPEC.items()]
    h += [Line2D([], [], marker="o", ls="", color=SC[s], ms=6, label=f"{s} sample") for s in SC]
    c_.legend(handles=h, loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=C.f(6.0), title="analysis", title_fontsize=C.f(6.2))
    save(fig, "V12_forest", [p])


# ------------------------------------------------------------------ S16
DIST = {"distance 1": "#B2182B", "distance 2": "#EF8A62", "distance 3+": "#FDDBC7", "ancestor-descendant": "#5E3C99", "siblings": "#B2ABD2"}
MINN = 10


def dose():
    f2, f8 = RES / "exp04_revision2/revision2.csv", RES / "exp04_revision3/R8.csv"
    fp = ROOT / "results/figures/redesign_v3/data/rd_e_per_root.csv"
    r2, r8 = pd.read_csv(f2), pd.read_csv(f8)
    pr = pd.read_csv(fp); pr = pr[(pr.n1 + pr.n2 + pr.n3) > 0].copy(); pr["tot"] = pr.n1 + pr.n2 + pr.n3
    short = lambda r: r.split("/")[-1]

    fig = plt.figure(figsize=(W, 8.4))
    fig.suptitle("Closer relatives agree more: lineage-distance dose-response (primary sample, post hoc)",
                 fontsize=C.f(9), fontweight="bold", y=0.997)
    G = fig.add_gridspec(3, 1, height_ratios=[0.78, 1.25, 0.95], hspace=0.42, left=0.15, right=0.95, top=0.94, bottom=0.05)

    # (a) contrasts: pooled vs different-root pairs | within roots
    S = G[0].subgridspec(1, 2, wspace=0.06)
    items = [("distance 1", "tree distance"), ("distance 2", "tree distance"), ("distance 3+", "tree distance"),
             ("ancestor-descendant", "relation"), ("siblings", "relation")]
    for c, (ttl, src) in enumerate((("vs different-root pairs (pooled)", r2), ("within roots (root fixed effects)", r8))):
        ax = fig.add_subplot(S[c])
        ax.axhspan(2.5, 4.6, color=C.PANEL_BG, zorder=0)
        for k, (lab, key) in enumerate(items):
            pop = (src["population"] == "primary") if "population" in src else (src["sample"] == "primary")
            rows = src[src.analysis.str.contains(key) & (src.term == lab) & pop]
            if not len(rows):
                ax.text(0.4, k, "reference class", fontsize=C.f(6), color=C.GREY, va="center", style="italic")
                continue
            r = rows.iloc[0]; se = r.se_jackknife if "se_jackknife" in r else r.se
            gradient_ci(ax, 100 * r.estimate, 100 * se, k, DIST[lab], h=0.6, lo=100 * r.ci95_low, hi=100 * r.ci95_high)
            ax.plot(100 * r.estimate, k, "o", ms=6, mfc=DIST[lab], mec=C.INK, mew=0.7, zorder=4)
            ax.text(100 * r.ci95_high + 0.5, k, f"{100 * r.estimate:.1f} [{100 * r.ci95_low:.1f}, {100 * r.ci95_high:.1f}]",
                    fontsize=C.f(5.8), va="center", zorder=5)
        ax.axvline(0, color=C.INK, lw=0.9)
        ax.set(ylim=(4.6, -0.6), xlim=(-1, 30) if c == 0 else (-1, 12))
        ax.set_yticks(range(5)); ax.set_yticklabels([i[0] for i in items] if c == 0 else [], fontsize=C.f(6.6))
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("contrast (points of agreement; jackknife 95% CI)", fontsize=C.f(6.4))
        C.head(ax, "a" if c == 0 else "", ttl, fs=7.4)
        if c == 0:
            ax.text(-0.42, 1.0, "tree distance", transform=ax.transAxes, fontsize=C.f(6), color=C.GREY, rotation=90, va="top")
            ax.text(-0.42, 0.33, "relation", transform=ax.transAxes, fontsize=C.f(6), color=C.GREY, rotation=90, va="top")

    # (b) heatmap of raw mean agreement with a pairs track; (c) slopegraph of the same raw means
    S = G[1].subgridspec(1, 5, width_ratios=[1.35, 0.42, 0.06, 0.30, 1.50], wspace=0.08)
    hb, tr, cx, sl = (fig.add_subplot(S[i]) for i in (0, 1, 2, 4))
    elig = pr[(pr[["n1", "n2", "n3"]] >= MINN).any(axis=1)].sort_values("tot", ascending=False).head(14).reset_index(drop=True)
    M = elig[["mean1", "mean2", "mean3"]].to_numpy(float); N = elig[["n1", "n2", "n3"]].to_numpy(float)
    Mm = np.where(N >= MINN, M, np.nan)
    lab = [[(f"{Mm[i, j]:.2f}\nn={int(N[i, j])}" if np.isfinite(Mm[i, j]) else f"n={int(N[i, j])}") for j in range(3)] for i in range(len(elig))]
    im = C.heat(hb, Mm, cmap="magma_r", vmin=0.45, vmax=0.95, labels=lab, fs=5.0)
    hb.set_xticks(range(3), ["d = 1", "d = 2", "d = 3+"], fontsize=C.f(6.4)); hb.xaxis.tick_top()
    hb.set_yticks(range(len(elig)), [short(r)[:22] for r in elig.root], fontsize=C.f(6.0))
    C.head(hb, "b", None); hb.set_title(f"Raw mean agreement within roots\n(grey: < {MINN} pairs, masked)", fontsize=C.f(7.2), fontweight="bold", pad=16)
    tr.barh(range(len(elig)), elig.tot, color=C.GREY, height=0.72)
    for i, t in enumerate(elig.tot):
        tr.text(t * 1.08, i, f"{int(t)}", va="center", fontsize=C.f(5.2))
    tr.set(ylim=hb.get_ylim(), xscale="log", yticks=[]); tr.set_xlim(5, 4000); tr.grid(axis="y", visible=False)
    tr.set_xlabel("pairs (log)", fontsize=C.f(6)); tr.tick_params(labelsize=C.f(5.4))
    C.cbar(fig, im, cax=cx, label="raw mean agreement")
    for i, r in elig.iterrows():
        xs = [j for j in range(3) if N[i, j] >= MINN]
        if len(xs) < 2:
            continue
        col = C.CAT[i % len(C.CAT)]
        sl.plot(xs, [M[i, j] for j in xs], "-", color=col, lw=0.6 + 0.45 * np.log10(r.tot), alpha=0.85)
        sl.scatter(xs, [M[i, j] for j in xs], s=[4 + 3 * np.sqrt(N[i, j]) for j in xs], color=col, ec="white", lw=0.6, zorder=3)
        sl.text(xs[-1] + 0.06, M[i, xs[-1]], short(r.root)[:18], fontsize=C.f(5.0), va="center", color=col)
    sl.set(xlim=(-0.25, 2.95), xticks=range(3))
    sl.set_xticklabels(["d = 1", "d = 2", "d = 3+"])
    sl.grid(axis="x", visible=False)
    C.head(sl, "c", f"Same raw means, per root\n(classes with ≥ {MINN} pairs; marker area ~ pairs)", fs=7.2)

    # (d) composition
    ax = fig.add_subplot(G[2])
    top = pr.sort_values("tot", ascending=False).head(14).reset_index(drop=True); left = np.zeros(len(top))
    for col, labd, c in (("n1", "distance 1", DIST["distance 1"]), ("n2", "distance 2", DIST["distance 2"]), ("n3", "distance 3+", "#C9C9C9")):
        v = 100 * top[col] / top.tot
        ax.barh(range(len(top)), v, left=left, color=c, label=labd, height=0.74, ec="white", lw=0.5)
        left += v.to_numpy()
    for i, r in top.iterrows():
        ax.text(101, i, f"{int(r.tot):,} pairs", fontsize=C.f(5.6), va="center")
    ax.set_yticks(range(len(top)), [short(r)[:24] for r in top.root], fontsize=C.f(5.8)); ax.invert_yaxis()
    ax.set_xlim(0, 113); ax.set_xlabel("share of the root's same-root pairs (%)", fontsize=C.f(6.6)); ax.grid(axis="y", visible=False)
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.45, 1.0), fontsize=C.f(6), frameon=False)
    C.head(ax, "d", None)
    ax.text(0.45, 1.13, "Pairs by tree distance in the 14 roots with most same-root pairs", transform=ax.transAxes, ha="center",
            fontsize=C.f(7.4), fontweight="bold")
    save(fig, "V12_dose", [f2, f8, fp], note="post hoc, exploratory", n_roots_matrix=int(len(elig)), min_pairs_per_class=MINN)


def main():
    C.combined()
    forest()
    dose()


if __name__ == "__main__":
    main()
