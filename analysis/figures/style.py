"""Shared figure style, palette and manifest writer for the figure-engineering pipeline.

Widths follow IEEE Access: 3.5 in (single column) and 7.16 in (double column).
Colours are fixed across all figures (colour-blind-safe Okabe-Ito based) and are always
paired with marker or line style.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "figures"
DATA_OUT = OUT / "data"

COL1, COL2 = 3.5, 7.16
SAME = "#D55E00"        # same-root pairs
DIFF = "#0072B2"        # different-root pairs
INK = "#222222"
GREY = "#7F7F7F"
LIGHT = "#E6E6E6"
PRE = "#1F3A5F"         # pre-specified
EXPL = "#009E73"        # exploratory
POST = "#CC79A7"        # post hoc
METHOD = {"model-dyadic": "#0072B2", "root-dyadic": "#56B4E9", "jackknife (normal)": "#D55E00",
          "jackknife (t, 62 df)": "#E69F00", "root bootstrap": "#009E73"}
SAMPLE = {"primary": "#1F3A5F", "expanded": "#4C9A9A", "primary_S2": "#7A5C99", "expanded_S2": "#B07FB8"}


def apply():
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix",
        "font.size": 7, "axes.labelsize": 7, "axes.titlesize": 7.5, "xtick.labelsize": 6, "ytick.labelsize": 6,
        "legend.fontsize": 6, "legend.frameon": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
        "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5, "lines.linewidth": 1.0,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK,
        "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 300, "figure.dpi": 150,
    })


def panel(ax, letter, x=-0.12, y=1.04):
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=8.5, fontweight="bold", va="bottom", ha="left")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def save(fig, fig_id: str, *, inputs: list[Path], script: str, method: str, seed=None, extra: dict | None = None):
    OUT.mkdir(parents=True, exist_ok=True)
    pdf, png = OUT / f"{fig_id}.pdf", OUT / f"{fig_id}.png"
    fig.savefig(pdf, metadata={"CreationDate": None, "Creator": "analysis/figures"}, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(png, dpi=300, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    man = {"figure_id": fig_id, "script": script, "method": method, "seed": seed,
           "inputs": [{"path": str(p.relative_to(ROOT)), "sha256": sha256(p)} for p in inputs],
           "outputs": [str(pdf.relative_to(ROOT)), str(png.relative_to(ROOT))],
           "output_sha256": {"pdf": sha256(pdf)}, "git_commit": git_commit(),
           "created_utc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
           "validation_status": "generated; not yet validated", **(extra or {})}
    (OUT / f"{fig_id}.manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    return man
