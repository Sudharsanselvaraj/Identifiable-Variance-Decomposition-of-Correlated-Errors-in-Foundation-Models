"""fetch_v1.reference() must be thread-safe (audit MA-02).

A clean-room download on 16 Oct 2026 validated 976 of 977 models: with 8 worker threads, a second thread could
see the half-built reference cache, miss a subject and return 'row_count_mismatch' for a model that is fine
(0-hero/Matter-0.2-7B, the first in the list). The committed manifest was produced on a run where the race did not
trigger. This test widens the race window deterministically.
"""
import threading
import time

import numpy as np

from lineage_era.ollb import fetch_v1


class SlowNpz(dict):
    """npz stand-in whose array access is slow, so that building the cache takes long enough to overlap."""

    def __getitem__(self, key):
        time.sleep(0.004)
        return super().__getitem__(key)


def test_reference_is_complete_for_every_concurrent_caller(monkeypatch):
    subjects = [f"subj{k:02d}" for k in range(57)]
    items = np.array([f"{s}:{p}" for s in subjects for p in range(4)])
    z = SlowNpz(item=items, gold=np.zeros(len(items), np.int8), hash=np.array([""] * len(items)))
    monkeypatch.setattr(fetch_v1.np, "load", lambda path: z)
    monkeypatch.setattr(fetch_v1, "_ref_cache", {})
    start = threading.Barrier(8)
    seen = []

    def work(delay):
        start.wait()
        time.sleep(delay)             # later callers arrive while the first is still building the cache
        seen.append(len(fetch_v1.reference()))

    threads = [threading.Thread(target=work, args=(0.02 * k,)) for k in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert seen == [57] * 8, seen
