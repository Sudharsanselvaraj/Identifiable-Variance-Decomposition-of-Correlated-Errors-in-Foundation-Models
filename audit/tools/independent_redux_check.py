#!/usr/bin/env python3
"""Master audit: independent check of the MMLU-Redux sensitivity analysis and of the item-identity assumption.

Independent of scripts/run_exp04_revision3.py and of the `datasets` library: question text is read
directly from the public cais/mmlu parquet files.

1. Item identity: the answer files identify an item as "subject:position". The analysis assumes this
   position is the row of cais/mmlu's test split. Test: the reference model's gold vector must equal
   cais/mmlu's `answer` column row by row, for all 14,042 items.
2. Matching to MMLU-Redux 2.0 by normalised (question, choices); counts per error type.
3. Shared-root coefficient (delete-one-root jackknife) with the erroneous items removed, with only
   the 'ok' items, and with only the Redux items; accuracy recomputed on the item subset.
Outputs: audit/outputs/redux_check.json
"""
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import independent_verify as V  # noqa: E402

CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/mmlu_cache")
CACHE.mkdir(parents=True, exist_ok=True)
norm = lambda s: " ".join(str(s).split())  # noqa: E731


def mmlu_test(subject: str) -> pd.DataFrame:
    f = CACHE / f"{subject}.parquet"
    if not f.exists():
        url = f"https://huggingface.co/datasets/cais/mmlu/resolve/main/{subject}/test-00000-of-00001.parquet"
        f.write_bytes(urllib.request.urlopen(url, timeout=90).read())
    return pd.read_parquet(f)


ref = np.load(V.ROOT / "datasets/ollb/v1/meta-llama__Llama-2-7b-hf.npz")
items, gold_ref = ref["item"], ref["gold"]
subj_of = np.array([i.split(":")[0] for i in items])
pos_of = np.array([int(i.split(":")[1]) for i in items])
out = {}

# ---- 1. item identity
mism, total, len_bad = 0, 0, []
tests = {}
for s in sorted(set(subj_of)):
    t = mmlu_test(s)
    tests[s] = t
    m = subj_of == s
    if len(t) != m.sum():
        len_bad.append((s, len(t), int(m.sum())))
        continue
    g = gold_ref[m][np.argsort(pos_of[m])]
    mism += int((g != t.answer.to_numpy()).sum())
    total += len(g)
out["item_identity"] = {"subjects": len(tests), "items_compared": total, "gold_mismatches": mism,
                        "length_mismatches": len_bad}
print("[1] gold vs cais/mmlu answer:", out["item_identity"])

# ---- 1b. true item identity: question text of the reference model read from the leaderboard itself
import pyarrow.parquet as pq  # noqa: E402
from huggingface_hub import HfFileSystem  # noqa: E402

fs = HfFileSystem()
base = "datasets/open-llm-leaderboard-old/details_meta-llama__Llama-2-7b-hf"
run = str(ref["run"])
squash = lambda s: "".join(str(s).split())  # noqa: E731  (the leaderboard text has joined words, e.g. 'thenumber')
import time  # noqa: E402

lb_text = {}
cache_json = CACHE / "leaderboard_example_text.json"
if cache_json.exists():
    lb_text = json.loads(cache_json.read_text())
for s in sorted(set(subj_of)):
    if s in lb_text:
        continue
    for attempt in range(8):                    # the Hub quota is shared with other jobs: back off on 429
        try:
            fn = fs.glob(f"{base}/{run}/*hendrycksTest-{s}|5_*.parquet")
            with fs.open(fn[0], "rb") as fh:
                lb_text[s] = pq.ParquetFile(fh).read(columns=["example"])["example"].to_pylist()
            break
        except Exception as e:  # noqa: BLE001
            if "429" not in str(e) and "Too Many" not in str(e):
                raise
            time.sleep(60 * (attempt + 1))
    cache_json.write_text(json.dumps(lb_text))
true_row = np.full(len(items), -1)          # leaderboard item -> row of cais/mmlu test, by text
amb = unmatched = gold_bad = 0
for s, texts in lb_text.items():
    t = tests[s]
    cand = {}
    for k, (q, ch) in enumerate(zip(t.question, t.choices)):
        cand.setdefault(squash(f"{q}A.{ch[0]}B.{ch[1]}C.{ch[2]}D.{ch[3]}Answer:"), []).append(k)
    used = set()
    for p, tx in enumerate(texts):
        ks = [k for k in cand.get(squash(tx), []) if k not in used]
        idx = np.flatnonzero((subj_of == s) & (pos_of == p))[0]
        if not ks:
            unmatched += 1
            continue
        amb += len(cand[squash(tx)]) > 1
        k = ks[0]; used.add(k); true_row[idx] = k
        gold_bad += int(gold_ref[idx] != t.answer.iloc[k])
