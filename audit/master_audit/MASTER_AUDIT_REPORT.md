# Master audit — IEEE Access full submission review

**Paper:** *Lineage and Release Timing in Correlated Errors of Open-Weight Language Models: A Pair-Level Study*
**Audited state:** GitHub `main` @ `b9dd314` (tag `submission-candidate`); working tree clean and identical. PDFs rendered and inspected page by page: IEEE manuscript 17 pp., supplement 16 pp., master 26 pp.
**Date:** 16 October 2026. **Mode:** read-only for tracked files; everything new is under `audit/` (untracked). Nothing was committed, pushed or deleted.
**Supporting files in this folder:** `FIGURE_MAP.csv`, `TABLE_MAP.csv`, `RESULT_MAP.csv`, `REFERENCE_MAP.csv`, `PAGE_LAYOUT_MAP_IEEE.csv`, `MASTER_ISSUE_REGISTER.csv`. New tools: `audit/tools/independent_{redux_check,checks2,identifiability,reml_check,reml_rmse,bootstrap_large}.py`; outputs in `audit/outputs/`. The earlier audit (10 Oct) is in `audit/*.md` and PR #6.

---

## 0. Inputs, method, and limits

**Opened directly (not from memory):** a fresh clone of GitHub `main`; every script that generates a figure, table or reported number; the validated answer files (977) and the manifest; the LaTeX sources (IEEE, supplement, master); the three compiled PDFs, every page rendered as an image; each bibliographic entry, checked against the arXiv API, Crossref, DataCite, conference pages and web search.

**Nothing was missing.** One tool was unavailable (WebFetch); arXiv, Crossref and DataCite were queried directly instead.

**Independence.** The auditor is Claude, the same AI family that, per the manuscript's own disclosure, wrote much of the code and text, and which assisted in earlier sessions of this project (see MA-05). Mitigation: estimators were re-implemented from the manuscript's equations with no shared code, external sources were queried directly, and every row of `RESULT_MAP.csv` says what kind of check it received. A human statistician should re-run `audit/tools/` and judge interpretation.

**A mismatch in the prompt, stated plainly.** Several parts of the audit brief (identifiability *gate* results on an empirical population, a design-space *sweep*, Algorithm 1 selecting on family-share bias, D1–D4 simulations, "provisional accuracy") describe the **withdrawn per-model study**. They do not appear in the current manuscript; the closest live analogues are Supplement S1 (precision/identifiability), S3 (simulation check) and S7 (withdrawn evaluation). I audited those, and applied the brief's *principles* (identifiability vs conditioning vs reportability; provenance of every count) to the current study. Labels: VERIFIED, UNVERIFIED, CONFLICT, EVIDENCE GAP, OVERCLAIM. Severities P0–P3.

**Corrections to my own earlier audit (10 Oct).** (1) I rated Fig. 11 "sound"; it has real tick-label collisions (MA-07). (2) I listed the MMLU-Redux sensitivity as "committed only"; checking it independently found a mapping defect (MA-01). (3) I had not verified the classic references online; they are now verified (L).

---

## B. Inventory

Full maps: `FIGURE_MAP.csv` (11 main + 7 supplement figures), `TABLE_MAP.csv` (5 main + 18 supplement tables), `RESULT_MAP.csv` (42 headline numbers), `REFERENCE_MAP.csv` (38 references), `PAGE_LAYOUT_MAP_IEEE.csv`.

**Structure.** Sections I–VIII with subsections I.A–B, III.A–E, IV.A–G, V.A–G; Eq. (1) outcome, (2) pair model, (3) dyadic variance; Data Availability; Acknowledgment; 38 references; six biographies. Supplement S1–S8, Algorithm S1, Eq. (S1). **Datasets:** Open LLM Leaderboard v1 details (per-item, not redistributed), leaderboard contents metadata, Hub metadata caches, configuration-lineage caches, Kim et al. files (CC BY 4.0), MMLU-Redux 2.0 (CC BY 4.0, now tracked), `cais/mmlu` (read for this audit only). **Scripts:** `fetch_v1_contents_meta`, `roster_v1`, `rebuild_frozen_lists`, `compare_rosters`, `download_ollb_v1`, `validation_report`, `run_exp04_{final,item_null,revision2,revision3,heterogeneity,matched_followup,audit_followup}`, `run_pair_gate_audit`, `run_precision_gate`, `make_exp04_{tables,figures}`, `make_master_manuscript`.

