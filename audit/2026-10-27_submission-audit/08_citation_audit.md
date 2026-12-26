# 08 Citation and bibliography audit

Method. For each of the 40 bibliography entries: (1) in-text locations extracted from the LaTeX source (all 40 cited, none missing, none unused); (2) identity checked against arXiv abstract pages, PMLR / ICLR / NeurIPS / ACL proceedings pages, or search results for the exact title; (3) claim support checked against the abstract, and for the four most consequential related-work claims against the full text (PDF text extracted locally or the arXiv HTML). Abstract-only agreement is recorded as METADATA VERIFIED with SUPPORT PARTIAL; it is never recorded as VERIFIED. Web checks were made on 27 Oct 2026.

## Result
| Status | Identity | Claim support |
|---|---|---|
| VERIFIED | 5 (kim2025, bradley2024, lihai2026, hossain2026, goel2025) | 3 (kim2025, bradley2024, lihai2026) |
| METADATA VERIFIED | 17 | - |
| SUPPORT PARTIAL | - | 19 |
| UNVERIFIED (not checked) | 18 | 18 |
| BROKEN / SUPPORT NOT FOUND | 0 | 0 |

The 18 UNVERIFIED entries are `claude2026` (not independently verifiable) and 17 standard sources not checked in this pass (Dietterich 2000, Kuncheva and Whitaker 2003, Patterson and Thompson 1971, Harville 1977, Searle et al. 1992, Brennan 2001, Fafchamps and Gubert 2007, Cameron et al. 2011, Aronow et al. 2015, Efron 1982, Breiman 2001, Kleinberg and Raghavan 2021, Bommasani et al. 2022, Beeching et al. 2023, Hendrycks et al. 2021, Gao et al. 2021, Gema et al. 2025). The 16 Oct audit has a reference map (`audit/2026-10-16_master-audit/REFERENCE_MAP.csv`) that was not re-verified. **The statement "all important citations have been checked for both identity and claim support" cannot be made.**

## Findings that matter
1. **Initial false alarm resolved.** The abstract of Li and Hai (2607.23931) describes 28 models and no families, which looked like a mis-attribution. The full text confirms the manuscript's statement: 20 open-weight instruction-tuned models from 10 families, and a same-family association whose 95% interval includes zero (Appendix S10). Hossain et al. likewise supports the manuscript only through the full text. Lesson: the abstract alone is not a basis for marking either citation as unsupported or supported.
2. **Kim et al. (2025), the central comparator.** Verified from the arXiv HTML: Open LLM Leaderboard **v2**, 349 models, 60,726 pairs, mean agreement 0.423 against a random baseline of 0.127 (more than 80% of questions have 10 options); regressors include same company, same architecture, accuracy, a model-level "generation" variable (coefficient 0.0031), no description of how SEs are computed or of dependence correction. The manuscript's characterisation is accurate. Two cautions: their 0.423 and this paper's 4-option mean of 0.423 are different quantities that coincide numerically; and their abstract reports that newer models are more correlated, so release timing is not absent from prior work, which the novelty section must respect (see 04).
3. **Wording stronger than the source.** Kim D. 2026: "the only stable remaining signal" versus the abstract's "with one exception". Chen 2026: the ceiling holds for policies returning one member's answer; "mixture-of-agents" is not clearly covered. Hossain 2026: the four models include instruct variants ("base models" unverified).
4. **Unchecked consistency claim.** The manuscript says the original CAPA uses option probabilities that were not retained; this was not checked against Goel et al.
5. **Preprint reliance.** Eleven of 40 entries are 2026 arXiv preprints, several cited as evidence about LLM behaviour. They are labelled as preprints; no conclusion depends on them.
6. **Self-citation.** One self-citation-like entry exists only for the AI system (`claude2026`); no excessive self-citation.
7. **Non-peer-reviewed web source for the data.** The Open LLM Leaderboard Space is cited by URL with no archive identifier; the leaderboard's per-item details declare no licence (the manuscript says so).

## Recommended actions
- Verify the 17 standard references and `claude2026` before submission (identity, pages, DOI).
- Replace "only" (Kim D.), qualify "mixture-of-agents" (Chen), soften "base models" (Hossain).
- Add a version string and access dates for `claude2026` and an archive link for the leaderboard.
