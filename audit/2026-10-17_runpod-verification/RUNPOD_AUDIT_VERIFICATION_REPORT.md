# RunPod execution audit: verification report (17 Oct 2026)

Scope: extension of Supplementary S7. Nothing committed or pushed. `datasets/`, `results/phase2_empirical/` and every earlier invalid artifact are unchanged (git status shows only new files there).

## 1. Reconciliation of the audit statements against the files

| Statement | Result | Source |
|---|---|---|
| 47 candidates, 22-record target roster | Confirmed (47 rows, 22 `kept`; same names as `trait_definition.csv`) | `minimum_valid_population.csv` |
| 20-model GPU manifest | Confirmed (17 bf16 + 3 4-bit planned, plus 2 imputed in the 22) | `a100_full_subset.csv`, `trait_definition.csv` |
| 16 result CSV rows | Confirmed (15 bf16 tag, 1 4-bit tag) | `phase2_eval_results.csv` |
| 16 JSONL files predict option A on every item | Confirmed: 16 files x 14,042 rows, 1 distinct prediction, 1 stored score per item. Field is `predicted`, not `pred` | `results/runpod_audit/jsonl_integrity.csv` |
| 0 of 3 NF4 runs | Confirmed: Qwen1.5-72B, Llama-3.1-70B, Llama-3.3-70B have no row or file | ledger |
| Mistral-Small-4 unscripted FP4 run | **Partly.** Confirmed: planned bf16 (32B), recorded 4-bit tag from the 119B repo. **Not confirmed:** FP4. The code passes only `load_in_4bit=True` (library default type is FP4; I could not check this locally, bitsandbytes is not installed) and no NF4 setting exists anywhere. A patch strips `load_in_*` kwargs for one Mistral class, so even quantization is unconfirmed. The archived checklist calls it NF4, which the code cannot produce. Paper says "precision not confirmed" | `phase2_eval.py`, archived checklist |
| 2 DeepSeek imputations specified, not generated | Confirmed: no `imputed` row, no imputation report or draw file | `impute.py`, `datasets/` |
| Rank 14 of 15, era collapses to ~0 | Confirmed. Rank recomputed independently; fits reproduced to 1e-8 (era variance 2.06e-9) | `audit_summary.json`, `reml_diagnostics.json` |

## 2. Discrepancies and cautions found

1. The uploaded "RunPod A100 Evaluation Audit & Strategic Decision Report" is **not in the repository or Downloads**. I used `docs/08_Reviews/RunPod_Phase2_Audit_2026-10-10.md` as its stand-in. If the uploaded report has facts not in the repo, they are not in the paper.
2. `audit_summary.json` and `Phase2_16Model_Audit.md` call the JSONL files "simulated data". The files are real lm-eval output damaged by an extraction bug, not simulated. The paper says extraction failure.
3. The 16-model REML fit uses lm-eval aggregate accuracies (`trait == csv acc`, max difference 0), not the JSONL. They include 6 chance-level values and are unvalidated, so even family-only shares are not estimates.
4. Transformers pin: pinned 16 Aug (179e8c2), but a later comment cites "transformers 5.15.0" (cca711c) and commit d1d90fd refers to 5.x. Runtime version is unverified. The paper says so.
5. "Chat-template incompatibility" is **not evidenced** in the repo (only tokenizer/loader patches), so it is not claimed.
6. Planned minutes: the cost model sums to 605.0 for the manifest (plan says about 604). 322.3 min (53%) belong to the 4 models never run.
7. `reml_check.json` uses a simulated response. It is cited only as an illustration of a flat surface, labelled as simulated.
8. G3 simulation was **not re-run**; figures read from the committed `g3_report.md`. The precision-gate Monte Carlo was replicated by the earlier master audit (within 0.02).
9. A RunPod invoice exists outside the repo (Downloads). It records a prepaid credit purchase, not usage, so billed cost stays "not recorded". Amount and billing details are deliberately not in the paper or repo.

## 3. Unverified values (stated as such in the paper)
Allocated disk, peak GPU memory, observed GPU runtime, billed cost, runtime package versions; host RAM (117 GB), 16 vCPUs, PyTorch 2.8.0 and the A100 allocation are author-reported only. Result-commit span 16 Aug 18:08 to 18 Aug 09:12 UTC (39 h wall-clock) is the only timing.

## 4. Validation run
- `scripts/make_runpod_audit.py`: asserts all headline counts, then regenerates everything (exit 0).
- Repo intake check on the 20-model manifest, today: FAIL, 34 errors (1 missing models, 1 empty `acc_norm`, 32 per-file).
- Unit tests: extractor/intake/impute modules 22 passed; full suite 83 passed.
- Supplement: 0 undefined references; standalone submission-package compile OK, text identical to repo PDF; no `??` in text.
- Page counts: supplement 21 pp (was 16 at start; S7 now pp. 11-20); main manuscript 18 pp and master 26 pp (unchanged, not rebuilt).
- Pages were checked as rendered images (flow, ledger, environment, failure tables, figures). Remaining LaTeX warnings are underfull/overfull boxes in older tables.

## 5. Files
Scripts: `scripts/make_runpod_audit.py`. Curated inputs: `datasets/coverage/runpod_environment_evidence.csv`, `runpod_failure_register.csv`. Outputs: `results/runpod_audit/` (jsonl_integrity, model_execution_ledger, g3_gate_trace, counts.json, reml_diagnostics.json, intake_check_output.txt); `paper/tables/tab_runpod_{env,counts,ledger,failures}.tex`, `runpod_numbers.tex`; `paper/figures/runpod_{flow,integrity,design}.pdf`. Edited: `paper/src/supplement.tex` (S7 only, plus a macro include and `array`). Main manuscript: no change needed (its introduction already discloses the withdrawn evaluation and points to S7). The submission folder was regenerated with `build_submission_folder.py`, so its supplement PDF/source match.

## 6. Open items
Author statements still without a document: why the 4 models were not run (funding), why Mistral-Small-4 used the 119B repo. Old table `tab_runpod.tex` is still generated but no longer included in S7 (its content is in the ledger).

## 7. Addendum: provider audit log (the provider audit-log export of 2026-10-17, kept outside the repository)
Read in full and reduced by `scripts/extract_runpod_audit_log.py` to `datasets/coverage/runpod_pod_lifecycle.csv` (no e-mail, user id, API-key id or pod id kept; the raw export is not in the repo).
- 5 pods on 4 host machines, 16 Aug 15:15 to 18 Aug 09:45 UTC. P1-P2 are set-up pods with no result commit; the 18 result commits all fall inside P3 (1), P4 (14) and P5 (3). P4 and P5 were created by migrations to different hosts, so **the earlier "one pod" wording was wrong**; the paper now says one pod at a time across three pods.
- Network volumes 300 GB (15:15) and 321 GB (16:45), both **deleted by the provider on 1 Sep 2026**. Raw lm-eval output kept only on them is gone, which supports "not recoverable".
- Create-to-stop total for the three evaluation pods: 22.3 h (upper bound on allocated time; not GPU time, not billed time). Filled "allocated disk" and bounded "observed runtime".
- The log has **no GPU model or count, CPU, RAM, price or package field**: A100, 117 GB, 16 vCPUs, PyTorch 2.8.0 stay author-reported; billed cost stays not recorded.
- Added to S7: Table SXVIII (pods and volumes), environment-table rows, failure F11, resource-provenance text.
