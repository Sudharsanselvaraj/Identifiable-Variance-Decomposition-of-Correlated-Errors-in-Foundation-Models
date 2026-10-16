#!/usr/bin/env python3
"""Map every leaderboard item ('subject:position') to its row in cais/mmlu (test split).

The leaderboard's per-item files are NOT in cais/mmlu order: the same 14,042 questions appear in a fixed,
different order within each subject (found by the 16 Oct 2026 audit; the reference model's gold vector disagrees
with cais/mmlu 'answer' on 10,403 rows if position is assumed to equal row). Anything that needs the question
itself (the MMLU-Redux sensitivity analysis, R12) must therefore map by question text, not by position.

Method: the reference model's details file stores the full prompt of every item in the 'example' column, in
leaderboard order. Each prompt is matched to a cais/mmlu row on whitespace-stripped (question, four choices); the
leaderboard text has a few joined words (e.g. 'thenumber') so whitespace is ignored on both sides. Fail-closed:
every item must match exactly one unused cais row and the gold answer must agree for all 14,042 items.

Usage (repo root; needs network and datasets/ollb/v1/meta-llama__Llama-2-7b-hf.npz):
    python3 scripts/build_item_map.py
Output: datasets/ollb/item_cais_row.csv (item, subject, position, cais_row: integers only, no question text)
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "datasets" / "ollb" / "v1" / "meta-llama__Llama-2-7b-hf.npz"
OUT = ROOT / "datasets" / "ollb" / "item_cais_row.csv"
BASE = "datasets/open-llm-leaderboard-old/details_meta-llama__Llama-2-7b-hf"


def squash(s: str) -> str:
    return "".join(str(s).split())


def leaderboard_prompts(subject: str, run: str) -> list[str]:
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem
    fs = HfFileSystem()
    for attempt in range(8):                      # the Hub request quota may be shared with other jobs
        try:
            fn = fs.glob(f"{BASE}/{run}/*hendrycksTest-{subject}|5_*.parquet")
            with fs.open(fn[0], "rb") as fh:
                return pq.ParquetFile(fh).read(columns=["example"])["example"].to_pylist()
        except Exception as exc:  # noqa: BLE001
            if "429" not in str(exc) and "Too Many" not in str(exc):
                raise
            time.sleep(60 * (attempt + 1))
    raise RuntimeError(f"rate limited too long for {subject}")


def main() -> int:
    from datasets import load_dataset
    ref = np.load(REF)
    items, gold, run = ref["item"], ref["gold"], str(ref["run"])
    subj = np.array([i.split(":")[0] for i in items])
    pos = np.array([int(i.split(":")[1]) for i in items])
    rows, problems = [], []
    for s in sorted(set(subj)):
        test = load_dataset("cais/mmlu", s, split="test").to_pandas()
        texts = leaderboard_prompts(s, run)
        cand: dict[str, list[int]] = {}
        for k, (q, ch) in enumerate(zip(test.question, test.choices)):
            cand.setdefault(squash(f"{q}A.{ch[0]}B.{ch[1]}C.{ch[2]}D.{ch[3]}Answer:"), []).append(k)
        used: set[int] = set()
        for p, tx in enumerate(texts):
            ks = [k for k in cand.get(squash(tx), []) if k not in used]
            idx = np.flatnonzero((subj == s) & (pos == p))
            if len(idx) != 1 or not ks:
                problems.append(f"{s}:{p} unmatched")
                continue
            k = ks[0]
            used.add(k)
            if int(gold[idx[0]]) != int(test.answer.iloc[k]):
                problems.append(f"{s}:{p} gold {gold[idx[0]]} != cais answer {test.answer.iloc[k]}")
            rows.append((items[idx[0]], s, p, k))
        print(f"{s}: {len(texts)} items mapped", flush=True)
    if problems or len(rows) != len(items):
        print(f"FAILED: {len(problems)} problem(s), {len(rows)} of {len(items)} mapped: {problems[:5]}")
        return 1
    df = pd.DataFrame(rows, columns=["item", "subject", "position", "cais_row"]).sort_values(["subject", "position"])
    df.to_csv(OUT, index=False)
    same = int((df.position == df.cais_row).sum())
    print(f"wrote {OUT} ({len(df)} items; {same} items have leaderboard position == cais row)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
