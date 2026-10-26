"""FE8: influence of single roots and of data checks on the shared-root coefficient (primary sample).

(a) leave-one-root-out estimates for all 351 roots (results/exp04_heterogeneity/delete_one_root.csv);
(b) the estimate under substantive checks, every row read from a result file: full sample, omit the two roots
with most same-root pairs (FE2), uploader control and exclusion of same-uploader pairs
(results/exp04_audit_followup/followup.csv), MMLU-Redux variants (R12). Nothing is typed in.
Run: python -m analysis.figures.fe8_influence
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data, style
from .style import COL2, plt

FIG_ID = "FE8_influence"


def checks():
    inf = data.csv("exp04_final/inference_audit.csv")
    full = inf[(inf.population == "primary") & (inf.term == "same_root") & (inf.inference == "delete-one-root jackknife")].iloc[0]
    rows = [("Full primary sample", full.estimate, full.ci_low, full.ci_high, "pre-specified model, jackknife CI")]
    lk = pd.read_csv(style.DATA_OUT / "fe2_leave_k.csv")
    r = lk[(lk.population == "primary") & (lk.k == 2)].iloc[0]
    rows.append(("Omit the two roots with most same-root pairs", r.estimate, r.estimate - 1.96 * r.se, r.estimate + 1.96 * r.se, "FE2, jackknife over remaining roots"))
    f = data.csv("exp04_audit_followup/followup.csv")
    f = f[f["sample"] == "primary"]
    u = f[(f.check == "controlling for same uploader") & (f.term == "same_root")].iloc[0]
    rows.append(("Control for same uploader", u.estimate, u.ci_lo, u.ci_hi, "audit follow-up"))
    e = f[(f.check == "excluding same-root pairs by one uploader") & (f.term == "same_root")].iloc[0]
    rows.append(("Exclude same-root pairs by one uploader", e.estimate, e.ci_lo, e.ci_hi, "audit follow-up"))
    r12 = data.csv("exp04_revision3/R12.csv")
    r12 = r12[(r12["sample"] == "primary") & (r12.term == "same_root")].set_index("analysis")
    for an, lab in (("items flagged as erroneous in MMLU-Redux removed", "MMLU-Redux: flagged items removed (all others kept)"),
                    ("MMLU-Redux items annotated ok only", "MMLU-Redux: items annotated correct only (5,329)"),
                    ("MMLU-Redux items only (5,700)", "MMLU-Redux: all re-annotated items (5,700)")):
        x = r12.loc[an]
        rows.append((lab, x.estimate, x.ci95_low, x.ci95_high, "R12"))
    return pd.DataFrame(rows, columns=["check", "estimate", "lo", "hi", "source"])


def draw(loo, ck, full):
    style.apply()
    fig = plt.figure(figsize=(COL2, 2.7))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.15], wspace=1.1, left=0.07, right=0.985, top=0.9, bottom=0.17)
    ax = fig.add_subplot(gs[0])
    v = np.sort(loo.same_root.to_numpy()) * 100
    ax.plot(np.arange(len(v)), v, "o", ms=1.6, color=style.PRE)
    ax.axhspan(full.ci_low * 100, full.ci_high * 100, color=style.LIGHT, zorder=0)
    ax.axhline(full.estimate * 100, color=style.GREY, lw=0.6, ls=":")
    lo_i, hi_i = loo.same_root.idxmin(), loo.same_root.idxmax()
    ax.annotate(f"omit {loo.root[lo_i].split('/')[-1]}: {loo.same_root[lo_i]*100:.2f}", (0, v[0]), xytext=(20, v[0] - 0.9), fontsize=5.5, arrowprops=dict(arrowstyle="-", lw=0.4))
    ax.annotate(f"omit {loo.root[hi_i].split('/')[-1]}: {loo.same_root[hi_i]*100:.2f}", (len(v) - 1, v[-1]), xytext=(150, v[-1] - 0.5), fontsize=5.5, arrowprops=dict(arrowstyle="-", lw=0.4))
    ax.set_xlabel("351 roots, ordered by the estimate without them")
    ax.set_ylabel("Shared-root coefficient (points)")
    ax.set_title("Leave-one-root-out", loc="left", pad=6)
    ax.text(0.98, 0.97, "shaded: primary jackknife 95% CI", transform=ax.transAxes, ha="right", va="top", fontsize=5.5)
    style.panel(ax, "a", x=-0.2)
    ax = fig.add_subplot(gs[1])
    n = len(ck)
    for k, r in ck.iterrows():
        y = n - 1 - k
        ax.errorbar(r.estimate * 100, y, xerr=[[(r.estimate - r.lo) * 100], [(r.hi - r.estimate) * 100]], fmt="o", ms=3.6, color=style.PRE if k == 0 else style.EXPL, lw=0.9, capsize=1.8)
        ax.text(r.hi * 100 + 0.4, y, f"{r.estimate*100:.1f}", fontsize=5.6, va="center")
    ax.set_yticks(range(n)); ax.set_yticklabels(ck.check[::-1], fontsize=5.6)
    ax.axvline(full.estimate * 100, color=style.GREY, lw=0.6, ls=":")
    ax.set_xlabel("Shared-root coefficient (points, 95% CI)")
    ax.set_title("Checks (all post hoc except the first row)", loc="left", pad=6)
    style.panel(ax, "b", x=-1.05)
    return fig


def main():
    loo = data.csv("exp04_heterogeneity/delete_one_root.csv")
    ck = checks()
    ck.to_csv(style.DATA_OUT / "fe8_checks.csv", index=False)
    inf = data.csv("exp04_final/inference_audit.csv")
    full = inf[(inf.population == "primary") & (inf.term == "same_root") & (inf.inference == "delete-one-root jackknife")].iloc[0]
    fig = draw(loo, ck, full)
    style.save(fig, FIG_ID, inputs=[data.RES / "exp04_heterogeneity/delete_one_root.csv", data.RES / "exp04_final/inference_audit.csv",
                                    data.RES / "exp04_audit_followup/followup.csv", data.RES / "exp04_revision3/R12.csv", style.DATA_OUT / "fe2_leave_k.csv"],
               script="analysis/figures/fe8_influence.py", method="assembly of recorded estimates; FE2 leave-two-roots-out")
    return ck


if __name__ == "__main__":
    print(main())
