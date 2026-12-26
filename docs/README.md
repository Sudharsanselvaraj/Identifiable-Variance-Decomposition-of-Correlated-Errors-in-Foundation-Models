# Documentation

The current study is *Lineage and Release Timing in Correlated Errors of Open-Weight Language Models: A Pair-Level Study*. The manuscript, supplement and submission files are not part of this repository (release boundary of 27 Oct 2026). [`../RESEARCH_STATUS.md`](../RESEARCH_STATUS.md) says which files are the current study and which are history.

## Current study

| Path | Purpose |
|---|---|
| [`05_Experiments/Exp04_Leaderboard_Lineage_Era.md`](05_Experiments/Exp04_Leaderboard_Lineage_Era.md) | Analysis plan and its three dated amendments (pre-specified, not externally registered) |
| [`REPRODUCIBILITY_CHECKLIST.md`](REPRODUCIBILITY_CHECKLIST.md) | Environment, seeds, runbook and chronology |
| [`TERMINOLOGY_NOTE.md`](TERMINOLOGY_NOTE.md) | Why "pre-specified" and not "pre-registered" |
| [`08_Reviews/`](08_Reviews) | Revision log, errata and review responses |
| [`figure-pipeline.md`](figure-pipeline.md) | How the current figures are generated and tested |
| [`figure-engineering/`](figure-engineering) | Figure design plans and validation reports, by redesign round |
| [`release/LICENSING_NOTES.md`](release/LICENSING_NOTES.md) | License decision register (Apache-2.0 since 27 Oct 2026) |
| [`workflow/`](workflow) | Workflow state and the chronology anchor (OpenTimestamps proof of key commit hashes, 27 Oct 2026) |
| [`assets/`](assets) | Images used in the documentation |

## History

| Path | Purpose |
|---|---|
| [`history/withdrawn-per-model-study/`](history/withdrawn-per-model-study/README.md) | Documents of the earlier per-model study, whose findings were withdrawn. **Not evidence for the current paper.** |
| `05_Experiments/Exp01`–`Exp03` | Analysis plans of the withdrawn study. They stay next to the current plan because the paper cites this folder |

The earlier manuscript versions were removed from the working tree on 27 Oct 2026. They remain in git history and in the tag `manuscript-v1-16model`.

## Tooling

[`tooling/`](tooling) describes the optional Claude Code research-workflow tooling in `.claude/`, which is not needed to reproduce the study.

## Audit records

[`../audit/`](../audit/README.md) holds dated audit and review snapshots, one folder per audit.
