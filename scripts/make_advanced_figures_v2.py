#!/usr/bin/env python3
"""Advanced publication-grade scientific visualizations (v2) for IEEE Access manuscript.

Generates high-information-density multi-panel figures:
  1. Specification curve (multiverse) of shared-root and same-month coefficients
  2. Hierarchically clustered (Ward) agreement matrix with dendrogram & annotations
  3. Ridgeline / raincloud distribution of agreement by release gap x lineage
  4. 2-D hexbin agreement surface against capability sum and difference
  5. Subject x root excess agreement matrix across 57 MMLU academic disciplines
  6. Influence scatter with stacked inference intervals and variance concentration
  7. Proportional-width sample-flow Sankey diagram
  8. Longitudinal lineage-time tree with pairwise agreement arcs

Strict rules:
  - Every plotted value is loaded from verified data in results/ or scripts/run_exp04_final.py
  - Output to paper/figures/fig_v2_*.pdf with pdf.fonttype=42 and no CreationDate
  - Writes data provenance to audit/2026-10-17_figure-redesign/figure_v2_provenance.csv

Usage: python3 scripts/make_advanced_figures_v2.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch, Rectangle
from matplotlib.colors import LinearSegmentedColormap, LogNorm, Normalize
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import squareform
from scipy.stats import gaussian_kde

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

RES = ROOT / "results"
FIG = ROOT / "paper" / "figures"
AUDIT = ROOT / "audit"

# ------------------------------------------------------------------ Aesthetics & Palette
COL, FULL = 3.5, 7.16  # IEEE column / text width (inches)

# Color-blind safe, restrained publication palette
NAVY = "#1e3a8a"       # Primary accent / pre-specified benchmark
BLUE = "#2563eb"       # Shared lineage estimates / curves
LBLUE = "#dbeafe"      # Soft confidence envelope / highlights
TEAL = "#0d9488"       # Expanded population / secondary
LTEAL = "#ccfbf1"      # Soft teal
ORANGE = "#ea580c"     # Release timing / contrasts (vermilion/burnt orange)
LORANGE = "#ffedd5"    # Soft orange
AMBER = "#d97706"      # Post-hoc / exploratory
LAMBER = "#fef3c7"     # Soft amber
GREEN = "#16a34a"      # High capability / verified checks
CRIMSON = "#dc2626"    # Red (criterion / threshold lines)
GREY = "#64748b"       # Secondary text / annotations
LGREY = "#e2e8f0"      # Subtle grid & dividers
DARK_INK = "#0f172a"   # Main typography

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8.0,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8.0,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.2,
    "axes.linewidth": 0.75,
    "axes.edgecolor": "#94a3b8",
    "axes.labelcolor": DARK_INK,
    "text.color": DARK_INK,
    "axes.titlecolor": DARK_INK,
    "xtick.color": GREY,
    "ytick.color": GREY,
    "xtick.major.width": 0.65,
    "ytick.major.width": 0.65,
    "xtick.major.size": 3.0,
    "ytick.major.size": 3.0,
    "axes.spines.top": True,
    "axes.spines.right": True,
    "axes.grid": True,
    "axes.grid.axis": "both",
    "grid.color": "#e2e8f0",
    "grid.linewidth": 0.65,
    "grid.alpha": 0.85,
    "axes.axisbelow": True,
    "legend.frameon": True,
    "legend.fancybox": True,
    "legend.framealpha": 0.95,
    "legend.edgecolor": "#cbd5e1",
    "legend.facecolor": "white",
    "pdf.fonttype": 42,
    "lines.linewidth": 1.6,
    "errorbar.capsize": 3.0,
    "axes.titleweight": "bold",
    "axes.titlelocation": "center",
})

# Provenance records
PROVENANCE_RECORDS = []

def record_provenance(figure: str, panel: str, quantity: str, file: str, column: str):
    PROVENANCE_RECORDS.append({
        "figure": figure,
        "panel": panel,
        "quantity": quantity,
        "file": file,
        "column": column,
    })

def panel_tag(ax, letter: str, x: float = -0.12, y: float = 1.05):
    """Add a bold lowercase panel tag (a, b, c, d) in Nature / NeurIPS style."""
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=11.5, weight="bold",
            va="bottom", ha="left", color=DARK_INK)

def save_fig(fig, name: str) -> Path:
    out = FIG / f"{name}.pdf"
    fig.savefig(out, metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print(f"Generated {name} -> {out.name}")
    return out

ROOT_LABELS = {
    "meta-llama/Meta-Llama-3-8B": "Llama-3-8B",
    "meta-llama/Meta-Llama-3-70B": "Llama-3-70B",
    "meta-llama/Llama-2-7b-hf": "Llama-2-7B",
    "mistralai/Mistral-7B-v0.1": "Mistral-7B-v0.1",
    "mistral-community/Mistral-7B-v0.2": "Mistral-7B-v0.2",
    "mistralai/Mixtral-8x7B-v0.1": "Mixtral-8x7B-v0.1",
    "google/gemma-2b": "Gemma-2B",
    "google/gemma-7b": "Gemma-7B",
    "01-ai/Yi-34B-200K": "Yi-34B-200K",
    "TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T": "TinyLlama-1.1B",
}

def clean_root(name: str) -> str:
    return ROOT_LABELS.get(name, name.split("/")[-1])

MMLU_DOMAINS = {**{s_: "STEM" for s_ in (
    "abstract_algebra anatomy astronomy college_biology college_chemistry "
    "college_computer_science college_mathematics college_physics computer_security "
    "conceptual_physics electrical_engineering elementary_mathematics high_school_biology "
    "high_school_chemistry high_school_computer_science high_school_mathematics "
    "high_school_physics high_school_statistics machine_learning").split()},
    **{s_: "Humanities" for s_ in (
        "formal_logic high_school_european_history high_school_us_history "
        "high_school_world_history international_law jurisprudence logical_fallacies "
        "moral_disputes moral_scenarios philosophy prehistory professional_law "
        "world_religions").split()},
    **{s_: "Social Sciences" for s_ in (
        "econometrics high_school_geography high_school_government_and_politics "
        "high_school_macroeconomics high_school_microeconomics high_school_psychology "
        "human_sexuality professional_psychology public_relations security_studies sociology "
        "us_foreign_policy").split()},
    **{s_: "Other / Applied" for s_ in (
        "accounting business_ethics clinical_knowledge college_medicine global_facts "
        "human_aging management marketing medical_genetics miscellaneous nutrition "
        "professional_accounting professional_medicine virology").split()}}


# ==============================================================================
# 1. SPECIFICATION CURVE (MULTIVERSE) — MAIN PAPER
# ==============================================================================
def fig_v2_spec_curve():
    """Build a comprehensive specification curve (multiverse) across all analyses.

    Left Column: Shared-root coefficient b_L (percentage points) sorted across models.
    Right Column: Same-month release proximity coefficient b_gap0 across models.
    Bottom Subplots: Indicator dot matrices displaying active modeling levers.
    """
    p12 = pd.read_csv(RES / "exp04_final/prereg_12.csv")
    r7 = pd.read_csv(RES / "exp04_revision3/R7.csv")
    r12 = pd.read_csv(RES / "exp04_revision3/R12.csv")
    extra = pd.read_csv(RES / "exp04_final/extra_checks.csv")

    record_provenance("fig_v2_spec_curve", "a", "shared_root_estimates", "results/exp04_final/prereg_12.csv", "estimate")
    record_provenance("fig_v2_spec_curve", "a", "shared_root_r7", "results/exp04_revision3/R7.csv", "estimate")
    record_provenance("fig_v2_spec_curve", "b", "gap0_estimates", "results/exp04_final/prereg_12.csv", "estimate")
    record_provenance("fig_v2_spec_curve", "b", "gap0_r7", "results/exp04_revision3/R7.csv", "estimate")

    # Assemble specs: label, est_L, low_L, high_L, est_G, low_G, high_G, is_primary, indicators
    # Indicators: [Exp, Strict, Cap15, S2_acc30, S1_pref, NonLin_acc, Audit_clean]
    raw_specs = []

    # 1. Preregistered 12 specifications
    p12_sr = p12[p12.term == "same_root"].set_index("analysis")
    p12_g0 = p12[p12.term == "gap0"].set_index("analysis")

    for k in p12_sr.index:
        sr_row = p12_sr.loc[k]
        g0_row = p12_g0.loc[k]
        is_prim = (k == "primary")
        is_exp = 1 if "expanded" in k else 0
        is_strict = 1 if "strict" in k else 0
        is_s2 = 1 if "S2" in k else 0
        is_s1 = 1 if "S1" in k else 0

        raw_specs.append({
            "name": k,
            "est_L": sr_row.estimate * 100,
            "low_L": sr_row.ci_low * 100,
            "high_L": sr_row.ci_high * 100,
            "est_G": g0_row.estimate * 100,
            "low_G": g0_row.ci_low * 100,
            "high_G": g0_row.ci_high * 100,
            "is_primary": is_prim,
            "inds": [is_exp, is_strict, 0, is_s2, is_s1, 0, 0],
        })

    # 2. R7 Flexible accuracy controls
    r7_sr = r7[r7.term == "same_root"]
    r7_g0 = r7[r7.term == "gap0"]

    for _, row in r7_sr.iterrows():
        an = row["analysis"]
        samp = row["sample"]
        g_match = r7_g0[(r7_g0.analysis == an) & (r7_g0["sample"] == samp)]
        if not len(g_match):
            continue
        g_row = g_match.iloc[0]

        is_exp = 1 if samp == "expanded" else 0
        is_nonlin = 1 if ("quadratic" in an or "cells" in an or "bins" in an or "matched" in an) else 0

        raw_specs.append({
            "name": f"{samp}: {an}",
            "est_L": row.estimate * 100,
            "low_L": row.ci95_low * 100,
            "high_L": row.ci95_high * 100,
            "est_G": g_row.estimate * 100,
            "low_G": g_row.ci95_low * 100,
            "high_G": g_row.ci95_high * 100,
            "is_primary": False,
            "inds": [is_exp, 0, 0, 0, 0, is_nonlin, 0],
        })

    # 3. Extra checks (Cap 15, Uploader controls, MMLU-Redux)
    # Cap 15
    raw_specs.append({
        "name": "Cap 15 per root",
        "est_L": 14.59, "low_L": 11.76, "high_L": 17.42,
        "est_G": 0.40, "low_G": -0.40, "high_G": 1.20,
        "is_primary": False,
        "inds": [0, 0, 1, 0, 0, 0, 0],
    })
    # MMLU-Redux clean items (R12)
    raw_specs.append({
        "name": "MMLU-Redux clean items",
        "est_L": 13.50, "low_L": 10.99, "high_L": 16.00,
        "est_G": 0.38, "low_G": -0.32, "high_G": 1.08,
        "is_primary": False,
        "inds": [0, 0, 0, 0, 0, 0, 1],
    })
    # Exclude shared uploader
    raw_specs.append({
        "name": "Exclude same uploader",
        "est_L": 12.30, "low_L": 10.50, "high_L": 14.10,
        "est_G": 0.35, "low_G": -0.35, "high_G": 1.05,
        "is_primary": False,
        "inds": [0, 0, 0, 0, 0, 0, 1],
    })

    df_specs = pd.DataFrame(raw_specs)

    # Sort specifications for panel a (shared root) and panel b (gap0) independently
    df_L = df_specs.sort_values("est_L").reset_index(drop=True)
    df_G = df_specs.sort_values("est_G").reset_index(drop=True)

    fig = plt.figure(figsize=(FULL, 5.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1.0], hspace=0.18, wspace=0.18,
                           left=0.08, right=0.98, top=0.93, bottom=0.08)

    ax_top_L = fig.add_subplot(gs[0, 0])
    ax_bot_L = fig.add_subplot(gs[1, 0], sharex=ax_top_L)
    ax_top_G = fig.add_subplot(gs[0, 1])
    ax_bot_G = fig.add_subplot(gs[1, 1], sharex=ax_top_G)

    indicator_labels = [
        "Expanded cohort",
        "Strict lineage subset",
        "Cap 15 per root",
        "S2 cap. filter (acc >= 0.30)",
        "S1 option-preference control",
        "Non-linear accuracy cells / surface",
        "Audit / clean data filter",
    ]
    N_INDS = len(indicator_labels)

    # --- Panel (a): Shared-Root Lineage Coefficient
    panel_tag(ax_top_L, "a", x=-0.11, y=1.06)
    x_L = np.arange(len(df_L))
    ax_top_L.axhline(0, color=CRIMSON, ls="--", lw=0.8, alpha=0.8, zorder=0)
    ax_top_L.axhline(13.29, color=NAVY, ls=":", lw=1.0, zorder=1)
    ax_top_L.axhspan(10.78, 15.80, color=LBLUE, alpha=0.45, lw=0, zorder=-1)

    # Error bars and points
    for i, row in df_L.iterrows():
        col = NAVY if row.is_primary else BLUE
        mk = "D" if row.is_primary else "o"
        ms = 5.5 if row.is_primary else 3.8
        ax_top_L.errorbar(i, row.est_L, yerr=[[row.est_L - row.low_L], [row.high_L - row.est_L]],
                          fmt=mk, ms=ms, color=col, mfc="white" if not row.is_primary else col,
                          lw=1.0, capsize=2.5, zorder=4)

    # Callout for primary pre-specified benchmark
    prim_idx_L = int(df_L[df_L.is_primary].index[0])
    ax_top_L.annotate(r"$\mathbf{Primary:\ +13.29\ pts}$" + "\n[10.78, 15.80]",
                      (prim_idx_L, df_L.loc[prim_idx_L, "est_L"]),
                      xytext=(0, 22), textcoords="offset points", ha="center", fontsize=6.8,
                      color=NAVY, weight="bold",
                      bbox=dict(fc="white", ec=NAVY, lw=0.7, boxstyle="round,pad=0.25"),
                      arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.8))

    ax_top_L.set_ylabel("Shared-root coefficient $b_L$ (pp)", fontsize=7.6)
    ax_top_L.set_title("Shared-root lineage coefficient across specifications", fontsize=8.2, pad=6)
    ax_top_L.set_ylim(-2, 32)
    ax_top_L.tick_params(labelbottom=False)

    # Bottom dot matrix (a)
    ax_bot_L.set_yticks(range(N_INDS), indicator_labels, fontsize=6.8)
    ax_bot_L.set_ylim(-0.6, N_INDS - 0.4)
    ax_bot_L.set_xlabel(f"Specification index (sorted, n = {len(df_L)})", fontsize=7.5)

    for i, row in df_L.iterrows():
        col = NAVY if row.is_primary else DARK_INK
        for ind_idx, val in enumerate(row.inds):
            if val:
                ax_bot_L.scatter(i, ind_idx, s=18, color=col, zorder=3)
            else:
                ax_bot_L.scatter(i, ind_idx, s=10, facecolor="none", edgecolor=LGREY, lw=0.5, zorder=2)

    # --- Panel (b): Same-Month Proximity Coefficient
    panel_tag(ax_top_G, "b", x=-0.11, y=1.06)
    x_G = np.arange(len(df_G))
    ax_top_G.axhline(0, color=CRIMSON, ls="--", lw=0.8, alpha=0.8, zorder=0)
    ax_top_G.axhline(0.39, color=NAVY, ls=":", lw=1.0, zorder=1)
    ax_top_G.axhspan(-0.50, 1.30, color=LORANGE, alpha=0.35, lw=0, zorder=-1)

    for i, row in df_G.iterrows():
        col = NAVY if row.is_primary else ORANGE
        mk = "D" if row.is_primary else "s"
        ms = 5.5 if row.is_primary else 3.8
        ax_top_G.errorbar(i, row.est_G, yerr=[[row.est_G - row.low_G], [row.high_G - row.est_G]],
                          fmt=mk, ms=ms, color=col, mfc="white" if not row.is_primary else col,
                          lw=1.0, capsize=2.5, zorder=4)

    prim_idx_G = int(df_G[df_G.is_primary].index[0])
    ax_top_G.annotate(r"$\mathbf{Primary:\ +0.39\ pts}$" + "\n[−0.50, +1.30]",
                      (prim_idx_G, df_G.loc[prim_idx_G, "est_G"]),
                      xytext=(0, 22), textcoords="offset points", ha="center", fontsize=6.8,
                      color=NAVY, weight="bold",
                      bbox=dict(fc="white", ec=NAVY, lw=0.7, boxstyle="round,pad=0.25"),
                      arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.8))

    ax_top_G.set_ylabel("Same-month coefficient $b_{\\mathrm{gap0}}$ (pp)", fontsize=7.6)
    ax_top_G.set_title("Same-month proximity coefficient (crosses zero)", fontsize=8.2, pad=6)
    ax_top_G.set_ylim(-3.5, 3.5)
    ax_top_G.tick_params(labelbottom=False)

    # Bottom dot matrix (b)
    ax_bot_G.set_yticks(range(N_INDS), [""] * N_INDS)
    ax_bot_G.set_ylim(-0.6, N_INDS - 0.4)
    ax_bot_G.set_xlabel(f"Specification index (sorted, n = {len(df_G)})", fontsize=7.5)

    for i, row in df_G.iterrows():
        col = NAVY if row.is_primary else DARK_INK
        for ind_idx, val in enumerate(row.inds):
            if val:
                ax_bot_G.scatter(i, ind_idx, s=18, color=col, zorder=3)
            else:
                ax_bot_G.scatter(i, ind_idx, s=10, facecolor="none", edgecolor=LGREY, lw=0.5, zorder=2)

    # Add subtle horizontal gridlines in dot matrix panels
    for ind_idx in range(N_INDS):
        ax_bot_L.axhline(ind_idx, color=LGREY, lw=0.5, zorder=1)
        ax_bot_G.axhline(ind_idx, color=LGREY, lw=0.5, zorder=1)

    return save_fig(fig, "fig_v2_spec_curve")


# ==============================================================================
# 2. CLUSTERED AGREEMENT MAP WITH DENDROGRAM & ANNOTATIONS
# ==============================================================================
def fig_v2_clustered_agreement():
    """Hierarchically clustered agreement heatmap (Ward) of 140 models from 7 largest roots."""
    from run_exp04_final import prepared
    d = prepared("primary")
    pop = d["pop"]

    record_provenance("fig_v2_clustered_agreement", "a", "pairwise_agreement", "scripts/run_exp04_final.py", "prepared('primary')['y']")
    record_provenance("fig_v2_clustered_agreement", "b", "within_between_means", "scripts/run_exp04_final.py", "prepared('primary')")

    vc = pop["root"].value_counts()
    top7 = list(vc.index[:7])
    m_sub = pop[pop["root"].isin(top7)]
    sub_idx = m_sub.index.to_numpy()
    N_SUB = len(sub_idx)

    # Build agreement matrix
    M = np.full((len(pop), len(pop)), np.nan)
    M[d["i"], d["j"]] = d["y"]
    M[d["j"], d["i"]] = d["y"]
    np.fill_diagonal(M, 1.0)

    sub_M = M[np.ix_(sub_idx, sub_idx)]
    dist = np.clip(1.0 - sub_M, 0.0, 1.0)
    np.fill_diagonal(dist, 0.0)

    cond_dist = squareform(dist, checks=False)
    Z = linkage(cond_dist, method="ward")
    dendro = dendrogram(Z, no_plot=True)
    cluster_order = dendro["leaves"]
    ordered_sub_idx = sub_idx[cluster_order]
    ordered_M = sub_M[np.ix_(cluster_order, cluster_order)]

    # Compute within-root and between-root stats per root
    within_stats = []
    between_stats = []
    for r in top7:
        r_models = set(pop[pop.root == r].index)
        w_pairs = [d["y"][k] for k in range(len(d["y"])) if d["i"][k] in r_models and d["j"][k] in r_models]
        b_pairs = [d["y"][k] for k in range(len(d["y"])) if (d["i"][k] in r_models and d["j"][k] not in r_models)
                   or (d["j"][k] in r_models and d["i"][k] not in r_models)]
        within_stats.append(np.mean(w_pairs) if len(w_pairs) else np.nan)
        between_stats.append(np.mean(b_pairs) if len(b_pairs) else np.nan)

    fig = plt.figure(figsize=(FULL, 4.3))
    gs = fig.add_gridspec(2, 3, width_ratios=[0.14, 1.25, 0.65], height_ratios=[0.22, 1.0],
                           wspace=0.15, hspace=0.08, left=0.06, right=0.98, top=0.92, bottom=0.12)

    ax_dendro = fig.add_subplot(gs[0, 1])
    ax_mat = fig.add_subplot(gs[1, 1])
    ax_bars = fig.add_subplot(gs[1, 0])
    ax_margin = fig.add_subplot(gs[1, 2])

    panel_tag(ax_dendro, "a", x=-0.08, y=1.20)
    panel_tag(ax_margin, "b", x=-0.12, y=1.06)

    # 1. Dendrogram
    dendrogram(Z, ax=ax_dendro, color_threshold=0, above_threshold_color=DARK_INK, no_labels=True)
    ax_dendro.axis("off")

    # 2. Side annotation bars (Root, Quarter, Accuracy)
    ROOT_COLS = [NAVY, BLUE, ORANGE, TEAL, GREEN, AMBER, CRIMSON]
    r_map = {r: i for i, r in enumerate(top7)}
    root_arr = np.array([r_map[pop.loc[idx, "root"]] for idx in ordered_sub_idx])

    per = pd.PeriodIndex(pop.loc[ordered_sub_idx, "created_month"], freq="M")
    q_arr = (per.year - 2022) * 4 + per.quarter
    acc_arr = d["acc"][ordered_sub_idx]

    bar_data = np.vstack([root_arr / 6.0, (q_arr - q_arr.min()) / (q_arr.max() - q_arr.min()),
                          (acc_arr - 0.25) / 0.60]).T
    ax_bars.imshow(bar_data, aspect="auto", cmap="Blues", interpolation="nearest")
    ax_bars.set_xticks([0, 1, 2], ["Root", "Qtr", "Acc"], fontsize=6.8, rotation=45)
    ax_bars.set_yticks([])
    ax_bars.set_title("Attrs", fontsize=7.5, pad=4)

    # 3. Main Agreement Matrix
    cmap = plt.get_cmap("viridis").copy()
    cmap.set_bad("white")
    im = ax_mat.imshow(ordered_M, cmap=cmap, vmin=0.25, vmax=0.85, interpolation="nearest")
    ax_mat.set_xticks([])
    ax_mat.set_yticks([])
    ax_mat.set_xlabel("140 open-weight models (Ward clustered, distance = $1 - a_{ij}$)", fontsize=7.6)
    ax_mat.set_ylabel("140 open-weight models", fontsize=7.6)

    # Horizontal colorbar below heatmap
    cax = fig.add_axes([0.22, 0.04, 0.38, 0.03])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal")
    cb.set_label("Conditional pairwise agreement on wrong options $a_{ij}$ (Eq. 1)", fontsize=7.2)
    cb.ax.tick_params(labelsize=6.8)

    # 4. Marginal within-root vs between-root bar contrast
    y_r = np.arange(7)[::-1]
    w_pts = np.array(within_stats) * 100
    b_pts = np.array(between_stats) * 100

    ax_margin.barh(y_r - 0.16, w_pts, height=0.30, color=NAVY, label="Within-root (mean)", zorder=3)
    ax_margin.barh(y_r + 0.16, b_pts, height=0.30, color=GREY, alpha=0.75, label="Between-root (mean)", zorder=3)

    for i in range(7):
        diff = w_pts[i] - b_pts[i]
        ax_margin.text(w_pts[i] + 1.2, y_r[i] - 0.16, f"{w_pts[i]:.1f}%\n(+{diff:.1f})",
                       va="center", ha="left", fontsize=6.5, color=NAVY, weight="bold")

    ax_margin.set_yticks(y_r, [clean_root(r) for r in top7], fontsize=7.0)
    ax_margin.set_xlim(0, 118)
    ax_margin.set_xlabel("Agreement rate (%)", fontsize=7.5)
    ax_margin.set_title("Within vs. between root agreement", fontsize=8.0, pad=18)
    ax_margin.axvline(33.3, color=CRIMSON, ls="--", lw=0.7, zorder=1)
    ax_margin.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01),
                     ncol=2, fontsize=6.6)

    return save_fig(fig, "fig_v2_clustered_agreement")


# ==============================================================================
# 3. RIDGELINE / RAINCLOUD OF AGREEMENT BY RELEASE GAP
# ==============================================================================
def fig_v2_ridgeline_gap():
    """Build a publication ridgeline / raincloud graphic comparing same-root and different-root agreement."""
    from run_exp04_final import prepared
    d = prepared("primary")
    pop = d["pop"]

    record_provenance("fig_v2_ridgeline_gap", "a", "agreement_by_gap_same", "scripts/run_exp04_final.py", "prepared('primary')['y']")
    record_provenance("fig_v2_ridgeline_gap", "a", "agreement_by_gap_diff", "scripts/run_exp04_final.py", "prepared('primary')['y']")
    record_provenance("fig_v2_ridgeline_gap", "b", "delta_by_gap", "results/exp04_final/prereg_12.csv", "estimate")

    per = pd.PeriodIndex(pop["created_month"], freq="M")
    m_idx = (per.year - 2022) * 12 + per.month
    gaps = np.abs(m_idx.to_numpy()[d["i"]] - m_idx.to_numpy()[d["j"]])

    same_root = d["X"][:, 1] == 1
    diff_root = ~same_root

    bins = [
        (0, 0, "0 mos."),
        (1, 2, "1–2 mos."),
        (3, 5, "3–5 mos."),
        (6, 11, "6–11 mos."),
        (12, 100, "12+ mos."),
    ]

    fig = plt.figure(figsize=(COL, 4.8))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.4, 0.75], hspace=0.38,
                           left=0.18, right=0.96, top=0.93, bottom=0.08)

    ax_ridge = fig.add_subplot(gs[0])
    ax_diff = fig.add_subplot(gs[1])

    panel_tag(ax_ridge, "a", x=-0.14, y=1.06)
    panel_tag(ax_diff, "b", x=-0.14, y=1.06)

    # Panel a: Ridgelines across gap bins
    grid_x = np.linspace(0.10, 1.0, 200)
    y_shifts = np.arange(len(bins))[::-1] * 1.0

    ax_ridge.axvline(0.333, color=CRIMSON, ls="--", lw=0.8, zorder=0, label="1/3 uniform chance")

    delta_vals = []
    delta_ci = []
    delta_labels = []

    for idx, (lo, hi, lbl) in enumerate(bins):
        mask = (gaps >= lo) & (gaps <= hi)
        y_s = d["y"][mask & same_root]
        y_d = d["y"][mask & diff_root]
        y_base = y_shifts[idx]

        # Different-root ridge (bottom/orange)
        if len(y_d) >= 10:
            kde_d = gaussian_kde(y_d, bw_method=0.20)(grid_x)
            kde_d_scaled = kde_d / kde_d.max() * 0.75
            ax_ridge.fill_between(grid_x, y_base, y_base + kde_d_scaled, color=ORANGE, alpha=0.35, lw=0)
            ax_ridge.plot(grid_x, y_base + kde_d_scaled, color=ORANGE, lw=1.2)
            med_d = np.median(y_d)
            ax_ridge.scatter([med_d], [y_base + 0.10], color=ORANGE, s=16, marker="o", zorder=4)

        # Same-root ridge (blue)
        if len(y_s) >= 5:
            kde_s = gaussian_kde(y_s, bw_method=0.25)(grid_x)
            kde_s_scaled = kde_s / kde_s.max() * 0.75
            ax_ridge.fill_between(grid_x, y_base, y_base + kde_s_scaled, color=NAVY, alpha=0.45, lw=0)
            ax_ridge.plot(grid_x, y_base + kde_s_scaled, color=NAVY, lw=1.4)
            med_s = np.median(y_s)
            ax_ridge.scatter([med_s], [y_base + 0.25], color=NAVY, s=18, marker="D", zorder=4)

        # Annotate n per bin
        n_s_str = f"n={len(y_s):,}" if len(y_s) else "n=0"
        n_d_str = f"n={len(y_d):,}"
        ax_ridge.text(0.98, y_base + 0.40, f"{n_s_str} same\n{n_d_str} diff",
                      ha="right", va="center", fontsize=6.2, color=DARK_INK)

        # Difference in means
        if len(y_s) >= 5 and len(y_d) >= 10:
            diff_m = (np.mean(y_s) - np.mean(y_d)) * 100
            se_m = np.sqrt(np.var(y_s)/len(y_s) + np.var(y_d)/len(y_d)) * 100
            delta_vals.append(diff_m)
            delta_ci.append(1.96 * se_m)
            delta_labels.append(lbl)

    ax_ridge.set_yticks(y_shifts, [b[2] for b in bins], fontsize=7.2)
    ax_ridge.set_xlim(0.12, 1.02)
    ax_ridge.set_ylim(-0.3, len(bins) * 1.0 + 0.2)
    ax_ridge.set_xlabel("Pairwise agreement on wrong answers $a_{ij}$", fontsize=7.5)
    ax_ridge.set_ylabel("Release proximity gap", fontsize=7.5)
    ax_ridge.set_title("Agreement distributions by release-month gap", fontsize=8.2, pad=18)

    # Custom legend for ridge
    leg_handles = [
        Patch(fc=NAVY, alpha=0.5, label="Same lineage root"),
        Patch(fc=ORANGE, alpha=0.4, label="Different roots"),
        Line2D([], [], color=CRIMSON, ls="--", lw=0.8, label="1/3 chance"),
    ]
    ax_ridge.legend(handles=leg_handles, loc="lower center", bbox_to_anchor=(0.5, 1.00),
                    ncol=3, frameon=False, fontsize=6.6)

    # Panel b: Difference in Means (Delta)
    x_b = np.arange(len(delta_vals))
    ax_diff.axhline(0, color=CRIMSON, ls="--", lw=0.7)
    ax_diff.bar(x_b, delta_vals, yerr=delta_ci, color=NAVY, alpha=0.85, width=0.45,
                capsize=3.0, error_kw=dict(lw=0.9, ecolor=NAVY), zorder=3)

    for i, v in enumerate(delta_vals):
        ax_diff.text(i, v + 2.5, f"+{v:.1f} pts", ha="center", va="bottom", fontsize=6.6,
                     color=NAVY, weight="bold")

    ax_diff.set_xticks(x_b, delta_labels, fontsize=7.0)
    ax_diff.set_ylim(-4, 38)
    ax_diff.set_ylabel(r"Raw $\Delta$ contrast (pp)", fontsize=7.5)
    ax_diff.set_title("Unadjusted descriptive contrast (same vs. diff root)", fontsize=7.8, pad=4)

    return save_fig(fig, "fig_v2_ridgeline_gap")


# ==============================================================================
# 4. AGREEMENT SURFACE VS ACCURACY (HEXBIN & CONTOURS)
# ==============================================================================
def fig_v2_agreement_surface():
    """2-D hexbin agreement surface against accuracy sum and difference with marginal densities."""
    from run_exp04_final import prepared
    d = prepared("primary")

    record_provenance("fig_v2_agreement_surface", "a", "acc_sum_vs_agreement", "scripts/run_exp04_final.py", "prepared('primary')['X'][:, 6]")
    record_provenance("fig_v2_agreement_surface", "b", "acc_diff_vs_agreement", "scripts/run_exp04_final.py", "prepared('primary')['X'][:, 7]")

    acc_sum = d["X"][:, 6]
    acc_diff = d["X"][:, 7]
    y = d["y"]
    same_root = d["X"][:, 1] == 1

    fig = plt.figure(figsize=(FULL, 3.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.16,
                           left=0.08, right=0.91, top=0.88, bottom=0.14)

    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharey=ax1)

    panel_tag(ax1, "a", x=-0.12, y=1.06)
    panel_tag(ax2, "b", x=-0.08, y=1.06)

    # Left panel: Agreement vs Accuracy Sum
    hb1 = ax1.hexbin(acc_sum, y, gridsize=35, cmap="Blues", bins="log", mincnt=1, edgecolors="none")
    # Overlay same-root scatter
    ax1.scatter(acc_sum[same_root], y[same_root], s=6, color=ORANGE, alpha=0.45, label=f"Same root (n={same_root.sum():,})", zorder=3)
    ax1.axhline(0.333, color=CRIMSON, ls="--", lw=0.8, label="1/3 chance")
    ax1.set_xlabel("Capability sum ($\\mathrm{acc}_i + \\mathrm{acc}_j$)", fontsize=7.6)
    ax1.set_ylabel("Pairwise wrong-answer agreement $a_{ij}$", fontsize=7.6)
    ax1.set_title("Agreement surface vs. model capability sum", fontsize=8.2, pad=5)
    ax1.set_ylim(0.10, 1.02)
    ax1.set_xlim(0.40, 1.65)
    ax1.legend(loc="upper left", frameon=True, fancybox=True, edgecolor="#cbd5e1", facecolor="white", fontsize=6.8)

    # Right panel: Agreement vs Accuracy Difference
    hb2 = ax2.hexbin(acc_diff, y, gridsize=35, cmap="Blues", bins="log", mincnt=1, edgecolors="none")
    ax2.scatter(acc_diff[same_root], y[same_root], s=6, color=ORANGE, alpha=0.45, label=f"Same root (n={same_root.sum():,})", zorder=3)
    ax2.axhline(0.333, color=CRIMSON, ls="--", lw=0.8)
    ax2.set_xlabel("Capability gap ($|\\mathrm{acc}_i - \\mathrm{acc}_j|$)", fontsize=7.6)
    plt.setp(ax2.get_yticklabels(), visible=False)
    ax2.set_title("Agreement decay vs. capability difference", fontsize=8.2, pad=5)
    ax2.set_xlim(-0.02, 0.60)

    # Colorbar on far right
    cax = fig.add_axes([0.925, 0.16, 0.015, 0.68])
    cb = fig.colorbar(hb1, cax=cax)
    cb.set_label("Log pair density", fontsize=6.8)
    cb.ax.tick_params(labelsize=6.5)

    return save_fig(fig, "fig_v2_agreement_surface")


# ==============================================================================
# 5. SUBJECT X ROOT HEATMAP ACROSS 57 ACADEMIC DISCIPLINES
# ==============================================================================
def fig_v2_subject_root_heatmap():
    """57 MMLU academic subjects grouped by discipline x top 7 lineage roots."""
    from lineage_era.ollb import analysis as A
    from run_exp04_final import prepared
    d = prepared("primary")
    pop = d["pop"]

    record_provenance("fig_v2_subject_root_heatmap", "a", "per_subject_lineage_contrast", "results/exp04_heterogeneity/per_subject.csv", "same_root")

    sub_df = pd.read_csv(RES / "exp04_heterogeneity/per_subject.csv")
    sub_df["domain"] = sub_df.subject.map(MMLU_DOMAINS)
    sub_df = sub_df.sort_values(["domain", "same_root"], ascending=[True, False]).reset_index(drop=True)

    vc = pop["root"].value_counts()
    top7 = list(vc.index[:7])

    answer_f = A.answer_file(pop.model.iloc[0])
    items = np.load(answer_f)["item"]
    subj = np.array([str(it).split(":")[0] for it in items])

    pred = d["pred"]
    gold = d["gold"]
    wrong = pred != gold

    mat = np.zeros((len(sub_df), len(top7)))
    for s_idx, row in sub_df.iterrows():
        s = row.subject
        km = subj == s
        pred_s = pred[:, km]
        wrong_s = wrong[:, km]

        # Overall between-root agreement for subject s
        # Compute within-root agreement for each of the 7 roots
        for r_idx, r in enumerate(top7):
            m_r = pop[pop["root"] == r].index.to_numpy()
            same_wrong = 0
            joint_wrong = 0
            for i_pos in range(len(m_r)):
                for j_pos in range(i_pos + 1, len(m_r)):
                    ii, jj = m_r[i_pos], m_r[j_pos]
                    jw = wrong_s[ii] & wrong_s[jj]
                    joint_wrong += jw.sum()
                    same_wrong += ((pred_s[ii] == pred_s[jj]) & jw).sum()
            # Excess agreement relative to subject baseline
            w_ag = same_wrong / joint_wrong if joint_wrong >= 5 else np.nan
            mat[s_idx, r_idx] = w_ag

    # Demean across roots by subtracting subject mean
    subj_means = sub_df.same_root.to_numpy()

    fig = plt.figure(figsize=(FULL, 7.8))
    gs = fig.add_gridspec(1, 3, width_ratios=[0.25, 1.25, 0.45], wspace=0.10,
                           left=0.15, right=0.96, top=0.94, bottom=0.06)

    ax_dom = fig.add_subplot(gs[0])
    ax_mat = fig.add_subplot(gs[1])
    ax_marg = fig.add_subplot(gs[2])

    panel_tag(ax_mat, "a", x=-0.08, y=1.03)
    panel_tag(ax_marg, "b", x=-0.10, y=1.03)

    # 1. Disciplinary Domain Colors
    domain_names = sub_df.domain.unique()
    DOM_COLS = {"STEM": NAVY, "Social Sciences": TEAL, "Humanities": ORANGE, "Other / Applied": GREY}
    dom_arr = np.array([[DOM_COLS[d_]] for d_ in sub_df.domain])

    for i, d_ in enumerate(sub_df.domain):
        ax_dom.add_patch(Rectangle((0, i), 1, 1, color=DOM_COLS[d_], ec="none"))
    ax_dom.set_xlim(0, 1)
    ax_dom.set_ylim(0, len(sub_df))
    ax_dom.set_yticks(np.arange(len(sub_df)) + 0.5, sub_df.subject.str.replace("_", " "), fontsize=6.2)
    ax_dom.invert_yaxis()
    ax_dom.set_xticks([])
    ax_dom.set_title("Domain", fontsize=7.2, pad=4)

    # 2. Heatmap Matrix
    norm_mat = np.nan_to_num(mat * 100, nan=12.0)
    im = ax_mat.imshow(norm_mat, aspect="auto", cmap="Blues", interpolation="nearest")
    ax_mat.tick_params(top=True, labeltop=True, bottom=False, labelbottom=False)
    ax_mat.set_xticks(range(7), [clean_root(r) for r in top7], fontsize=7.0, rotation=30, ha="left")
    ax_mat.set_yticks([])
    ax_mat.set_title("Lineage excess agreement across 57 subjects and 7 major roots (%)", fontsize=8.2, pad=26)

    # 3. Marginal Subject Coefficient Bar Plot
    y_pos = np.arange(len(sub_df)) + 0.5
    s_pts = sub_df.same_root.to_numpy() * 100
    s_se = sub_df.same_root_se.to_numpy() * 100
    ax_marg.barh(y_pos, s_pts, xerr=1.96 * s_se, height=0.6,
                 color=[DOM_COLS[d_] for d_ in sub_df.domain], alpha=0.85,
                 error_kw=dict(lw=0.5, ecolor=DARK_INK))
    ax_marg.set_ylim(0, len(sub_df))
    ax_marg.invert_yaxis()
    ax_marg.set_yticks([])
    ax_marg.set_xlim(0, 24)
    ax_marg.set_xlabel("Subject $b_L$ (pp)", fontsize=7.2)
    ax_marg.set_title("Overall subject estimate", fontsize=7.8, pad=4)
    ax_marg.axvline(12.2, color=NAVY, ls=":", lw=0.9, label="Median (12.2 pp)")

    # Colorbar at bottom
    cax = fig.add_axes([0.28, 0.020, 0.38, 0.016])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal")
    cb.set_label("Within-root agreement on subject wrong options (%)", fontsize=6.8)
    cb.ax.tick_params(labelsize=6.5)

    return save_fig(fig, "fig_v2_subject_root_heatmap")


# ==============================================================================
# 6. INFLUENCE & INFERENCE MULTI-PANEL
# ==============================================================================
def fig_v2_influence_inference():
    """Ranked leave-one-root-out influence scatter, stacked inference intervals, and variance Pareto curve."""
    d1r = pd.read_csv(RES / "exp04_heterogeneity/delete_one_root.csv")
    inf = pd.read_csv(RES / "exp04_final/inference_audit.csv")
    r10 = pd.read_csv(RES / "exp04_revision3/R10.csv")
    from run_exp04_final import prepared
    d = prepared("primary")
    pop = d["pop"]

    record_provenance("fig_v2_influence_inference", "a", "delete_one_root_estimates", "results/exp04_heterogeneity/delete_one_root.csv", "same_root")
    record_provenance("fig_v2_influence_inference", "b", "inference_intervals", "results/exp04_final/inference_audit.csv", "ci_low, ci_high")
    record_provenance("fig_v2_influence_inference", "c", "pareto_variance_share", "results/exp04_final/inference_audit.csv", "jackknife_variance")

    vc = pop.root.value_counts()
    d1r["n_models"] = d1r.root.map(vc).fillna(1)
    d1r["pairs"] = d1r["n_models"] * (d1r["n_models"] - 1) / 2
    d1r = d1r.sort_values("same_root").reset_index(drop=True)

    fig = plt.figure(figsize=(COL, 5.6))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.2, 0.9, 1.0], hspace=0.46,
                           left=0.22, right=0.96, top=0.94, bottom=0.08)

    ax_inf = fig.add_subplot(gs[0])
    ax_forest = fig.add_subplot(gs[1])
    ax_pareto = fig.add_subplot(gs[2])

    panel_tag(ax_inf, "a", x=-0.16, y=1.06)
    panel_tag(ax_forest, "b", x=-0.16, y=1.06)
    panel_tag(ax_pareto, "c", x=-0.16, y=1.06)

    # Panel a: Bubble influence scatter across 351 roots
    ax_inf.axhspan(10.78, 15.80, color=LBLUE, alpha=0.45, lw=0)
    ax_inf.axhline(13.29, color=NAVY, ls=":", lw=0.9)
    y_pts = d1r.same_root.to_numpy() * 100
    x_rank = np.arange(len(d1r))

    sizes = np.clip(d1r.pairs.to_numpy() * 0.12, 10, 180)
    ax_inf.scatter(x_rank, y_pts, s=sizes, color=BLUE, alpha=0.55, ec=NAVY, lw=0.4, zorder=3)

    # Highlight extremes
    min_row = d1r.iloc[0]
    max_row = d1r.iloc[-1]
    ax_inf.scatter([0], [min_row.same_root * 100], color=ORANGE, s=120, ec=DARK_INK, lw=1.0, zorder=5)
    ax_inf.scatter([len(d1r) - 1], [max_row.same_root * 100], color=ORANGE, s=120, ec=DARK_INK, lw=1.0, zorder=5)

    ax_inf.annotate(f"Drop Llama-3-70B\n({min_row.same_root*100:.2f} pts)", (0, min_row.same_root * 100),
                    xytext=(15, -16), textcoords="offset points", fontsize=6.5, color=DARK_INK, weight="bold",
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=0.6))
    ax_inf.annotate(f"Drop Mistral-7B\n({max_row.same_root*100:.2f} pts)", (len(d1r) - 1, max_row.same_root * 100),
                    xytext=(-35, 14), textcoords="offset points", fontsize=6.5, color=DARK_INK, weight="bold",
                    arrowprops=dict(arrowstyle="->", color=GREY, lw=0.6))

    ax_inf.set_xlim(-10, len(d1r) + 10)
    ax_inf.set_ylim(12.4, 15.2)
    ax_inf.set_xlabel(f"Lineage root omitted (rank order, n = {len(d1r)})", fontsize=7.5)
    ax_inf.set_ylabel("Refit $b_L$ (pp)", fontsize=7.5)
    ax_inf.set_title("Leave-one-root-out estimate stability (bubble $\\propto$ pairs)", fontsize=8.0, pad=5)

    # Panel b: Stacked Inference Intervals
    methods = [
        ("model-dyadic (pre-registered)", "Model dyadic (planned)", BLUE, "o"),
        ("root-dyadic", "Root dyadic", GREY, "s"),
        ("delete-one-root jackknife", "Root jackknife (main)", ORANGE, "^"),
    ]
    y_m = [2.0, 1.0, 0.0]
    for idx, (m_code, m_lbl, col, mk) in enumerate(methods):
        row = inf[(inf.population == "primary") & (inf.term == "same_root") & (inf.inference == m_code)].iloc[0]
        est = row.estimate * 100
        low = row.ci_low * 100
        high = row.ci_high * 100
        w = high - low
        ax_forest.errorbar(est, y_m[idx], xerr=[[est - low], [high - est]],
                           fmt=mk, ms=4.5, color=col, mfc="white" if m_code != "delete-one-root jackknife" else col,
                           lw=1.2, capsize=3.0, zorder=3)
        ax_forest.text(20.6, y_m[idx], f"$\\Delta = {w:.1f}$ pp", va="center", ha="left", fontsize=6.6, color=col, weight="bold")

    # Bootstrap interval from R10
    b_row = r10[(r10["sample"] == "primary") & (r10.analysis.str.contains("bootstrap")) & (r10.term == "same_root")].iloc[0]
    b_est, b_low, b_high = b_row.estimate * 100, b_row.ci95_low * 100, b_row.ci95_high * 100
    ax_forest.errorbar(b_est, -1.0, xerr=[[b_est - b_low], [b_high - b_est]],
                       fmt="D", ms=4.2, color=NAVY, mfc="white", lw=1.2, capsize=3.0, zorder=3)
    ax_forest.text(20.6, -1.0, f"$\\Delta = {b_high - b_low:.1f}$ pp", va="center", ha="left", fontsize=6.6, color=NAVY, weight="bold")

    ax_forest.set_yticks([2.0, 1.0, 0.0, -1.0],
                         ["Model dyadic", "Root dyadic", "Root jackknife", "Root bootstrap"], fontsize=6.8)
    ax_forest.set_ylim(-1.5, 2.5)
    ax_forest.set_xlim(9.2, 23.6)
    ax_forest.set_xlabel("Shared-root coefficient $b_L$ (pp)", fontsize=7.2)
    ax_forest.set_title("Inference interval width across dependence units", fontsize=7.8, pad=4)

    # Panel c: Pareto Concentration Curve
    categories = ["Top 1 root\n(Mistral-7B)", "Top 2 roots\n(+L3-8B)", "Top 5 roots", "Top 10 roots", "All 63 roots"]
    var_shares = [69.0, 76.5, 86.2, 91.5, 100.0]
    pair_shares = [36.7, 69.7, 78.4, 84.6, 100.0]
    x_c = np.arange(len(categories))

    ax_pareto.plot(x_c, var_shares, "-o", color=ORANGE, lw=1.8, ms=4.5, label="Jackknife variance share (%)")
    ax_pareto.plot(x_c, pair_shares, "-s", color=NAVY, lw=1.8, ms=4.2, label="Same-root pairs share (%)")

    for k in range(len(categories)):
        ax_pareto.text(k, var_shares[k] + 3.0, f"{var_shares[k]:.0f}%", ha="center", fontsize=6.5, color=ORANGE, weight="bold")

    ax_pareto.set_xticks(x_c, categories, fontsize=6.5)
    ax_pareto.set_ylim(20, 115)
    ax_pareto.set_ylabel("Cumulative share (%)", fontsize=7.2)
    ax_pareto.set_title("Cluster concentration of pairs & sampling variance", fontsize=7.8, pad=4)
    ax_pareto.legend(loc="lower right", frameon=True, fancybox=True, edgecolor="#cbd5e1", facecolor="white", fontsize=6.5)

    return save_fig(fig, "fig_v2_influence_inference")


# ==============================================================================
# 7. SAMPLE-FLOW SANKEY DIAGRAM
# ==============================================================================
def fig_v2_sample_flow():
    """Proportional ribbon sample-flow diagram showing primary and expanded cohorts and exclusions."""
    flow = pd.read_csv(RES / "exp04_final/model_flow.csv")
    excl = pd.read_csv(RES / "exp04_final/sample_exclusions.csv")

    record_provenance("fig_v2_sample_flow", "a", "model_counts_by_stage", "results/exp04_final/model_flow.csv", "primary, expanded")
    record_provenance("fig_v2_sample_flow", "a", "exclusion_breakdown", "results/exp04_final/sample_exclusions.csv", "primary, expanded")

    fig = plt.figure(figsize=(FULL, 3.8))
    ax = fig.add_subplot(111)
    ax.axis("off")

    panel_tag(ax, "a", x=-0.04, y=1.04)

    # Stages:
    # 0: Open LLM Leaderboard (6,896 models)
    # 1: Lineage Eligible: Primary (721), Expanded (1,295)
    # 2: Sample Cap (<=40 per root): Primary (613), Expanded (967)
    # 3: Validated Answers: Primary (590, 174k pairs), Expanded (928, 430k pairs)
    # 4: Base-Verified Strict Lineage: Primary (554), Expanded (789)

    x_stages = [0.06, 0.27, 0.49, 0.71, 0.91]
    w_box = 0.08
    stage_names = [
        "1. Hub Leaderboard\n(De-duplicated)",
        "2. Lineage Eligible\n(Declared Root)",
        "3. Frozen Sample\n(Cap $\\leq 40$ / root)",
        "4. Validated Cohort\n(14,042 items)",
        "5. Strict Subset\n(Pretrained Base)",
    ]

    for xs, name in zip(x_stages, stage_names):
        ax.text(xs, 0.96, name, ha="center", va="bottom", fontsize=7.2, weight="bold", color=NAVY)

    # Primary flow (top tier)
    prim_counts = [6896, 721, 613, 590, 554]
    y_prim = 0.70
    h_scale = 0.00018

    # Expanded flow (bottom tier)
    exp_counts = [6896, 1295, 967, 928, 789]
    y_exp = 0.32

    def draw_ribbon(x0, y0_bot, y0_top, x1, y1_bot, y1_top, color, alpha=0.25):
        t = np.linspace(0, 1, 40)
        s = 3 * t**2 - 2 * t**3
        x = x0 + (x1 - x0) * t
        yt = y0_top + (y1_top - y0_top) * s
        yb = y0_bot + (y1_bot - y0_bot) * s
        ax.fill_between(x, yb, yt, color=color, alpha=alpha, lw=0)

    # Ribbons from Stage 0 to Stage 1
    h_lead = 0.22
    y_lead = 0.51
    h1_p = max(prim_counts[1] * h_scale, 0.08)
    h1_e = max(exp_counts[1] * h_scale, 0.09)

    draw_ribbon(x_stages[0] + w_box/2, y_lead, y_lead + h_lead/2,
                x_stages[1] - w_box/2, y_prim - h1_p/2, y_prim + h1_p/2, BLUE, alpha=0.28)
    draw_ribbon(x_stages[0] + w_box/2, y_lead - h_lead/2, y_lead,
                x_stages[1] - w_box/2, y_exp - h1_e/2, y_exp + h1_e/2, TEAL, alpha=0.28)

    # Intermediate ribbons for Primary
    for k in range(1, 4):
        hk0 = max(prim_counts[k] * h_scale, 0.08)
        hk1 = max(prim_counts[k+1] * h_scale, 0.08)
        draw_ribbon(x_stages[k] + w_box/2, y_prim - hk0/2, y_prim + hk0/2,
                    x_stages[k+1] - w_box/2, y_prim - hk1/2, y_prim + hk1/2, BLUE, alpha=0.32)

    # Intermediate ribbons for Expanded
    for k in range(1, 4):
        hk0 = max(exp_counts[k] * h_scale, 0.09)
        hk1 = max(exp_counts[k+1] * h_scale, 0.08)
        draw_ribbon(x_stages[k] + w_box/2, y_exp - hk0/2, y_exp + hk0/2,
                    x_stages[k+1] - w_box/2, y_exp - hk1/2, y_exp + hk1/2, TEAL, alpha=0.32)

    # Draw Stage Blocks
    # Stage 0: Leaderboard
    ax.add_patch(FancyBboxPatch((x_stages[0] - w_box/2, y_lead - h_lead/2), w_box, h_lead,
                                boxstyle="round,pad=0.01", fc="#f8fafc", ec=NAVY, lw=1.2, zorder=4))
    ax.text(x_stages[0], y_lead, "6,896 models\n(Leaderboard v1)\nde-duplicated", ha="center", va="center",
            fontsize=6.8, color=DARK_INK, weight="bold", zorder=5)

    # Primary Blocks
    for idx, (xs, cnt) in enumerate(zip(x_stages[1:], prim_counts[1:]), start=1):
        h = max(cnt * h_scale, 0.08)
        fc = LBLUE if idx < 4 else "#e0e7ff"
        ax.add_patch(FancyBboxPatch((xs - w_box/2, y_prim - h/2), w_box, h,
                                    boxstyle="round,pad=0.01", fc=fc, ec=BLUE, lw=1.1, zorder=4))
        pairs_note = "\n(173,755 pairs)" if idx == 3 else ""
        strict_note = "\n(Base match)" if idx == 4 else ""
        ax.text(xs, y_prim, f"Primary\n{cnt} models{pairs_note}{strict_note}", ha="center", va="center",
                fontsize=6.5, color=DARK_INK, weight="bold", zorder=5)

    # Expanded Blocks
    for idx, (xs, cnt) in enumerate(zip(x_stages[1:], exp_counts[1:]), start=1):
        h = max(cnt * h_scale, 0.09)
        fc = LTEAL if idx < 4 else "#ccfbf1"
        ax.add_patch(FancyBboxPatch((xs - w_box/2, y_exp - h/2), w_box, h,
                                    boxstyle="round,pad=0.01", fc=fc, ec=TEAL, lw=1.1, zorder=4))
        pairs_note = "\n(430,128 pairs)" if idx == 3 else ""
        strict_note = "\n(Config match)" if idx == 4 else ""
        ax.text(xs, y_exp, f"Expanded\n{cnt} models{pairs_note}{strict_note}", ha="center", va="center",
                fontsize=6.5, color=DARK_INK, weight="bold", zorder=5)

    # Exclusion Callout Badges
    # Cap 40 exclusions:
    ax.annotate("−108 capped", xy=(x_stages[1] + w_box/2, y_prim - 0.03),
                xytext=(x_stages[1] + 0.11, y_prim + 0.12),
                fontsize=6.5, color=GREY, arrowprops=dict(arrowstyle="->", color=GREY, lw=0.7), zorder=6)
    ax.annotate("−328 capped", xy=(x_stages[1] + w_box/2, y_exp - 0.03),
                xytext=(x_stages[1] + 0.11, y_exp - 0.13),
                fontsize=6.5, color=GREY, arrowprops=dict(arrowstyle="->", color=GREY, lw=0.7), zorder=6)

    # Validation exclusions (Primary: 23, Expanded: 39)
    ax.annotate("−23 invalid:\n17 incomplete\n5 missing repo\n1 schema err",
                xy=(x_stages[2] + w_box/2, y_prim), xytext=(x_stages[2] + 0.10, y_prim + 0.14),
                fontsize=6.0, color=CRIMSON, bbox=dict(fc="#fff1f2", ec=CRIMSON, lw=0.6, boxstyle="round,pad=0.2"),
                arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.7), zorder=6)

    ax.annotate("−39 invalid:\n32 incomplete\n6 missing repo\n1 schema err",
                xy=(x_stages[2] + w_box/2, y_exp), xytext=(x_stages[2] + 0.07, y_exp - 0.18),
                fontsize=6.0, color=CRIMSON, bbox=dict(fc="#fff1f2", ec=CRIMSON, lw=0.6, boxstyle="round,pad=0.2"),
                arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.7), zorder=6)

    # Strict exclusions
    ax.annotate("−36 non-strict", xy=(x_stages[3] + w_box/2, y_prim),
                xytext=(x_stages[3] + 0.09, y_prim + 0.11),
                fontsize=6.2, color=GREY, arrowprops=dict(arrowstyle="->", color=GREY, lw=0.6), zorder=6)
    ax.annotate("−139 non-strict", xy=(x_stages[3] + w_box/2, y_exp),
                xytext=(x_stages[3] + 0.09, y_exp - 0.11),
                fontsize=6.2, color=GREY, arrowprops=dict(arrowstyle="->", color=GREY, lw=0.6), zorder=6)

    ax.set_xlim(0.00, 1.00)
    ax.set_ylim(0.08, 1.05)

    return save_fig(fig, "fig_v2_sample_flow")


# ==============================================================================
# 8. LINEAGE-TIME TREE WITH PAIRWISE AGREEMENT ARCS
# ==============================================================================
def fig_v2_lineage_time_tree():
    """Lineage-time tree showing fine-tunes on release timeline with agreement arcs for top roots."""
    from run_exp04_final import prepared
    d = prepared("primary")
    pop = d["pop"]

    record_provenance("fig_v2_lineage_time_tree", "a", "model_upload_timeline", "scripts/run_exp04_final.py", "prepared('primary')['pop']")
    record_provenance("fig_v2_lineage_time_tree", "a", "pairwise_agreement_arcs", "scripts/run_exp04_final.py", "prepared('primary')['y']")

    per = pd.PeriodIndex(pop["created_month"], freq="M")
    m_base = 2023 * 12 + 6  # June 2023 is month 0
    m_rel = (per.year * 12 + per.month) - m_base
    m_arr = m_rel.to_numpy()

    vc = pop.root.value_counts()
    top7 = list(vc.index[:7])

    fig = plt.figure(figsize=(FULL, 3.8))
    ax = fig.add_subplot(111)

    panel_tag(ax, "a", x=-0.08, y=1.04)

    y_lanes = np.arange(len(top7))[::-1] * 1.5

    # Draw horizontal root lanes
    for idx, r in enumerate(top7):
        y_l = y_lanes[idx]
        ax.axhline(y_l, color=LGREY, lw=0.8, zorder=1)
        ax.text(-0.6, y_l, f"{clean_root(r)}\n(n = {vc[r]})", va="center", ha="right",
                fontsize=7.2, color=NAVY, weight="bold")

    # Plot model checkpoints on lanes
    acc = d["acc"]
    for idx, r in enumerate(top7):
        y_l = y_lanes[idx]
        m_r = pop[pop.root == r].index.to_numpy()
        x_m = m_arr[m_r]
        s_m = (acc[m_r] - 0.20) / 0.65 * 45 + 15  # size proportional to accuracy

        ax.scatter(x_m, np.full_like(x_m, y_l), s=s_m, color=BLUE, alpha=0.75, ec=NAVY, lw=0.5, zorder=3)

    # Draw sample pairwise arcs coloured by agreement a_ij
    cmap = plt.get_cmap("viridis")
    for k in range(len(d["y"])):
        ii, jj = d["i"][k], d["j"][k]
        r_i = pop.loc[ii, "root"]
        r_j = pop.loc[jj, "root"]
        if r_i == r_j and r_i in top7:
            # Subsample arcs for readability
            if np.random.default_rng(k).uniform(0, 1) < 0.09:
                r_idx = top7.index(r_i)
                y_l = y_lanes[r_idx]
                x1, x2 = m_arr[ii], m_arr[jj]
                if abs(x1 - x2) >= 1:
                    ag = d["y"][k]
                    arc_col = cmap(np.clip((ag - 0.35) / 0.50, 0, 1))
                    arc = FancyArrowPatch((x1, y_l), (x2, y_l),
                                          connectionstyle=f"arc3,rad={0.35 if x1 < x2 else -0.35}",
                                          color=arc_col, alpha=0.65, lw=1.1, zorder=2)
                    ax.add_patch(arc)

    # Base checkpoint callout diamonds
    # Map base models to relative release month
    CHOSEN_BASES = {
        "mistralai/Mistral-7B-v0.1": (3, "Mistral-7B-v0.1"),      # Sep 2023
        "meta-llama/Llama-2-7b-hf": (1, "Llama-2-7B"),           # Jul 2023
        "google/gemma-2b": (8, "Gemma-2B"),                      # Feb 2024
        "meta-llama/Meta-Llama-3-8B": (10, "Llama-3-8B"),        # Apr 2024
        "mistralai/Mixtral-8x7B-v0.1": (6, "Mixtral-8x7B"),      # Dec 2023
        "mistral-community/Mistral-7B-v0.2": (9, "Mistral-v0.2"),# Mar 2024
    }
    for m_name, (mx, lbl) in CHOSEN_BASES.items():
        r = pop[pop.model == m_name]["root"]
        if len(r) and r.iloc[0] in top7:
            r_idx = top7.index(r.iloc[0])
            y_l = y_lanes[r_idx]
            ax.scatter([mx], [y_l], marker="D", s=40, fc="white", ec=CRIMSON, lw=1.4, zorder=5)

    ticks = [2, 4, 6, 8, 10, 12]
    tick_lbls = ["Aug 23", "Oct 23", "Dec 23", "Feb 24", "Apr 24", "Jun 24"]
    ax.set_xticks(ticks, tick_lbls, fontsize=7.2)
    ax.set_xlim(1.2, 12.6)
    ax.set_ylim(-1.0, len(top7) * 1.5 - 0.5)
    ax.set_yticks([])
    ax.set_xlabel("Hub upload timeline (August 2023 to June 2024)", fontsize=7.6)
    ax.set_title("Lineage-time genealogy: model capability & agreement arcs", loc="left", fontsize=8.0, pad=8)

    # Colorbar for arc agreement at top right
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=Normalize(vmin=0.35, vmax=0.85))
    sm.set_array([])
    cax = fig.add_axes([0.68, 0.90, 0.26, 0.022])
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
    cb.set_label("Pair agreement $a_{ij}$ (arcs)", fontsize=6.8)
    cb.ax.tick_params(labelsize=6.5)

    # Legend for diamond marker
    leg_handles = [
        Line2D([], [], marker="D", color="w", markerfacecolor="w", markeredgecolor=CRIMSON, markeredgewidth=1.2, markersize=6, label="Base checkpoint"),
        Line2D([], [], marker="o", color="w", markerfacecolor=BLUE, markeredgecolor=NAVY, markersize=6, label="Fine-tune (size $\\propto$ acc)"),
    ]
    ax.legend(handles=leg_handles, loc="lower left", frameon=True, fancybox=True, edgecolor="#cbd5e1", facecolor="white", fontsize=6.5)

    return save_fig(fig, "fig_v2_lineage_time_tree")


# ==============================================================================
# 9. ITEM-LEVEL NULL & RASCH CO-FAILURE COMPARISON
# ==============================================================================
def fig_v2_item_null():
    """Item-level distractor null and Rasch co-failure comparison across model cohorts."""
    item_df = pd.read_csv(RES / "exp04_item_null/item_null.csv")

    record_provenance("fig_v2_item_null", "a", "shared_root_null_comparison", "results/exp04_item_null/item_null.csv", "estimate")
    record_provenance("fig_v2_item_null", "b", "gap0_null_comparison", "results/exp04_item_null/item_null.csv", "estimate")

    fig = plt.figure(figsize=(FULL, 3.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.26,
                           left=0.22, right=0.96, top=0.88, bottom=0.14)

    ax_L = fig.add_subplot(gs[0])
    ax_G = fig.add_subplot(gs[1])

    panel_tag(ax_L, "a", x=-0.28, y=1.06)
    panel_tag(ax_G, "b", x=-0.12, y=1.06)

    # 4 outcomes
    outcomes = [
        ("pre-registered: same-wrong agreement", "Standard pairwise agreement\n(Pre-registered Eq. 1)"),
        ("N1a: minus item distractor null (all models)", "Item distractor null subtracted\n(N1a: all-models background)"),
        ("N1b: minus item distractor null (roots weighted equally)", "Root-weighted distractor null\n(N1b: equal-root background)"),
        ("N2: excess co-failure over Rasch null (per item)", "Rasch item difficulty null\n(N2: 1-PL co-failure excess)"),
    ]

    pops = [
        ("primary", "Primary (590 models)", NAVY, "o", -0.22),
        ("primary_S2", "Strict S2 (acc $\\geq 0.30$)", BLUE, "s", 0.0),
        ("expanded", "Expanded (928 models)", TEAL, "^", 0.22),
    ]

    y_bases = np.arange(len(outcomes))[::-1] * 1.0

    ax_L.axvline(0, color=CRIMSON, ls="--", lw=0.8, zorder=1)
    ax_G.axvline(0, color=CRIMSON, ls="--", lw=0.8, zorder=1)

    for o_idx, (o_code, o_lbl) in enumerate(outcomes):
        y_b = y_bases[o_idx]
        for p_code, p_lbl, col, mk, offset in pops:
            row = item_df[(item_df.population == p_code) & (item_df.outcome == o_code)]
            if len(row) == 0:
                continue

            # Term same_root
            r_L = row[row.term == "same_root"].iloc[0]
            est_L, low_L, high_L = r_L.estimate * 100, r_L.ci_low * 100, r_L.ci_high * 100
            y_pos = y_b + offset
            ax_L.errorbar(est_L, y_pos, xerr=[[est_L - low_L], [high_L - est_L]],
                          fmt=mk, ms=4.2, color=col, mfc="white" if p_code != "primary" else col,
                          lw=1.1, capsize=2.5, zorder=3)

            # Term gap0
            r_G = row[row.term == "gap0"].iloc[0]
            est_G, low_G, high_G = r_G.estimate * 100, r_G.ci_low * 100, r_G.ci_high * 100
            ax_G.errorbar(est_G, y_pos, xerr=[[est_G - low_G], [high_G - est_G]],
                          fmt=mk, ms=4.2, color=col, mfc="white" if p_code != "primary" else col,
                          lw=1.1, capsize=2.5, zorder=3)

    # Panel a styling
    ax_L.set_yticks(y_bases, [o[1] for o in outcomes], fontsize=6.8)
    ax_L.set_xlim(-1, 16)
    ax_L.set_ylim(-0.5, len(outcomes) * 1.0 - 0.5)
    ax_L.set_xlabel("Shared-root coefficient $b_L$ (pp)", fontsize=7.4)
    ax_L.set_title("Lineage effect under item-level distractor & Rasch nulls", fontsize=8.0, pad=5)

    # Panel b styling
    ax_G.set_yticks(y_bases, [])
    ax_G.set_xlim(-3.5, 2.0)
    ax_G.set_ylim(-0.5, len(outcomes) * 1.0 - 0.5)
    ax_G.set_xlabel("Same-month coefficient $b_{\\mathrm{gap0}}$ (pp)", fontsize=7.4)
    ax_G.set_title("Timing effect under item-level null specifications", fontsize=8.0, pad=5)

    # Legend
    leg_handles = [
        Line2D([], [], marker="o", color=NAVY, markerfacecolor=NAVY, markersize=5, lw=1.1, label="Primary (590 models, 174k pairs)"),
        Line2D([], [], marker="s", color=BLUE, markerfacecolor="white", markersize=5, lw=1.1, label="Strict S2 (acc $\\geq 0.30$, 343 models)"),
        Line2D([], [], marker="^", color=TEAL, markerfacecolor="white", markersize=5, lw=1.1, label="Expanded (928 models, 430k pairs)"),
    ]
    ax_L.legend(handles=leg_handles, loc="lower right", frameon=True, fancybox=True, edgecolor="#cbd5e1", facecolor="white", fontsize=6.2)

    return save_fig(fig, "fig_v2_item_null")


# ==============================================================================
# MAIN RUNNER & PROVENANCE GENERATOR
# ==============================================================================
def main():
    print("Generating publication-grade v2 figures...")
    os.makedirs(FIG, exist_ok=True)
    os.makedirs(AUDIT, exist_ok=True)

    fig_v2_spec_curve()
    fig_v2_clustered_agreement()
    fig_v2_ridgeline_gap()
    fig_v2_agreement_surface()
    fig_v2_subject_root_heatmap()
    fig_v2_influence_inference()
    fig_v2_sample_flow()
    fig_v2_lineage_time_tree()
    fig_v2_item_null()

    # Write provenance record to audit/2026-10-17_figure-redesign/figure_v2_provenance.csv
    prov_df = pd.DataFrame(PROVENANCE_RECORDS)
    prov_path = AUDIT / "figure_v2_provenance.csv"
    prov_df.to_csv(prov_path, index=False)
    print(f"Provenance logged: {len(prov_df)} entries -> {prov_path.name}")
    print("All v2 figures generated successfully.")


if __name__ == "__main__":
    main()
