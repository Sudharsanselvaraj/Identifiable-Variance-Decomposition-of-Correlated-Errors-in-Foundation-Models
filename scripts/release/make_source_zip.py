"""Builds the source ZIP of a git revision for a release, deliberately and checkably.

    python scripts/release/make_source_zip.py [REF] [--out dist]

Uses `git archive` (tracked files only; git-ignored and untracked files cannot leak in), then checks the archive against the release boundary and writes
a SHA-256 file and a JSON manifest next to it. It refuses to finish if LICENSE is missing or if a manuscript, supplement, submission package, PDF of the paper
or a path in the forbidden list is present. It does not create a tag or publish anything.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FORBIDDEN_PREFIXES = ("paper/src/", "paper/build/", "submission/", "datasets/eval_samples.sim/", "datasets/kim/")
FORBIDDEN_PATTERNS = (r"(^|/)ieee_access_manuscript", r"(^|/)supplement\.tex$", r"audit/2026-10-26_full-manuscript-repair/refs/.*\.txt$", r"\.docx$", r"\.fls$")
REQUIRED = ("LICENSE", "README.md", "pyproject.toml", "CITATION.cff", "THIRD_PARTY.md")


def git(*a) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ref", nargs="?", default="HEAD")
    ap.add_argument("--out", default="dist")
    a = ap.parse_args()
    commit = git("rev-parse", a.ref)
    short = commit[:9]
    out = ROOT / a.out
    out.mkdir(exist_ok=True)
    zpath = out / f"lineage-era-source-{short}.zip"
    subprocess.run(["git", "archive", "--format=zip", f"--prefix=lineage-era-{short}/", "-o", str(zpath), commit], cwd=ROOT, check=True)
    problems = []
    with zipfile.ZipFile(zpath) as z:
        names = [n.split("/", 1)[1] for n in z.namelist() if "/" in n and not n.endswith("/")]
        bad = zipfile.ZipFile(zpath).testzip()
    if bad:
        problems.append(f"corrupt member: {bad}")
    for n in names:
        if n.startswith(FORBIDDEN_PREFIXES) or any(re.search(p, n) for p in FORBIDDEN_PATTERNS):
            problems.append(f"forbidden path in archive: {n}")
    for r in REQUIRED:
        if r not in names:
            problems.append(f"required file missing: {r}")
    digest = hashlib.sha256(zpath.read_bytes()).hexdigest()
    (out / f"{zpath.name}.sha256").write_text(f"{digest}  {zpath.name}\n")
    manifest = {"commit": commit, "ref": a.ref, "archive": zpath.name, "sha256": digest, "files": len(names), "bytes": zpath.stat().st_size,
                "tags_pointing_here": [t for t in git("tag", "--points-at", commit).splitlines() if t], "problems": problems}
    (out / f"{zpath.name}.manifest.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps({k: manifest[k] for k in ("commit", "archive", "files", "bytes", "tags_pointing_here", "problems")}, indent=1))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
