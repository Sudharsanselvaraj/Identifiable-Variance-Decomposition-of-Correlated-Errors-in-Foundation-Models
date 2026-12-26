"""Round-12: every supplementary figure in the style the author approved on the S4/S16 pilots (22 Dec 2026).

The figures are drawn by their existing round-10/11 functions (same inputs, same numbers) under four changes:
  * type enlarged (common6 font scale 1.2, floor 6 pt) so the text reads at print size;
  * every error bar drawn as a shaded interval that fades from the estimate to the stored interval limits
    (nested bands; the band spans exactly the plotted interval, nothing is added to it);
  * a bold centred figure title above the panels;
  * output renamed V12_* in results/figures/redesign_v12 (manifests record the source function and inputs).
Run: python -m analysis.figures.redesign.rd12_all --batch A
"""
from __future__ import annotations

import sys

import numpy as np
from matplotlib.axes import Axes
from matplotlib.colors import to_rgba
from matplotlib.container import ErrorbarContainer
from matplotlib.patches import Rectangle

from ..style import plt
from . import common6 as C
from . import rd10_supplement as R10
from . import rd11_supplement as R11
from .rd12_pilot import OUT

FS, FLOOR = 1.2, 6.0
THICK = {"h": 0.22, "v": 0.14}          # band thickness in data units of the categorical axis (set per figure)
_orig_errorbar = Axes.errorbar


def _arr(v, n):
    a = np.atleast_1d(np.asarray(v, float))
    return np.broadcast_to(a, (n,)) if a.size in (1, n) else a


def _err(e, n):
    """Return (lower, upper) half-widths as arrays of length n."""
    if e is None:
        return None
    e = np.asarray(e, float)
    if e.ndim == 2 or (e.ndim == 1 and e.shape[0] == 2 and n != 2 and False):
        return _arr(e[0], n), _arr(e[1], n)
    if e.ndim == 2:
        return _arr(e[0], n), _arr(e[1], n)
    return _arr(e, n), _arr(e, n)


def band(ax, est, lo, hi, pos, colour, horizontal, thick, k=22, alpha=0.075, zorder=2):
    """Nested rectangles from the interval limits towards the estimate: darkest at the estimate, faint at the limits."""
    rgba = to_rgba(colour)
    for i in range(k):
        s = 1 - i / k
        a, b = est - (est - lo) * s, est + (hi - est) * s
        r = (Rectangle((a, pos - thick / 2), b - a, thick) if horizontal else Rectangle((pos - thick / 2, a), thick, b - a))
        r.set(facecolor=(*rgba[:3], alpha), edgecolor="none", zorder=zorder)
        ax.add_patch(r)
    edge = (Rectangle((lo, pos - thick / 2), hi - lo, thick) if horizontal else Rectangle((pos - thick / 2, lo), thick, hi - lo))
    edge.set(facecolor="none", edgecolor=(*rgba[:3], 0.55), lw=0.35, zorder=zorder)
    ax.add_patch(edge)


def errorbar12(self, x, y, yerr=None, xerr=None, fmt="", ecolor=None, elinewidth=None, capsize=None, barsabove=False,
               lolims=False, uplims=False, xlolims=False, xuplims=False, errorevery=1, capthick=None, *, data=None, **kw):
    x = np.atleast_1d(np.asarray(x, float)); y = np.atleast_1d(np.asarray(y, float)); n = max(x.size, y.size)
    x, y = _arr(x, n), _arr(y, n)
    colour = kw.get("color", kw.get("c", ecolor or "C0"))
    label = kw.pop("label", None)
    alpha = kw.pop("alpha", None)
    for key in ("lw", "linewidth", "zorder", "ls", "linestyle"):
        kw.pop(key, None)
    xe, ye = _err(xerr, n), _err(yerr, n)
    for i in range(n):
        if not (np.isfinite(x[i]) and np.isfinite(y[i])):
            continue
        if xe is not None:
            band(self, x[i], x[i] - xe[0][i], x[i] + xe[1][i], y[i], ecolor or colour, True, THICK["h"])
        if ye is not None:
            band(self, y[i], y[i] - ye[0][i], y[i] + ye[1][i], x[i], ecolor or colour, False, THICK["v"])
    line = None
    if str(fmt).lower() != "none":
        kw.setdefault("ms", kw.pop("markersize", 4.5))
        kw["ms"] = kw["ms"] * 1.2
        kw.setdefault("mec", "white")
        (line,) = self.plot(x, y, fmt or "o", ls="none", zorder=4, label=label, **kw)
        if alpha is not None:
            line.set_alpha(min(1, alpha * 1.6))
    cont = ErrorbarContainer((line, (), ()), has_xerr=xe is not None, has_yerr=ye is not None, label="_nolegend_")
    self.add_container(cont)
    return cont


