"""Regenerate every figure in this pipeline and run its tests.
Usage (repository root): python3 -m analysis.figures.run_all
Order matters: FE2 writes results/figures/data/fe2_leave_k.csv, which FE8 reads.
Random seeds: FE2 bootstrap seed 20261026 (replicates cached in results/figures/data/fe2_bootstrap_*.csv;
delete them to resample). Runtime on a laptop: a few minutes (bootstrap dominates the first run).
"""
import importlib
import subprocess
import sys

ORDER = ["fe1_overview", "fe2_inference", "fe3_distributions", "fe4_accuracy", "fe5_timing", "fe6_heterogeneity", "fe7_spec_curve", "fe8_influence"]

if __name__ == "__main__":
    for name in ORDER:
        print("generating", name, flush=True)
        importlib.import_module(f"analysis.figures.{name}").main()
    sys.exit(subprocess.call([sys.executable, "-m", "pytest", "analysis/figures", "-q"]))
