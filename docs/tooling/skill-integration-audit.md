# Claude Scholar skill-integration audit

Audited: https://github.com/Galaxy-Dawn/claude-scholar at commit `d394fb599ed9e6ea2212a9e6daa864345fe97a26` (cloned read-only to a scratch directory, MIT licence). Date: 2026-10-26. Target: this repository (`sudharsan2ndpaper`, IEEE Access paper), branch `feat/scholar-research-workflow`.

Everything below comes from reading the files. Where a statement is an inference it says so.

## 1. Starting state of this machine and project

| Item | Finding |
|---|---|
| Claude Scholar installed? | No. `~/.claude/skills` holds only `lori-agent-coordination`; no `~/.claude/agents`, `commands`, `rules`, or `plugins`. |
| User-level config | `~/.claude/settings.json` has Lori notification hooks (Elicitation, Notification, …), `effortLevel`, `theme`. `~/.claude/CLAUDE.md` is a Lori-managed block ("global-rules"). No MCP servers in settings. |
| Project-level config | None: no `.claude/`, no project `CLAUDE.md`. |
| Project planning/persistence conventions | `RESEARCH_STATUS.md`, `docs/05_Experiments/*` (analysis plan with amendments), `docs/history/withdrawn-per-model-study/EVIDENCE_MATRIX.md`, `docs/history/withdrawn-per-model-study/CLAIM_AUDIT.md`, `docs/REPRODUCIBILITY_CHECKLIST.md`, `audit/` (untracked audits). |
| Python / tools | python3.11; numpy, pandas, scipy, statsmodels, matplotlib, requests present; `tectonic` and `pdflatex` present; `node` present; `uv` present. |
| Missing | `pubfig`, `pubtab` (both exist on PyPI: pubfig 0.3.0, pubtab 1.0.2; not installed), Zotero MCP, Obsidian vault. |
| "IEEE Access Figure Engineer" | **Not found** in the project, `~/.claude`, or Claude Scholar (searched for the phrase). Treated as not installed. |
| Standing user constraints (memory) | Stage files explicitly; no history rewrite; no push/merge without request; audits do not modify tracked files. |

Consequence: the integration had to *install* the components it routes to, at project scope, rather than only wire up an existing installation.

## 2. Repository inventory

### 2.1 Skills (45)

Vendored into this project (unchanged) are marked **V**.

