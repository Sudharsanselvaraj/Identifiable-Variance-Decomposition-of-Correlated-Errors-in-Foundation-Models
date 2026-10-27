# Datasets

**No rights are assumed.** The table of every dataset family with its source, license, transformations and release status is [`DATA_SOURCES.csv`](DATA_SOURCES.csv). Entries marked `AUTHOR/LEGAL CHECK REQUIRED` have an unresolved license; do not redistribute them elsewhere.

| Path | Status | Note |
|---|---|---|
| `ollb/frozen/` | current | Frozen model lists (public versions); hashes recorded in `results/exp04_rosters/` |
| `ollb/` (metadata, roster, lineage caches) | current, rights unresolved | Rebuilt by `scripts/fetch_v1_contents_meta.py` and `lineage_era.ollb.roster_v1`; the source declares no license |
| `ollb/v1/` (not in git) | current | About 11 GB of per-item answer files; `scripts/download_ollb_v1.py` |
| `mmlu_redux/` | current (robustness) | MMLU-Redux 2.0 annotations, CC BY 4.0 per the licensing notes; keep the attribution |
| `kim/` | **removed 2026-10-27** | Data released with Kim et al.; license unverified, so it is no longer redistributed (in git history; restore from the authors' release if needed) |
| `eval_samples/`, `eval_samples.sim/` | **WITHDRAWN, data removed 2026-10-27** | Earlier per-model evaluation; invalid extraction of option-A likelihoods. The data files (about 185 MB) are no longer redistributed (in git history); only `eval_samples/INVALID_DO_NOT_USE.md` stays. |
| `coverage/`, `phase2_*.csv` | **WITHDRAWN: NOT USED FOR CURRENT INFERENCE** | Planning and result tables of the earlier evaluation, kept as research history. |

Per-item leaderboard files and the full metadata copy are not redistributed; scripts rebuild them and verify them against recorded SHA-256 hashes.
