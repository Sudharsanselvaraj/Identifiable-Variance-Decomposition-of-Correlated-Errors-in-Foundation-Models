# Terminology: "pre-registered" versus "pre-specified"

The manuscript says the analysis plan was **pre-specified, not pre-registered**: it was written
and dated in this repository before any pair outcome was computed, but it was **not deposited
with an external registry**. Its chronology rests only on commit times (see
`docs/REPRODUCIBILITY_CHECKLIST.md`, Section 5), which an author can set.

Older files in this repository use the word "pre-registered" loosely for the same thing: a dated,
version-controlled plan. Where it appears:

* **Documents about the withdrawn per-model study** (August 2026; `docs/history/withdrawn-per-model-study/00_Project`, `docs/05_Experiments/Exp02_*`,
  `docs/history/withdrawn-per-model-study/06_Results`, `docs/07_Paper`, `docs/08_Reviews`, `docs/history/withdrawn-per-model-study/10_Population`, `docs/history/withdrawn-per-model-study/CLAIM_AUDIT.md`,
  `docs/history/withdrawn-per-model-study/EVIDENCE_MATRIX.md`). They are kept unchanged as records and carry a banner pointing here.
* **The Exp04 plan** (`docs/05_Experiments/Exp04_Leaderboard_Lineage_Era.md`) and result labels written by the
  analysis scripts (for example `prereg_12.csv`, and the strings "(pre-registered)" in output tables). They are left
  unchanged because they are file names and join keys, and because the plan must stay as it was dated.
* **Commit messages**, which cannot be changed.

Read every such use as "pre-specified in a dated, version-controlled plan; not externally registered".