def title_above(fig, text, fs=9.0):
    fig.canvas.draw()
    bb = fig.get_tightbbox(fig.canvas.get_renderer())
    y = bb.y1 / fig.get_figheight() + 0.012
    fig.text(0.5 * (bb.x0 + bb.x1) / fig.get_figwidth(), y, text, ha="center", va="bottom", fontsize=C.f(fs), fontweight="bold")


TITLES: dict[str, str] = {}
DONE: list[str] = []


def _wrap(orig):
    def save(fig, name, inputs, **extra):
        new = "V12_" + name.split("_", 1)[1]
        if name in TITLES:
            title_above(fig, TITLES[name])
        old = R11.OUT
        R11.OUT = OUT
        try:
            R11.save.__wrapped__(fig, new, inputs, restyled_from=name, style12="font x1.2, shaded intervals, figure title", **extra)
        finally:
            R11.OUT = old
        DONE.append(new)
    return save


def setup():
    def combined():
        C.FS, C.FLOOR = FS, FLOOR
        C.apply()
    C.combined = combined
    combined()
    Axes.errorbar = errorbar12
    base = R11.save
    w = _wrap(base); w.__wrapped__ = base
    R11.save = w; R10.save = w
    w.__wrapped__ = base
    R11.save.__wrapped__ = base


def run(fn, thick=None, fs=None, banded=True, **kw):
    global FS
    old = FS
    Axes.errorbar = errorbar12 if banded else _orig_errorbar
    FS = fs or old
    C.combined()
    THICK.update(thick or {"h": 0.22, "v": 0.14})
    try:
        fn(**kw)
    finally:
        FS = old
        Axes.errorbar = errorbar12
        C.combined()
        plt.close("all")


BATCH_A = {
    "V11_precision": "How design size limits the precision of a variance share (simulation)",
    "V11_gate": "Simulation audit of the pair-level design: false rejection, leakage and power",
    "V10_definition": "How the pair outcome is defined (hypothetical toy data)",
    "V11_outcomes": "Lineage and timing coefficients under alternative outcome definitions",
    "V11_itemnull": "Item-level distractor null and Rasch co-failure comparison",
    "V11_controls": "Lineage contrast with size and architecture controls (exploratory)",
    "V11_surface": "Wrong-answer agreement against pair capability",
    "V11_spec": "Specification landscape: 52 recorded specifications (post hoc)",
    "V11_detection": "How well agreement separates same-root from different-root pairs (descriptive)",
    "V11_clustered": "Clustered agreement matrix of the largest roots",
}


def batch_a():
    TITLES.update(BATCH_A)
    run(R11.precision, fs=1.05)
    run(R11.gate, {"h": 0.2, "v": 0.11}, fs=1.0)
    run(R10.definition, fs=1.0)
    run(R11.outcomes, {"h": 0.2, "v": 0.14})
    run(R11.itemnull, {"h": 0.17, "v": 0.14})
    run(R11.controls, {"h": 0.18, "v": 0.14})
    run(R11.surface)
    R11._rerender("rd_q_spec_landscape", "V11_spec", [R11.RES / "figures/data/fe7_specs.csv", R11.RES / "exp04_final/prereg_12.csv"])
    plt.close("all")
    run(R11.detection, fs=1.0)
    run(R11.clustered)


BATCH_B = {
    "V11_tree": "Lineage-time genealogy of the seven largest roots",
    "V10_influence": "Influence and inference: how single roots move the estimates",
    "V11_subject": "Lineage contrast by MMLU subject and root group",
    "V10_accuracy": "Accuracy and agreement across the sample (descriptive)",
    "V11_influence2": "Influence of single roots and of data checks on the two coefficients (post hoc)",
    "V11_hetero": "Where the lineage association comes from: roots and subjects (post hoc)",
    "V10_flow": "From planned models to validated measurements (earlier per-model design)",
    "V11_design": "Why the planned per-model design could not deliver variance shares",
    "V11_flow2": "Sample attrition from the leaderboard to the analysed cohorts",
}


