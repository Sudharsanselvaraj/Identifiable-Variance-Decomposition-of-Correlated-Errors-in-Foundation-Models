# 06 Redesign specifications for the next implementation phase

No figure was redesigned in this audit. Each specification states the claim, the data already on disk, the encoding, and a verification test. All values must continue to be read from committed files.

| ID | Target | Specification | Data | Test |
|---|---|---|---|---|
| F-01 | Fig. 6a | Keep the grouped forest. Reduce to the estimate, interval and status columns plus pair count; move "interval width" and "difference" columns to the caption or the supplement; raise minimum placed text to >= 6 pt by giving the panel a full text width or splitting the 12 pre-specified rows (Table IV) from the 17 post hoc rows | `prereg_12.csv`, `inference_audit.csv`, `R7/R9/fe8/item_null/revision2` | rows equal sources; every pre-specified row labelled P |
| F-02 | Figs. 6e + 6g | one panel: ECDF of 351 delete-one-root estimates and the variance-share bars of the twelve most influential roots; drop the k-removal inset or keep as a second small panel | `delete_one_root.csv`, `fe2_leave_k.csv` | shares sum and ECDF count (351) |
| F-03 | Fig. 6f | regenerate from the R10 bootstrap draws (seed 20261010) so the box, the violin and the text agree; report the Monte Carlo spread of the upper percentile | requires re-running `r10` with saved draws (needs approval) | percentile equals the text (11.4-19.6) |
| F-04 | Fig. 5d | keep, but draw the interval as a point with an interval bar; mark the three zero-excluding cells; add a row for the pre-specified phi outcome and WLS outcome so the timing evidence is complete | `fe5_gap0_specs.csv`, `outcome_audit.csv` | 28 cells + 2 outcome rows; D-03 resolved |
| F-05 | Figs. 5a + 5c | one heatmap pair sharing the gap-bin axis (all primary pairs; same-root pairs for the seven largest roots) | pair loader | counts equal sources |
| F-06 | Figs. 4a + 4b | one panel: density scatter with the split violins as a right-hand margin | pair loader | counts and medians unchanged |
| F-07 | Figs. 2a + 2c | one two-panel row (capability over time; concentration) | pair loader | Spearman and 39 / 37% unchanged |
| F-08 | Fig. 3e | remove or move to the supplement unless the author keeps it for presentation; if kept, state the threshold rule in the panel | `rd8_agreement` | - |
| F-09 | all panels | place at no less than 0.85 of the available width and re-check legibility at 100% in the compiled PDF; if the 20-page target is binding, drop merged panels (F-05, F-06, F-08) instead of shrinking | compiled PDF | minimum placed text size reported by `export_panel` manifests |
| F-10 | captions | one-sentence bold title + only what the panel needs; shared definitions (a_ij, S1, S2, jackknife) moved to a single list in Study Design | captions | no undefined symbol in any caption |
