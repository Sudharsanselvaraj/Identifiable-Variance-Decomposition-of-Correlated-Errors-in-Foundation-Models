# Portal answers for the IEEE Access submission form

Generated from `paper/src/ieee_access_manuscript.tex` by `scripts/build_submission_folder.py`
(2026-10-16). Do not edit by hand: change the source and rebuild.

| Field | Answer |
|---|---|
| Manuscript type | Research Article |
| Title | Lineage and Release Timing in Correlated Errors of Open-Weight Language Models: A Pair-Level Study |
| Abstract (239 words, one paragraph) | see below |
| Keywords (7; portal accepts 3-10) | Correlated errors; dyadic regression; error agreement; Hugging Face; large language models; model lineage; Open LLM Leaderboard |
| Authors, in order | Sudharsan S; S. Kanaga Suba Raja; Shree Harish V; Chin-Shiuh Shieh; Mong-Fong Horng; Lavanya R |
| Corresponding author (only one allowed) | S. Kanaga Suba Raja, kanagass@srmist.edu.in |
| Submitting author | **NEEDS AUTHOR INPUT** (the portal account holder; IEEE Access requires a public, populated ORCID iD for this person) |
| ORCID of the submitting author | **NEEDS AUTHOR INPUT** |
| Funding / support | The Acknowledgment states support by the two departments; no grant numbers are given. **NEEDS AUTHOR INPUT**: add any grant or sponsor, or confirm there is none |
| Prior publication / similar work | An earlier per-model version of this study (a 16-model evaluation) was public in the project repository (tag `manuscript-v1-16model`) and its findings are withdrawn; it was not published or submitted elsewhere. **NEEDS AUTHOR INPUT**: confirm |
| Concurrent submission | **NEEDS AUTHOR INPUT**: confirm that the article is not under consideration elsewhere |
| Conflicts of interest | **NEEDS AUTHOR INPUT**: confirm none |
| Human or animal subjects | Not applicable (public leaderboard predictions of language models; no participants) |
| Supplementary material | `supplementary_material.pdf` (S1-S8) |
| Video | none |
| Opposed reviewers | **NEEDS AUTHOR INPUT** (optional list) |
| Data and code availability | https://github.com/Sudharsanselvaraj/Identifiable-Variance-Decomposition-of-Correlated-Errors-in-Foundation-Models (the repository name refers to an earlier withdrawn study; the README says so); version: git tag `submission-candidate` or its successor. Code licence: **NEEDS AUTHOR INPUT** (pending co-author and institutional approval) |

## Abstract

When two open-weight language models both answer a question wrongly, how often do they choose the same wrong option, and is that more closely associated with shared ancestry or with release timing? We checked reconstructed item-level predictions against stored item-level correctness on the Massive Multitask Language Understanding benchmark for 977 models from the Open LLM Leaderboard, which form two overlapping samples that differ in how lineage is declared. In the primary sample (590 leaderboard entries, 173,755 pairs), two models descended from the same declared base model choose the same wrong option 13.3 percentage points more often than unrelated models of equal accuracy and release gap (95% confidence interval 10.8–15.8; pairs weighted equally, so the two largest roots dominate; 28.3 points without the accuracy adjustment); in the expanded sample (928 models) the difference is 12.7 points (11.0–14.5). The association holds across twelve analyses whose plan was committed hours before the first pairwise outcome (not externally registered), root-level inference, item-difficulty-aware null models, a chance-adjusted agreement metric and the removal of duplicate and degenerate models. Release proximity, whether of the models themselves or of their base models, shows only small associations once accuracies are controlled, and their sign depends on the specification: same-month pairs agree up to a few points more in several specifications and less among models above 0.30 accuracy. The study is diagnostic: it does not test ensembles, and the associations are observational in a population dominated by community fine-tunes.

## AI disclosure (Acknowledgment of the manuscript)

This work was supported in part by the Department of Computer Science and Engineering, SRM Institute of Science and Technology, Tiruchirappalli, India, and in part by the Research Institute of IoT Cybersecurity, National Kaohsiung University of Science and Technology, Kaohsiung, Taiwan. In line with the IEEE policy on AI-generated content, the authors disclose that they used Claude (Anthropic), accessed through Claude Code [4]: Claude Opus5 in August 2026 (work on the earlier per-model version of this study) and Claude Opus5.5 and Claude Sonnet5.5 in October 2026. The assistant implemented and debugged the data-extraction, analysis, simulation and figure- and table-generation code; drafted SectionsI–VIII and the supplementary material, which the authors then revised; and, in October 2026, ran a pre-submission audit (a re-implementation of the main estimator written from the manuscript's equations, a check of the references against their sources, and the corrections that followed). The sections drafted with AI assistance carry a citation to the system. The authors directed the study, approved each analysis decision and analysis-plan amendment, checked the outputs, revised the text, and take full responsibility for the methods, results and conclusions.

Sections that carry the citation to the AI system: Introduction, Related Work, Data and Lineage, Study Design,
Results, Discussion, Limitations, Conclusion, and the supplementary material (IEEE Access requires a citation to the
AI system in the sections that use AI-generated text).
