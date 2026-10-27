# A-03 Chronology and history-rewrite disclosure: DRAFT FOR AUTHOR REVIEW

Status: **APPLIED to the manuscript on 27 Oct 2026 at the author's instruction** (Study Design, Analysis Plan and Deviations; shortened variant, 20 pages kept by trimming ~8 lines of the paper's own text elsewhere in Study Design, Robustness and Results). Repository history and GitHub were not modified; no external timestamp was created. All facts below were read from git or the GitHub API (read-only) on 27 Oct 2026.

## What the repository shows (verified)
1. **A history rewrite happened on 9 Oct 2026.** Commit `3d32260` (17:35 IST): "update recorded commit hashes after removing the unlicensed metadata file from branch history". A branch `backup/pre-history-rewrite` (tip `de7b6fb`, author date 17:34:25 IST) exists locally and on `origin`.
2. **What the rewrite changed.** For the four commits that have a pre-rewrite twin (`c4a990b`/`e233fc5` amendment 3; `2d4429a`/`679c5b7` the 12 pre-specified results; `b049a9c`/`a008920` inference audit; `0aa190b`/`639d885` nulls), `git diff --stat` between twin and rewritten commit shows exactly one file deleted: `datasets/ollb/v1_contents_meta.csv` (7,261 lines). All other files are byte-identical, including the analysis-plan document (same blob `72d0f993`). Author dates are identical across twins (for example 14:44:47 and 15:55:50 IST). The plan commit `898c223` (11:27) and amendment 2 `6ef5daa` (13:09) have no twin because they predate the file.
3. **GitHub holds both histories.** `gh api` returns `e233fc5` (committer 09:14:47Z = 14:44:47 IST) and the pre-rewrite twin `2d4429a`.
4. **Server-side push times (the only independent clock).** The earliest push event visible through the GitHub events API for `main` is **14:43:07Z = 20:13 IST on 9 Oct 2026** (head `a867266`, "manuscript v5", author time 20:12 IST). The first pair outcomes were committed at 15:55 IST. Therefore **no third-party timestamp precedes the first outcomes**; the order "plan, amendments, first outcomes" rests on the commit author dates, which cannot be independently authenticated. (The events API shows only recent events and may omit earlier pushes; confirm in the repository's GitHub Insights or by asking GitHub support for push logs.)
5. **The manuscript's current wording.** "The plan, the three amendments and the first pair outcome were all committed on 9 October 2026, within about four and a half hours; the order is recorded only by the repository's commit times." It does not mention the rewrite, and Table III and the abstract call the plan "pre-specified", not "pre-registered" (correct).

## Assessment
The core claim (the plan preceded the outcomes by hours) is supported by identical author dates in the rewritten and the pre-rewrite histories and by a content-neutral rewrite (one unlicensed file removed). It is not independently timestamped. The omission of the rewrite from the manuscript is a transparency gap, not evidence of manipulation; it becomes an integrity problem only if left undisclosed. Not BLOCKER on current evidence.

## Proposed wording (about 80 words; for Study Design, "Analysis Plan and Deviations", replacing the final clause of the existing sentence on commit times)
> The plan, the three amendments and the first pair outcomes were committed on 9 October 2026, within about four and a half hours (author dates 11:27 to 15:55 IST). The repository history was rewritten the same evening, after these commits, solely to remove one unlicensed metadata file; the pre-rewrite history is preserved in the branch \texttt{backup/pre-history-rewrite}, commit dates are unchanged, and no other file differs. The work was first pushed to GitHub at 20:13 IST, after the first outcomes, so the order rests on commit dates and is not independently timestamped.

Page cost: about 4 lines (the manuscript is at exactly 20 pages; adding it needs 4 lines removed elsewhere, or a shorter variant: delete the third sentence's "so the order rests ..." clause).

## Options to add an independent timestamp (none executed; each publishes something outward)
- Archive the repository in Software Heritage (`https://archive.softwareheritage.org/save/`) and cite the SWHID of the 9 Oct plan commit; this proves the content existed by the archive date, not before it.
- Create a Zenodo/GitHub release of the plan commit (DOI with deposit date).
- Anchor the plan document's hash with OpenTimestamps or a signed tag.
None can establish a date earlier than today; they only fix the record from now on. State this limit in the paper.

## Questions for the authors
1. Was the rewrite performed only to remove the unlicensed file, as the commit message says?
2. Were any pushes made before 20:13 IST that the events API no longer shows?
3. Do you want the disclosure in the main text (Study Design), in Limitations, or only in the supplement and README?
4. Which of the options above do you approve (they publish content externally)?

## Resolution (27 Oct 2026)
- Questions 1 and 2 are facts only the authors know; the applied text asserts only what git shows (rewrite removed one file; push at 20:13 IST per the events API). Please confirm or correct before submission; if an earlier push existed, the sentence "first push ... 20:13 IST" must change.
- Question 3: placed in the main text (Study Design). Question 4: no outward-publishing option was run (needs a separate explicit approval).
- Applied wording (differs slightly from the proposal): "(11:27 to 15:55 IST). The history was rewritten that evening solely to remove one unlicensed metadata file; the pre-rewrite history is kept in the branch backup/pre-history-rewrite, commit dates are unchanged and no other file differs. The first push to GitHub (20:13 IST) followed the first outcomes, so the order rests on commit dates and is not independently timestamped."
- Text trimmed to make room (no result, number or claim removed): wording tightened in the Introduction (earlier-version sentences), the simulation paragraph, the Results heterogeneity paragraph, the primary-results paragraph (dropped "The other gap bins show the same pattern."), and the crossed-random-effects sentence.

## Author confirmation (27 Oct 2026, in chat)
Questions 1 and 2 answered by the author: nothing was pushed before 20:13 IST on 9 Oct 2026, and the rewrite was performed only to remove the unlicensed file. The applied manuscript sentences are therefore consistent with the author's account. This is the author's statement; it is not independently verifiable from the repository.
