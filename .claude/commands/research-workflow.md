---
name: research-workflow
description: Orchestrate the full research lifecycle (ideation to submission preparation) or only the stages an existing project needs, routing to installed Claude Scholar skills with explicit gates between stages.
args:
  - name: mode
    description: "full | existing | status | probe. full = ideation through final review; existing = start from current artifacts and run only needed stages; status = show progress record; probe = dependency check only."
    required: false
    default: existing
  - name: target
    description: "Optional goal or stage list, e.g. 'figures', 'S08-S11', 'verify citations', or a topic for full mode."
    required: false
tags: [Research, Orchestration, Workflow]
---

# /research-workflow

This command coordinates existing components; it does not restate their instructions. Routing, prerequisites, gates and approvals for every stage are in `.claude/research-workflow/stages.json`. Rules are in `.claude/rules/research-integrity.md`. Architecture: `docs/research-workflow-architecture.md`.

## Step 0: Briefing (always first, before any stage runs)

1. Run `python3 scripts/scholar/check_integration.py --verify` and `--probe`. Report errors and warnings as they are. If `--verify` has errors, stop and report them.
2. Read `docs/workflow/workflow_state.json` and `RESEARCH_STATUS.md`.
3. Detect and list the project's artifacts: manuscript source, supplement, result directories, datasets, figure scripts, bibliography, submission folder, existing audits (`audit/`, `docs/CLAIM_AUDIT.md`, `docs/EVIDENCE_MATRIX.md`).
4. Print one briefing containing:
   - detected project and artifacts found / not found;
   - stages selected for this run (for `existing`, only those the target needs plus any unverified prerequisites) and the order;
   - per stage: the skills, agents and commands from `stages.json`, inputs, expected outputs;
   - dependencies per stage: ready / degraded / blocked from `--probe`, naming what is missing;
   - components that are not installed (say "not available", never substitute silently);
   - decisions that need the researcher (the `approval` lists of the selected stages).
5. Wait for the researcher's go-ahead on the plan and on each approval item. In `status` mode print the progress record and stop; in `probe` mode print the probe and stop.

## Step 1: Prerequisite check per stage

Before running a stage, read its `requires` in `stages.json` and its status in `docs/workflow/workflow_state.json`.

- Prerequisite `verified` or `skipped` (with reason): continue.
- Prerequisite `not_assessed`: either assess it now (read-only: check that its outputs exist and meet its `gate`) or stop and tell the researcher. Do not assume it passed.
- Prerequisite `blocked` or `degraded`: stop and report, unless the researcher explicitly accepts proceeding on degraded input; record that acceptance in the state file.

## Step 2: Run a stage

Invoke the routed components with the Skill tool (skills), the Agent tool (agents) or by following the routed command. Pass the stage's inputs by file path, not by paraphrase. If a routed component or dependency is unavailable, report that, set the stage `degraded` or `blocked` in the state file, and continue only with what the component's own fallback allows. Stages with no routed skill (S04, S05, S12 in part) are project-owned: say so, and use the project's scripts and the listed project artifacts.

Stage-specific notes:
- S08 follows `.claude/research-workflow/figure-engineering-ieee-access.md` through `publication-chart-skill`; propose before changing figures.
- S09 and S10: writing edits go to a branch; every number and citation must trace to the S07 report or S03 ledger.
- S12: fetch the journal's current instructions during this run and record URL and date. Never upload or submit.

## Step 3: Gate and record

After each stage, check its `gate` text against the actual outputs. Then update `docs/workflow/workflow_state.json`: status, evidence paths (files that exist), date, limitations or blockers, and new `open_issues`. Mark `verified` only if the gate is met and evidence paths exist. Run `--verify` again; it rejects a `verified` stage with missing evidence or unverified prerequisites. Use `docs/workflow/task_plan.md` and `notes.md` (the `planning-with-files` convention) for per-run narrative, not for stage status.

## Step 4: Final report

State per stage: ran / not run / degraded / blocked, what files were produced, what was not verified, and the open issues. Do not commit, push or publish; ask first.

## Existing command compatibility

`/analyze-results`, `/research-init` and `/rebuttal` are installed unchanged and still work on their own. `/research-workflow` calls them at S06-S07, S01-S02 and S13 respectively.
