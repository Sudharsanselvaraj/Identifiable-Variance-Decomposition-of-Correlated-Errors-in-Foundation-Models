"""Shared helpers for the round-4 redesigns (output: results/figures/redesign_v4)."""
from __future__ import annotations

import json

from .. import style

OUT4 = style.OUT / "redesign_v4"
(OUT4 / "data").mkdir(parents=True, exist_ok=True)


def save4(fig, fig_id, script, inputs, **extra):
    fig.savefig(OUT4 / f"{fig_id}.pdf", bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUT4 / f"{fig_id}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    style.plt.close(fig)
    man = {"figure_id": fig_id, "script": script, "status": "generated; review pending",
           "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in inputs],
           "git_commit": style.git_commit(), **extra}
    (OUT4 / f"{fig_id}.manifest.json").write_text(json.dumps(man, indent=2) + "\n")
