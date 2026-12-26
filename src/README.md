# Source

The installable Python package `lineage_era` (`python -m pip install -e ".[test,ollb]"`).

| Path | Contents |
|---|---|
| [`lineage_era/ollb/`](lineage_era/ollb) | **Current study:** Open LLM Leaderboard pipeline (Hub metadata, lineage resolution, extraction and validation, simulation check, pair-level analysis) |
| [`lineage_era/analysis/`](lineage_era/analysis) | Per-model precision analysis of the withdrawn study; also used in supplement S1 |
| `lineage_era/phase*.py`, `audit_16model*.py`, `dgp.py`, `estimator.py`, … | Legacy modules of the withdrawn per-model study, kept as history |
| `lineage_era/test_*.py` | Package tests (`python -m pytest -m "not slow"`) |

[`lineage_era/README.md`](lineage_era/README.md) maps each module to the current or the withdrawn study. Module paths stay as they are because the supplement cites some of them and the tests import them.
