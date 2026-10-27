import json
from .. import style
OUT5 = style.OUT / "redesign_v5"; (OUT5 / "data").mkdir(parents=True, exist_ok=True)
def save5(fig, fig_id, script, inputs, **extra):
    fig.savefig(OUT5 / f"{fig_id}.pdf", bbox_inches="tight", pad_inches=0.03, metadata={"CreationDate": None})
    fig.savefig(OUT5 / f"{fig_id}.png", dpi=300, bbox_inches="tight", pad_inches=0.03)
    style.plt.close(fig)
    man = {"figure_id": fig_id, "script": script, "status": "pilot; review pending", "inputs": [{"path": str(p.relative_to(style.ROOT)), "sha256": style.sha256(p)} for p in inputs], "git_commit": style.git_commit(), **extra}
    (OUT5 / f"{fig_id}.manifest.json").write_text(json.dumps(man, indent=2) + "\n")