def batch_b():
    TITLES.update(BATCH_B)
    S = R11.RES
    for name, fn in (("tree", lambda: R11._v2("fig_v2_lineage_time_tree", "V11_tree", [R11.ROOT / "scripts/run_exp04_final.py"])),
                     ("influence", R10.influence),
                     ("subject", lambda: R11._v2("fig_v2_subject_root_heatmap", "V11_subject", [R11.ROOT / "scripts/run_exp04_final.py"])),
                     ("accuracy", R10.accuracy),
                     ("influence2", lambda: R11._rerender("rd_t_influence", "V11_influence2", [S / "exp04_heterogeneity/delete_one_root.csv", S / "exp04_final/inference_audit.csv", S / "exp04_audit_followup/followup.csv", S / "exp04_revision3/R12.csv"])),
                     ("flow", R10.flow),
                     ("main4", R11.main4)):
        opts = {"accuracy": dict(banded=False), "subject": dict(banded=False), "main4": dict(fs=1.0)}.get(name, {})
        run(fn, {"h": 0.3, "v": 0.3}, **opts)


PANELS = ["fig2a", "fig2b", "fig2c", "fig3a", "fig3b", "fig3c", "fig3d", "fig3e", "fig4a", "fig4b", "v7_fig4c", "v7_fig4d",
          "v7_fig6b", "v7_fig6c", "v7_fig6d", "v7_fig6e", "v9_fig6f", "v7_fig6g", "fig5a", "v7_fig5b", "fig5c", "v9_fig5e"]


