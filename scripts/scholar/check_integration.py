#!/usr/bin/env python3
"""Validation and preflight for the Claude Scholar research-workflow integration.

Modes
  --verify   static integrity: routed components exist, stage graph is acyclic,
             vendored files match .claude/research-workflow/VENDOR.lock.json,
             progress record obeys the gate rules
  --probe    which dependencies are available and what that means per stage
  --status   print the progress record
  --lock SRC regenerate VENDOR.lock.json from a Claude Scholar checkout SRC

Exit code 0 = no errors (warnings allowed), 1 = errors, 2 = bad usage.
Reads only; --lock is the only mode that writes (the lock file).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLAUDE = ROOT / ".claude"
WF = CLAUDE / "research-workflow"
STAGES = WF / "stages.json"
LOCK = WF / "VENDOR.lock.json"
STATE = ROOT / "docs" / "workflow" / "workflow_state.json"

STATUSES = {"not_assessed", "in_progress", "blocked", "degraded", "verified", "skipped"}
VENDORED_DIRS = ("skills", "agents", "commands")


def load(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def frontmatter_name(path: Path) -> str | None:
    m = re.match(r"---\n(.*?)\n---", path.read_text(encoding="utf-8", errors="replace"), re.S)
    if not m:
        return None
    n = re.search(r"^name:\s*(\S+)", m.group(1), re.M)
    return n.group(1).strip("'\"") if n else None


def component_path(root: Path, kind: str, name: str) -> Path:
    base = root / ".claude"
    return {
        "skills": base / "skills" / name / "SKILL.md",
        "agents": base / "agents" / f"{name}.md",
        "commands": base / "commands" / f"{name}.md",
    }[kind]


# ---------------------------------------------------------------- verify
def verify(root: Path = ROOT, stages_path: Path | None = None, lock_path: Path | None = None,
           state_path: Path | None = None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    stages_path = stages_path or root / ".claude/research-workflow/stages.json"
    lock_path = lock_path or root / ".claude/research-workflow/VENDOR.lock.json"
    state_path = state_path or root / "docs/workflow/workflow_state.json"

    if not stages_path.exists():
        return [f"missing {stages_path}"], warnings
    cfg = load(stages_path)
    stages = {s["id"]: s for s in cfg["stages"]}

    # 1. routed components exist and carry the right name
    for s in cfg["stages"]:
        for kind in VENDORED_DIRS:
            for name in s["route"].get(kind, []):
                p = component_path(root, kind, name)
                if not p.exists():
                    errors.append(f"{s['id']}: {kind[:-1]} '{name}' routed but {p.relative_to(root)} is missing")
                    continue
                fm = frontmatter_name(p)
                if fm is not None and fm != name:
                    errors.append(f"{s['id']}: {p.relative_to(root)} declares name '{fm}', expected '{name}'")
        for art in s["route"].get("project_artifacts", []):
            if not (root / art).exists():
                warnings.append(f"{s['id']}: project artifact '{art}' does not exist")
        ref = s["route"].get("reference")
        if ref and not (root / ref).exists():
            errors.append(f"{s['id']}: reference file '{ref}' is missing")
        for r in s["route"].get("rules", []):
            if not (root / ".claude/rules" / f"{r}.md").exists():
                errors.append(f"{s['id']}: rule '{r}' routed but .claude/rules/{r}.md is missing")
        for d in s.get("deps_required", []) + s.get("deps_optional", []):
            if d not in cfg["deps"]:
                errors.append(f"{s['id']}: dependency '{d}' is not declared in deps")

    # 2. stage graph: known ids, acyclic, ids unique
    ids = [s["id"] for s in cfg["stages"]]
    if len(ids) != len(set(ids)):
        errors.append("duplicate stage ids")
    for s in cfg["stages"]:
        for r in s["requires"]:
            if r not in stages:
                errors.append(f"{s['id']}: requires unknown stage {r}")
    seen: dict[str, int] = {}

    def visit(n: str, trail: tuple[str, ...]):
        if seen.get(n) == 2:
            return
        if seen.get(n) == 1:
            errors.append("cycle: " + " -> ".join(trail + (n,)))
            return
        seen[n] = 1
        for r in stages[n]["requires"]:
            if r in stages:
                visit(r, trail + (n,))
        seen[n] = 2

    for n in stages:
        visit(n, ())

    # 3. vendored files match the lock
    if not lock_path.exists():
        errors.append(f"missing lock file {lock_path.relative_to(root)}")
    else:
        lock = load(lock_path)
        for rel, digest in lock["files"].items():
            p = root / rel
            if not p.exists():
                errors.append(f"vendored file missing: {rel}")
            elif sha256(p) != digest:
                errors.append(f"vendored file modified since lock: {rel}")
        locked = set(lock["files"])
        for kind in VENDORED_DIRS:
            for p in (root / ".claude" / kind).rglob("*") if (root / ".claude" / kind).exists() else []:
                rel = p.relative_to(root).as_posix()
                if (p.is_file() and rel not in locked and p.name != ".DS_Store" and "__pycache__" not in rel
                        and rel not in cfg.get("project_owned", [])):
                    warnings.append(f"file under .claude/{kind} not in lock (project-owned?): {rel}")
        # 4. references from vendored text to upstream skills that were not vendored
        absent = set(lock.get("upstream_skills", [])) - set(lock.get("vendored_skills", []))
        dangling: dict[str, set[str]] = {}
        for rel in locked:
            if not rel.endswith(".md"):
                continue
            p = root / rel
            if not p.exists():
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            for name in absent:
                if re.search(r"`" + re.escape(name) + r"`", text):
                    dangling.setdefault(name, set()).add(rel.split("/")[2] if rel.count("/") > 2 else rel)
        for name, where in sorted(dangling.items()):
            warnings.append(f"vendored text references non-vendored skill '{name}' (in {', '.join(sorted(where))})")
        # 5. hard-coded user-level paths
        hard = sorted({r for r in locked if r.endswith(".md") and (root / r).exists()
                       and "~/.claude/skills/" in (root / r).read_text(encoding="utf-8", errors="replace")})
        for r in hard:
            warnings.append(f"hard-coded ~/.claude/skills path (see path_overrides): {r}")

    # 6. progress record
    errors += check_state(cfg, state_path, root)
    return errors, warnings


def check_state(cfg: dict, state_path: Path, root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    if not state_path.exists():
        return [f"missing progress record {state_path}"]
    st = load(state_path)
    rec = st.get("stages", {})
    ids = {s["id"] for s in cfg["stages"]}
    for sid in rec:
        if sid not in ids:
            errors.append(f"state: unknown stage {sid}")
    for s in cfg["stages"]:
        sid = s["id"]
        r = rec.get(sid)
        if r is None:
            errors.append(f"state: stage {sid} has no record")
            continue
        status = r.get("status")
        if status not in STATUSES:
            errors.append(f"state: {sid} has invalid status {status!r}")
            continue
        if status == "verified":
            if not r.get("evidence"):
                errors.append(f"state: {sid} is verified without evidence paths")
            else:
                for e in r["evidence"]:
                    if not (root / e).exists():
                        errors.append(f"state: {sid} evidence path does not exist: {e}")
            if not r.get("verified_on"):
                errors.append(f"state: {sid} is verified without verified_on date")
            for req in s["requires"]:
                if rec.get(req, {}).get("status") not in ("verified", "skipped"):
                    errors.append(f"state: {sid} verified while prerequisite {req} is "
                                  f"{rec.get(req, {}).get('status')!r}")
        if status == "degraded" and not r.get("limitations"):
            errors.append(f"state: {sid} is degraded without limitations text")
        if status == "blocked" and not r.get("blockers"):
            errors.append(f"state: {sid} is blocked without blockers text")
        if status == "skipped" and not r.get("reason"):
            errors.append(f"state: {sid} is skipped without reason")
    return errors


# ----------------------------------------------------------------- probe
def probe_dep(spec: dict) -> tuple[bool, str]:
    kind = spec["kind"]
    if kind == "binary":
        p = shutil.which(spec["name"])
        return bool(p), p or "not on PATH"
    if kind == "any_binary":
        for n in spec["names"]:
            p = shutil.which(n)
            if p:
                return True, p
        return False, "none of " + ", ".join(spec["names"]) + " on PATH"
    if kind == "pymodule":
        try:
            found = importlib.util.find_spec(spec["name"]) is not None
        except (ImportError, ValueError):
            found = False
        return found, "importable" if found else "not installed"
    if kind == "mcp_or_binary":
        p = shutil.which(spec.get("binary", ""))
        if p:
            return True, p
        for cfgp in (Path.home() / ".claude.json", Path.home() / ".claude/settings.json",
                     ROOT / ".mcp.json", ROOT / ".claude/settings.json"):
            try:
                if spec["name"] in (load(cfgp).get("mcpServers") or {}):
                    return True, f"configured in {cfgp}"
            except (OSError, ValueError):
                continue
        return False, "no zotero MCP server configured, zotero-mcp not on PATH"
    return False, f"unknown dependency kind {kind}"


def probe(cfg: dict) -> dict:
    deps = {k: probe_dep(v) for k, v in cfg["deps"].items()}
    stages = {}
    for s in cfg["stages"]:
        missing_req = [d for d in s["deps_required"] if not deps[d][0]]
        missing_opt = [d for d in s["deps_optional"] if not deps[d][0]]
        if missing_req:
            level = "blocked"
        elif missing_opt:
            level = "degraded"
        else:
            level = "ready"
        stages[s["id"]] = {"level": level, "missing_required": missing_req, "missing_optional": missing_opt}
    return {"deps": {k: {"available": a, "detail": d} for k, (a, d) in deps.items()}, "stages": stages}


def cmd_probe(as_json: bool) -> int:
    cfg = load(STAGES)
    res = probe(cfg)
    if as_json:
        print(json.dumps(res, indent=2))
        return 0
    print("Dependencies")
    for k, v in res["deps"].items():
        print(f"  [{'ok' if v['available'] else '--'}] {k:12s} {v['detail']}")
    print("\nStage readiness (dependencies only; says nothing about prerequisite stages)")
    for s in cfg["stages"]:
        r = res["stages"][s["id"]]
        extra = ""
        if r["missing_required"]:
            extra = " missing required: " + ", ".join(r["missing_required"])
        elif r["missing_optional"]:
            extra = " missing optional: " + ", ".join(r["missing_optional"])
        print(f"  {s['id']} {s['name']:48s} {r['level']}{extra}")
    return 0


def cmd_status() -> int:
    cfg = load(STAGES)
    st = load(STATE)
    print(f"project: {st.get('project')}  updated: {st.get('updated')}")
    for s in cfg["stages"]:
        r = st["stages"].get(s["id"], {})
        print(f"  {s['id']} {s['name']:48s} {r.get('status', '?')}")
    opened = [i for i in st.get("open_issues", []) if i.get("status", "open") == "open"]
    print(f"open issues: {len(opened)}")
    for i in opened:
        print(f"  - [{i.get('stage')}] {i.get('text')}")
    return 0


# ------------------------------------------------------------------ lock
def cmd_lock(src: Path) -> int:
    src = src.resolve()
    if not (src / "skills").is_dir():
        print(f"{src} does not look like a Claude Scholar checkout", file=sys.stderr)
        return 2
    try:
        commit = subprocess.run(["git", "-C", str(src), "rev-parse", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        commit = "unknown"
    files = {}
    vendored_skills = []
    patches = load(LOCK).get("patches", {}) if LOCK.exists() else {}
    for kind in VENDORED_DIRS:
        base = CLAUDE / kind
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            rel = p.relative_to(ROOT).as_posix()
            if not p.is_file() or p.name == ".DS_Store" or "__pycache__" in rel:
                continue
            up = src / p.relative_to(CLAUDE)
            if up.exists():  # only files that exist upstream are vendored; others are project-owned
                patch = patches.get(rel)
                if sha256(up) != sha256(p):
                    if not patch or patch["upstream_sha256"] != sha256(up):
                        print(f"refusing to lock: {rel} differs from upstream", file=sys.stderr)
                        return 1
                files[rel] = sha256(p)
    for d in sorted((CLAUDE / "skills").iterdir()):
        if d.is_dir() and (src / "skills" / d.name).is_dir():
            vendored_skills.append(d.name)
    upstream_skills = sorted(d.name for d in (src / "skills").iterdir() if d.is_dir())
    LOCK.write_text(json.dumps({
        "source": "https://github.com/Galaxy-Dawn/claude-scholar",
        "commit": commit, "license": "MIT (.claude/research-workflow/LICENSE.claude-scholar)",
        "vendored_skills": vendored_skills, "upstream_skills": upstream_skills,
        "patches": patches, "files": files}, indent=2) + "\n", encoding="utf-8")
    print(f"locked {len(files)} files at {commit[:12]}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--lock", metavar="SRC")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.lock:
        return cmd_lock(Path(a.lock))
    if a.probe:
        return cmd_probe(a.json)
    if a.status:
        return cmd_status()
    if a.verify:
        errs, warns = verify()
        for w in warns:
            print("WARN ", w)
        for e in errs:
            print("ERROR", e)
        print(f"{len(errs)} error(s), {len(warns)} warning(s)")
        return 1 if errs else 0
    ap.print_usage()
    return 2


if __name__ == "__main__":
    sys.exit(main())
