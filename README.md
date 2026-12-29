<div align="center">

# Lineage and Release Timing in Correlated Errors of Open-Weight Language Models

**A pair-level study of when open-weight language models make the same mistakes**

[![CI](https://github.com/Sudharsanselvaraj/dyadic-lineage-error-concordance/actions/workflows/ci.yml/badge.svg)](https://github.com/Sudharsanselvaraj/dyadic-lineage-error-concordance/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB)](pyproject.toml)
[![Paper](https://img.shields.io/badge/paper-prepared%20for%20IEEE%20Latin%20America%20Transactions-00629B)](#citation)
[![Analysis plan](https://img.shields.io/badge/analysis%20plan-pre--specified-6E56CF)](docs/05_Experiments/Exp04_Leaderboard_Lineage_Era.md)

[News](#news) · [Key results](#key-results) · [Quick start](#quick-start) · [Reproduce](#full-reproduction) · [Layout](#repository-layout) · [Status of analyses](#status-of-the-analyses) · [Citation](#citation)

</div>

**TL;DR.** Across 173,755 pairs of open-weight language models, two models that share a declared base model pick the *same wrong answer* about 13 percentage points more often than unrelated models of equal accuracy; release timing shows no stable association.

## News

- **2026-12** Repository reorganised and renamed to `dyadic-lineage-error-concordance`; post hoc same-architecture and few-cluster analyses added.
- **2026-12** Manuscript prepared for *IEEE Latin America Transactions*.
- **2026-10** Code, results and documentation released under Apache-2.0 (`v1.0.0-code`).

## Why

Systems that combine several open-weight language models, or use one model to check another, are only as reliable as the models' errors are different. When two models are both wrong on a question, how often do they pick the *same* wrong option, and is that tied more to **shared ancestry** (a common declared base model) or to **release timing**?

We rebuilt and validated the item-level MMLU predictions of **977 models** from the first Open LLM Leaderboard, traced their lineage from Hugging Face metadata, and modelled agreement on wrong answers for every pair of models, with dependence-aware inference.

## Key results

<p align="center">
  <img src="results/figures/redesign_v8/v8_fig6a.png" width="88%" alt="Forest plot of the shared-root coefficient across 29 analyses: pre-specified estimates near 13 points, post hoc checks between about 12 and 16 points">
  <br><sub><b>Shared-root coefficient across 29 analyses</b> (main paper figure). Blue: the twelve pre-specified analyses; squares: post hoc checks; gray: a model without accuracy terms (different estimand).</sub>
</p>

Primary sample: 590 models, 173,755 pairs. Percentage points of same-wrong-option agreement, at equal accuracy and release gap.

| Comparison | Estimate | 95% interval | Status |
|---|--:|---|---|
| Same declared lineage root vs. different root | **+13.3** | 10.8 to 15.8 (delete-one-root jackknife) | pre-specified model |
| Same as above, expanded sample (928 models) | +12.7 | 11.0 to 14.5 | pre-specified model |
| Same root, among models of the same architecture | +10.4 | 6.1 to 14.7 | post hoc |
| Same root, same architecture and size within 10% | +5.2 | 0.2 to 10.1 (about 1.3 effective roots) | post hoc |
| Same upload month vs. 12 or more months apart | +0.4 | −0.5 to +1.3 | pre-specified model |

**Read with care.** The lineage interval rests on few independent roots: about 2.1 effective root clusters, and one root (Mistral-7B-v0.1) carries 69% of the jackknife variance. With few-cluster *t* references the primary interval is 8.0 to 18.6 (df = G<sub>eff</sub>) or −0.7 to 27.2 (df = G<sub>eff</sub> − 1), post hoc ([`results/exp04_fewcluster/`](results/exp04_fewcluster)). Release timing shows no stable association; secondary analyses disagree on its sign. The study is observational, uses one English benchmark, and does not test ensembles.

## Quick start

```bash
git clone https://github.com/Sudharsanselvaraj/dyadic-lineage-error-concordance.git
cd dyadic-lineage-error-concordance
python -m pip install -e ".[test,ollb]"
python -m pytest -m "not slow"      # package tests (what CI runs)
python -m pytest analysis/figures   # figure and text-consistency tests
```

Tables and most figures need only the committed results in [`results/`](results):

```bash
make -C paper tables figures
make figures        # single driver for the current figures (needs the frozen inputs; see docs/figure-pipeline.md)
make source-zip     # release source ZIP of HEAD, checked against the release boundary
```

Six figures are drawn from pair-level data and also need the rebuilt frozen lists and validated answer files (next section).

## Full reproduction

The leaderboard's per-item files declare no license, so they are regenerated from the public source rather than redistributed. Each step checks its inputs against recorded SHA-256 hashes.

<details>
<summary><b>Step-by-step commands (about 11 GB download)</b></summary>

```bash
python scripts/fetch_v1_contents_meta.py       # leaderboard metadata
python -m lineage_era.ollb.roster_v1           # lineage roster
python scripts/rebuild_frozen_lists.py         # frozen samples, checked against recorded hashes
python scripts/compare_rosters.py              # re-draws the samples (seed 0, at most 40 per root)
python scripts/download_ollb_v1.py             # reference model first, then the answer files
python scripts/validation_report.py            # per-model validation manifest
python scripts/run_exp04_final.py              # pre-specified analyses and audits
python scripts/run_exp04_item_null.py          # item-difficulty-aware nulls
python scripts/run_pair_gate_audit.py --population primary --cap 40 --reps 500
python scripts/run_exp04_revision2.py          # timing, dose-response, CAPA and data-quality checks
python scripts/run_exp04_heterogeneity.py      # heterogeneity, lineage detection, descriptives
python scripts/build_item_map.py               # leaderboard item -> cais/mmlu row map
python scripts/run_exp04_revision3.py          # flexible accuracy, item fixed effects, bootstrap, MMLU-Redux
python scripts/run_exp04_matched_followup.py   # accuracy-matched pairs
python scripts/run_exp04_audit_followup.py     # largest-root influence, same-uploader control
python scripts/run_exp04_same_architecture.py  # same-architecture and size-matched comparisons (post hoc)
python scripts/run_fewcluster_intervals.py     # few-cluster t intervals and root variance shares (post hoc)
python -m analysis.figures.unified_bootstrap   # saved bootstrap draws (seed 20261010, 999 draws)
python -m analysis.figures.jackknife_outcomes  # jackknife intervals for the WLS and phi outcomes
make -C paper tables figures
```

</details>

Environment, seeds and the chronology of the analysis plan: [`docs/REPRODUCIBILITY_CHECKLIST.md`](docs/REPRODUCIBILITY_CHECKLIST.md).

## Repository layout

```text
.
├── src/lineage_era/        Python package
│   ├── ollb/               current study: Hub metadata, lineage resolution, extraction, validation, pair analysis
│   └── analysis/           per-model precision analysis (withdrawn study; supplement S1)
├── scripts/                entry points for every analysis, table and figure (index: scripts/README.md)
├── analysis/figures/       reproducible figure pipeline and figure/text consistency tests
├── results/                committed outputs behind every reported number (index: results/README.md)
├── datasets/               frozen model lists and data-source register (raw leaderboard files are regenerated)
├── paper/                  figure and table assets and their make targets (no manuscript source)
├── docs/                   analysis plan, reproducibility checklist, revision log (index: docs/README.md)
│   └── history/            documents of the withdrawn per-model study
├── audit/                  dated audit and review records, one folder per audit (index: audit/README.md)
├── .github/                CI, issue and PR templates, contributing guide, code of conduct, security policy
├── CHANGELOG.md            release and repository history
├── CITATION.cff            how to cite this repository
└── RESEARCH_STATUS.md      which files are the current study and which are history
```

| Start here | Purpose |
|---|---|
| [`results/README.md`](results/README.md) | Every result folder, its status (pre-specified, post hoc, simulation, withdrawn) and the script that produced it |
| [`docs/05_Experiments/Exp04_Leaderboard_Lineage_Era.md`](docs/05_Experiments/Exp04_Leaderboard_Lineage_Era.md) | Analysis plan and its three dated amendments |
| [`docs/README.md`](docs/README.md) | Documentation index |
| [`docs/08_Reviews/`](docs/08_Reviews) | Revision log, including errata |
| [`scripts/README.md`](scripts/README.md) | Every script, its status and its output folder |
| [`audit/README.md`](audit/README.md) | Index of the dated audit records |

## Status of the analyses

A dated analysis plan in this repository fixed the outcome, the pair model, the sample rules and a simulation check before any pair outcome was computed. Three dated amendments followed (leaderboard version, populations and cap, and two sensitivity analyses); the third was informed by per-model accuracies, not pair outcomes. The plan was not deposited with an independent registry, so it is called *pre-specified*, not pre-registered ([terminology note](docs/TERMINOLOGY_NOTE.md)). The order of events rests on commit dates; the history was rewritten once, on 9 October 2026, only to remove one unlicensed metadata file (the earlier history is kept on the branch `backup/pre-history-rewrite`). Every analysis added later, including the same-architecture comparison and the few-cluster intervals of December 2026, is labelled exploratory or post hoc, in the paper and in [`results/README.md`](results/README.md).

## Data availability and license

- **Code and documentation:** Apache License 2.0 ([`LICENSE`](LICENSE)). It covers the authors' original code and documents only; third-party material keeps its own terms ([`THIRD_PARTY.md`](THIRD_PARTY.md), [`docs/release/LICENSING_NOTES.md`](docs/release/LICENSING_NOTES.md)).
- **Leaderboard data:** the per-item details and metadata declare no license, so the derived answer files and three copied metadata fields are not redistributed; the scripts rebuild them from the public source and verify them against recorded hashes.
- **Included:** frozen model lists, Hugging Face metadata caches, validation reports and all analysis outputs.
- **Not included:** the manuscript, supplement and submission files (release boundary of 27 October 2026).

## Limitations

- Observational results in a self-selected population dominated by community fine-tunes released between 2022 and 2024.
- One four-option English benchmark, scored by the leaderboard's evaluation pipeline.
- Declared lineage may be wrong or missing, and it was not verified from weights.
- The lineage interval rests on few independent roots (see [Key results](#key-results)).
- Release timing is estimated mainly among different-root pairs; its sign depends on the accuracy control and on the comparison group.
- The plan was not registered externally, and its timing rests on commit dates.
- An earlier per-model evaluation (16 of 20 planned models on one rented GPU) is not used, because an extraction error invalidated its per-question outputs; supplement sections S2 and S7 document it.

## AI-use disclosure

As the paper discloses under IEEE policy, Claude (Anthropic), accessed through Claude Code, was used to write and debug analysis, simulation and figure code, to draft manuscript and supplement text, and to run pre-submission audits. The authors directed the study, approved each analysis decision, checked the outputs and take responsibility for the methods, results and conclusions.

## Contributing

Questions about the analysis, reproduction problems and corrections are welcome. See the [contributing guide](.github/CONTRIBUTING.md), the [code of conduct](.github/CODE_OF_CONDUCT.md) and the [security policy](.github/SECURITY.md). Changes are listed in [`CHANGELOG.md`](CHANGELOG.md).

## Citation

If you use this code or these results, please cite the paper (manuscript prepared for IEEE Latin America Transactions) and this repository ([`CITATION.cff`](CITATION.cff)):

```bibtex
@misc{sudharsan2026lineage,
  title  = {Lineage and Release Timing in Correlated Errors of Open-Weight
            Language Models: A Pair-Level Study},
  author = {Sudharsan S and Usha Kiruthika S and Kanaga Suba Raja, S. and
            Shree Harish V},
  year   = {2026},
  note   = {Manuscript prepared for IEEE Latin America Transactions},
  url    = {https://github.com/Sudharsanselvaraj/dyadic-lineage-error-concordance}
}
```

## Authors

| Author | Affiliation | ORCID |
|---|---|---|
| Sudharsan S | Department of Computer Science and Engineering, SRM Institute of Science and Technology, Tiruchirappalli, India | [0009-0009-5939-5039](https://orcid.org/0009-0009-5939-5039) |
| Usha Kiruthika S (corresponding author) | Department of Computer Science and Engineering, National Institute of Technology Tiruchirappalli, India | |
| S. Kanaga Suba Raja | Department of Computer Science and Engineering, SRM Institute of Science and Technology, Tiruchirappalli, India | |
| Shree Harish V | Department of Computer Science and Engineering, SRM Institute of Science and Technology, Tiruchirappalli, India | [0009-0003-8533-2302](https://orcid.org/0009-0003-8533-2302) |

Correspondence: Usha Kiruthika S (usha@nitt.edu).

<sub>Until 29 December 2026 this repository was called `Identifiable-Variance-Decomposition-of-Correlated-Errors-in-Foundation-Models`, after an earlier per-model study whose findings were withdrawn ([`RESEARCH_STATUS.md`](RESEARCH_STATUS.md)); the old URL redirects here. *Dyadic* = pair-level; *error concordance* = agreement on wrong answers.</sub>
