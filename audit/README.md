# Audit records

Dated snapshots of the audits and reviews run on this study. Each folder is a record of what was checked on that date and is not updated afterwards, so file paths inside an older record may describe the repository as it was then. Data records (`.csv`, `.json`) keep the paths that were valid on their date.

**Current evidence for the paper lives in [`results/`](../results) and [`docs/`](../docs), not here.**

| Folder | Date | Contents |
|---|---|---|
| [`tools/`](tools), [`outputs/`](outputs) | 10–16 Oct 2026 | Independent re-implementations (REML, bootstrap, MMLU-Redux and other checks) and their outputs. The supplement cites these paths, so they keep their names |
| [`2026-10-10_research-audit/`](2026-10-10_research-audit) | 10 Oct 2026 | First pre-submission audit: claim-evidence ledger, issue register, statistical and reproducibility verification, recommended and applied corrections, simulated peer review |
| [`2026-10-16_master-audit/`](2026-10-16_master-audit) | 16 Oct 2026 | Broader master audit: figure, table, result and reference maps, issue register, remediation log (supersedes parts of the 10 Oct audit) |
| [`2026-10-17_figure-redesign/`](2026-10-17_figure-redesign) | 17 Oct 2026 | Figure redesign inventory and blueprint, figure data provenance |
| [`2026-10-17_runpod-verification/`](2026-10-17_runpod-verification) | 17 Oct 2026 | Verification of the rented-GPU execution audit (supplement S7) |
| [`2026-10-26_full-manuscript-repair/`](2026-10-26_full-manuscript-repair) | 26–27 Oct 2026 | Artifact dependency map, reference verification, reproduction plan and report, stage D/E checks, revision log |
| [`2026-10-27_submission-audit/`](2026-10-27_submission-audit) | 27 Oct 2026 | Section-by-section submission audit, citation audit, three simulated reviewers, revision roadmap, readiness scorecard (`AUDIT_INDEX.md` is its index; `earlier_drafts/` holds two superseded drafts) |
| [`2026-10-27_repository-cleanup/`](2026-10-27_repository-cleanup) | 27 Oct 2026 | Release-boundary and rights review, file release classification, cleanup plan, migration log, draft release manifest |
| [`2026-10-27_paperpal-review/`](2026-10-27_paperpal-review) | 27 Oct 2026 | Classification of language-tool suggestions |
| [`2026-10-27_layout-optimization/`](2026-10-27_layout-optimization) | 27 Oct 2026 | Page-layout audit |
| [`2026-10-27_voice-revision/`](2026-10-27_voice-revision) | 27 Oct 2026 | Voice and style revision log |
| [`2026-10-27_ai-disclosure/`](2026-10-27_ai-disclosure) | 27 Oct 2026 | AI-use disclosure record |

The audits were run with AI assistance (see the AI-use disclosure in the [README](../README.md#ai-use-disclosure)); simulated reviews are labelled as such and are not independent peer review.
