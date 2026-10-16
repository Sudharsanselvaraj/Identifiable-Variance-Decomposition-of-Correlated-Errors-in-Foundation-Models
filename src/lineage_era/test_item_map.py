"""datasets/ollb/item_cais_row.csv: leaderboard item -> cais/mmlu row (audit MA-01).

The leaderboard lists each subject's questions in a different order from cais/mmlu; the map must be a
permutation of 0..n-1 within every subject, cover each item once, and not be the identity.
"""
from pathlib import Path

import pandas as pd
import pytest

MAP = Path(__file__).resolve().parents[2] / "datasets" / "ollb" / "item_cais_row.csv"
pytestmark = pytest.mark.skipif(not MAP.exists(), reason="item map not built")


def test_map_covers_every_item_once():
    m = pd.read_csv(MAP)
    assert len(m) == 14042 and m.item.is_unique
    assert (m.item == m.subject + ":" + m.position.astype(str)).all()
    assert m.subject.nunique() == 57


def test_map_is_a_permutation_within_each_subject():
    m = pd.read_csv(MAP)
    for s, g in m.groupby("subject"):
        n = len(g)
        assert sorted(g.position) == list(range(n)), s
        assert sorted(g.cais_row) == list(range(n)), s


def test_leaderboard_order_is_not_cais_order():
    """The defect behind MA-01: position == row would be the identity map. Only chance coincidences remain."""
    m = pd.read_csv(MAP)
    assert (m.position == m.cais_row).mean() < 0.01