same_pos = int(sum(true_row[i] == pos_of[i] for i in range(len(items))))
out["item_identity_by_text"] = {"items": len(items), "unmatched": int(unmatched), "ambiguous_duplicates": int(amb),
                                "gold_mismatch_after_text_mapping": int(gold_bad),
                                "items_where_leaderboard_position_equals_cais_row": same_pos}
print("[1b] text mapping:", out["item_identity_by_text"])

# ---- 2. match to Redux, two mappings: the paper's (leaderboard position = cais row) and the text-based one
red = pd.read_parquet(V.ROOT / "datasets/mmlu_redux/mmlu_redux_2.parquet")
flag_pos = pd.Series("not in Redux", index=items)      # as in scripts/run_exp04_revision3.py
flag_txt = pd.Series("not in Redux", index=items)      # correct mapping
row_to_item = {(subj_of[i], int(true_row[i])): i for i in range(len(items)) if true_row[i] >= 0}
for s, g in red.groupby("subject"):
    t = tests[s]
    pos = {}
    for k, (q, ch) in enumerate(zip(t.question, t.choices)):
        pos.setdefault((norm(q), tuple(map(norm, ch))), []).append(k)
    for q, ch, et in zip(g.question, g.choices, g.error_type):
        for k in pos.get((norm(q), tuple(map(norm, ch))), []):
            if f"{s}:{k}" in flag_pos.index:
                flag_pos[f"{s}:{k}"] = et
            if (s, k) in row_to_item:
                flag_txt.iloc[row_to_item[(s, k)]] = et
bad_types = ["bad_question_clarity", "wrong_groundtruth", "multiple_correct_answers",
             "no_correct_answer", "expert", "bad_options_clarity"]
out["redux_matching"] = {"redux_rows": int(len(red)),
                         "paper_mapping_flag_counts": {k: int(v) for k, v in flag_pos.value_counts().items()},
                         "text_mapping_flag_counts": {k: int(v) for k, v in flag_txt.value_counts().items()}}
print("[2] paper mapping :", out["redux_matching"]["paper_mapping_flag_counts"])
print("    text mapping  :", out["redux_matching"]["text_mapping_flag_counts"])
fp, ft = flag_pos.to_numpy(), flag_txt.to_numpy()
out["redux_matching"]["items_flagged_erroneous_agreeing_between_mappings"] = int((np.isin(fp, bad_types) & np.isin(ft, bad_types)).sum())

# ---- 3. estimates (text mapping, all four samples; primary also with the paper's old mapping for comparison)
res = {}
for samp, min_acc in (("primary", None), ("primary", 0.30), ("expanded", None), ("expanded", 0.30)):
    tag = samp + ("_S2" if min_acc else "")
    s_df, pred, gold, _ = V.load(samp, min_acc)
    assert np.array_equal(gold, gold_ref)
    maps = {"text_mapping": ft}
    if samp == "primary" and min_acc is None:
        maps["paper_mapping"] = fp
    for mapname, f in maps.items():
        masks = {"erroneous_removed": ~np.isin(f, bad_types), "ok_only": f == "ok", "redux_items_only": f != "not in Redux"}
        if mapname == "paper_mapping":
            masks["all_items"] = np.ones(len(f), bool)
        for name, mk in masks.items():
            acc = (pred[:, mk] == gold[None, mk]).mean(1)
            I, J, y, both, _ = V.pair_outcomes(pred[:, mk], gold[mk])
            X, root = V.design(s_df, acc, I, J)
            b = V.ols(X, y)
            se, _ = V.jackknife(X, y, root, I, J)
            res[f"{tag}|{mapname}|{name}"] = {"items": int(mk.sum()), "shared_root": float(b[1]), "se_jk": float(se[1]),
                                              "ci": [float(b[1] - V.Z * se[1]), float(b[1] + V.Z * se[1])],
                                              "same_month": float(b[2]), "same_month_se_jk": float(se[2])}
            print(f"[3] {tag:12s} {mapname:13s} {name:18s} items {int(mk.sum()):6d}  shared-root {100*b[1]:.2f} [{100*(b[1]-V.Z*se[1]):.2f}, {100*(b[1]+V.Z*se[1]):.2f}]  same-month {100*b[2]:+.2f}", flush=True)
out["estimates"] = res
(V.OUTD / "redux_check.json").write_text(json.dumps(out, indent=1))
