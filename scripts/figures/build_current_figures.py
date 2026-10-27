"""Single entry point for the figures of the current manuscript and supplement (see docs/figure-pipeline.md).

Runs the current generator of each figure family in order and copies the outputs that are written under results/figures into paper/figures,
verifying every copy by SHA-256. Needs the committed results and the rebuilt frozen inputs (data.pairs); it does not need the manuscript.

    python scripts/figures/build_current_figures.py            # panel rounds 6-9 and the supplement figures
    python scripts/figures/build_current_figures.py --list     # show the steps and their outputs
    python scripts/figures/build_current_figures.py --only rd9 # one step
    python scripts/figures/build_current_figures.py --legacy   # also run the older generators (make_exp04_figures.py, make_advanced_figures_v2.py)

Not run here: analysis.figures.unified_bootstrap and analysis.figures.jackknife_outcomes (20 min; their saved outputs under
results/exp04_bootstrap_unified/ are committed) and the original Fig. 1 pipeline diagram (paper/figures/fig_pipeline.pdf, kept as is).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
PF = ROOT / "paper" / "figures"
RF = ROOT / "results" / "figures"

# (key, module, callable, [(source under results/figures or None if written straight to paper/figures, paper/figures file)])
STEPS = [
    ("rd6-composition", "analysis.figures.redesign.rd6_composition", "export_panels", [(None, f"fig2{p}.pdf") for p in "abc"]),
    ("rd6-agreement", "analysis.figures.redesign.rd6_agreement", "export_panels", [(None, f"fig3{p}.pdf") for p in "abcde"]),
    ("rd6-gap", "analysis.figures.redesign.rd6_gap_patterns", "export_panels", [(None, f"fig4{p}.pdf") for p in "ab"]),
    ("rd6-timing", "analysis.figures.redesign.rd6_timing", "export_panels", [(None, f"fig5{p}.pdf") for p in "ac"]),
    ("rd7-descriptive", "analysis.figures.redesign.rd7_descriptive", "main", [(RF / "redesign_v7" / f"v7_fig4{p}.pdf", f"v7_fig4{p}.pdf") for p in "cd"]),
    ("rd7-timing", "analysis.figures.redesign.rd7_timing", "main", [(RF / "redesign_v7" / "v7_fig5b.pdf", "v7_fig5b.pdf")]),
    ("rd7-lineage", "analysis.figures.redesign.rd7_lineage", "main", [(RF / "redesign_v7" / f"v7_fig6{p}.pdf", f"v7_fig6{p}.pdf") for p in "bcdeg"]),
    ("rd8", "analysis.figures.redesign.rd8_lineage_forest", "main", [(RF / "redesign_v8" / "v8_fig6a.pdf", "v8_fig6a.pdf")]),
    ("rd9", "analysis.figures.redesign.rd9_remediation", "main", [(RF / "redesign_v9" / f"v9_{n}.pdf", f"v9_{n}.pdf") for n in ("fig5d", "fig5e", "fig6f")]),
    ("rd-k", "analysis.figures.redesign.rd_k_heterogeneity", "main", [(RF / "redesign_v5" / "RD_K_heterogeneity.pdf", "RD_K_heterogeneity.pdf")]),
    ("rd-p", "analysis.figures.redesign.rd_p_definition", "main", [(RF / "redesign_v5" / "RD_P_definition.pdf", "RD_P_definition.pdf")]),
    ("rd-q", "analysis.figures.redesign.rd_q_spec_landscape", "main", [(RF / "redesign_v5" / "RD_Q_spec_landscape.pdf", "RD_Q_spec_landscape.pdf")]),
    ("rd-s", "analysis.figures.redesign.rd_s_dose", "main", [(RF / "redesign_v5" / "RD_S_dose.pdf", "RD_S_dose.pdf")]),
    ("rd-t", "analysis.figures.redesign.rd_t_influence", "main", [(RF / "redesign_v5" / "RD_T_influence.pdf", "RD_T_influence.pdf")]),
    ("fe4", "analysis.figures.fe4_accuracy", "main", [(RF / "FE4_accuracy.pdf", "FE4_accuracy.pdf")]),
]
LEGACY = [["python3", "scripts/make_exp04_figures.py"], ["python3", "scripts/make_advanced_figures_v2.py"]]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_step(key, module, func, outs) -> list[str]:
    problems = []
    t0 = time.time()
    getattr(importlib.import_module(module), func)()
    for src, name in outs:
        dst = PF / name
        if src is not None:
            if not src.exists():
                problems.append(f"{key}: expected output missing: {src.relative_to(ROOT)}")
                continue
            shutil.copy(src, dst)
            if sha(src) != sha(dst):
                problems.append(f"{key}: copy differs for {name}")
        elif not dst.exists():
            problems.append(f"{key}: expected output missing: paper/figures/{name}")
    print(f"  {key}: {len(outs)} outputs ({time.time() - t0:.0f} s)")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--only", help="run only the steps whose key contains this text")
    ap.add_argument("--legacy", action="store_true", help="also run the older generators")
    a = ap.parse_args()
    steps = [s for s in STEPS if not a.only or a.only in s[0]]
    if a.list:
        for key, module, func, outs in steps:
            print(f"{key:16s} {module}.{func}()  ->  " + ", ".join(n for _, n in outs))
        for cmd in LEGACY:
            print(f"{'(legacy)':16s} {' '.join(cmd)}")
        return 0
    problems = []
    for step in steps:
        problems += run_step(*step)
    if a.legacy:
        for cmd in LEGACY:
            print("  legacy:", " ".join(cmd))
            r = subprocess.run(cmd, cwd=ROOT)
            if r.returncode:
                problems.append(f"legacy step failed: {' '.join(cmd)}")
    for p in problems:
        print("PROBLEM:", p)
    print("done:", "no problems" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
