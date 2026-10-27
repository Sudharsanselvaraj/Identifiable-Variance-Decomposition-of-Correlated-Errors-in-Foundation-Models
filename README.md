# Lineage and Release Timing in Correlated Errors of Open-Weight Language Models

Code, frozen sample lists and analysis outputs for the paper *Lineage and Release Timing in Correlated Errors of Open-Weight Language Models: A Pair-Level Study* (prepared for submission to IEEE Access).

> The repository name refers to an earlier per-model variance-decomposition study, whose findings were withdrawn. It is not the subject of this paper. [RESEARCH_STATUS.md](RESEARCH_STATUS.md) lists which files belong to the current study and which are kept as history.

## Summary

When two open-weight language models are both wrong on a question, how often do they choose the same wrong option, and is that tied more to shared ancestry or to release timing? We rebuilt item-level predictions on the Massive Multitask Language Understanding (MMLU) benchmark for 977 Open LLM Leaderboard models and analyzed model pairs.

- **Lineage.** In the primary sample (590 models, 173,755 pairs), models descended from the same declared base model choose the same wrong option **13.3 percentage points** more often than unrelated models of equal accuracy and release gap (delete-one-root jackknife 95% CI 10.8–15.8; root bootstrap 11.4–19.6). In the expanded sample (928 models) the difference is 12.7 points (11.0–14.5). The interval rests on few independent roots: one root carries 69% of the jackknife variance.
- **Release timing.** Under the pre-specified model, same-month pairs agree 0.4 points more than pairs uploaded a year or more apart (jackknife CI −0.5 to +1.3). We found no stable association; secondary analyses disagree on its sign.
- **Scope.** The study is observational, covers one benchmark and a self-selected population of community fine-tunes from 2022 to 2024, and does not evaluate ensembles.

## Repository layout

| Path | Contents |
|---|---|
| `paper/` | Figure and table assets, the `make tables figures` targets and IEEE support files (see `paper/README.md`); the manuscript source is not included |
| `src/lineage_era/ollb/` | Leaderboard pipeline: Hub metadata, lineage resolution, extraction and validation, simulation check, analysis |
| `src/lineage_era/analysis/` | Per-model precision analysis used in the withdrawn study and in supplement S1 |
| `analysis/figures/` | Reproducible figure pipeline and the tests that tie figures and text to the result files |
| `scripts/` | Entry points for every analysis, table and figure |
| `results/` | Committed outputs from which every reported number is generated |
| `datasets/ollb/frozen/` | Frozen model lists (public versions) |
| `docs/05_Experiments/` | Analysis plan and its three dated amendments |
| `docs/08_Reviews/` | Revision log, including errata |
| `audit/` | Audit and review records |

## Installation and tests

```bash
git clone https://github.com/Sudharsanselvaraj/Identifiable-Variance-Decomposition-of-Correlated-Errors-in-Foundation-Models.git
cd Identifiable-Variance-Decomposition-of-Correlated-Errors-in-Foundation-Models
python -m pip install -e ".[test,ollb]"
python -m pytest -m "not slow"      # package tests
python -m pytest analysis/figures   # figure and text-consistency tests
```

Tables and most figures need only the committed results. Six figures are drawn from pair-level data and also need the rebuilt frozen lists and validated answer files (see below).

```bash
make -C paper tables figures
make figures        # single driver for the current figures (needs the frozen inputs; docs/figure-pipeline.md)
make source-zip    # release source ZIP of HEAD, checked against the release boundary
```

The manuscript, supplement and submission package are not part of this repository while the release scope is under review. `make paper`, `make submission` and the figure/text tests need the manuscript source and stop with a message when it is absent.

## Full reproduction from the public source

The leaderboard's per-item files declare no license, so they are regenerated rather than redistributed. Each step verifies its inputs against recorded SHA-256 hashes.

