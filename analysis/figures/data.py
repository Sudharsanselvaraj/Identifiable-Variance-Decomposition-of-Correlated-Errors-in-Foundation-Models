"""Data access for the figure pipeline. Wraps the project's own loader so figures read the same pairs
as every reported analysis, and fails loudly if a required input is missing or inconsistent."""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

RES = ROOT / "results"


def need(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"required input missing: {path}")
    return path


@lru_cache(maxsize=None)
def pairs(pop: str, min_acc: float | None = None) -> dict:
    """Pair-level data for a population: X design, y outcome, i/j model indices, rid root ids, acc, pop frame."""
    np.seterr(all="ignore")
    import run_exp04_final as R
    d = R.prepared(pop, min_acc=min_acc)
    d["group_name"] = d["pop"].groupby(d["rid"])["root"].first()
    return d


def csv(rel: str) -> pd.DataFrame:
    return pd.read_csv(need(RES / rel))
