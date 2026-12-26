# Licensing notes (prepared 2026-10-09; updated 2026-10-27)

## Code licence: Apache-2.0 (selected 2026-10-27)
On 2026-10-27 the submitting author instructed that the repository use the Apache License 2.0. `LICENSE` holds the standard text unmodified (no copyright-holder line was filled in; the holder is still an open question below). The earlier MIT draft was removed. The license covers the authors' original code and documents; `THIRD_PARTY.md` lists what it does not cover. The items below were required by the earlier plan and are **not verified in this repository**; they remain the authors' responsibility:

- [ ] every co-author approves (Sudharsan S, S. Kanaga Suba Raja, Shree Harish V,
      Chin-Shiuh Shieh, Mong-Fong Horng, Lavanya R);
- [ ] SRM Institute of Science and Technology and National Kaohsiung University of
      Science and Technology IP / open-source policies are checked (they may
      determine the copyright holder);
- [ ] the copyright line is filled in.

## Runtime dependencies (not redistributed)
numpy, scipy, pandas, statsmodels (BSD); matplotlib (PSF-based); tabulate, pytest
(MIT); pyarrow, huggingface_hub, requests (Apache-2.0). All permissive and
installed separately; compatible with an Apache-2.0 licence for our code.

## Excluded from the code licence (third-party material in the repository)
| Path | Owner / terms | Action needed |
|---|---|---|
| `paper/support/`, `docs/07_Paper/ieeeaccess_support/`, `IEEEtran.cls` | IEEE Access LaTeX template: class, bibliography style, fonts (`.pfb/.tfm/.map/.fd`), logos and placeholder author images | Check the template's redistribution terms (especially the fonts) before publishing the repository; otherwise remove and document how to obtain the template |
| `datasets/kim/` | Kim et al., CC BY 4.0 | Keep with attribution |
| `datasets/ollb/roster.csv` | derived from `datasets/kim/hugging_face.csv` (CC BY 4.0) | Keep with attribution |

## Third-party data not redistributed
| Data | Terms | Handling |
|---|---|---|
| Open LLM Leaderboard (v1) per-item details | none declared | regenerate: `scripts/download_ollb_v1.py` |
| Open LLM Leaderboard (v1) contents metadata | none declared | regenerate: `scripts/fetch_v1_contents_meta.py`; full frozen lists rebuilt by `scripts/rebuild_frozen_lists.py` (hash-verified) |
| MMLU | MIT | not copied |

Exact private copies of the regenerated inputs, with SHA-256 hashes and retrieval
dates, are kept outside version control in `private/exp04_input_snapshot/`.

## Still to decide
- Per-model aggregate accuracies derived from leaderboard predictions appear in
  `results/exp04_validation/per_model.csv` and `datasets/ollb/fetch_v1_log.jsonl`.
  They are computed statistics rather than copied records, but come from data with
  no declared licence; decide before publishing.
- The manuscript's own licence is set by the publisher's copyright form.
- **Dataset release checklist (27 Oct 2026).** Removed from the tree: `datasets/eval_samples/` data, `datasets/eval_samples.sim/`, `datasets/kim/`. Kept, **final approval still needs the authors' sign-off**: the Hub metadata and lineage caches and frozen lists in `datasets/ollb/` (public Hub metadata and model names, needed to reproduce the sample without a network round trip; the source declares no license), `datasets/mmlu_redux/` (CC BY 4.0, attribution kept) and the derived per-model accuracies in `results/exp04_validation/per_model.csv`. If the authors decline, remove those paths and rely on the fetch scripts.
- **Data removed (27 Oct 2026).** `datasets/eval_samples/`, `datasets/eval_samples.sim/`, `datasets/kim/` and the template placeholder photos `paper/figures/author*.png` were removed from the tree (rights unresolved); they stay in git history. `datasets/DATA_SOURCES.csv` records each.
- **Release boundary (27 Oct 2026).** The manuscript, supplement and submission package were removed from the tree; they are not part of any release until the authors approve. No licence is selected: the MIT draft is not in effect, and the IEEE support files in `paper/support/`, the root `IEEEtran.cls` and the dataset scope remain open (`audit/2026-10-27_repository-cleanup/release_scope_and_rights_review.md`).
