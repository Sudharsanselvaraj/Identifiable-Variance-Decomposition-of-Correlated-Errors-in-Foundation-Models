> **Terminology note:** "pre-registered" in this document means a dated, version-controlled plan in this repository, **not** external registration. The manuscript says "pre-specified". See [`docs/TERMINOLOGY_NOTE.md`](../TERMINOLOGY_NOTE.md).

> **Superseded: earlier study (notice added 2026-10-10).** This document belongs to the earlier per-model variance-decomposition study. That study's item-level predictions were invalid (the extraction code read only option A's log-likelihood) and its findings are withdrawn or corrected (Supplementary Section S2 of the current manuscript). It is kept as research history and is not evidence for the current pair-level study: see [RESEARCH_STATUS.md](../../RESEARCH_STATUS.md).

# Kill Test

Every rejection — of a claim, an experiment, or the program itself — with reason and
status. Mirrors the Disconfirmability Register (`docs/history/withdrawn-per-model-study/06_Results/Negative_Results.md`).

| Date | Item killed | Reason | Status |
|---|---|---|---|
| 2026-08-02 | "Quantitative Genetics" as lead framing | Biology analogy overshadowed the statistical contribution; risk of claiming heredity not identified from observational data | Killed (framing); kept as Phase 3 gated analogy |
| 2026-08-02 | "convergent evolution" as any phrasing | Term claimed by Fu et al. (arXiv:2604.20817) for a different phenomenon | Killed (terminology) |
| 2026-08-02 | "error inheritance" as framing | Violates framing must-hold; replaced with lineage / replicates-blind-spots | Killed (framing) |
| 2026-08-02 | Single merged estimand | Release year is both mediator and confounder; merging conflates the roles | Killed (replaced by θ_P / θ_M rule) |
| _pending_ | D3 nested aliasing | Expected: estimator must fail detectably; if it doesn't, mis-specification is silent | Armed (Phase 1) |
| _pending_ | Diversification-as-remedy | Refuted if V_era dominates (register item 1) | Armed (Phase 2) |
| _pending_ | Breeder's-equation analogy | Refuted if Δerror-response doesn't track h²·S (register item 3) | Armed (Phase 3) |

## Status legend

- **Killed** — permanently rejected (may stay as background/rationale).
- **Alive** — the claim/experiment stands.
- **Armed** — pre-registered condition under which it dies; not yet triggered.

## Review rule

A submission is not ready until every claim in it has a Kill-Test entry, and every
"armed" condition is honestly reported if triggered.
