# Third-party material

The Apache-2.0 license in `LICENSE` covers the authors' original code and documentation. It does **not** cover the items below, which keep their own terms.

| Item | Terms | Where |
|---|---|---|
| MMLU-Redux 2.0 annotations | CC BY 4.0 (attribution required; verify at the source) | `datasets/mmlu_redux/` |
| `IEEEtran.cls`, `IEEEtran.bst` (Michael Shell) | LaTeX Project Public License | `paper/support/` |
| `placeins.sty` (Donald Arseneau) | public domain | `paper/support/` |
| Open LLM Leaderboard v1 data and Hugging Face Hub metadata | the sources declare no license; model cards carry their own terms; per-item files are not redistributed (scripts rebuild them) | `datasets/ollb/` caches and frozen lists, see `datasets/DATA_SOURCES.csv` |
| Vendored Claude Scholar files | MIT (`.claude/research-workflow/LICENSE.claude-scholar`) | `.claude/` |
| Runtime dependencies (numpy, scipy, pandas, statsmodels, matplotlib, tabulate, pytest, pyarrow, huggingface_hub) | their own permissive licenses; installed separately, not redistributed | `pyproject.toml` |

Material removed because its rights were unresolved is listed in `docs/release/LICENSING_NOTES.md` and `datasets/DATA_SOURCES.csv`.
