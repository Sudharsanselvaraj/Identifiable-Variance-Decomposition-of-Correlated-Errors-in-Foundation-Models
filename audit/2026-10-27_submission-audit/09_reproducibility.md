# 09 Methods, reproducibility and research integrity

## Can an independent researcher reproduce the main analysis?
Yes in principle, with effort: the README lists the commands; frozen model lists (`datasets/ollb/frozen/*.csv`) and scripts are committed; the item-level answer files are not redistributed (the leaderboard details declare no licence) and must be re-downloaded (about 11 GB read, `scripts/download_ollb_v1.py`) and checked against recorded hashes. Environment pinned in `pyproject.toml` (Python >= 3.11; numpy 2.1.3, scipy 1.17.1, pandas 3.0.5, statsmodels 0.14.6, matplotlib 3.9.2, huggingface_hub 0.36.2, pyarrow 25.0.0). No GPU needed.

## Which claims are reproducible from the committed artefacts alone?
- Without downloads: all tables (via `make_exp04_tables.py`) and 14 of the 20 older figures (README); every number in the manuscript that I traced to a result CSV (45 claims; 05).
- With downloads: the pair-level analyses, the six pair-data figures and all of Figs. 2-6 panels built from the pair loader.
- Not reproducible from the repository alone: the correctness of the extracted answers (needs the public source) and the chronology (needs trust in git dates).

## Findings
1. **Seeds and provenance of resampling results are inconsistent (D-01).** R10 (seed 20261010) feeds the text; the figure pipeline (seed 20261026) feeds Figs. 5e and 6f violins; the captions cite the latter. Two 999-draw bootstraps disagree at the upper percentile (18.2 vs 19.6).
2. **Test scope.** The default pytest path covers `src/lineage_era` only; the 60 figure tests live under `analysis/figures` and are not in `testpaths`. They check plotted values against source rows but cannot catch a mismatch between a source row and the manuscript text unless a test encodes that comparison (D-01 would not have been caught).
3. **Stale supplement.** The built supplement predates the latest main-text edits (D-09).
4. **No licence.** No `LICENSE` file at the repository root; MIT is "proposed, pending co-author and institutional approval" in the checklist. The Data Availability statement is otherwise explicit about what is and is not released.
5. **Script-vs-manuscript consistency.** The 12 pre-specified analyses reproduce the committed outputs to 1e-16 (script's own diff). This verifies determinism, not that the manuscript's description matches the model; the manuscript's equations match the plan document.
6. **Preregistration.** The plan, three amendments and results are dated 9 Oct 2026 11:27-15:55 in git; no independent registry. The manuscript calls it "pre-specified" and says "not externally registered". Unverified lead (from the author's project notes, not checked in the repository): the repository history was rewritten once before (an unlicensed metadata file was removed); the manuscript relies on commit times as chronology and does not disclose a rewrite (D-06).
7. **Deviation records.** Amendments 1-3 are documented in the plan; Table III lists run-after-review and post hoc analyses; analyses promised and not run (v2 replication, per-model decomposition) are listed as "Not done". Good practice.
8. **AI-assisted analysis.** The Acknowledgment states that an AI assistant wrote and debugged the analysis code and ran a pre-submission audit including a re-implementation of the main estimator. That re-implementation is evidence of independent checking only if its code and outputs are kept; `audit/outputs/independent_*.json` exist; not inspected in this pass.

## What was not done
No expensive analysis was re-run. The answer files were used only through the committed pair loader (read-only) for the recomputations in 05.
