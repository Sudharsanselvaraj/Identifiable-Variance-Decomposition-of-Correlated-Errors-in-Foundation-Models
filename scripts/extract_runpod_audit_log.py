#!/usr/bin/env python3
"""Reduce a RunPod account audit-log export to its pod and volume lifecycle.

The raw export holds account e-mail addresses, user and API-key identifiers; none is
kept. Output (committed input of scripts/make_runpod_audit.py):
  datasets/coverage/runpod_pod_lifecycle.csv   one row per pod and per network volume

Pods get labels P1.. in order of creation; machines are numbered M1.. in order of
first appearance; the provider ids are dropped. The log records no GPU type, RAM,
CPU, container disk, billing or software, so none of those is output.

Usage: python3 scripts/extract_runpod_audit_log.py ~/Downloads/audit-logs-2026-10-17.json
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main(path: str) -> None:
    ev = sorted(json.loads(Path(path).read_text()), key=lambda e: e["timestamp"])
    pods, vols, machines = {}, {}, {}
    for e in ev:
        t, rid, act, kind = e["timestamp"], e["resourceId"], e["action"], e["resourceType"]
        v = json.loads(e["value"]) if e.get("value") else {}
        if kind == "pod":
            p = pods.setdefault(rid, {"created": None, "ended": None, "end_action": None, "machine": None,
                                      "migrated_from": None})
            if act == "create":
                p["created"] = t
                p["machine"] = machines.setdefault(v["machineId"], f"M{len(machines) + 1}")
            elif act in ("stop", "terminate", "delete") and p["ended"] is None:
                p["ended"], p["end_action"] = t, act
        elif kind == "network volume":
            q = vols.setdefault(rid, {})
            if act == "create":
                q.update(created=t, size_gb=v["size"])
            elif act == "delete":
                q.update(deleted=t, deleted_by=e["actorId"])
    order = sorted((k for k, p in pods.items() if p["created"]), key=lambda k: pods[k]["created"])
    label = {k: f"P{i + 1}" for i, k in enumerate(order)}
    rows = []
    for k in order:
        p = pods[k]
        rows.append({"kind": "pod", "label": label[k], "created_utc": p["created"], "ended_utc": p["ended"],
                     "end_action": p["end_action"], "machine": p["machine"], "size_gb": "",
                     "note": ""})
    # successor chain: a migration request appears with the creation of the new pod
    for e in ev:
        if e["action"] == "migration_requested":
            src = e["resourceId"]
            v = json.loads(e["value"])
            succ = [k for k in order if pods[k]["created"] == e["timestamp"] and k != src]
            for r in rows:
                if succ and r["label"] == label[succ[0]]:
                    r["note"] = f"migration of {label[src]} to a different machine"
    for i, (k, q) in enumerate(sorted(vols.items(), key=lambda kv: kv[1]["created"])):
        rows.append({"kind": "network volume", "label": f"V{i + 1}", "created_utc": q["created"],
                     "ended_utc": q.get("deleted"), "end_action": "delete (" + q.get("deleted_by", "") + ")",
                     "machine": "", "size_gb": q["size_gb"], "note": ""})
    out = ROOT / "datasets" / "coverage" / "runpod_pod_lifecycle.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print(pd.DataFrame(rows).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
