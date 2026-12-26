# Remediation changelog (16 Oct 2026)

Branch `fix/master-audit-remediation` (from `main` @ `b9dd314`). Source of truth: `MASTER_ISSUE_REGISTER.csv`.
Every "old → new" value below was produced by re-running the code; nothing was typed in by hand.

**Tests:** `pytest` → **83 passed** (the expected 79 plus 3 in `src/lineage_era/test_item_map.py` and 1 in `src/lineage_era/test_fetch_reference.py`).
`python3 audit/tools/repro_gate_limit.py` still raises `not_the_validated_file` (the swapped-file defense from PR #6 intact).
`python3 scripts/check_bibliography_order.py` → `OK: 40 references in first-citation order`.

## P1

| ID | What changed | Old → new | Files | Regenerated |
|---|---|---|---|---|
| **MA-01** | Redux flags are now assigned through a leaderboard-item → `cais/mmlu`-row map built from the leaderboard's own question text (14,042 items; 0 unmatched; 0 gold mismatches; only 54 positions coincide with the `cais` order). R12 re-run. | Primary, flagged items removed: **13.39 [10.87, 15.91] → 13.50 [10.99, 16.00]** (Table V 13.4 → 13.5; same-month +0.0039 → +0.0034). Primary, "ok" items only: 13.30 → **13.38** (13.3 → 13.4). Primary, Redux items only: 13.07 → **12.87** (13.1 → 12.9). Other samples: primary S2 12.06/11.94/11.75 → 12.15/12.03/11.59; expanded 12.81/12.97/12.80 → 12.89/13.08/12.69; expanded S2 12.25/12.36/12.22 → 12.33/12.49/12.15 (flagged removed / ok only / Redux only). "All items" rows unchanged. Counts (5,698 matched; 369 erroneous; 5,329 ok) unchanged. Independent code reproduces all twelve rows. | `scripts/run_exp04_revision3.py` (`redux_flags`), **new** `scripts/build_item_map.py`, **new** `datasets/ollb/item_cais_row.csv`, `results/exp04_revision3/R12.csv`, `paper/tables/tab_robust.tex`, `tab_revision3.tex`, `paper/src/ieee_access_manuscript.tex` (Sec. V-E), `paper/src/supplement.tex` (S6), **new** `src/lineage_era/test_item_map.py` | Table V, Table SXI, all PDFs |
| **MA-02** | Clean-room reproduction | **RESOLVED, after finding and fixing MA-24.** Fresh clone of `main` @ `b9dd314`, empty data folder, documented pipeline: metadata, roster, frozen lists, seed-0 sampling all exit 0; first full download exit 0 but validation **976 of 977** (exit 1) and the expanded sample had 927 models, pre-specified diff 9.3e-4 (primary unaffected). Cause and fix: MA-24. After the fix the resumed download gave 977 validated (973 files on this case-insensitive disk): `per_model.csv` **byte-identical** to the committed manifest (1,018 rows, `pred_sha256` of all 977 vectors), `validation_report.py` exit 0, `run_exp04_final.py` max \|diff\| 9.9e-17 with every exploratory output matching; largest numeric difference in the 12 regenerated `summary.json` files 0.0 (they gain a `not_the_validated_file` counter that PR #6 added after they were last written). | none | none |
| **MA-03** | **NOT DONE: needs you.** The draft says it must not become `LICENSE` until every co-author and both institutions approve, and its copyright-holder line is an unfilled placeholder; I will not invent either. | - | - | - |
| **MA-04** | Version pin and history paragraph | `manuscript-v3` on `release/manuscript-v3` → `submission-candidate`; the "history kept privately / git bundle" paragraph deleted and replaced by a statement that the full history is public. MMLU-Redux "fetched separately" → tracked, CC BY 4.0. | `docs/REPRODUCIBILITY_CHECKLIST.md`, `README.md` | none |
| **MA-05** | AI disclosure | "Claude Opus 5.5 … October 2026" → **Claude Opus 5 (Aug 2026), Claude Opus 5.5 and Claude Sonnet 5.5 (Oct 2026)**, with the sections drafted and the level of use; reference [38] → [4] (it is now first cited in Section I) with all three models. Added after review of the IEEE Access guideline: **each AI-drafted section now carries a citation to the system** (Sections I-VIII; the supplement). Acronym "AI" defined at first use. | `paper/src/ieee_access_manuscript.tex`, `paper/src/supplement.tex` | IEEE, master, supplement PDFs |
| **MA-06** | **NOT DONE: needs you.** Degrees for Shree Harish V and Lavanya R and an ORCID are not in any file. | - | - | - |

## P2

| ID | What changed | Old → new | Files |
|---|---|---|---|
| MA-07 | Fig. 11 redrawn: spacer column between panels (b) and (c), two-line tick labels, panel-(c) title shortened, one-column legend (three iterations; first attempt clipped the title and collided the legend, both fixed). Rendered and inspected: no collisions. | tick collisions → none | `scripts/make_exp04_figures.py`, `paper/figures/fig_heterogeneity.pdf` |
| MA-08 | Page 17 | about 85% blank → carries references 30-40 and all six biographies; no forced break | (side effect of the other edits) |
| MA-09 | Li, Sarna & Lin (arXiv:2502.03937) and Bradley (arXiv:2411.01539) added to Sec. II and the references; novelty sentence unchanged. Their content was read before it was described. Bibliography reordered to first-citation order (new tool). | 38 → 40 references | `ieee_access_manuscript.tex`, **new** `scripts/check_bibliography_order.py` |
| MA-10 | README banner naming the current paper; **new** `docs/TERMINOLOGY_NOTE.md`; banner on 20 historical documents; live docstrings and the checklist reworded to "pre-specified". **Not done:** repository rename (your standing rule) and the Zenodo DOI (needs your account). String literals that are data keys ("(pre-registered)") and the dated Exp04 plan were deliberately left untouched. | ~125 occurrences, 40 files | `README.md`, `docs/`, 5 script/module docstrings |
| MA-11 | Sec. V-G now states the per-subject specification | clause added | `ieee_access_manuscript.tex` |
| MA-12 | **New** `datasets/mmlu_redux/README.md` (source, CC BY 4.0, citation, change log; content verified identical to upstream) | - | docs |
| MA-13 | Relaxed float parameters in the master generator | master 26 → **25 pages**; pages whose content spans under 75% of the text height: 4 (pp. 7, 10, 18, 20) → **0** | `scripts/make_master_manuscript.py` |

## P3

| ID | Status |
|---|---|
| MA-14 | **Skipped.** Tried changing one float; the void moved from page 12 to page 13 with no net gain. Page 15 is inherent to the rotated Table SXVIII. |
| MA-15 | Done: IV-E, V-E and S6 report 11.4-19.6 (999 draws) and 11.4-18.8 (20,000 draws; block upper bounds 18.6-19.4). |
| MA-16 | Done: note added to S1 (optimiser stops short in 0-15% of replicates; RMSEs change by at most 0.02). Correction to my earlier register: the maximum difference is 0.02, not 0.015. |
| MA-17 | Done: reference now reads "all versions; latest release v0.4.13, 2026". |
| MA-18 | Done: the 73.4/56.4 and 73.1/42.0 figures are now stated to be different sets of pairs. |
| MA-19 | Done: "does not change appreciably in these data". |
| MA-20 | Checked: abstract 239 words (limit 250). The parenthetical acronym was also removed from the abstract (IEEE template: no abbreviations). |
| MA-21 | Checked: the result, table and ledger maps already mark the permutation test, N2, scaling curve and config check as unverified/committed-only; no document implied otherwise. |


## New finding from the MA-02 run: MA-24 (P1, fixed)

`fetch_v1.reference()` built its shared cache without a lock. With 8 download threads a second thread could see the cache half built and return `row_count_mismatch` for a sound model; the download script still exited 0 and the validation report exited 1. A deterministic regression test (`src/lineage_era/test_fetch_reference.py`) **fails on the old code** (concurrent callers received caches of 1, 3, 5, 7 … subjects instead of 57) and **passes after the fix** (cache built under a lock and published atomically). Files: `src/lineage_era/ollb/fetch_v1.py`, `src/lineage_era/test_fetch_reference.py`, `docs/REPRODUCIBILITY_CHECKLIST.md`.

## Regressions found and fixed along the way

* My own PR #6 edit cited MMLU in the Introduction ahead of its bibliography slot, so reference numbers were out of order from [4]; fixed by removing the early citation and adding the order-check tool.
* New acronyms flagged by a first-use scan (STEM, SHA-256) were defined.

## Added from the IEEE Access guidelines (not in the audit)

`submission/` folder (README, checklist, cover-letter draft, list of what only the authors can supply) and `submission/ieee_access/` generated by `scripts/build_submission_folder.py` (upload files, flat source, portal answers, checks). Abstract 239 words; 7 keywords; 17 pages; files 0.7-1.2 MB each; class files byte-identical to the official 13 May 2026 template.

## Re-stated GO / NO-GO (after remediation)

```
SCIENCE: GO
LAYOUT: GO (IEEE: no dead page; master: float voids fixed; supplement pp. 12 and 15 remain, P3)
FIGURES: GO (Fig. 11 fixed and inspected)
TABLES: GO (Table V and Table SXI Redux rows corrected and independently reproduced)
STATISTICS: GO
REPRODUCIBILITY: GO AFTER MA-03 (clean-room run verified; licence needs the authors)
REFERENCES: GO
IEEE FORMAT: GO AFTER MA-06 (two degrees, ORCID)
OVERALL: GO AFTER P1 FIXES

P0 ISSUES REMAINING: none
P1 ISSUES REMAINING: 2 - MA-03 (licence: co-author/institution approval and copyright holder), MA-06 (degrees for two authors; ORCID of the submitting author)
Pending confirmations (not defects): MA-05 model list for 2-5 Aug and 16 Aug-16 Sep (no logs); MA-10 repository rename and Zenodo DOI
P2 remaining: MA-10 (partial). P3 skipped: MA-14.

FINAL VERDICT: GO AFTER P0+P1 FIXES  (blocked only on author input)
```

## PDFs against the 16 Oct versions

Page counts: IEEE 17 → 17; supplement 16 → 16; master 26 → 25. The tables below list, for each page, whether its text differs and which edits are visible on it.


#### IEEE manuscript: 17 -> 17 pages

| page | text differs from the 16 Oct page | edits visible on this page |
|---|---|---|
| 1 | yes | AI-assistance citation; Abstract acronym removed |
| 2 | yes | AI-assistance citation; Li-Sarna-Lin / Bradley (MA-09); 73.4% vs all-pairs means (MA-18) |
| 3 | yes | AI-assistance citation |
| 4 | yes | reflow and citation renumbering from earlier edits |
| 5 | yes | AI-assistance citation |
| 6 | yes | reflow and citation renumbering from earlier edits |
| 7 | yes | bootstrap 20,000 draws (MA-15) |
| 8 | yes | reflow and citation renumbering from earlier edits |
| 9 | yes | AI-assistance citation |
| 10 | yes | bootstrap 20,000 draws (MA-15) |
| 11 | yes | reflow and citation renumbering from earlier edits |
| 12 | yes | Redux 13.5 / 13.4 in text (MA-01) |
| 13 | yes | AI-assistance citation; per-subject specification (MA-11) |
| 14 | yes | AI-assistance citation; wording (MA-19) |
| 15 | yes | AI-assistance citation; Fig. 11 redrawn (MA-07) |
| 16 | yes | AI-assistance citation; AI disclosure and reference [4] (MA-05); Li-Sarna-Lin / Bradley (MA-09) |
| 17 | yes | harness reference (MA-17) |

#### Supplement: 16 -> 16 pages

| page | text differs from the 16 Oct page | edits visible on this page |
|---|---|---|
| 1 | yes | AI-assistance citation; REML optimiser note (MA-16) |
| 2 | no | - |
| 3 | no | - |
| 4 | no | - |
| 5 | no | - |
| 6 | no | - |
| 7 | no | - |
| 8 | yes | item-matching sentence (MA-01) |
| 9 | yes | bootstrap 20,000 draws (MA-15) |
| 10 | no | - |
| 11 | no | - |
| 12 | no | - |
| 13 | no | - |
| 14 | no | - |
| 15 | yes | AI disclosure and reference [4] (MA-05) |
| 16 | no | - |

#### Master: 26 -> 25 pages

| page | text differs from the 16 Oct page | edits visible on this page |
|---|---|---|
| 1 | yes | Abstract acronym removed |
| 2 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 3 | yes | AI-assistance citation; Li-Sarna-Lin / Bradley (MA-09) |
| 4 | yes | AI-assistance citation; acronyms defined (SHA-256, STEM) |
| 5 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 6 | yes | acronyms defined (SHA-256, STEM) |
| 7 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 8 | yes | AI-assistance citation |
| 9 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 10 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 11 | yes | bootstrap 20,000 draws (MA-15) |
| 12 | yes | AI-assistance citation |
| 13 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 14 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 15 | yes | bootstrap 20,000 draws (MA-15) |
| 16 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 17 | yes | Redux 13.5 / 13.4 in text (MA-01) |
| 18 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 19 | yes | per-subject specification (MA-11) |
| 20 | yes | AI-assistance citation; Fig. 11 redrawn (MA-07) |
| 21 | yes | AI-assistance citation; wording (MA-19) |
| 22 | yes | AI-assistance citation |
| 23 | yes | AI-assistance citation; AI disclosure and reference [4] (MA-05); Li-Sarna-Lin / Bradley (MA-09) |
| 24 | yes | reflow (relaxed float parameters, MA-13) and earlier edits |
| 25 | yes | harness reference (MA-17) |