**Result of cross-checking the maps** (counts from the CSVs): of 42 headline results, **33 VERIFIED** by independent code or raw-output recomputation, 2 PARTLY verified (root bootstrap upper bound; per-root rows), 4 UNVERIFIED by independent means (permutation test, N2 Rasch null, scaling curve, config-file check), **2 CONFLICT** (MMLU-Redux estimates; AI-model list) and **1 PENDING** (clean-room reproduction). Of 18 figures, 17 VERIFIED and 1 UNVERIFIED (Fig. S6); of 17 table groups, 10 VERIFIED, 5 PARTLY, 2 UNVERIFIED; of 38 references, 35 VERIFIED, 1 PARTLY, 1 UNVERIFIED online, 1 CONFLICT.

---

## C. Novelty and contribution

**What exactly is new.** A pair-level, observational estimate, on 977 validated Open LLM Leaderboard v1 models, of how *declared fine-tune ancestry* (shared root; tree distance) and *release-month proximity* are associated with conditional agreement on the same wrong option, with inference that allows for dependence among pairs (dyadic, root-level, delete-one-root jackknife, root bootstrap). Supporting pieces: an item-by-item validation of reconstructed predictions, and a fully scripted regeneration path.

**Kind of contribution.** *Application of established tools* (OLS, dyadic cluster-robust variance [Aronow et al.], jackknife, accuracy controls) to a *new estimand*; *engineering* (validation pipeline); **no new statistical methodology**. The supplement's variance-decomposition material is an argument for *not* using that design (S1), not a contribution.

**Five closest neighbours** (independently searched; abstracts and, where noted, full texts read):

| Paper | Estimand | Population | Variance decomposition | Lineage handling | Era/time handling | Gate / outcome-independent selection | How this paper differs |
|---|---|---|---|---|---|---|---|
| Kim, Garg, Peng, Garg (ICML 2025) | agreement on the same wrong option | 349 HF + 71 HELM models | no | shared provider / architecture, coded | per-model "generation" covariate | no | per-model declared ancestry; release proximity tested jointly; dependence-aware inference |
| Li, Sarna, Lin (arXiv 2502.03937, 2025) — **uncited** | error correlations among models sharing algorithms, data or a foundation model | real-world ML tasks (abstract and selected passages of the HTML read; full text not read) | no | "fine-tuned from the same foundation model" scenario | none | no | LLM leaderboard scale, item-level wrong-option agreement, release timing, root-level inference |
| Bradley (arXiv 2411.01539, 2024) — **uncited** | pairwise error correlation; clustering | 37 LLMs | no | clusters recover families (descriptive) | none | no | regression with accuracy control and release gap; hundreds of models |
| Tamura et al. (arXiv 2504.19811, 2025) | per-instance correctness prediction | 2,934 HF models, 6 benchmarks | no | parent–child graph as regulariser | none | no | outcome is *which wrong option*, not correctness |
| Hossain et al. (arXiv 2606.20959, 2026) | overlap of temporal-conflict errors | four base models | no | architecture lineage | pretraining recency | no | era vs lineage on 590/928 models and a pair-level model |

Also relevant and cited: Goel et al. (CAPA), Jo et al. (null models), Li & Hai (family vs dependence), Chen, Kuai, Tieman, Kim (ensembles).

**Does the gap survive the most recent work?** Yes, in a narrower form: I found no 2025–2026 study that models per-model declared ancestry and release-month proximity *jointly* as correlates of wrong-option agreement at leaderboard scale with dependence-aware inference. This is a standard web search, not a systematic review, so absence cannot be guaranteed. **But the lineage half is not new on its own** (Li–Sarna–Lin; Kim et al.; Bradley), and two of those works are not cited (MA-09).

**"First / novel / unique" statements.** Exactly one: *"To our knowledge this is the first study to examine declared ancestry and release proximity jointly …"* (Sec. II). Defensible because of "jointly".

| Claimed novelty | Actually supported (conservative) |
|---|---|
| "first study to examine declared ancestry and release proximity jointly" | no earlier study found that models both jointly at this scale; lineage-only error correlation is previously reported |
| "pre-specified pair-level design" | a dated, version-controlled plan, not externally registered (stated) |
| "item-level validation protocol" | argmax-correctness check against the leaderboard's stored flags; it validates correctness, not the chosen wrong option (stated) |
| 13.3-point lineage association | an observational, one-benchmark, one-pipeline estimate; weights pairs equally |

**Publishable at IEEE Access with novelty downgraded?** Yes. IEEE Access judges technical soundness, not novelty; the contribution is a careful, reproducible, honestly bounded empirical study.

---

## D. Scientific story / staging

