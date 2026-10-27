---
name: ieee-figure-engineering
description: Use when auditing, redesigning or generating statistical figures for the IEEE Access manuscript in this repository. Routes work through the project's reproducible figure pipeline (analysis/figures), the figure-engineering documents, and publication-chart-skill, with data-validation gates. Project-level; not part of Claude Scholar.
---

# IEEE Access figure engineering (project skill)

This skill is a thin wrapper. It does not replace `publication-chart-skill`; read that skill's QA checklist for chart choice and export checks.

## Before generating anything

1. Confirm S06 (statistics) is verified in `docs/workflow/workflow_state.json`, or state that figures are built from committed result files whose provenance is recorded in the manifest. Do not plot unvalidated data.
2. Read `docs/figure-engineering/reference-image-analysis.md` (design system, unsuitable techniques), `current-figure-audit.md` and `figure-portfolio.md`.
3. Propose the figure (question, data, method, unit, uncertainty, risks) before building it.

## Build

- Put new figures in `analysis/figures/<id>.py` using `style.py` (fixed palette, 7.16 in width, embedded TrueType fonts), `data.py` (reads the project's pair loader and committed results) and `stats.py`.
- Each script ends with `style.save(...)` which writes PDF, 300 dpi PNG and a manifest with input hashes, seed, git commit.
- Never type values into a script; read them from files. Fail loudly on missing input. Fixed seeds for any resampling.
- Add invariant tests to `analysis/figures/test_figures.py` (data equals source; counts reconcile; manifest hashes; fonts; width).

## Validate and integrate

Run `python3 -m analysis.figures.run_all`. Inspect every exported PNG at full size (labels, overlaps, clipping, units, interval meaning). Only then copy the PDF to `paper/figures/` and update the caption (panels, n, interval method, post hoc status). Rebuild the manuscript in a scratch directory and check page count against the IEEE Access recommendation.

## Limits

Mark exploratory or post hoc analyses as such. Do not claim a figure is publication-ready until data, statistics, rendering and manuscript integration are checked. Research-integrity rules: `.claude/rules/research-integrity.md`.
