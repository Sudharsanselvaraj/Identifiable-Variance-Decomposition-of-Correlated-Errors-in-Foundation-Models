"""Round-13: new designs (not restyles) for the supplementary figures the author marked as not good (22 Dec 2026).

  V13_gate      S2  simulation audit as a criterion scorecard (results/pair_gate_audit/*.csv)
  V13_outcomes  S5  outcome definitions as an estimate-tile matrix (results/exp04_final/outcome_audit.csv)
  V13_itemnull  S6  item-level nulls as vertical interval columns (results/exp04_item_null/item_null.csv)
  V13_controls  S7  size/architecture controls as before-after arrows (results/exp04_final/exploratory_E1_E2.csv)

Every plotted or printed number is read from these files; intervals are the stored ones (S7: estimate +/- 1.96 SE, as before).
Run: python -m analysis.figures.redesign.rd13_redesign
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import FancyArrowPatch, Patch, Rectangle

from ..style import plt
from . import common6 as C
from . import rd11_supplement as R11
from .rd12_all import band, title_above
from .rd12_pilot import OUT

RES, W, Z = R11.RES, R11.W, R11.Z
DONE = []


def save(fig, name, inputs, **extra):
    old = R11.OUT
    R11.OUT = OUT
    try:
        R11.save(fig, name, inputs, script="analysis/figures/redesign/rd13_redesign.py", **extra)
    finally:
        R11.OUT = old
    DONE.append(name)


# ------------------------------------------------------------------ S2
def gate():
    files = [("primary_cap15", "Primary\ncap 15"), ("primary_cap40", "Primary\ncap 40\n(chosen)"),
             ("primary_cap1000", "Primary\nuncapped"), ("expanded_cap40", "Expanded\ncap 40")]
    paths = [RES / f"pair_gate_audit/{k}.csv" for k, _ in files]
    aud = {k: pd.read_csv(p, keep_default_na=False) for (k, _), p in zip(files, paths)}

    def row(a, truth, terms):
        r = a[(a.truth == truth) & a.term.isin(terms)]
        return r.loc[r.rate.idxmax()]
    rows = []                                   # (group, label, truth, terms, kind)
    for t, lab in (("same_root", "root coefficient"), ("gap0", "0-month coefficient"), ("gap1_2", "1–2-month coefficient")):
        rows.append(("Null: false rejection ≤ 10%", lab, "null", [t], "max"))
    for lam in ("0.03", "0.05", "0.1"):
        rows.append(("Leakage ≤ 10%", f"root coef. under release effect λ={float(lam):.2f}", f"era_{lam}", ["same_root"], "max"))
    for lam in ("0.03", "0.05", "0.1"):
        rows.append(("Leakage ≤ 10%", f"month coefs.* under lineage effect λ={float(lam):.2f}", f"lineage_{lam}", ["gap0", "gap1_2"], "max"))
    for lam in ("0.03", "0.05"):
        rows.append(("Power ≥ 80% at λ=0.05", f"root coef., lineage effect λ={float(lam):.2f}" + (" (not a criterion)" if lam == "0.03" else ""), f"lineage_{lam}", ["same_root"], "min"))
    for lam in ("0.03", "0.05"):
        rows.append(("Power ≥ 80% at λ=0.05", f"0-month coef., release effect λ={float(lam):.2f}" + (" (not a criterion)" if lam == "0.03" else ""), f"era_{lam}", ["gap0"], "min"))
    # 23 Dec 2026 (review fix): the plan sets the power criterion at λ=0.05 only; λ=0.03 power rows are shown for
    # information, in gray, without failure frames.
    crit = ["not a criterion" not in r[1] for r in rows]
    M = np.zeros((len(rows), len(files))); txt = [[""] * len(files) for _ in rows]
    for i, (g, lab, truth, terms, kind) in enumerate(rows):
        for j, (f, _) in enumerate(files):
            r = row(aud[f], truth, terms)
            M[i, j] = (10 - 100 * r.rate) if kind == "max" else (100 * r.rate - 80)        # margin to the criterion (points)
            txt[i][j] = f"{100 * r.rate:.1f}%\n[{100 * r.ci_low:.1f}–{100 * r.ci_high:.1f}]"
    fig, ax = plt.subplots(figsize=(W, 6.2))
    cmap = LinearSegmentedColormap.from_list("pf", ["#B2182B", "#F4A582", "#F7F7F7", "#92C5DE", "#2166AC"])
    norm = TwoSlopeNorm(0, -6, 20)
    im = ax.imshow(np.clip(M, -6, 20), cmap=cmap, norm=norm, aspect="auto")
    for i in range(len(rows)):
        if not crit[i]:
            for j in range(len(files)):
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fc="#E6E6E6", ec="none", zorder=2))
    for i in range(len(rows)):
        for j in range(len(files)):
            fail = M[i, j] < 0 and crit[i]
            ax.text(j, i, txt[i][j], ha="center", va="center", fontsize=C.f(6.4), color="white" if fail and M[i, j] < -3 else C.INK,
                    fontweight="bold" if fail else None, linespacing=1.15)
            if fail:
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, ec="#67001F", lw=2.0, zorder=5))
    ax.set_xticks(range(len(files)), [l for _, l in files], fontsize=C.f(6.8)); ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)), [r[1] for r in rows], fontsize=C.f(6.6))
    ax.set_xticks(np.arange(len(files) + 1) - 0.5, minor=True); ax.set_yticks(np.arange(len(rows) + 1) - 0.5, minor=True)
    ax.grid(False); ax.grid(which="minor", color="white", lw=1.5, ls="-"); ax.tick_params(which="minor", length=0)
    ax.add_patch(Rectangle((0.5, -0.5), 1, len(rows), fill=False, ec=C.INK, lw=2.2, zorder=6))
    groups = list(dict.fromkeys(r[0] for r in rows))
    for g in groups:
        idx = [i for i, r in enumerate(rows) if r[0] == g]
        if idx[0]:
            ax.axhline(idx[0] - 0.5, color=C.INK, lw=1.4)
        ax.text(-0.5, np.mean(idx), g, transform=plt.matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData),
                rotation=90, ha="right", va="center", fontsize=C.f(7), fontweight="bold", color=C.INK)
    ax.yaxis.set_tick_params(pad=4)
    cb = C.cbar(fig, im, ax=ax, label="margin to the criterion (percentage points)\nred: fails, blue: passes", fraction=0.04, pad=0.02)
    fig.text(0.5, 0.0, "Cell: rejection rate over 500 replicates [Wilson 95% CI]; dark frame: fails the criterion; gray rows: not a criterion; black column: design used;\ncolors clipped at −6 and +20 points.  * the larger of the 0-month and 1–2-month rates.",
             ha="center", va="top", fontsize=C.f(6.2), color=C.GREY)
    title_above(fig, "Simulation audit of the pair-level design: every criterion, every design")
    save(fig, "V13_gate", paths, note="500 replicates per scenario; Wilson 95% intervals; leakage into the month coefficient shows the larger of the 0- and 1-2-month rates")


# ------------------------------------------------------------------ S5
def outcomes():
    p = RES / "exp04_final/outcome_audit.csv"
    o = pd.read_csv(p)
    variants = [("primary outcome, OLS (pre-registered)", "Pre-specified\n(OLS)"), ("WLS, weight = jointly-wrong items", "WLS, weight =\njointly wrong items"),
                ("agreement minus position-based chance (exploratory)", "Minus option-\nposition chance"),
                ("phi of error indicators (secondary)", "Phi of error\nindicators")]
    cols = [("same_root", "primary"), ("same_root", "expanded"), ("gap0", "primary"), ("gap0", "expanded")]
    fig, axes = plt.subplots(1, 2, figsize=(W, 3.9), gridspec_kw=dict(wspace=0.12))
    for ax, term, title, cm, lim in ((axes[0], "same_root", "Shared root", "Reds", (0, 0.2)), (axes[1], "gap0", "Same upload month", "RdBu_r", (-0.03, 0.03))):
        sub = [(t, pop) for t, pop in cols if t == term]
        M = np.array([[o[(o.population == pop) & (o.term == term) & (o.variant == v)].estimate.iloc[0] for _, pop in sub] for v, _ in variants])
        norm = TwoSlopeNorm(0, lim[0], lim[1]) if term == "gap0" else plt.Normalize(*lim)
        im = ax.imshow(M, cmap=cm, norm=norm, aspect="auto")
        for i, (v, _) in enumerate(variants):
            for j, (_, pop) in enumerate(sub):
                r = o[(o.population == pop) & (o.term == term) & (o.variant == v)].iloc[0]
                excl = r.ci_low > 0 or r.ci_high < 0
                rgba = im.cmap(im.norm(r.estimate))
                ax.text(j, i - 0.12, f"{r.estimate:+.3f}", ha="center", va="center", fontsize=C.f(8.2), fontweight="bold" if excl else None,
                        color="white" if C.luminance(rgba) < 0.5 else C.INK)
                ax.text(j, i + 0.22, f"[{r.ci_low:+.3f}, {r.ci_high:+.3f}]", ha="center", va="center", fontsize=C.f(6.0),
                        color="white" if C.luminance(rgba) < 0.5 else C.INK)
        ax.set_xticks(range(2), ["Primary\n(590 models)", "Expanded\n(928 models)"]); ax.xaxis.tick_top()
        ax.set_xticks(np.arange(3) - 0.5, minor=True); ax.set_yticks(np.arange(len(variants) + 1) - 0.5, minor=True)
        ax.grid(False); ax.grid(which="minor", color="white", lw=2, ls="-"); ax.tick_params(which="minor", length=0)
        ax.axhline(2.5, color=C.INK, lw=1.6, ls="--")
        ax.set_yticks(range(len(variants)), [l for _, l in variants] if term == "same_root" else [])
        ax.set_title(title, fontsize=C.f(8.4), fontweight="bold", pad=30)
        cb = C.cbar(fig, im, ax=ax, label="coefficient", orientation="horizontal", fraction=0.05, pad=0.04)
        cb.set_ticks(np.linspace(lim[0], lim[1], 5))
    title_above(fig, "Lineage and timing coefficients under four outcome definitions")
    fig.text(0.5, -0.02, "Each tile: estimate (bold when its 95% CI excludes 0) and 95% CI. Below the dashed line: phi, a correlation, on another scale.",
             ha="center", fontsize=C.f(6.2), color=C.GREY)
    save(fig, "V13_outcomes", [p])


# ------------------------------------------------------------------ S6
def itemnull():
    p = RES / "exp04_item_null/item_null.csv"
    n = pd.read_csv(p)
    outs = [("pre-registered: same-wrong agreement", "Pre-specified"),
            ("N1a: minus item distractor null (all models)", "N1a"),
            ("N1b: minus item distractor null (roots weighted equally)", "N1b"),
            ("N2: excess co-failure over Rasch null (per item)", "N2")]
    pops = [("primary", "Primary (590 models)", C.RED, "o"), ("primary_S2", "Primary, acc ≥ 0.30 (343)", C.ORANGE, "s"),
            ("expanded", "Expanded (928 models)", C.BLUE, "^")]
    fig = plt.figure(figsize=(W, 5.6))
    G = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], width_ratios=[1, 1], hspace=0.55, wspace=0.22)
    for gi, (term, title, letter) in enumerate((("same_root", "Shared-root coefficient", "a"), ("gap0", "Same-month coefficient", "b"))):
        ax = fig.add_subplot(G[0, gi])
        for k in range(len(outs)):
            if k % 2 == 0:
                ax.axvspan(k - 0.5, k + 0.5, color=C.PANEL_BG, zorder=0)
            for j, (pc, plab, c, mk) in enumerate(pops):
                r = n[(n.population == pc) & (n.outcome == outs[k][0]) & (n.term == term)].iloc[0]
                x = k + (j - 1) * 0.26
                # 23 Dec 2026 (review fix): delete-one-root jackknife 95% CI (estimate +/- 1.96 se_jackknife), as in the
                # item-null table; the model-level ci_low/ci_high drawn before made Primary S2 same-month look significant.
                lo, hi = r.estimate - 1.96 * r.se_jackknife, r.estimate + 1.96 * r.se_jackknife
                band(ax, 100 * r.estimate, 100 * lo, 100 * hi, x, c, False, 0.2)
                ax.plot(x, 100 * r.estimate, mk, ms=6, mfc=c, mec="white", mew=0.7, zorder=4, label=plab if k == 0 else None)
        ax.axhline(0, color=C.INK, lw=0.9)
        ax.set_xticks(range(len(outs)), [l for _, l in outs], fontsize=C.f(7)); ax.set_xlim(-0.5, len(outs) - 0.5)
        ax.set_ylabel("coefficient (points, jackknife 95% CI)"); ax.grid(axis="x", visible=False)
        C.head(ax, letter, title, fs=8)
    # (c) outcome level: what the nulls remove
    ax = fig.add_subplot(G[1, :])
    x = np.arange(3)
    for j, (pc, plab, c, mk) in enumerate(pops):
        m = [n[(n.population == pc) & (n.outcome == o) & (n.term == "same_root")].outcome_mean.iloc[0] for o, _ in outs[:3]]
        bars = ax.bar(x + (j - 1) * 0.26, m, width=0.24, color=c, ec=C.INK, lw=0.5, alpha=0.9)
        for b, v in zip(bars, m):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{abs(v):.3f}" if abs(v) < 5e-4 else f"{v:.3f}", ha="center", va="bottom", fontsize=C.f(5.8))
    ax.set_xticks(x, ["Pre-specified agreement", "N1a: minus distractor null\n(all-model background)", "N1b: minus distractor null\n(roots weighted equally)"])
    ax.set(ylabel="mean outcome over pairs", ylim=(0, 0.68), xlim=(-0.5, 3.4)); ax.grid(axis="x", visible=False)
    ax.text(2.3, 0.34, "N2 (co-failure over Rasch null)\nis per item, another scale;\nnot shown", fontsize=C.f(6), color=C.GREY, style="italic", va="center")
    C.head(ax, "c", "Mean outcome over pairs, before and after subtracting the nulls", fs=8)
    h, l = fig.axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 0.995))
    fig.text(0.5, 0.925, "N1a / N1b: agreement minus the item distractor null (all-model background / roots weighted equally);  N2: co-failure over the Rasch null", ha="center", fontsize=C.f(6.0), color=C.GREY)
    title_above(fig, "Item-level distractor nulls and Rasch co-failure")
    save(fig, "V13_itemnull", [p])


# ------------------------------------------------------------------ S7
def controls():
    p = RES / "exp04_final/exploratory_E1_E2.csv"
    e = pd.read_csv(p).set_index("population")
    pops = list(R11.SAMPLES)

    def parse(s):
        est, se = s.replace("(", "").replace(")", "").split(); return float(est), float(se)
    fig = plt.figure(figsize=(W, 4.3))
    G = fig.add_gridspec(1, 3, width_ratios=[1.7, 1.15, 0.75], wspace=0.08)
    y = np.arange(len(pops))[::-1].astype(float)
    axes = []
    for gi, (a_col, b_col, title, letter, xl, col) in enumerate((
            ("same_root (model-cl)", "same_root +size/arch", "Shared root: before → after\nadding size and architecture", "a", (0.08, 0.152), C.RED),
            (None, "gap0 +size/arch", "Same month\n(+ size and architecture)", "b", (-0.045, 0.035), C.BLUE))):
        ax = fig.add_subplot(G[gi], sharey=axes[0] if axes else None); axes.append(ax)
        for i in range(len(pops)):
            if i % 2 == 0:
                ax.axhspan(y[i] - 0.5, y[i] + 0.5, color=C.PANEL_BG, zorder=0)
        for i, q in enumerate(pops):
            b, sb = parse(e.loc[q, b_col])
            if a_col is None:
                band(ax, b, b - Z * sb, b + Z * sb, y[i], col, True, 0.36)
                ax.plot(b, y[i], "o", ms=6, mfc=col, mec="white", mew=0.8, zorder=6)
                continue
            a, sa = parse(e.loc[q, a_col])
            band(ax, a, a - Z * sa, a + Z * sa, y[i] + 0.17, C.GREY, True, 0.22)
            band(ax, b, b - Z * sb, b + Z * sb, y[i] - 0.17, col, True, 0.22)
            ax.add_patch(FancyArrowPatch((a, y[i] + 0.17), (b, y[i] - 0.17), arrowstyle="-|>", mutation_scale=9, color=C.INK, lw=1.0, zorder=5))
            ax.plot(a, y[i] + 0.17, "o", ms=6, mfc="white", mec=C.INK, mew=0.9, zorder=6)
            ax.plot(b, y[i] - 0.17, "o", ms=6, mfc=col, mec="white", mew=0.8, zorder=6)
        if gi:
            ax.axvline(0, color=C.INK, lw=0.9)
        ax.set(xlim=xl, xlabel="coefficient (95% CI)")
        ax.grid(axis="y", visible=False)
        C.head(ax, letter, title, fs=7.6)
    axes[0].set_yticks(y, [R11.SAMPLES[q] for q in pops]); plt.setp(axes[1].get_yticklabels(), visible=False)
    ax = fig.add_subplot(G[2], sharey=axes[0])
    for i, q in enumerate(pops):
        v, s = parse(e.loc[q, "same_arch"])
        band(ax, v, v - Z * s, v + Z * s, y[i], C.PURPLE, True, 0.36)
        ax.plot(v, y[i], "s", ms=6, mfc=C.PURPLE, mec="white", zorder=5)
        ax.text(0.042, y[i] + 0.3, f"{int(e.loc[q, 'models'])} models", fontsize=C.f(5.8), color=C.GREY, ha="right")
    ax.axvline(0, color=C.INK, lw=0.9); ax.set(xlim=(-0.004, 0.043), xlabel="coefficient (95% CI)"); ax.grid(axis="y", visible=False)
    plt.setp(ax.get_yticklabels(), visible=False)
    C.head(ax, "c", "Same architecture", fs=7.6)
    h = [plt.Line2D([], [], marker="o", ls="", mfc="white", mec=C.INK, ms=6, label="pre-specified terms + S1"),
         plt.Line2D([], [], marker="o", ls="", color=C.RED, mec="white", ms=6, label="+ size and architecture (shared root)"),
         plt.Line2D([], [], marker="o", ls="", color=C.BLUE, mec="white", ms=6, label="same month (+ size and architecture)")]
    fig.legend(handles=h, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.03))
    title_above(fig, "Lineage contrast with size and architecture controls (exploratory)")
    save(fig, "V13_controls", [p])


def main():
    C.FS, C.FLOOR = 1.15, 6.0
    C.apply()
    gate(); outcomes(); itemnull(); controls()
    print("\n".join(DONE))


if __name__ == "__main__":
    main()
