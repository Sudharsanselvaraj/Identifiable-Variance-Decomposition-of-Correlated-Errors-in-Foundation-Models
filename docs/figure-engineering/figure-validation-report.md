# Figure validation report

Date: 2026-10-26. Branch `feat/figure-engineering` (nothing committed). Pipeline: `analysis/figures/` (scripts, tests), outputs in `results/figures/` (PDF, 300 dpi PNG, JSON manifest per figure, cached intermediate tables in `results/figures/data/`). Regenerate everything with `python3 -m analysis.figures.run_all` from the repository root (a few minutes; the bootstrap replicates are cached, delete `results/figures/data/fe2_bootstrap_*.csv` to resample).

## What was produced and where it is used

| ID | Question | Data and method | Output | In manuscript |
|---|---|---|---|---|
| FE1 overview | What was sampled; what can be identified | `model_flow.csv`, frozen pairs; descriptive | `results/figures/FE1_overview.pdf` | Not integrated (overlaps Figs. 1-2; Fig. 1 keeps its schematic) |
| FE2 inference | How uncertainty depends on the dependence unit | Eq. 2 OLS; dyadic (model, root), jackknife (normal, t), root bootstrap B=999 seed 20261026; variance Lorenz; leave-k-roots-out | `FE2_inference.pdf` | Replaces Fig. 8 (`fig:inference`) |
| FE3 distributions | Raw agreement by relation and gap | pair outcome a_ij; ECDF; delete-one-root jackknife of mean difference | `FE3_distributions.pdf` | Replaces Fig. 5 (`fig:gap`) |
| FE4 accuracy | Does the lineage gap persist along accuracy | hexbin; decile-binned means with root-jackknife intervals | `FE4_accuracy.pdf` | New, in the supplement (S6 area) with a paragraph in Sec. V-B |
| FE5 timing | Is the release-gap effect identified; how stable | support tables; 7 specifications x 4 samples (Stage E) | `FE5_timing.pdf` | Replaces Fig. 7 (`fig:timing`) |
| FE6 heterogeneity | Consistency across roots, capability, subjects | joint per-root regression; DerSimonian-Laird; committed subject results | `FE6_heterogeneity.pdf` | Replaces Fig. 11 (`fig:heterogeneity`) |
| FE7 specification curve | Estimates across every recorded specification | 52 rows of `prereg_12.csv`, `R7.csv`, `R12.csv` (no refitting) | `FE7_spec_curve.pdf` | Replaces Fig. 6 (`fig:forest`) |
| FE8 influence | Roots and data checks that move the estimate | `delete_one_root.csv`, `inference_audit.csv`, `followup.csv`, `R12.csv`, FE2 | `FE8_influence.pdf` | Replaces Fig. 10 (`fig:influence`) |

Retained unchanged because they regenerate from repository scripts: Figs. 2, 3, 4, 9. Fig. 1 retained (no generator; schematic). The superseded PDFs (`fig_v2_spec_curve.pdf`, `fig_timing.pdf`, `fig_inference.pdf`, `fig_robustness_influence.pdf`, `fig_heterogeneity.pdf`, `fig_v2_ridgeline_gap.pdf`) were not deleted. The new figures fix the earlier provenance gap (P-01) for those six; Fig. 1 still has none.

## Tests (actual results, this session)

| Suite | Command | Result |
|---|---|---|
| Figure invariants (19 tests) | `python3 -m pytest analysis/figures -q` | 19 passed |
| Existing project tests | `python3 -m pytest -q -m "not slow"` | 81 passed, 2 deselected |
| Workflow integration tests | `python3 -m pytest scripts/scholar -q` | 19 passed |

What the figure tests check: FE2 estimates and SEs equal `inference_audit.csv`; leave-two-out 15.95 equals Stage D; 999 bootstrap replicates; p-value functions at known points; FE3 counts 711/1,004/259/45/1 summing to 2,020 and 173,755, means equal an independent float64 computation, jackknife helper equals brute-force leave-one-out; FE4 bins partition all pairs; FE5 pre-specified jackknife row equals `inference_audit.csv`; FE6 reproduces the committed random-effects pool (16.62, SE 2.12, tau 7.89, 16 of 17 roots, 63 roots); FE7 contains exactly the 52 recorded specifications with finite estimates inside their intervals; FE8 rows equal their sources; every manifest's input hashes still match the files; every PDF embeds fonts, has no Type 3 fonts and is at most 7.3 in wide.

## Findings during validation

