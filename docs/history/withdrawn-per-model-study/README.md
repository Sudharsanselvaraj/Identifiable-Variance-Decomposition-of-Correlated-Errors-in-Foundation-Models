# Withdrawn per-model study (August–October 2026)

The repository began as a per-model variance-decomposition study ("identifiable variance decomposition of correlated errors"), which gave the repository its first name (`Identifiable-Variance-Decomposition-of-Correlated-Errors-in-Foundation-Models`, renamed `dyadic-lineage-error-concordance` on 29 Dec 2026). Its item-level predictions were invalid (the extraction code read only option A's log-likelihood), and its findings are withdrawn or corrected; supplement section S2 lists each one, and section S7 documents a later per-model evaluation on rented GPUs whose per-question outputs are also invalid.

**Nothing in this folder is evidence for the current paper.** The documents are kept unchanged as research history, and most carry a "Superseded" notice.

| Path | Contents |
|---|---|
| `00_Project/` | Research protocol and project framing |
| `01_Literature/` | Literature map, citation graph, related-work gaps, terminology |
| `02_Theory/` | Identifiability, statistical and causal models, co-failure ceiling |
| `03_Data/` | Dataset inventory, metadata, model lineages |
| `04_Methodology/` | Experimental design, baselines, evaluation, threats to validity |
| `06_Results/` | Ablations, negative results, reviewer questions |
| `09_Roadmap/` | Timeline, publication plan, future work |
| `10_Population/` | Population, lineage, trait and selection definitions |
| `archive/` | Reproducibility checklist of the 16-model version |
| `CLAIM_AUDIT.md`, `EVIDENCE_MATRIX.md`, `FINAL_EVIDENCE_MATRIX.md`, `EMPIRICAL_EVALUATION_VALIDITY_AUDIT.md`, `PEER_REVIEW.md`, `PEER_REVIEW_SIMULATION.md` | Audits and simulated reviews of the withdrawn study |

The analysis plans of that study (`Exp01`–`Exp03`) remain in [`../../05_Experiments/`](../../05_Experiments) next to the current plan, because the paper cites that folder. Its code is in `src/lineage_era/` (legacy modules listed in [`src/lineage_era/README.md`](../../../src/lineage_era/README.md)), and its simulated dry-run outputs are in [`results/withdrawn_study_dryrun/`](../../../results/withdrawn_study_dryrun).
