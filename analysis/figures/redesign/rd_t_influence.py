"""Pilot-style redesign of Fig. 10: influence of single roots and substantive checks on the shared-root coefficient (post hoc).

(a) every one of the 351 delete-one-root estimates of the shared-root coefficient, sorted, against the full-sample estimate and its
    jackknife interval; the most influential roots are named (delete_one_root.csv);
(b) leave-k-roots-out: estimate and jackknife 95% interval after removing the k roots with most same-root pairs (fe2_leave_k.csv), both samples;
(c, d) leave-one-root-out shared-root vs same-month estimates, and the sorted same-month estimates;
(e) substantive checks, primary and expanded (followup.csv) and MMLU-Redux item-set checks (R12.csv), jackknife 95% intervals.
Sensitivity to single roots is not a confidence interval. All values are read from result files.
Run: python -m analysis.figures.redesign.rd_t_influence
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import data, style
from ..style import plt
from .common5 import save5

FIG_ID = "RD_T_influence"


def short(r): return r.split("/")[-1]


def draw():
    style.apply()
    d = data.csv("exp04_heterogeneity/delete_one_root.csv"); inf = data.csv("exp04_final/inference_audit.csv")
    full = inf[(inf.population == "primary") & (inf.term == "same_root") & inf.inference.str.contains("jackknife")].iloc[0]
    fullg = inf[(inf.population == "primary") & (inf.term == "gap0") & inf.inference.str.contains("jackknife")].iloc[0]
    lk = pd.read_csv(style.DATA_OUT / "fe2_leave_k.csv"); fu = data.csv("exp04_audit_followup/followup.csv"); r12 = data.csv("exp04_revision3/R12.csv")
    fig = plt.figure(figsize=(5.9, 7.2))
    G = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.0, 1.35], hspace=0.5, wspace=0.34, left=0.1, right=0.975, top=0.955, bottom=0.06)
    # (a)
    ax = fig.add_subplot(G[0, 0]); s = d.sort_values("same_root").reset_index(drop=True); x = np.arange(len(s))
    ax.axhline(100 * full.estimate, color=style.PRE, lw=0.8)
    ax.plot(x, 100 * s.same_root, ".", ms=2.2, color=style.SAME)
    dev = (s.same_root - full.estimate).abs().sort_values(ascending=False).head(4).index
    for k, i in enumerate(dev): ax.annotate(short(s.root[i])[:20], (i, 100 * s.same_root[i]), xytext=(i - (150 if s.same_root[i] > full.estimate else -40), 100 * s.same_root[i] + (0.0 if s.same_root[i] > full.estimate else 0.45) - 0.12 * k), fontsize=4.4, arrowprops=dict(arrowstyle="-", lw=0.4))
    ax.set_xlabel("351 roots, sorted by the estimate without that root", fontsize=4.8); ax.set_ylabel("shared-root coefficient (points)", fontsize=5)
    ax.set_ylim(12.9, 14.7); ax.text(0.02, 0.96, f"full sample {100 * full.estimate:.1f} (line); jackknife 95% CI {100 * full.ci_low:.1f} to {100 * full.ci_high:.1f}\nis wider than this axis; range without one root {100 * s.same_root.min():.2f} to {100 * s.same_root.max():.2f}", transform=ax.transAxes, fontsize=4.4, va="top")
    ax.set_title("Delete-one-root estimates", loc="left", fontsize=5.6, pad=3); style.panel(ax, "a", x=-0.2, y=1.07)
    # (b)
    ax = fig.add_subplot(G[0, 1])
    for pop, col, dx in (("primary", style.PRE, -0.06), ("expanded", style.EXPL, 0.06)):
        t = lk[lk.population == pop]; k = t.k.to_numpy() + dx; e = 100 * t.estimate.to_numpy(); se = 100 * t.se.to_numpy()
        ax.errorbar(k, e, yerr=1.96 * se, fmt="o-", color=col, ms=3, lw=0.8, capsize=1.5, elinewidth=0.8, label=pop)
    ax.set_xlabel("k roots with most same-root pairs removed", fontsize=4.8); ax.set_ylabel("shared-root coefficient (points)", fontsize=5); ax.legend(fontsize=4.8, frameon=False, loc="upper left"); ax.set_ylim(5, 26)
    names = lk[lk.population == "primary"].dropped.fillna("")
    order_ = [short(x) for x in names.iloc[5].split(";")]
    ax.text(0.02, 0.02, "removed in order: " + ", ".join(order_), transform=ax.transAxes, fontsize=3.9, va="bottom", wrap=True)
    ax.set_title("Removing the largest roots", loc="left", fontsize=5.6, pad=3); style.panel(ax, "b", x=-0.2, y=1.07)
    # (c)
    sub = G[1, :].subgridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.34)
    ax = fig.add_subplot(sub[0]); ax.scatter(100 * d.same_root, 100 * d.gap0, s=4, color=style.POST, alpha=0.6, lw=0)
    ax.plot(100 * full.estimate, 100 * fullg.estimate, "o", mfc="white", mec=style.INK, ms=5, label="full sample")
    far = ((d.same_root - full.estimate).abs() * 100 + (d.gap0 - fullg.estimate).abs() * 100).sort_values(ascending=False).head(4).index
    for i in far: ax.annotate(short(d.root[i])[:16], (100 * d.same_root[i], 100 * d.gap0[i]), xytext=(4, 4), textcoords="offset points", fontsize=4.2)
    ax.set_xlabel("shared-root coefficient without the root (points)", fontsize=4.8); ax.set_ylabel("same-month coefficient (points)", fontsize=4.8); ax.legend(fontsize=4.6, frameon=False)
    ax.set_title("Delete-one-root: both coefficients", loc="left", fontsize=5.6, pad=3); style.panel(ax, "c", x=-0.2, y=1.07)
    # (d)
    ax = fig.add_subplot(sub[1]); sg = d.sort_values("gap0").reset_index(drop=True)
    ax.axhline(100 * fullg.estimate, color=style.PRE, lw=0.8); ax.plot(np.arange(len(sg)), 100 * sg.gap0, ".", ms=2.2, color=style.POST)
    ax.set_ylim(0.25, 0.56)
    ax.set_xlabel("351 roots, sorted", fontsize=4.8); ax.set_ylabel("same-month coefficient (points)", fontsize=4.8)
    ax.text(0.02, 0.96, f"full sample {100 * fullg.estimate:.2f} (line); jackknife 95% CI [{100 * fullg.ci_low:.1f}, {100 * fullg.ci_high:.1f}]\nis wider than this axis", transform=ax.transAxes, fontsize=4.4, va="top")
    ax.set_title("Same-month coefficient without one root", loc="left", fontsize=5.6, pad=3); style.panel(ax, "d", x=-0.2, y=1.07)
    ax = fig.add_subplot(G[2, :]); ax.set_xlim(9.5, 21)
    rows = []
    f = fu[fu.term == "same_root"]
    lab = {"pre-specified model": "pre-specified model", "without the two largest roots": "without the two largest roots", "controlling for same uploader": "controlling for same uploader", "excluding same-root pairs by one uploader": "excluding same-root pairs by one uploader"}
    for samp in ("primary", "expanded"):
        for _, r in f[f["sample"] == samp].iterrows(): rows.append((samp, lab.get(r.check, r.check), r.estimate, r.ci_lo, r.ci_hi, style.PRE if "pre-specified" in r.check else style.SAME))
    rr = r12[(r12["sample"] == "primary") & (r12.term == "same_root") & r12.inference.eq("jackknife")]
    for _, r in rr.iterrows(): rows.append(("primary, item sets", r.analysis, r.estimate, r.ci95_low, r.ci95_high, style.POST))
    ys = []; y = 0; prev = None
    for g, l, e, lo, hi, col in rows:
        if prev is not None and g != prev: y += 0.7
        ax.plot([100 * lo, 100 * hi], [y, y], color=col, lw=2.2, solid_capstyle="butt"); ax.plot(100 * e, y, "o", mfc="white", mec=col, ms=3.8, mew=1)
        ax.text(100 * hi + 0.4, y, f"{100 * e:.1f} [{100 * lo:.1f}, {100 * hi:.1f}]", fontsize=4.2, va="center"); ys.append((y, (f"{g}: " if l.startswith("pre-specified model") else "") + (l if len(l) < 58 else l[:56] + ".."))); prev = g; y += 1
    ax.set_yticks([a for a, _ in ys]); ax.set_yticklabels([b for _, b in ys], fontsize=4.3); ax.set_ylim(y, -1)
    ax.axvline(100 * full.estimate, color=style.PRE, lw=0.5, ls=":"); ax.set_xlabel("shared-root coefficient (points), jackknife 95% intervals", fontsize=5)
    ax.set_title("Substantive checks (blue: pre-specified model; orange: audit checks; purple: MMLU-Redux item sets)", loc="left", fontsize=5.4, pad=3); style.panel(ax, "e", x=-0.4, y=1.04)
    return fig, len(rows)


def main():
    fig, nrows = draw()
    save5(fig, FIG_ID, "analysis/figures/redesign/rd_t_influence.py", [data.RES / "exp04_heterogeneity/delete_one_root.csv", data.RES / "exp04_final/inference_audit.csv", style.DATA_OUT / "fe2_leave_k.csv", data.RES / "exp04_audit_followup/followup.csv", data.RES / "exp04_revision3/R12.csv"], note="post hoc sensitivity checks", n_check_rows=nrows)


if __name__ == "__main__":
    main()