Read as an argument: problem (shared errors threaten ensembles) → gap (lineage vs era not separated; dependence ignored) → RQ1, RQ2 → data and validation (III) → estimand and model (IV-B/C) → inference (IV-E) → plan and deviations (IV-F) → simulation check of separability (IV-G) → results (V-A…G) → discussion → limitations → conclusion. The earlier study's chain (identifiability gate → empirical gate failure → design-space analysis) is intentionally relegated to S1/S2/S7.

| RQ | Method | Result | Conclusion | Verdict |
|---|---|---|---|---|
| RQ1 shared root → same wrong answer at equal gap and accuracy | Eq. (2), jackknife/dyadic | +13.3 (10.8–15.8); 11.7–13.4 across 12 analyses; 11.0–14.9 across accuracy controls | Sec. VIII sentence 1; Abstract | **Answered**, as an association |
| RQ2 release proximity → agreement at equal lineage and accuracy | gap bins; root-release-month; equivalence bound | within 0.6 pt of zero in the pre-specified model; sign flips across specifications; accuracy-matched +3.3 | "at most weakly … sign depends on the specification" | **Partly answered** (timing proxy noisy; eras nested in lineage) — the paper says so |

*Results with no RQ:* dose-response (supports RQ1, labelled "plan; run after review"), heterogeneity (supports RQ1), lineage detection (descriptive), withdrawn per-model study (excluded). *Unsupported conclusions:* none found beyond one wording item (MA-19) and the MMLU-Redux inference (MA-01).

---

## E. Statistical and mathematical audit