| Skill | Purpose (from its definition) | Role in research lifecycle |
|---|---|---|
| **research-ideation** V | 5W1H brainstorming, literature search plan, gap analysis, research-question card, method selection, planning; Zotero integration | S01, S02 |
| **results-analysis** V | Blocker-first strict statistics, real figures, stats appendix, figure catalog, claim candidates, read-only audit mode. Explicitly *not* manuscript prose or pubfig/pubtab packaging | S06 |
| **results-report** V | Decision-oriented experiment report from the analysis bundle; hard gate: refuses without `analysis-report.md`, `stats-appendix.md`, `figure-catalog.md`, provenance | S07 |
| **publication-chart-skill** V | Chart selection, `pubfig`/`pubtab` workflow, export, publication QA; defines missing-dependency behaviour | S08 |
| **ml-paper-writing** V | NeurIPS/ICML/ICLR/ACL/AAAI/COLM drafting, citation workflow, templates (1.5 MB) | S09, S10 |
| **citation-verification** V | Reference guide + scripts (`verify-citations.py`, `api-clients.py`, `format-checker.py`) for existence, metadata and claim checks | S10 |
| **paper-self-review** V | Structure/logic/citation/figure review, claim audit (keep/weaken/revise/remove), final verdict | S11 |
| **review-response** V | Review-comment analysis → atomic objections → rebuttal | S13 |
| **planning-with-files** V | `task_plan.md` / `notes.md` persistent planning pattern | cross-cutting |
| expression-skill | Default communication layer (conclusion-first answers). Required by upstream `CLAUDE.md`. | not vendored (user's global rules govern style) |
| nature-writing, nature-polishing, nature-data, nature-response | Nature-style drafting, polishing, data presentation, response | not vendored: Nature-targeted; overlaps ml-paper-writing and review-response |
| writing-anti-ai | Remove AI-writing patterns from prose | not vendored (optional; changes wording only) |
| post-acceptance | Slides, posters, promotion *after acceptance* | not vendored: wrong phase |
| obsidian-project-kb-core, obsidian-literature-workflow, obsidian-source-ingestion, obsidian-kb-artifacts, zotero-obsidian-bridge, defuddle | Vault-first project knowledge base, literature notes, source ingestion | not vendored: need an Obsidian vault/Zotero that this project does not have |
| daily-paper-generator, latex-conference-template-organizer | arXiv/bioRxiv digests; organise template zips | not vendored: off the critical path |
| kaggle-learner | Kaggle solution knowledge | not relevant |
| bug-detective, code-review-excellence, verification-loop, daily-coding, git-workflow, architecture-design, uv-package-manager, webapp-testing, tdd (agent) | Development skills | not vendored: general coding; `code-reviewer` agent covers S04 |
| agent-identifier, command-development, hook-development, mcp-integration, plugin-structure, skill-development, skill-improver, skill-quality-reviewer | Claude Code extension-authoring skills | not relevant |
| frontend-design, ui-ux-pro-max, web-design-reviewer, doc-coauthoring | UI/design and document co-authoring | not relevant |

### 2.2 Agents (6)

| Agent | Responsibility | Vendored |
|---|---|---|
| literature-reviewer | Zotero-backed search, classification, gap and trend analysis (S02) | yes |
| code-reviewer | Diff review for quality, security, maintainability (S04) | yes |
| rebuttal-writer | Rebuttal drafting, tone (S13) | yes |
| paper-miner | Mines writing patterns into a shared writing memory | no (not a paper-authoring step) |
| kaggle-miner | Kaggle solution mining | no |
| tdd-guide | Test-first implementation | no |

### 2.3 Commands (35 top-level + `sc/`)

Research: `research-init` (Zotero-integrated startup; has dry-run gate), `analyze-results` (blocker-first `results-analysis` → `results-report`), `rebuttal`, `zotero-review`, `zotero-notes`, `mine-writing-patterns`, `poster`, `presentation`, `promote`, `learn`. Knowledge base (`kb-*`, 13 commands, all Obsidian). Development: `plan`, `tdd`, `code-review`, `build-fix`, `refactor-clean`, `verify`, `checkpoint`, `commit`, `update-github`, `update-memory`, `update-readme`, `create_project`, `setup-pm`. `commands/sc/` is a bundled SuperClaude dispatcher (30 sub-commands, incl. a generic `/sc:research`).

Vendored unchanged: `analyze-results`, `research-init`, `rebuttal`. The rest are either Obsidian/Zotero-dependent, post-acceptance, or general development commands, and overlap the user's own tooling.

### 2.4 Rules (5) and hooks (5)

| Rule | Content | Decision |
|---|---|---|
| `claude-scholar-core.md` | Identity, communication defaults, planning rule, minimal routing | Not installed: mandates `expression-skill`, overlaps the user's global instructions |
| `agents.md` | Agent table and "use agents proactively" | Not installed: lists agents not vendored |
| `experiment-reproducibility.md` | Seeds, config/env recording; examples are PyTorch/Hydra-centric | Not installed: this project is not PyTorch; the reproducibility requirements are restated in `research-integrity.md` and the existing checklist |
| `coding-style.md`, `security.md` | ML code style, secrets | Not installed: overlap existing project conventions |

| Hook | Event | Behaviour (from source) | Decision |
|---|---|---|---|
| `security-guard.js` | PreToolUse (Bash/Write/Edit) | Blocks catastrophic commands (exit 2); asks confirmation for `rm -rf`, `.env` writes, etc. | Not enabled: changes behaviour of every tool call; the user already has a permission mode |
| `skill-forced-eval.js` | UserPromptSubmit | Reads skills from `~/.claude/skills` and plugin cache and injects an evaluate-skills instruction; skips slash commands | Not enabled: would not see project-level skills (reads only `~/.claude`), duplicates the routing in `stages.json` |
| `session-start.js`, `session-summary.js`, `stop-summary.js` | SessionStart / SessionEnd / Stop | Print git status, write a work log, show temp files | Not enabled: write session logs outside the project's conventions |

Hooks exist only as `hooks/hooks.json` for plugin installs and `settings.json.template` (which wires them to `~/.claude/hooks/*.js` and embeds placeholders for a GitHub token and a Zotero API key).

### 2.5 Dependencies

Node (hooks), Python (skill scripts; `requests` for citation APIs), Git, Zotero + `zotero-mcp` with API key (research-init, literature-reviewer, zotero-* commands), Obsidian vault (kb-* commands, results-report write-back), `pubfig`/`pubtab` (publication-chart-skill; it can try to auto-install), network access (citation APIs). `scripts/setup.sh` installs into `~/.claude`, which would overwrite user-level `settings.json`/`CLAUDE.md` paths; it was not run.

## 3. Orchestration mechanisms already in the repository

- **Prose pipelines:** `research-ideation` (documents `research-ideation → experiments → results-analysis → ml-paper-writing`), `analyze-results` (gated two-stage), `citation-verification` ("supports ml-paper-writing"), `paper-self-review`.
- **Evidence gates inside skills:** `research-init` (dry-run if Zotero unavailable; no proposal unless card passes readiness gate), `results-analysis` (blocker-first, quarantines contradictory stats), `results-report` (hard gate on the analysis bundle), `kb-literature-review` (evidence gate before synthesis).
- **Persistence:** `planning-with-files` (task_plan.md/notes.md) and the Obsidian KB. No machine-readable cross-stage progress record.
- **Routing:** a keyword→skill table inside `skill-forced-eval.js`, and a "Minimal Routing" list in `claude-scholar-core.md`. There is no orchestrating command for the whole lifecycle.

## 4. Findings

**Gaps (missing handoffs)**
1. No single entry point and no stage-level prerequisite tracking; a later skill can run on an unassessed earlier stage.
2. `results-analysis` hands "publication-grade figures" to `publication-chart-skill`, but nothing checks that the figure's data were the validated ones.
3. `ml-paper-writing` → `citation-verification` is advisory; nothing ties each quantitative sentence to a stats-appendix row.
4. No skill for experiment design/execution (S04–S05), evidence-ledger maintenance outside Obsidian (S03), or pre-submission journal-requirement checks (S12). `post-acceptance` starts after acceptance.
5. Venue gap: `ml-paper-writing` ships NeurIPS/ICML/ICLR/ACL/AAAI/COLM templates only; none for IEEE Access.
6. The IEEE Access Figure Engineer instructions do not exist in any searched location.

**Overlaps**
- `results-analysis` figures vs `publication-chart-skill` (upstream resolves it: analysis makes real figures for interpretation; chart skill makes paper-grade ones). Integration rule: S08 re-reads S06 data, never S06 images.
- `ml-paper-writing` citation steps vs `citation-verification` (same workflow, reference-guide level). Both routed at S10; `citation-verification` is primary.
- `nature-*` vs `ml-paper-writing`, `review-response` vs `nature-response`, `/sc:research` vs `research-ideation`/`literature-reviewer`: resolved by not vendoring the Nature and `sc` variants.
- `claude-scholar-core.md` "Required default communication skill" vs the user's own global instructions.

**Conflicts / hazards**
- `rebuttal-writer.md` and `review-response/SKILL.md` hard-code `~/.claude/skills/...`; at project scope those paths do not exist. Handled by `path_overrides` in `stages.json` and a rule note; files left unmodified.
- `results-report` references `obsidian-project-kb-core` for write-back; not vendored, so write-back is unavailable. The report is still written to a file.
- `settings.json.template` holds placeholder secrets and `UNSAFE_OPERATIONS: all` for Zotero. Not used.
- Hooks read `~/.claude` only; they would ignore project-level skills.
- Installing upstream `setup.sh` globally would touch the user's Lori-managed `~/.claude/CLAUDE.md`/`settings.json`. Avoided.

## 5. Decisions

1. Install at **project scope** (`.claude/`), vendoring a minimal, unmodified subset (9 skills, 3 agents, 3 commands) pinned by commit and per-file SHA-256 in `.claude/research-workflow/VENDOR.lock.json`.
2. One new command `/research-workflow`, one machine-readable routing file `stages.json`, one rule `research-integrity.md`, one progress record `docs/workflow/workflow_state.json`, one validator `scripts/scholar/check_integration.py`.
3. No hooks, no global rules, no changes to user-level or existing project files.
4. S04, S05, S12 and the IEEE Access figure procedure are project-owned and labelled so; no skill is pretended to cover them.