```bash
python scripts/fetch_v1_contents_meta.py      # leaderboard metadata
python -m lineage_era.ollb.roster_v1          # lineage roster
python scripts/rebuild_frozen_lists.py        # frozen samples, checked against recorded hashes
python scripts/compare_rosters.py             # re-draws the samples (seed 0, at most 40 per root)
python scripts/download_ollb_v1.py            # reference model first, then the answer files (about 11 GB)
python scripts/validation_report.py           # per-model validation manifest
python scripts/run_exp04_final.py             # pre-specified analyses and audits
python scripts/run_exp04_item_null.py         # item-difficulty-aware nulls
python scripts/run_pair_gate_audit.py --population primary --cap 40 --reps 500
python scripts/run_exp04_revision2.py         # timing, dose-response, CAPA and data-quality checks
python scripts/run_exp04_heterogeneity.py     # heterogeneity, lineage detection, descriptives
python scripts/build_item_map.py              # leaderboard item -> cais/mmlu row map
python scripts/run_exp04_revision3.py         # flexible accuracy, item fixed effects, bootstrap, MMLU-Redux
python scripts/run_exp04_matched_followup.py  # accuracy-matched pairs
python scripts/run_exp04_audit_followup.py    # largest-root influence, same-uploader control
python -m analysis.figures.unified_bootstrap  # saved bootstrap draws (seed 20261010, 999 draws)
python -m analysis.figures.jackknife_outcomes # jackknife intervals for the WLS and phi outcomes
make -C paper tables figures
```

See [`docs/REPRODUCIBILITY_CHECKLIST.md`](docs/REPRODUCIBILITY_CHECKLIST.md) for the environment and seeds.

## Status of the analyses

A dated analysis plan in this repository fixed the outcome, the pair model, the sample rules and a simulation check before any pair outcome was computed. Three dated amendments followed (leaderboard version, populations and cap, and two sensitivity analyses); the third was informed by per-model accuracies, not pair outcomes. The plan was not deposited with an independent registry, so we call it pre-specified, not pre-registered ([terminology note](docs/TERMINOLOGY_NOTE.md)). The order of events rests on commit dates; the repository history was rewritten once on 9 October 2026 only to remove one unlicensed metadata file (the pre-rewrite history is kept on the branch `backup/pre-history-rewrite`). Every analysis added later is labeled exploratory or post hoc in the paper (Table III).

## Data availability and license

- **Code and documentation.** Apache License 2.0 (`LICENSE`), chosen on 2026-10-27 at the submitting author's instruction. It covers the authors' original code and documents only; third-party material keeps its own terms (`THIRD_PARTY.md`, `docs/release/LICENSING_NOTES.md`).
- **Leaderboard data.** The per-item details and metadata declare no license, so the derived answer files and three copied metadata fields are not redistributed. The scripts rebuild them from the public source and verify them against the recorded hashes.
- **Included.** Frozen model lists, Hugging Face metadata caches, validation reports and all analysis outputs.

## AI-use disclosure

In line with IEEE policy, the paper discloses that Claude (Anthropic), accessed through Claude Code, was used to write and debug analysis, simulation and figure code, to draft the manuscript and supplement text, and to run a pre-submission audit. The authors directed the study, approved each analysis decision, checked the outputs and take responsibility for the methods, results and conclusions. Commits made with that assistance carry a `Co-Authored-By` line.

## Limitations

- Observational results in a self-selected population dominated by community fine-tunes released between 2022 and 2024.
- One four-option benchmark, scored by the leaderboard's evaluation pipeline.
- Declared lineage may be wrong or missing, and it was not verified from weights.
- Release timing is estimated mainly among different-root pairs; its sign depends on the accuracy control and on the comparison group.
- The plan was not registered externally, and its timing rests on commit dates within a single day.
- An earlier per-model evaluation (16 of 20 planned models on one rented GPU) is not used, because an extraction error invalidated its per-question outputs; supplement sections S2 and S7 document it.

## Citation

```bibtex
@misc{sudharsan2026lineage,
  title  = {Lineage and Release Timing in Correlated Errors of Open-Weight
            Language Models: A Pair-Level Study},
  author = {Sudharsan S and Kanaga Suba Raja, S. and Shree Harish V and
            Shieh, Chin-Shiuh and Horng, Mong-Fong and Lavanya R},
  year   = {2026},
  note   = {Manuscript prepared for IEEE Access},
  url    = {https://github.com/Sudharsanselvaraj/Identifiable-Variance-Decomposition-of-Correlated-Errors-in-Foundation-Models}
}
```

## Authors

Sudharsan S, S. Kanaga Suba Raja, Shree Harish V, Chin-Shiuh Shieh, Mong-Fong Horng, Lavanya R

Department of Computer Science and Engineering, SRM Institute of Science and Technology, Tiruchirappalli, India.
Research Institute of IoT Cybersecurity, National Kaohsiung University of Science and Technology, Kaohsiung, Taiwan.

Correspondence: S. Kanaga Suba Raja (kanagass@srmist.edu.in)