- Two figures were wider than the IEEE Access page after tight cropping (FE1 8.8 in, FE5 7.9 in) because of long labels; fixed (now 7.1 and 7.0 in). The width test caught this.
- A first FE3 test failed because the stored pair outcome is float32; the figure code computes in float64 and the test now compares against float64.
- The per-root regression identifies the root excluded from the committed random-effects pool: `smol_llama-220M-GQA` (10 same-root pairs, non-positive variance estimate). This resolves audit item N4 (17 roots with >= 10 pairs, 16 pooled).
- Visual inspection of the exported PNGs found and fixed legend/annotation overlaps in FE2, FE3, FE5, FE6 and FE8, a wrong tick-label state in FE4, and a misleading truncated-bar encoding in FE1 (bars replaced by dots). There is no automated overlap test; the check is a manual look at each final PNG at full resolution, not a print proof.

## Statistical validity notes per figure

- FE2: intervals are sensitivity displays for the same coefficient, not a validity guarantee; the effective number of clusters is about 2 (primary), so every interval rests on very few independent roots. The t degrees of freedom are the number of roots contributing same-root pairs minus one (62 primary, 107 expanded). The bootstrap curve uses the percentile construction. Post hoc.
- FE3: descriptive; unadjusted; the 6-11 bin has 45 same-root pairs and the >= 12 bin one, marked in the figure.
- FE4: binned means are not a regression; the gap is not adjusted; several same-root deciles have few pairs and show wide intervals. Descriptive, post hoc.
- FE5: seven specifications, none selected; the overlap-weighted intervals are wide (effective reference size 1,118 in S2) and are shown in full; weights held fixed inside the jackknife. Post hoc.
- FE6: per-root and per-subject intervals are model-level dyadic (known to be too narrow; stated in the figure); roots with fewer than 10 pairs have no usable variance and are shown without intervals; subject groups come from the project's MMLU category map (STEM 19, humanities 13, social sciences 12, other 13), which follows the standard MMLU categories but whose source is not cited in the repository.
- FE7: the space is the union of the three result files, not an exhaustive grid; the no-accuracy estimates are a different estimand and are labelled; standard-error types are not merged.
- FE8: all rows read from files; the uploader definition in `followup.csv` (140 same-root same-uploader pairs) differs by one from the namespace count used in the text (139).

## Manuscript integration status

- Six figure blocks replaced, captions rewritten to name panels, n, interval methods and status; panel reference corrected (`fig:inference` b -> c); one paragraph added in Sec. V-B for FE4 (numbers from `fe4_bins_*.csv`); FE4 added to the supplement. Backup of the pre-integration source: `audit/2026-10-26_full-manuscript-repair/backup_before_repair/ieee_access_manuscript_before_figure_integration.tex`.
- Compiled with `pdflatex` (twice) in a scratch directory: manuscript **20 pages** (was 18), supplement 27, no undefined references, same overfull-box count as before. The official IEEE Access page recommends fewer than 20 pages; 20 is at the limit. Options that cut it: move Fig. 6 or Fig. 10 to the supplement, or return Fig. 5 to a single-column figure.
- `paper/build/` PDFs were not overwritten.

## Evidence map for the main claims

| Claim | Supporting analysis | Figure / table | Limits |
|---|---|---|---|
| Related models agree about 13 points more on wrong options | Eq. 2, pre-specified, 12 fixed analyses | Table IV, Fig. 6 (FE7) | Observational; interval rests on very few independent roots (FE2) |
| The association is not driven by one root | leave-one-out, leave-k-out | Figs. 8, 10 (FE2, FE8) | Estimate rises when top roots are removed; pair-weighted vs root-weighted differ (FE6a) |
| It appears in every subject and capability stratum | per-subject and per-stratum regressions | Fig. 11 (FE6) | Model-level intervals too narrow; low-accuracy stratum imprecise |
| The gap persists along the accuracy axis | binned means | FE4 (supplement) | Descriptive; not adjusted for gap |
| Release timing: no stable evidence | pre-specified model and seven sensitivity specifications | Figs. 5, 7 (FE3, FE5), Fig. 6b | Reference group small and different in accuracy; post hoc specs; sign unstable |
| Closer relatives agree more | tree-distance dose-response | Fig. 9 (unchanged) | Post hoc; small roots over-represented at short distances |

Claims that cannot be verified from this repository: effects on ensemble accuracy, error categories, calibration (no such outputs exist), and any statement about the generator of Fig. 1.

## Not done

FE9 (lineage tree), integration of FE1, per-gap-bin counts in Table II, regeneration of Fig. 1, an automated label-overlap check, a print-size proof, and any new experiment. Items needing the authors are listed in `audit/2026-10-26_full-manuscript-repair/final_readiness_report.md` (not yet written; Stages I and J of the earlier repair remain open).