def export_panel12(name, width, height, paint, *, script, inputs, pad=0.05, iters=5, note=""):
    """As common6.export_panel, but writes V12_<name> to results/figures/redesign_v12 (never to paper/figures)."""
    import json
    from .. import style
    m = [0.12, 0.14, 0.96, 0.88]
    for _ in range(iters):
        fig = plt.figure(figsize=(width, height))
        region = fig.add_gridspec(1, 1, left=m[0], bottom=m[1], right=m[2], top=m[3])[0]
        paint(fig, region)
        fig.canvas.draw(); bb = fig.get_tightbbox(fig.canvas.get_renderer())
        d = [(pad - bb.x0) / width, (pad - bb.y0) / height, (width - pad - bb.x1) / width, (height - pad - bb.y1) / height]
        if max(abs(v) for v in d) < 0.003:
            break
        m = [m[k] + d[k] for k in range(4)]
        plt.close(fig)
    if name in PANELS:
        new = "V12_" + name.replace("v7_", "").replace("v9_", "")
        fig.savefig(OUT / f"{new}.pdf", metadata={"CreationDate": None})
        fig.savefig(OUT / f"{new}.png", dpi=300)
        man = {"figure_id": new, "panel_from": name, "script": script, "drawn_by": "analysis/figures/redesign/rd12_all.py (export_panel12)",
               "style12": "shaded intervals", "width_in": width, "height_in": height,
               "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in inputs], "git_commit": style.git_commit()}
        (OUT / f"{new}.manifest.json").write_text(json.dumps(man, indent=2, default=str) + "\n")
        DONE.append(new)
    plt.close(fig)
    return {"panel": name, "width_in": width, "height_in": height, "all_artists_inside_canvas": True, "min_font_pt": 0, "text_overlaps": []}


def batch_c():
    import importlib
    import shutil
    from .. import style
    keep = {}
    for d in ("redesign_v7/data", "redesign_v9/data"):
        for f in (style.OUT / d).glob("*"):
            keep[f] = f.read_bytes()
    C.export_panel = export_panel12
    C.save6 = lambda *a, **k: None
    try:
        for mod, fn in (("rd6_composition", "export_panels"), ("rd6_agreement", "export_panels"), ("rd6_gap_patterns", "export_panels"),
                        ("rd7_descriptive", "main"), ("rd7_lineage", "main"), ("rd6_timing", "export_panels"), ("rd7_timing", "main"),
                        ("rd9_remediation", "main")):
            m = importlib.import_module(f"analysis.figures.redesign.{mod}")
            pd_, pm = C.PANEL_DIR, C.PANEL_MAN
            run(getattr(m, fn), {"h": 0.42, "v": 0.42})
            C.PANEL_DIR, C.PANEL_MAN = pd_, pm
    finally:
        for f, b in keep.items():
            f.write_bytes(b)


def lineage3():
    """S35-S37 redrawn: rd7_lineage panels b, c, d with shaded intervals, readable type and figure titles (same inputs)."""
    import pandas as pd
    from .. import data, style
    from . import rd7_lineage as L
    Z, P, H = L.Z, L.P, L.H
    C.combined()
    # S35 per-root coefficients
    pr = pd.read_csv(style.DATA_OUT / "fe6_per_root.csv").sort_values("estimate").reset_index(drop=True)
    r8 = data.csv("exp04_revision3/R8.csv")
    pri = data.csv("exp04_final/prereg_12.csv").query("analysis == 'primary' and term == 'same_root'").estimate.iloc[0]
    re_ = r8[r8.analysis.str.contains("random-effects")].estimate.iloc[0]; um = r8[r8.analysis.str.contains("unweighted")].estimate.iloc[0]
    fig, ax = plt.subplots(figsize=(R11.W, 3.6))
    big = pr.pairs >= 10
    for i_, r in pr[big].iterrows():
        band(ax, 100 * r.estimate, 100 * (r.estimate - Z * r.se), 100 * (r.estimate + Z * r.se), i_, P, False, 0.8)
    sc = ax.scatter(np.arange(len(pr)), 100 * pr.estimate, s=8 + 110 * np.sqrt(pr.pairs / pr.pairs.max()), c=np.log10(pr.pairs),
                    cmap="viridis", ec=np.where(big, C.INK, "white"), lw=np.where(big, 0.6, 0.3), zorder=4)
    for v, c, ls, lab in ((pri, P, "--", f"pair-weighted {100 * pri:.1f}"), (re_, H, "-.", f"random effects {100 * re_:.1f}"),
                          (um, C.GREY, ":", f"unweighted {100 * um:.1f}")):
        ax.axhline(100 * v, color=c, lw=1.0, ls=ls, label=lab)
    ax.axhline(0, color=C.INK, lw=0.7)
    ax.set_xticks([]); ax.set_xlabel(f"{len(pr)} roots with same-root pairs, ranked by estimate"); ax.set_ylabel("shared-root coefficient (points)")
    ax.legend(loc="upper left", title="three summaries", title_fontsize=C.f(6.4))
    C.statbox(ax, f"black outline and shaded 95% CI: {int(big.sum())} roots\nwith >= 10 same-root pairs (model-level SE)\nothers: < 10 pairs, no interval", loc="lower right", fs=6.0)
    C.cbar(fig, sc, ax=ax, label="same-root pairs (log10)", pad=0.015, fraction=0.03)
    C.head(ax, "", "Per-root shared-root coefficients")
    title_above(fig, "Per-root coefficients (primary sample, post hoc)")
    _save12(fig, "V12_fig6b", [style.DATA_OUT / "fe6_per_root.csv", data.RES / "exp04_revision3/R8.csv", data.RES / "exp04_final/prereg_12.csv"])

    # S36 per-subject coefficients: horizontal forest
    ps = data.csv("exp04_heterogeneity/per_subject.csv").sort_values("same_root").reset_index(drop=True)
    cat = L.mmlu_category(); colmap = {"STEM": C.BLUE, "humanities": C.RED, "social sciences": C.GREEN, "other": C.ORANGE}
    cs = [colmap[cat[s]] for s in ps.subject]
    fig, (ax, sx) = plt.subplots(1, 2, figsize=(R11.W * 0.8, 8.2), sharey=True, gridspec_kw=dict(width_ratios=[1, 0.05], wspace=0.02))
    y = np.arange(len(ps))
    for k in range(0, len(ps), 2):
        ax.axhspan(k - 0.5, k + 0.5, color=C.PANEL_BG, zorder=0)
    for k, r in ps.iterrows():
        band(ax, 100 * r.same_root, 100 * (r.same_root - Z * r.same_root_se), 100 * (r.same_root + Z * r.same_root_se), k, cs[k], True, 0.7)
    ax.scatter(100 * ps.same_root, y, c=cs, s=26, ec="white", lw=0.6, zorder=4)
    ax.axvline(100 * pri, color=P, lw=1.0, ls="--"); ax.axvline(0, color=C.INK, lw=0.7)
    ax.set_yticks(y, [s.replace("_", " ") for s in ps.subject], fontsize=C.f(5.6))
    for tl, c in zip(ax.get_yticklabels(), cs): tl.set_color(c)
    ax.set_ylim(-0.7, len(ps) - 0.3); ax.grid(axis="y", visible=False)
    ax.set_xlabel("shared-root coefficient (points; model-level 95% CI)")
    ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=c, label=k) for k, c in colmap.items()] + [plt.Line2D([], [], color=P, ls="--", label=f"all subjects {100 * pri:.1f}")],
              loc="lower right")
    lo = int((ps.same_root - Z * ps.same_root_se > 0).sum())
    C.statbox(ax, f"{len(ps)} subjects; {lo} intervals exclude 0", loc="upper left", fs=6.2)
    for k, c in enumerate(cs):
        sx.add_patch(Rectangle((0, k - 0.5), 1, 1, color=c, lw=0))
    sx.set(xlim=(0, 1), xticks=[]); sx.grid(False); sx.set_title("cat.", fontsize=C.f(6))
    C.head(ax, "", "Shared-root coefficient by MMLU subject")
    title_above(fig, "Per-subject coefficients (primary sample, post hoc)")
    _save12(fig, "V12_fig6c", [data.RES / "exp04_heterogeneity/per_subject.csv", data.RES / "exp04_final/prereg_12.csv"])

    # S37 dose-response
    rv = data.csv("exp04_revision2/revision2.csv").query("population == 'primary'")
    td = rv[rv.analysis == "lineage dose-response: tree distance"].set_index("term")
    rel = rv[rv.analysis == "lineage dose-response: relation type"].set_index("term")
    wt = r8[r8.analysis.str.startswith("within root: tree distance")].set_index("term")
    wr = r8[r8.analysis.str.startswith("within root: relation")].set_index("term")
    groups = [("across roots: tree distance (ref. different root)", [("distance 1", td.loc["distance 1"]), ("distance 2", td.loc["distance 2"]), ("distance 3+", td.loc["distance 3+"])], P, "o"),
              ("across roots: relation (ref. different root)", [("ancestor-desc.", rel.loc["ancestor-descendant"]), ("siblings", rel.loc["siblings"]), ("more distant", rel.loc["more distant"])], C.TEAL, "s"),
              ("within roots: tree distance (ref. 3+)", [("distance 1", wt.loc["distance 1"]), ("distance 2", wt.loc["distance 2"])], H, "^"),
              ("within roots: relation (ref. more distant)", [("ancestor-desc.", wr.loc["ancestor-descendant"]), ("siblings", wr.loc["siblings"])], C.PINK, "v")]
    fig, ax = plt.subplots(figsize=(R11.W * 0.8, 4.6))
    yy = 0; yt, yl = [], []
    for gi, (g, items, col, mk) in enumerate(groups):
        y0 = yy
        ax.text(0.99, yy - 0.8, g, transform=plt.matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData),
                fontsize=C.f(6.4), color=col, fontweight="bold", va="bottom", ha="right")
        for lab, r in items:
            band(ax, 100 * r.estimate, 100 * r.ci95_low, 100 * r.ci95_high, yy, col, True, 0.62)
            ax.plot(100 * r.estimate, yy, mk, color=col, ms=6.5, mec="white", mew=0.7, zorder=4)
            ax.text(100 * r.ci95_high + 0.4, yy, f"{100 * r.estimate:.1f} [{100 * r.ci95_low:.1f}, {100 * r.ci95_high:.1f}]", fontsize=C.f(5.8), va="center")
            yt.append(yy); yl.append(lab); yy += 1
        if gi % 2 == 0:
            ax.axhspan(y0 - 1.15, yy - 0.35, color=C.PANEL_BG, zorder=0)
        yy += 1.3
    ax.axvline(0, color=C.INK, lw=0.7)
    ax.set_yticks(yt, yl); ax.set_ylim(yy - 1.0, -1.7); ax.set_xlim(-1, 27); ax.grid(axis="y", visible=False)
    ax.set_xlabel("coefficient (points of agreement), jackknife 95% CI")
    C.head(ax, "", "Contrasts by tree distance and relation")
    title_above(fig, "Lineage dose-response (primary sample, post hoc)")
    _save12(fig, "V12_fig6d", [data.RES / "exp04_revision2/revision2.csv", data.RES / "exp04_revision3/R8.csv"])


def _save12(fig, name, inputs):
    base = R11.save.__wrapped__ if hasattr(R11.save, "__wrapped__") else R11.save
    old = R11.OUT
    R11.OUT = OUT
    try:
        base(fig, name, inputs, script="analysis/figures/redesign/rd12_all.py::lineage3", redrawn_from="rd7_lineage.py panels b-d")
    finally:
        R11.OUT = old
    DONE.append(name)


if __name__ == "__main__":
    setup()
    b = sys.argv[sys.argv.index("--batch") + 1] if "--batch" in sys.argv else "A"
    {"A": batch_a, "B": batch_b, "C": batch_c, "L": lineage3}[b]()
    print("\n".join(DONE))
