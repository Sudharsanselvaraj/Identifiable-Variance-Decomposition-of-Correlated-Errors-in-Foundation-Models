#!/usr/bin/env python3
"""Check (and optionally fix) that the manual bibliography follows first-citation order.

IEEE numbers references in order of first citation. The manuscripts use a hand-written
thebibliography, so adding a citation anywhere can silently put numbers out of order.

Usage (repo root):
    python3 scripts/check_bibliography_order.py [--fix] [file.tex]     (default: paper/src/ieee_access_manuscript.tex)
Exit status 1 if the order is wrong (check mode), or if a cited key has no \\bibitem or a \\bibitem is never cited.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(argv: list[str]) -> int:
    fix = "--fix" in argv
    files = [a for a in argv if not a.startswith("--")]
    path = Path(files[0]) if files else ROOT / "paper" / "src" / "ieee_access_manuscript.tex"
    tex = path.read_text()
    head, _, rest = tex.partition("\\begin{thebibliography}")
    block, end, tail = rest.partition("\\end{thebibliography}")
    # strip comments so commented-out \cite does not count
    body = re.sub(r"(?<!\\)%.*", "", head)
    order: list[str] = []
    for m in re.finditer(r"\\cite\w*\{([^}]*)\}", body):
        for k in (x.strip() for x in m.group(1).split(",")):
            if k and k not in order:
                order.append(k)
    first, items = block.split("\\bibitem", 1)[0], re.split(r"(?=\\bibitem\{)", block)[1:]
    entries = {re.match(r"\\bibitem\{([^}]*)\}", it).group(1): it.rstrip() + "\n\n" for it in items}
    have = list(entries)
    missing = [k for k in order if k not in entries]
    uncited = [k for k in have if k not in order]
    if missing or uncited:
        print(f"cited but no bibitem: {missing}; bibitem never cited: {uncited}")
        return 1
    if have == order:
        print(f"OK: {len(order)} references in first-citation order")
        return 0
    moved = [(i + 1, k) for i, k in enumerate(have) if order[i] != k]
    print(f"OUT OF ORDER: {len(moved)} of {len(have)} positions differ; first at [{moved[0][0]}] {moved[0][1]} (expected {order[moved[0][0] - 1]})")
    if not fix:
        return 1
    first_text = first  # the "{40}" label argument, kept as is
    new_block = first_text + "".join(entries[k] for k in order)
    path.write_text(head + "\\begin{thebibliography}" + new_block + end + tail)
    print(f"reordered {path.name}: bibliography now follows first citation")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
