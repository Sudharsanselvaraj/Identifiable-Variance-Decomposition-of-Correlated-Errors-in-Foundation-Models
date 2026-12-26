# Research workflow architecture

Entry point: `/research-workflow [mode] [target]` (`.claude/commands/research-workflow.md`).
Routing data: `.claude/research-workflow/stages.json` (single source of truth; the command and the validator read it, this document mirrors it).
Rules: `.claude/rules/research-integrity.md`. Progress record: `docs/workflow/workflow_state.json`.
Findings that drove the design: `docs/tooling/skill-integration-audit.md`.

## Design

The command is a thin coordinator. It prints a briefing, checks prerequisites, calls the routed skill/agent/command for each stage, checks the stage's gate against the files produced, and records the outcome. It contains none of the skills' instructions. Existing commands (`/analyze-results`, `/research-init`, `/rebuttal`) are installed unchanged and remain directly usable.

```
S01 ideation ─▶ S02 literature ─▶ S03 evidence ledger ──────────────┐
      └────────▶ S04 implementation ─▶ S05 execution ─▶ S06 stats ─▶ S07 report ─▶ S08 figures/tables
                                                                         │                │
                                                              S09 writing ◀──────────────┘ (also needs S03)
                                                                 ▼
                                    S10 citation check ─▶ S11 self-review ─▶ S12 submission prep ─▶ S13 review response (optional)
```

## Stages

| Stage | Route (installed) | Needs | Inputs → outputs | Handoff gate |
|---|---|---|---|---|
| S01 Ideation | `research-ideation`; `/research-init` | – | topic/manuscript → question card, hypotheses, scope, evaluation criteria | question, metric, unit of analysis written and approved; pre-specified vs post hoc marked |
| S02 Literature | `literature-reviewer` agent, `research-ideation`, `citation-verification`; `/research-init` | S01 | question card → candidate sources with identifiers, gaps | every source has identifier and read level; abstract-only cannot support claims |
| S03 Evidence | `planning-with-files`; project `docs/history/withdrawn-per-model-study/EVIDENCE_MATRIX.md`, `docs/history/withdrawn-per-model-study/CLAIM_AUDIT.md` | S02 | sources → claim ledger (established / hypothesis / open) | no claim without source or result file; strength not upgraded; no second ledger |
| S04 Implementation | `code-reviewer` agent; project `src/`, `scripts/` (no repository skill) | S01 | design, code → reviewed code, pinned deps | high-severity findings resolved or logged |
| S05 Execution | `planning-with-files`; project scripts (no repository skill) | S04 | code, data → run manifest (config, data hash, seeds, versions, commit), raw results | every result file maps to a manifest entry; no overwrite without backup |
| S06 Statistics | `results-analysis`; `/analyze-results` phase 1 | S05 | raw results → `analysis-report.md`, `stats-appendix.md`, `figure-catalog.md`, claim candidates | unit, n, comparison family, effect sizes, intervals, assumptions stated; blocker summary stops the flow |
| S07 Reporting | `results-report`; `/analyze-results` phase 2 | S06 | analysis bundle → results report | refuses without all three bundle files + provenance; numbers copied, not re-derived |
| S08 Figures/tables | `publication-chart-skill` (+`pubfig`/`pubtab`); procedure `figure-engineering-ieee-access.md` | S06, S07 | validated data + report → scripts, vector + PNG exports, QA record | figure script reads S06-validated files; missing tooling → `degraded`; illustrative content labelled |
| S09 Writing | `ml-paper-writing`; manuscript `paper/src/ieee_access_manuscript.tex` | S03, S07, S08 | ledger, report, figures → manuscript text | every number traces to a stats-appendix row, every cited claim to a ledger entry; IEEEtran source governs layout |
| S10 Citations | `citation-verification`, `ml-paper-writing` | S09 | bibliography, citing sentences → per-reference verdict | no accessible source ⇒ `unverified`; existence and claim support both checked |
| S11 Self-review | `paper-self-review` | S10 | manuscript, report, verdicts → claim audit, checklist, verdict | each revise/remove item fixed (→ S09) or logged open |
| S12 Submission prep | project `submission/ieee_access/`, `docs/REPRODUCIBILITY_CHECKLIST.md`; no skill | S11 | verdict → dated, sourced requirements checklist | requirements fetched this run with URL and date; nothing uploaded |
| S13 Review response (optional) | `review-response`, `rebuttal-writer`; `/rebuttal` | S11 | reviews → objection table, response, change list | promised new analyses re-enter at S05/S06 |

## Routing decisions

- **Analysis vs figures:** `results-analysis` makes interpretation figures; `publication-chart-skill` makes paper figures. S08 re-reads S06's validated data files, never S06's images.
- **Report vs writing:** `results-report` output is the only numeric source for S09. `ml-paper-writing` supplies structure and citation discipline only.
- **Citations:** `citation-verification` is primary at S10; `ml-paper-writing`'s citation workflow is supporting.
- **Obsidian/Zotero:** not installed. `/research-init` runs in its documented dry-run mode; `results-report` writes a file but cannot write back to a vault.
- **Nature-style skills, hooks, global rules:** not enabled (see audit §2, §5).

## Gap handling

Stages without a repository skill (S04, S05, S12, and the IEEE Access figure procedure) are labelled project-owned in `stages.json`, in the briefing and in the final report. A missing skill/agent/command or dependency is shown in the briefing and sets the stage `blocked`/`degraded`; it is never replaced silently.

## Progress record

`docs/workflow/workflow_state.json`: per stage `status` ∈ not_assessed, in_progress, blocked, degraded, verified, skipped, plus `evidence`, `verified_on`, `limitations`, `blockers`, `reason`; and `open_issues`. `check_integration.py --verify` rejects: `verified` without existing evidence paths or date; `verified` over a prerequisite that is not verified/skipped; `degraded`/`blocked`/`skipped` without explanation. The file is seeded all `not_assessed`; nothing was pre-marked as verified. Per-run narrative uses `docs/workflow/task_plan.md` and `notes.md` (the `planning-with-files` convention), not stage status.

## Modes

- `full`: S01 → S12 in dependency order, approvals at each listed decision.
- `existing` (default): infer artifacts, select only the stages the target needs, assess unverified prerequisites read-only first.
- `status`, `probe`: print progress record or dependency check and stop.

## Maintenance

- Upgrade Claude Scholar: re-clone, copy the same components over `.claude/`, run `python3 scripts/scholar/check_integration.py --lock <clone>` (refuses if a file differs from upstream), then `--verify` and the tests.
- Add a component: add it to `.claude/`, route it in `stages.json`, run `--verify`.
- Safety invariant: vendored files are never edited; project behaviour lives in `stages.json`, the command and the rule.
