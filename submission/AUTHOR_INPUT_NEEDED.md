# What only the authors can supply

Nothing below has been invented or filled with a placeholder in the manuscript.

| # | Item | Why | Where it goes |
|---|---|---|---|
| 1 | **ORCID iD of the submitting author** (public and populated) | required by IEEE Access for the portal account | portal; `ieee_access/metadata/submission_form_answers.md` |
| 2 | **Degree names** for Shree Harish V and Lavanya R (and their institutions if different from SRM) | biographies must be complete | `paper/src/ieee_access_manuscript.tex`, the two `IEEEbiographynophoto` blocks (currently "received the degree") |
| 3 | **Copyright-holder line** and written approval of all six co-authors and of both institutions | `docs/release/LICENSE-MIT.draft` must not become `LICENSE` without them (audit item MA-03) | `LICENSE` at the repository root |
| 4 | Confirm the **AI model list and level of use**; say whether any other AI system or version was used for the commits of 2-5 Aug and 16 Aug-16 Sep 2026 (no session logs exist for those dates) | the Acknowledgment names only what the logs show | Acknowledgment and reference [4] |
| 5 | Confirm: not under consideration elsewhere; prior public version withdrawn; no conflicts of interest; all six meet the IEEE definition of authorship | IEEE submission policy | portal; cover letter |
| 6 | Funding: any grant or sponsor to name, or confirm none | the template's first-page support footnote | Acknowledgment / first-page footnote |
| 7 | Opposed reviewers (optional) | portal field | portal |
| 8 | Decide the **repository name / DOI archive**: the README now says the name refers to a withdrawn study; a Zenodo deposit under the current title needs your GitHub-Zenodo link (audit item MA-10) | the Data Availability URL still contains the old name | Zenodo; Data Availability |
| 9 | After the remediation branch is merged: **move the tag `submission-candidate`** (or create a new one) to the commit you actually submit | the tag is the version pin in the checklist | git |
