# Changelog

Notable changes to this repository. Dates are commit or merge dates (UTC+05:30). The manuscript itself is not part of the repository; the commits named below mark the code state behind each manuscript version (their `manuscript-*` tags were removed on 29 Dec 2026).

## v1.1.0 (2026-12-29): Zenodo release

- Archived on Zenodo: doi 10.5281/zenodo.25747594 (concept DOI for all versions: 10.5281/zenodo.25747593), built from commit `f9b95df` with `scripts/release/make_source_zip.py`.
- Repository renamed from `Identifiable-Variance-Decomposition-of-Correlated-Errors-in-Foundation-Models` to `dyadic-lineage-error-concordance` (29 Dec 2026); GitHub redirects the old URL. Links in the README, `CITATION.cff`, issue templates, reproducibility checklist and submission builder updated. Historical records keep the old URL.
- Claude Code tooling (`.claude/`, `scripts/scholar/`, `docs/tooling/`) removed from the published repository; it is kept outside version control (`.gitignore`).
- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md` and `SECURITY.md` moved to `.github/` (GitHub still shows them).
- README: TL;DR, headline figure; news and AI-use sections removed, limitations shortened; repository description and topics set on GitHub.
- Tags of manuscript versions (`manuscript-v1-16model`, `manuscript-v2-exp04`, `manuscript-v3`, `manuscript-v3-dev`, `manuscript-v5`, `manuscript-v6`, `submission-candidate`) deleted from GitHub on 29 Dec 2026; their commits remain in the history. `v1.0.0-code` is kept.

## 2026-12-26: repository structure (pull request #21)

- `audit/`: loose records gathered into one dated folder per audit (`2026-10-10_research-audit/`, `2026-10-16_master-audit/`, `2026-10-17_figure-redesign/`, `2026-10-17_runpod-verification/`, `2026-10-26_full-manuscript-repair/`, `2026-10-27_*`); `audit/tools/` and `audit/outputs/` unchanged because the supplement cites them. New `audit/README.md` index.
- `docs/`: documents of the withdrawn per-model study moved to `docs/history/withdrawn-per-model-study/`; Claude Code tooling notes moved to `docs/tooling/`; `docs/README.md` rewritten. `docs/05_Experiments/` unchanged because the paper cites it.
- `src/results/` (simulated dry-run outputs of the withdrawn study) moved to `results/withdrawn_study_dryrun/`, so `src/` holds only code.
- New `scripts/README.md`, `src/README.md` and `analysis/README.md`; empty placeholder files removed (`notebooks/`, `src/.gitkeep`, `datasets/.gitkeep`).
- References to the moved paths updated in documents and code; dated data records (`.csv`, `.json` under `audit/` and `results/`) keep the paths valid on their date.

## 2026-12-26: front page and community files (pull request #20)

- Repository organisation: new README layout, contributing guide, code of conduct, security policy, changelog, and issue and pull request templates. `CITATION.cff` and the README list the current four authors and the target journal (IEEE Latin America Transactions).

## 2026-12-26: December analyses (pull request #19)

- Added `scripts/run_exp04_same_architecture.py` and `results/exp04_same_architecture/` (post hoc): the shared-root coefficient among models of the same architecture and of similar size.
- Added `scripts/run_fewcluster_intervals.py` and `results/exp04_fewcluster/` (post hoc, exploratory): few-cluster *t* intervals and per-root jackknife variance shares.
- Added the figure scripts `analysis/figures/redesign/rd10` to `rd13b`.

## v1.0.0-code (2026-10-27)

- Code, results and documentation release under the Apache License 2.0 (pull requests #10 to #18): license, `CITATION.cff` and third-party notice; release boundary that keeps the manuscript, supplement and submission files out of the repository; removal of withdrawn data and third-party text; structural clean-up.

## 2026-10-10 to 2026-10-17: audits and corrections

- Validation gate, precision analysis, figure review and audit fixes (pull requests #2 to #9). Submission candidate: commit `b9dd314` (2026-10-11).

## 2026-10-09: pair-level study

- Analysis plan and three dated amendments; download and validation of the Open LLM Leaderboard predictions; pre-specified pair-level analyses. Manuscript versions at commits `249f6d8`, `7f99217`, `a867266` and `2ae523e`.
- The history was rewritten once on this day, only to remove one unlicensed metadata file; the earlier history is on the branch `backup/pre-history-rewrite`.

## 2026-08 to 2026-09: withdrawn per-model study

- Earlier per-model variance-decomposition study, later withdrawn (see `RESEARCH_STATUS.md` and supplement sections S2 and S7). Withdrawn version: commit `4749ad9`.
