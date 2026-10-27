# Documentation index

Status of each document group. The manuscript, supplement and submission package are not part of this repository while the release scope is under review. The current study is *Lineage and Release Timing in Correlated Errors of Open-Weight Language Models: A Pair-Level Study*; see [`../RESEARCH_STATUS.md`](../RESEARCH_STATUS.md).

## Current
| Path | Purpose |
|---|---|
| [`05_Experiments/Exp04_Leaderboard_Lineage_Era.md`](05_Experiments/Exp04_Leaderboard_Lineage_Era.md) | Analysis plan and its three dated amendments (pre-specified, not externally registered) |
| [`REPRODUCIBILITY_CHECKLIST.md`](REPRODUCIBILITY_CHECKLIST.md) | Environment, seeds, runbook, chronology |
| [`TERMINOLOGY_NOTE.md`](TERMINOLOGY_NOTE.md) | Why "pre-specified" and not "pre-registered" |
| [`08_Reviews/`](08_Reviews) | Revision log, errata and review responses |
| [`release/LICENSING_NOTES.md`](release/LICENSING_NOTES.md) | License decision register (Apache-2.0 selected 2026-10-27; open items listed there) |
| [`figure-engineering/`](figure-engineering) | Figure design plans and validation reports, by round |
| [`workflow/`](workflow) | Workflow state and the chronology anchor (OpenTimestamps proof of the key commit hashes, 27 Oct 2026) |

## Historical: the withdrawn per-model study (August-October 2026)
`00_Project/` to `04_Methodology/`, `06_Results/`, `09_Roadmap/`, `10_Population/`, `CLAIM_AUDIT.md`, `EVIDENCE_MATRIX.md`, `FINAL_EVIDENCE_MATRIX.md`, `EMPIRICAL_EVALUATION_VALIDITY_AUDIT.md`, `PEER_REVIEW*.md`, `archive/`. These carry a "Superseded" notice and are kept as research history. They are **not** evidence for the current paper. The earlier manuscript versions (`paper/src/archive/`, `master/`, `docs/07_Paper/`) were removed from the working tree on 27 Oct 2026; they remain in git history and in the tag `manuscript-v1-16model`.

## Internal tooling notes
`research-workflow-architecture.md`, `skill-integration-audit.md`, `skill-integration-test-report.md` describe optional Claude Code tooling (`.claude/`), which is not needed to reproduce the study.

## Audit records
[`../audit/`](../audit) holds dated audit and review snapshots (each file states its date); `audit/repository-cleanup-plan.md` is the current release-readiness plan.
