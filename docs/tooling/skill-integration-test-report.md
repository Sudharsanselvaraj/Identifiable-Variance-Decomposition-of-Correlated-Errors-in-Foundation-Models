# Skill-integration test report

Date: 2026-10-26. Branch `feat/scholar-research-workflow` (nothing committed). Claude Scholar commit `d394fb5`. Environment: macOS, Python 3.11, pytest. All results below were produced by commands run in this session.

## Results

| # | Check | Command | Result |
|---|---|---|---|
| 1 | Static integrity of the integration (routed skills/agents/commands/rules exist, frontmatter names match, stage graph acyclic, 145 vendored files match SHA-256 lock, progress record obeys gate rules) | `python3 scripts/scholar/check_integration.py --verify` | **0 errors, 3 warnings** (below) |
| 2 | Integration tests (17) | `python3 -m pytest scripts/scholar -v` | **17 passed**, 0 failed |
| 3 | Dependency probe detects unavailable components | `check_integration.py --probe` | Reports `pubfig`, `pubtab`, `zotero_mcp`, `bibtexparser` unavailable; S01, S02, S08, S10 show `degraded`; all others `ready` |
| 4 | Existing project tests not broken | `python3 -m pytest -q -m "not slow"` (repo's configured testpaths) | **81 passed**, 2 deselected |
| 5 | Existing project files untouched | `git status` / `git diff --quiet HEAD -- scripts/*.py src` | New untracked: `.claude/`, `docs/workflow/`, `scripts/scholar/`, three docs. Pre-existing modified PDFs/figures were already modified before this work and were not touched |
| 6 | Vendored scripts start | `format-checker.py --help`, `ensure_publication_tooling.py --help` | Both start; the first warns that `bibtexparser` is not installed |

Negative tests in (2) show the gates fire: missing skill, missing agent, tampered vendored file, dependency cycle, undeclared dependency, `verified` without evidence, `verified` with a non-existent evidence file, `verified` over an unassessed prerequisite, `degraded`/`blocked` without explanation, missing required dependency ⇒ `blocked`, missing optional ⇒ `degraded`. A sample chain S01→S03 verified in order with evidence passes.

Warnings from (1), all expected and documented in the audit:
- `results-report` mentions `obsidian-project-kb-core` (not vendored; no vault write-back).
- `rebuttal-writer.md` and `review-response/SKILL.md` hard-code `~/.claude/skills/` (handled by `path_overrides`; files left unmodified).

## Not verified

- **The slash command was not invoked.** `/research-workflow` and the vendored commands/skills/agents load when Claude Code starts a session in this directory; I could not start a new session from here. What was verified is that the files exist, have valid frontmatter, and match the routing. Check it by opening a new session and typing `/research-workflow probe`.
- **No stage was executed end to end.** The "sample workflow" is the state-gate chain in the tests, run on a temporary copy; no skill (results-analysis, citation-verification, etc.) was run on the paper's data, and no artifacts such as `analysis-report.md` were produced. `/research-workflow` has therefore not been exercised.
- **Traceability of results and citations to sources** is enforced as rules and gates (state evidence paths, ledger requirement), not tested against the manuscript. The paper's bibliography is embedded in the `.tex` (no `.bib`), so `citation-verification` scripts have no direct input; extraction would be needed at S10.
- `pubfig`/`pubtab` were not installed or exercised (installation is left to the researcher). No figure was produced.
- `ensure_publication_tooling.py` was only run with `--help` because its purpose is to install packages.
- Zotero/Obsidian paths, network citation APIs and the hooks were not exercised; hooks are not enabled.
- The IEEE Access Figure Engineer instructions were not found, so no such skill was integrated; a project-written stand-in procedure exists (`.claude/research-workflow/figure-engineering-ieee-access.md`) and is untested.
- Current IEEE Access formatting requirements were not fetched (S12 does this at run time).

## Remaining limitations

1. S04, S05 and S12 have no repository skill; they are project-owned and rely on the researcher's scripts and checklists.
2. `ml-paper-writing` has no IEEE Access template; the project's IEEEtran source governs layout.
3. 2.1 MB of upstream files are vendored; upgrades are a manual copy + `--lock` + `--verify`.
4. The progress record is seeded `not_assessed` for all stages; assessing the current paper's real status is the first job of `/research-workflow existing`.
5. The validator checks structure and gates, not scientific correctness.
