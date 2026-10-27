# Research integrity rules

Apply to every stage of `/research-workflow` and to any ad-hoc work on the manuscript, results, figures or references in this repository. They add to, and do not replace, the user's global instructions and the rules in `docs/REPRODUCIBILITY_CHECKLIST.md`.

## Never

- Invent data, results, references, citations, p-values, intervals or experimental outcomes.
- Say a skill, agent, script, test or analysis ran when it did not. If a component or dependency is unavailable, say so and say what was done instead.
- Change a conclusion to improve presentation. A review may recommend wording changes; the researcher decides.
- Present simulated, illustrative or inferred numbers as measured. Label them in the text and in captions.
- Overwrite the manuscript source, result files or datasets without a git-tracked original or a copy. Work on a branch.
- Upload, send, push, merge, open a PR or delete anything without an explicit request in the chat.

## Always

- Keep the unit of analysis, sample sizes, model configuration, seeds, dataset hashes and code commit next to every result that is reported.
- Mark each analysis as pre-specified or post hoc, matching `docs/05_Experiments/Exp04_Leaderboard_Lineage_Era.md`.
- Treat a reference as unverified until its existence and the sentence it supports have both been checked against an accessible source. Abstract-only reading supports only what the abstract says.
- Carry numbers between stages by copying from the stats appendix, never by re-deriving or re-rounding them.
- Record failed validations, unavailable dependencies, assumptions and open questions in `docs/workflow/workflow_state.json` (`open_issues`).
- A stage is `verified` only with evidence paths, a date and verified prerequisites. Later stages must not treat `not_assessed`, `blocked` or `degraded` earlier stages as verified.

## Conflicts with vendored Claude Scholar files

- Vendored files under `.claude/skills`, `.claude/agents` and `.claude/commands` are unmodified upstream copies (see `.claude/research-workflow/VENDOR.lock.json`). Do not edit them; extend through `.claude/research-workflow/stages.json` and this file.
- Where a vendored file names `~/.claude/skills/<x>`, read `.claude/skills/<x>` in this project.
- Claude Scholar hooks (`security-guard`, `skill-forced-eval`, session hooks) are not enabled in this project.
