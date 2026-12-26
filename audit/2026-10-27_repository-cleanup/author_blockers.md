# Author-only blockers (not filled by inference)

Only the authors can supply or decide these. Nothing here was invented.

| # | Item | Why it blocks | Known facts |
|---|---|---|---|
| 1 | **Final source revision, release tag, and whether the paper is in the public release** | The ZIP/main carry the 18-page version; the 20-page version is local only | Local HEAD `3f028a3`; `submission-candidate` tag is older (`0ae08ee`) |
| 2 | **Code license and copyright holder** | No `LICENSE`; MIT is only a draft | Needs six co-author approvals and an institutional IP check (`docs/release/LICENSING_NOTES.md`) |
| 3 | **ORCID IDs** (submitting author at least) | IEEE Access requires a public, populated ORCID | Not in the repository |
| 4 | **Degrees in the biographies** of Shree Harish V and Lavanya R | IEEE biography requirement | Flagged by `scripts/build_submission_folder.py` |
| 5 | **Claude model identifiers and session periods** for the AI-use disclosure | Accuracy of the Acknowledgment and reference [AI system] | Entry lists Opus 5, Opus 5.5, Sonnet 5.5 (Aug-Oct 2026); identifiers and per-period use not recorded |
| 6 | **Authorship and affiliation confirmation, funding statement** | IEEE checklist items 3 and 5 | |
| 7 | **Repository title or rename** | Name refers to the withdrawn study; renaming is the authors' decision | Current name unchanged |
| 8 | **DOI archive decision** (Zenodo or Software Heritage) | Needs a public repository first (it is private) | OpenTimestamps manifest was submitted on 27 Oct; it only fixes the record from that date |
| 9 | **Rights to redistribute** IEEE class, fonts, logos; Kim et al. data; leaderboard metadata caches | Public release scope | `DATA_SOURCES.csv`, `file_release_classification.csv` |
| 10 | **Permission to remove** the eight third-party text extracts from the tree | Rights | Files on `origin/main` |
| 11 | **Confirm** the paper was not submitted elsewhere; list of opposed reviewers; manuscript type | IEEE checklist items 9, 13, 14 | |