| Element | Finding | Status |
|---|---|---|
| Estimand (Eq. 1) | implemented from the equation with no shared code; matches committed outputs to 1.2e-9 | VERIFIED |
| Model (Eq. 2), reference coding | gap 12+ and different-root pairs are references; design columns equal the repository's | VERIFIED |
| Design matrix, rank, conditioning | rank 8 of 8 in both samples; κ(X'X) = 192 / 199; VIFs ≤ 2.15 (primary), ≤ 2.51 (expanded); corr(shared root, same-month) = 0.099 | VERIFIED |
| Dyadic variance (Eq. 3) | equals brute-force double sum to 1e-16 | VERIFIED |
| Jackknife | equals literal refits (new unit tests); variance concentrated (69% / 86%) | VERIFIED |
| Root bootstrap | lower bound 11.43 confirmed; upper 18.8 at large B vs 19.6 (999 draws) | PARTLY (MA-15) |
| Permutation, N2, pair×item FE, cap-15, config-consistent | match committed outputs only | UNVERIFIED (independent) |
| Accuracy specifications | quadratic, deciles, 20-bin cells, matched pairs reproduced to 3 decimals | VERIFIED |
| Tree distance, relation classes, within-root | reproduced to 2–3 decimals | VERIFIED |
| Per-subject coefficients | reproduced exactly (specification undocumented in the text, MA-11) | VERIFIED |

**Important consequence of the VIFs:** at pair level, lineage and release gap are *not* collinear (VIF 1.05; correlation 0.10). The identification limit the paper describes is substantive (pretraining era is nested in lineage; the Hub creation month is a noisy proxy), **not a rank or conditioning problem**. The Discussion's reading of the joint timing model as "collinearity" refers to the two *timing indicators* with each other, not to lineage; that wording is acceptable but should say so.

**Fixed-effect vs covariance vs conditioning vs reportability (Supplement S1).** Independently recomputed for five designs (16-model, 16 minus Llama-1, 22-, 47-model, nested 72): FE rank/p, κ over every reference choice, and covariance-basis rank match exactly (e.g. 16 models: FE rank 14/15, κ undefined, covariance basis 3/3; nested: 2/3). The manuscript **never calls the variance components "non-identifiable" when only the fixed-effects gate failed**: S1 says the dummy-design rank "is not the relevant condition", the covariance basis has full rank, and the conclusion is imprecision ("does not show that the shares are inestimable"); Table SII lists the earlier "not identifiable" claim as withdrawn. The only design called "not identified" is the nested reference, where covariance-basis rank is 2/3, which is correct. No search hit for "non-identifiable" in either source. **VERIFIED.**

**REML implementation.** The repository's restricted log-likelihood (Woodbury form) equals a brute-force dense REML objective to 1e-10 at 300 random parameter vectors on five designs, and equals two-way ANOVA estimates on balanced data. **But** `CrossedREML.fit` (single-start Nelder–Mead) stops short of the global maximum in 0–15% of Monte Carlo replicates (low-signal scenarios worst); an independent replication of the Table SI Monte Carlo with a global optimiser gives RMSEs within 0.02 of the committed values (e.g. 16-model worst 0.296 vs 0.302), so the conclusion is unchanged (MA-16).

**Unjustified "A implies B" statements.** (1) "so answer-key errors do not drive the estimate" rests on the mis-mapped check (MA-01). (2) "the nulls … show that the lineage contrast does not depend on [the null]" is absolute; the data show it moves by less than 0.2 point (MA-19). (3) "we read this as collinearity, not as two opposing effects" (joint timing model) is an interpretation, flagged as such. Others (e.g. "the leak is a small positive bias … extrapolation, not a measured bias") are properly hedged.

---

## F. Gates, simulation, data integrity, provenance

**Gates, reconstructed from code (not captions):**

| Gate | Manuscript | Code | Threshold | Exact match? |
|---|---|---|---|---|
| Validation (i)–(iii) | 14,042 items; argmax correctness equals stored flag on every item; order and gold equal reference | `fetch_v1.py` (n_bad per item), `validation_report.check_file`, `analysis.choice_matrix` (now also binds file to manifest hash) | zero tolerance | yes |
| S1 covariate | ½Σ_o \|π_i(o) − π_j(o)\| | `analysis.position_tv` | — | yes |
| S2 subset | accuracy ≥ 0.30 | `acc >= min_acc` (0.30) | 0.30 | yes |
| Simulation check | null ≤ 10%, leakage ≤ 10%, power ≥ 80% at λ = 0.05 | plan document + `make_exp04_tables.py` | as stated | yes |
| Simulation generator | θ ~ N(0.3,1), d ~ N(0,1), λ_L/λ_E/λ_A = 0.15, persistence 0.8 | `pair_gate.simulate_choices` (named `lam_G`) | — | yes |
| Precision gate | RMSE of each share ≤ 0.10; scenarios 0.5/0.2/0.3, 0.2/0.5/0.3, balanced, 0.1/0.1/0.8 | `SHARE_RMSE_MAX`, `SCENARIOS` | 0.10 | yes |
| Degenerate / duplicate | ≥ 95% one letter; ≥ 99.9% identical | `run_exp04_revision2.py` lines 228–229 | 0.95 / 0.999 | yes |
| N1a / N1b | distractor nulls; roots weighted equally | `run_exp04_item_null.py` | — | N1a exact; N1b within 0.001 (weighting detail) |
| N2 | Rasch co-failure | `run_exp04_item_null.py` | — | not re-implemented |

**Simulation.** The 500-replicate audit's rates and Wilson intervals recompute exactly from the raw rejection counts (leakage 10.8% [8.4, 13.8], expanded 12.6%; other cells 3.6–7.8%; null 5.8–7.8%; power 100%). Model-level SEs are 5.4% and 3.1% below the simulated spread (primary, cap 40). **Circular calibration:** the thresholds were fixed in the plan before results; the *cap of 40* was chosen from the 20-replicate check, which the 500-replicate audit later ranked differently — the paper says exactly this and keeps cap 40 "because it was the dated choice". Chosen design exceeds its own leakage criterion (10.8% > 10%): disclosed in Sec. IV-G, S3 and Sec. VII-7 (not in the Abstract). No conflation of family-share and era-share quantities: the live paper has no selection algorithm on them.

**Population and provenance.** Every count in Sec. III-C/D recomputes (590 entries = 563 distinct repositories = 552 distinct prediction vectors; 21 one-letter models, all below 0.30, max 0.231; 193 near-identical pairs; 50 entries → 23 repositories). Taxonomy: lineage is declared `base_model` or a documented config-file link; undocumented family merges do not exist because there are no "families"; the only manual list is the nine-entry mirror table (documented). **Valid vs provisional vs unsupported:** the manuscript separates them (Table III statuses; S7 labels recorded / planned / author-reported / unknown). Sweep provenance: no sweep appears in the live manuscript; Table SI's sweep rows (30- and 42-model) were not rebuilt (UNVERIFIED), the other five designs were.

**Withdrawn evaluation (S7).** All 16 per-question files predict option A on 14,042 items with one log-likelihood per item; Qwen-7B's 0.2294 equals the all-A share (first audit). No current script reads them. The new `INVALID_DO_NOT_USE.md` notices are in the folders.

---

## G. Figures and tables

Per-figure and per-table audits with scores are in `FIGURE_MAP.csv` and `TABLE_MAP.csv`. Summary:

* **Data integrity:** every main figure reproduces from data except where listed; no interpolated or invented values were found; every caption names its interval type.
* **Defects:** **Fig. 11** (panel (b) tick labels collide; panel (c) y labels overlap panel (b)) — MA-07. Cosmetic: Fig. 6 pair-count labels touch violin tails; Fig. 9 legend close to titles. Smallest text 7.4–7.9 pt in main figures (IEEE advises about 8 pt).
* **Cross-checks:** simulation table ↔ simulation figure (Table SIV ↔ Fig. S2): equal. Gate table ↔ gate figure: equal. Accuracy table ↔ Fig. 3: equal. Table IV ↔ Fig. 8(a) ↔ Fig. S3: 12 analyses equal. Table V ↔ Figs. 9, 10: equal. Table II ↔ Fig. 2: equal.
* **Table V**: all rows consistent with prose; the "MMLU-Redux flagged items removed" row is mislabelled (MA-01). Supplement Table SXI shows the same issue.

**Fig. 1 stays small** (not enlarged).

---

## H. Results consistency (red-team numerics)

The same numbers were cross-checked across abstract, introduction, results, discussion, conclusion, tables, captions, README and the master source. Findings:

| Claim A | Claim B | Same? | Fix |
|---|---|---|---|
| IEEE source numbers | master source numbers | **same** (differences are LaTeX widths only) | — |
| Abstract 13.3 (10.8–15.8) | Sec. V-B, VI, VIII, Table IV/V, Fig. 7 | same | — |
| Intro "73.4% vs 56.4%" (seven largest roots) | Sec. V-A "73.1% vs 42.0%" (all pairs) | different populations | say so (MA-18) |
| "590 models" (Abstract now "entries") | Table II, Fig. 2 "models" | same objects, different word | acceptable; note in Table II caption |
| README "590 leaderboard entries, 563 distinct repositories" | Sec. III-C | same | — |
| Checklist "manuscript-v3" pin | submission-candidate tag | **conflict** | MA-04 |
| Abstract "pre-specified … not externally registered" | ~30 docs "pre-registered" | **conflict** | MA-10 |
| Table V Redux row 13.4 | correct mapping 13.5 | **conflict** | MA-01 |

No inconsistent rounding of reported statistics was found (all one-decimal in text, three-decimal in tables).

---

## I. Abstract, title, introduction–conclusion consistency

* **Title:** "A Pair-Level Study" — matches the content. The words "variance decomposition", "identifiability-gated" and "empirical gate" from the earlier title are gone from the paper. **The repository URL in Data Availability still names the withdrawn study** ("Identifiable-Variance-Decomposition…"): a reviewer may think the paper and repository describe different studies (MA-10).
* **Abstract** states the 13.3-point association with its interval, the 28.3-point unadjusted figure, "not externally registered", and that the study is diagnostic and observational; it does not imply successful inference where a gate failed. Length 243 words (limit 250).
* Abstract, Introduction contributions, Discussion and Conclusion promise the same thing (association; timing weak and specification-dependent; no ensemble test).

---

## J. Claim-strength audit

Scanned for *proves, demonstrates, establishes, validates, guarantees, sufficient, necessary, identifiable, causal, first, novel, viable, robust, reliable.* No "prove/establish/guarantee/novel/viable" occurs. "Validate" always refers to the item-level check and is qualified ("validates correctness status; it does not independently verify which wrong option"). "Robust" is used for the estimator class and section title. Only items worth changing:

| Claim | Current wording | Evidence | Safe wording | Severity |
|---|---|---|---|---|
| nulls | "show that the lineage contrast does not depend on it" | moves < 0.2 pt | "does not change it appreciably in these data" | P3 (MA-19) |
| answer-key errors | "so answer-key errors do not drive the estimate" | mis-mapped check | restore after re-run (13.5 / 13.4) | P1 (MA-01) |
| novelty | "To our knowledge … first … jointly" | search above | keep (hedged); add the two neighbours | P2 (MA-09) |
| Discussion | "strongly associated" | 13.3 pt, 31% increase | acceptable | — |

---

## K. Limitations and reproducibility

**Limitations coverage.** Sec. VII covers: observational scope; lineage measurement and misclassification; release-timing proxy and nested eras; one benchmark, near-chance models (339 of 977), contamination; outcome scope; identification and few influential roots (now with the drop-two-roots result); simulation leakage miss, SE shortfall and linear-accuracy false rejection, and the unregistered plan. Artifact corruption of the *earlier* study is covered in S2/S7; "lack of a fully passing real population" is covered by S1 (no design reaches RMSE 0.10); synthetic-vs-real in Sec. IV-G; causal scope in IV-C and VI; taxonomy uncertainty in VII-2.

**Can an independent researcher reproduce it today?**

| Stage | Evidence this audit | Status |
|---|---|---|
| Install, tests | 79 tests pass (16 Oct) | VERIFIED |
| Metadata, roster, frozen lists, seed-0 cap-40 sampling | clean clone, 16 Oct 19:23 IST: all four steps exit 0; frozen-list hashes match | VERIFIED |
| Tables and PDFs from committed outputs | byte-identical tables, text-identical PDFs (first audit) | VERIFIED |
| Independent regeneration of the headline and 12 analyses | independent code, 1.2e-9 | VERIFIED |
| Full re-download of all 977 files, validation, `run_exp04_final.py` | **running at the time of writing** (see below) | PENDING (MA-02) |
| Repo URL, tag, licence, seeds, versions | URL live; tag `submission-candidate` exists; seeds recorded; core packages and retrieval path now pinned; **no LICENSE file; checklist pins an older tag** | P1 (MA-03, MA-04) |

**Claimed "available" but not:** a code licence (checklist says "pending"); a version pin that matches the submission. **Newly tracked:** `datasets/mmlu_redux/` (CC BY 4.0) lacks an attribution note (MA-12).

CLEAN_ROOM_RESULT_PLACEHOLDER

---

## L. References

All 38 entries were checked (`REFERENCE_MAP.csv`): 12 arXiv entries against the arXiv API (titles, authors, dates match; Kuai v2 and Messing v6 titles differ from earlier drafts because arXiv versions were retitled), 10 journal and proceedings entries against Crossref, the NeurIPS/ICLR/ACL/PMLR listings for the conference papers, DataCite for the harness, and an HTTP request for the leaderboard URL. The 21 research-paper citations were also claim-checked against their sources in the first audit. **Flags:** [24] Searle et al. is a book not confirmed online (standard citation); [36] cites the harness concept DOI, which now resolves to a 2026 release (MA-17); [38] lists one model where logs show three (MA-05). **Missing:** Li, Sarna & Lin 2025 and Bradley 2024 (MA-09). No reference was found whose cited ID, author list or title was changed without a version explanation.

---

## M. IEEE Access format and visual layout

**Format checks (IEEE Access author guidance, read in the first audit):** abstract 243 words (limit 250); 7 index terms (3–10); 17 pages (under 20); AI disclosure in the Acknowledgment naming system, sections and level of use (**model list incomplete, MA-05**); all figures vector with embedded fonts; references numbered by first citation; biographies for six authors (**two without degree, MA-06**); date/DOI/volume placeholders expected at submission.

**Scores (/10), IEEE manuscript:** page balance 8 · figure distribution 8 · figure sizing/readability 7 · table sizing 8 · caption placement 9 · section flow 8 · whitespace control 7 · text density 6 · two-column balance 8 · overall visual quality 7.

**Page-by-page** (`PAGE_LAYOUT_MAP_IEEE.csv`): 14 pages GREEN, 2 YELLOW (p10: two full-width floats stacked; p14: Fig. 11 defects), **1 RED (p17: five biographies, about 85% blank).**

**Figure distribution map:** p3 Fig. 1 · p5 Fig. 2 · p6 Fig. 3 · p7 Figs. 4–5 · p9 Fig. 6 · p10 Fig. 7 · p11 Fig. 8 · p12 Figs. 9–10 · p14 Fig. 11. Related figures share pages (4–5, 9–10); no multi-page block of unrelated figures; no severe cluster.

**Whitespace:** *intentional* — column ends, small gaps under Figs. 3 and 5. *Unwanted* — p17 (dead page, cause: biography flow; severity P2; fix: complete bios, trim). **Layout commands:** the IEEE source has 12 floats, all `[!t]`, and no `\clearpage`, `\newpage`, `\FloatBarrier`, `[H]` or manual `\vspace` (the only `\vskip` lines are in the preamble's title-spacing macro), so no page is distorted by forced breaks; the IEEE class (`ltxgrid`) ignores float-limit counters. The master source also contains none of these commands: its voids come from ordinary float placement.

**Master paper (26 pp., single column):** content and numbers are identical to the IEEE source and compile without undefined references, but figures 3, 5, 6, 9 and 10 sit alone on pages with 40–60% white space (pp. 7, 10, 13, 18, 20) and it has no biographies or supplement (MA-13). **Supplement (16 pp.):** p12 about 45% blank, p15 about 75% blank before a rotated table; several tables at very small type (MA-14).

---

## N. Submission fitness and mock reviewer panel

| Dimension | Score /10 | Note |
|---|---|---|
| Scientifically defensible | 8 | careful, narrow, honest |
| Statistically defensible | 8 | estimator and inference independently reproduced; few-cluster caveat reported |
| Evidence sufficient | 8 | one mis-targeted robustness check (MA-01) |
| Reproducible | 6 | strong engineering; pending clean-room run, no licence, stale pins |
| References adequate | 7 | all real and accurate; two close neighbours missing |
| Figures and tables adequate | 7 | Fig. 11 defect; Table V row |
| Writing clear | 7 | dense results prose |
| Layout professional | 7 (IEEE) · 5 (master) | dead last page; master voids |
| Scope coherent | 8 | withdrawn study quarantined |
| Claims appropriately cautious | 9 | a strength |

**SUBMISSION STATUS: READY AFTER MINOR REVISION** — with six P1 items (all small) and no P0.

### Fifteen strongest objections, and the authors' honest defence

| # | Objection | Evidence | Valid? | Sev. | Defence / wording needed |
|---|---|---|---|---|---|
| 1 | "Lineage" bundles weights, data, developer, recipe | VI–VII; same-uploader +6.7, shared root stays 12.9 | partly | P2 | Association only; developer control done; dose-response within roots +5.5. Say "declared descent" and avoid mechanism language. |
| 2 | 13.3 describes two roots (70% of pairs); typical root 16.6–25.3 | V-G | yes | P2 | Disclosed; dropping both raises it to 16.0. Keep the "pairs weighted equally" clause. |
| 3 | RQ2 not answerable with this proxy; matched pairs +3.3 | V-D/E | partly | P2 | Sign unstable and bounded; weaken "at most weakly" to "inconclusive in these data". |
| 4 | One benchmark, old pipeline, 42% near chance, contamination | VII-4 | yes (scope) | P2 | S2 gives 12.0; scope stated. |
| 5 | Process credibility: unregistered, same-day plan, ~60 analyses, AI-drafted | IV-F, Table III | partly | P2 | Table III, commit-time evidence, explicit non-registration. Nothing more to weaken. |
| 6 | The MMLU-Redux robustness check flags the wrong items | MA-01 | **yes** | P1 | Fix and rerun; conclusion unchanged (13.5 / 13.4). |
| 7 | Closest work omitted (Li–Sarna–Lin; Bradley) | Sec. II | **yes** | P2 | Cite; novelty remains "jointly". |
| 8 | Reproducibility claims exceed the artifact: no licence, stale pin, "private history" | MA-03/04 | **yes** | P1 | Fix documents; finish clean-room run. |
| 9 | Chosen design fails its own leakage criterion (10.8% > 10%) | IV-G, S3 | yes, disclosed | P3 | Bias ≈ 3e-4 against 0.133; cap fixed before outcomes. |
| 10 | Linear accuracy control rejects falsely 27–31% in the stress scenario | IV-G | yes, disclosed | P2 | Flexible controls give 11.0–14.9; induced bias small (−0.15). |
| 11 | Jackknife chosen as the widest; bootstrap asymmetric; few clusters | V-E | yes | P3 | All three reported; large-B bootstrap 11.4–18.8. |
| 12 | Same-root group includes 32 duplicate-repository pairs (coefficient ≈ 38) | V-F | partly | P3 | Clean sample 12.8. |
| 13 | Only 10% of leaderboard models declare parents: selection | III-B | yes (scope) | P2 | Expanded and strict samples agree (12.7–13.4). |
| 14 | AI-written paper and an AI-run "independent" audit in the repository | Acknowledgment; `audit/` | partly | P1 | Authors directed and checked; **do not call the audit independent**; list every model used; have a human re-run `audit/tools/`. |
| 15 | A withdrawn earlier study and a mismatched repository name suggest a pattern | S2, S7, URL | partly | P3 | Documented transparently; archive a DOI under the current title. |

---

## O. Final output

### Prioritised fix list

| Pri | Where | Problem | Why it matters | Exact fix | Source/code change? | Regenerate? |
|---|---|---|---|---|---|---|
| **P1** MA-01 | `run_exp04_revision3.py` `redux_flags`; Table V; Table SXI; Sec. V-E; S6 | flags assigned by leaderboard position, not question | stated check tests a random subset | map by question text or item hash; re-run R12; 13.4/13.3 → 13.5/13.4, Redux-only 13.1 → 12.9 | code + results | tables, PDFs |
| **P1** MA-02 | clean-room run | pending | "regenerates" claim | finish; record exit codes; fix any diff | none unless fails | none |
| **P1** MA-03 | repo root | no LICENSE | code not reusable | add MIT (draft exists) after approvals | add file | none |
| **P1** MA-04 | checklist §1; README | pins `manuscript-v3`; "history private" | reproducer gets old code | pin `submission-candidate`; delete private-history paragraph | docs | none |
| **P1** MA-05 | Acknowledgment; [38] | model list incomplete (Opus 5, Opus 5.5, Sonnet 5.5) | IEEE policy | list all models and periods; authors confirm | tex | IEEE + master PDFs |
| **P1** MA-06 | biographies; first page | two degrees missing; no ORCID | completeness | authors supply | tex | IEEE PDF |
| P2 MA-07 | Fig. 11 | tick collisions | readability | re-space panels (b)/(c) | figure script | figure + PDFs |
| P2 MA-08 | IEEE p17 | dead page | polish | complete bios, trim | tex | IEEE PDF |
| P2 MA-09 | Sec. II; Table I; refs | two neighbours missing | novelty framing | cite; keep "jointly" | tex | PDFs |
| P2 MA-10 | ~30 docs; URL; docstring | "pre-registered"; old name | contradicts paper | banners; reword; DOI archive | docs | none |
| P2 MA-11 | Sec. V-G | per-subject spec undocumented | reproducibility | add one clause | tex | PDFs |
| P2 MA-12 | `datasets/mmlu_redux/` | no attribution | CC BY | README note | docs | none |
| P2 MA-13 | master PDF | voids | looks unfinished | relax floats | master build | master PDF |
| P3 MA-14…21 | see register | supplement voids; bootstrap draws; optimiser; harness DOI; 73.4 vs 73.1; wording; abstract near limit; unverified rows | polish | per register | mixed | mixed |

### Do-not-touch list

Fig. 2 (study flow), Fig. 5 (worked example), Fig. 8 (heatmaps), Fig. 1 size, Tables III and IV, Table II, the explicit "not externally registered" wording, S1's separation of rank / covariance / precision, S7's evidence labels, the narrow novelty sentence, the Limitations list, the fail-closed loader with manifest hashes, and the figure and table generation scripts (byte-reproducible).

### GO / NO-GO

```
SCIENCE: GO
LAYOUT: GO AFTER P2 FIXES (IEEE: dead last page; master: float voids)
FIGURES: GO AFTER P2 FIX (Fig. 11)
TABLES: GO AFTER P1 FIX (Table V Redux row; Table SXI)
STATISTICS: GO (one stated robustness check mis-targeted; conclusions unchanged)
REPRODUCIBILITY: GO AFTER P1 FIXES (clean-room result, licence, version pin)
REFERENCES: GO AFTER P2 FIX (add two neighbours; cite harness version)
IEEE FORMAT: GO AFTER P1 FIXES (biographies; AI-model list)
OVERALL: GO AFTER P1 FIXES

P0 ISSUES REMAINING: none
P1 ISSUES REMAINING: MA-01, MA-02, MA-03, MA-04, MA-05, MA-06 (six)

FINAL VERDICT: GO AFTER P0+P1 FIXES
```

### First five things that would make an IEEE Access handling editor hesitate on this exact PDF today

1. **Unfinished front/back matter:** template placeholders on page 1, two biographies that say "received the degree" with no degree, and a nearly empty page 17.
2. **A substantial AI role** (code, analysis and drafted text) with a disclosure that names only one of the three Claude models used, and a repository containing an AI-written "independent" audit.
3. **Scope:** one benchmark, one retired leaderboard, 42% of the primary models near chance, and an estimate dominated by two roots (70% of same-root pairs).
4. **The paper's own history:** a withdrawn earlier study (Supplement S2, S7) and a repository whose name still describes it.
5. **Density:** 11 figures, 5 tables and about 60 analyses in 17 pages, with Fig. 11's tick collisions and a results section that reads as a wall of parenthetical numbers.

### Five strongest things in this manuscript as submitted

1. **The central number reproduces from independent code** to 1e-9, together with the other 12 pre-specified analyses, and many "committed-only" extras now match to 2–3 decimals (accuracy specifications, tree distance, within-root gradient, 57 subjects).
2. **Item-by-item validation** of every reconstructed prediction against the leaderboard's stored correctness, with a fail-closed loader that now also binds each file to its model by hash.
3. **Unusual transparency:** Table III labels every analysis, the abstract says "not externally registered", the simulation check's missed criterion is reported, and the withdrawn study is documented rather than hidden.
4. **Calibrated claims:** association not mechanism, timing "at most weakly", influence of two roots and the drop-two-roots result reported, no overreaching verbs.
5. **A scripted regeneration path** (byte-identical tables; 14 of 20 figures from committed outputs alone and all 20 with the validated answer files; 79 passing tests) and verified, accurate references.
