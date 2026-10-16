# MMLU-Redux 2.0 (third-party data, redistributed with attribution)

`mmlu_redux_2.parquet` holds the 5,700 re-annotated MMLU questions of **MMLU-Redux 2.0**
(100 per subject, 57 subjects) with their annotations: `question`, `choices`, `answer`,
`error_type`, `source`, `correct_answer`, `potential_reason`, `subject`.

| | |
|---|---|
| Source | Hugging Face dataset `edinburgh-dawg/mmlu-redux-2.0` (University of Edinburgh, "dawg") |
| Licence | **Creative Commons Attribution 4.0 International (CC BY 4.0)**, as stated on the dataset card (checked 16 Oct 2026) |
| Citation | A. P. Gema *et al.*, "Are we done with MMLU?", Proc. Conf. Nations of the Americas Chapter of the ACL (NAACL), 2025, pp. 5069-5096, doi:10.18653/v1/2025.naacl-long.262 |
| Changes | The 57 per-subject configurations were concatenated into one parquet file with a `subject` column. The content of every other column is identical to the upstream data (verified 16 Oct 2026: all 5,700 rows equal after sorting). No other change was made. |

The file is used only by `scripts/run_exp04_revision3.py` (section R12, the answer-key sensitivity
analysis). The mapping from leaderboard items to MMLU rows needed by that analysis is
`datasets/ollb/item_cais_row.csv` (integers only), built by `scripts/build_item_map.py`.

This notice covers `datasets/mmlu_redux/` only. The repository's code licence status is in
`docs/release/LICENSING_NOTES.md`.
