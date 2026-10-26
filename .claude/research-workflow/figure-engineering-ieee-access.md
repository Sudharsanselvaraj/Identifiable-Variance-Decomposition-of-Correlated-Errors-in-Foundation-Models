# IEEE Access figure engineering (project-level procedure for stage S08)

Status of the source: no skill named "IEEE Access Figure Engineer" was found in this project, in `~/.claude/skills`, or in Claude Scholar at commit d394fb5. This file is a project-written procedure, not an installed skill. It is executed through `publication-chart-skill` and does not duplicate that skill's chart-selection or QA content; read `.claude/skills/publication-chart-skill/SKILL.md` and `references/publication-qa-checklist.md` first.

If the researcher supplies the Figure Engineer instructions, put them next to this file and make this one point to them; do not merge the two silently.

## Preconditions (stop if any fails)

1. S06 is `verified` and the figure's data file is one S06 validated. A plotting skill being available is not a reason to proceed.
2. The figure's claim is listed in the S07 report or the S03 ledger. A figure with no claim is not made.
3. `pubfig`/`pubtab` availability is recorded (`check_integration.py --probe`). If missing, ask before installing; otherwise use the skill's design-spec fallback and set S08 to `degraded`.

## Steps

1. **Inventory.** List every figure in `paper/src/ieee_access_manuscript.tex` and the supplement: file, caption, generating script, source data, citing passage. Write it to `docs/workflow/figure_inventory.md`.
2. **Evaluate.** Per figure: does it show the claim; units and axis labels; type size at final column width; legibility in greyscale; legend and label collisions; consistent colours and ordering across figures.
3. **Propose before changing.** Write the proposed change per figure and wait for approval. Do not regenerate figures that are already in a submitted PDF without approval.
4. **Statistical figures** come from real data through a script under `scripts/`, with a fixed seed where anything is resampled. Show uncertainty as the interval the analysis reported (name the method: jackknife, bootstrap, ...), not a recomputed one.
5. **Export.** Vector PDF (or SVG) for the manuscript, 300 dpi or higher PNG for preview. Embed fonts. Check the PDF with `pdffonts` for Type 3 fonts.
6. **Diagrams** (research design, pipeline) are drawn in an editable vector form (TikZ in the LaTeX source, or SVG) and kept as source. No raster-only diagrams.
7. **Validate.** Sizes against the IEEE Access column width (re-read the current author instructions, record URL and date); no clipping at the edges; every number in the figure matches the stats appendix; every interval has a stated meaning in the caption; labelled illustrative content is labelled.
8. **Preserve and document.** Keep the old script and figure in git history; append a change note (what, why, which data) to the figure inventory.

## Style limits

Restrained: white background, at most four hues, direct labels over legends where possible, no gradients, shadows, decorative icons or 3-D effects. A figure that cannot be tied to a defensible result or a method concept is dropped, not decorated.
