# 08 Missing citations and references (candidates; existence and fit not verified in this audit)

Claims or methods in the manuscript that rely on an established method or result without a citation. Do not add references merely to increase the count.

| Manuscript location | Claim or method | Candidate source | Priority |
|---|---|---|---|
| Methods (Inference); Robustness | cluster bootstrap over roots with very few effective clusters (2.1) | Cameron, Gelbach and Miller (2008) on bootstrap-based improvements with few clusters; Owen (2007) pigeonhole bootstrap (the code docstring refers to a pigeonhole pairing) | MAJOR: the paper's uncertainty claim rests on few clusters |
| Study Design (equivalence bound); Release Timing | "equivalence bound" from a 90% interval | Schuirmann (1987), two one-sided tests; Lakens (2017) | MAJOR: avoids reading the bound as a TOST |
| Study Design (Rasch null N2) | joint maximum likelihood Rasch model | Rasch (1960); Baker and Kim (2004) | MINOR |
| Supplement (random effects) / Results | DerSimonian-Laird pooling of per-root estimates | DerSimonian and Laird (1986) | MINOR (named only in the supplement) |
| Methods (S1 covariate) | option-position bias in multiple-choice LLM evaluation | Zheng et al., "Large language models are not robust multiple choice selectors" (ICLR 2024) | MAJOR: motivates S1 and the near-chance models |
| Limitations | contamination could create shared memorisation | benchmark-contamination literature (e.g., Magar and Schwartz 2022; Oren et al. 2024) | MINOR |
| Outcome | chance-adjusted agreement (kappa-type) | Cohen (1960) alongside Goel et al. (cited) | MINOR |
| Related Work | "monoculture" literature beyond Kleinberg and Raghavan | Bommasani et al. (cited) | covered |
| Data | Hugging Face metadata, base_model field semantics | Hugging Face model-card documentation | MINOR |
| Introduction | "when several public LLMs are asked the same hard question they often fail together" | Kim et al. (cited) | covered |

Priority claims that must be cited before submission: the few-cluster bootstrap and equivalence-test references, because the paper's central uncertainty statement and its "no stable evidence" interpretation depend on them.
