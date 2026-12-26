"""Writes docs/figure-pipeline.md in a worktree (usage: <script> <worktree>) from the figure asset map and a search of the worktree's scripts.
Only recorded facts: a generator is listed when a panel manifest names it or when a script in the tree mentions the output's file stem."""
import csv, re, subprocess, sys
from pathlib import Path

W = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parents[2]
rows = [r for r in csv.DictReader(open(ROOT / "audit/2026-10-27_repository-cleanup/figure_asset_map.csv")) if r["status"] == "referenced"]
tracked = subprocess.run(["git", "ls-files", "*.py"], cwd=W, capture_output=True, text=True).stdout.splitlines()
src = {p: (W / p).read_text(errors="ignore") for p in tracked if p.startswith(("scripts/", "analysis/figures/")) and "/test" not in p and not Path(p).name.startswith("test_")}
seen, out = set(), []
for r in rows:
    a = r["asset"]
    if a in seen:
        continue
    seen.add(a)
    stem = Path(a).stem
    gen = r["generator_script_from_manifest"]
    if not gen:
        found = sorted(p for p, t in src.items() if re.search(r"(?<![A-Za-z0-9_])" + re.escape(stem) + r"(?![A-Za-z0-9_])", t))
        gen = ", ".join(f"`{p}`" for p in found[:3]) if found else "none recorded (no script in the repository names this output)"
    else:
        gen = f"`{gen}`"
    out.append((a, "main paper" if r["in_main_tex"] == "True" else "supplement", gen))
lines = ["# Figure pipeline", "",
         "Generators of the figure assets used by the current manuscript and supplement (the manuscript itself is not in this repository; see `paper/README.md`). "
         "A generator is listed when a panel manifest names it or when a script mentions the output's file name. **There is no single driver:** the figures come from several rounds of scripts, "
         "and `make -C paper figures` runs only `scripts/make_exp04_figures.py`. Consolidation is pending (`audit/2026-10-27_repository-cleanup/repository-cleanup-plan.md`).", "",
         "| Asset (`paper/figures/`) | Used in | Generator |", "|---|---|---|"]
lines += [f"| `{a}` | {where} | {gen} |" for a, where, gen in out]
lines += ["", "Panel outputs of the redesign rounds are written with a manifest (script, input hashes, seed, size and font checks) under `results/figures/`. "
          "Older figures of superseded rounds are in `paper/figures/_archive/` or are still produced by the legacy scripts named in `audit/2026-10-27_repository-cleanup/proposed_figure_moves.csv`.", ""]
(W / "docs/figure-pipeline.md").write_text("\n".join(lines))
print(len(out), "assets;", sum(1 for _, _, g in out if g.startswith("none")), "without a recorded generator")
