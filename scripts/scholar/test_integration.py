"""Tests for the research-workflow integration. Run: python3 -m pytest scripts/scholar -q

Negative tests mutate a temporary copy of .claude/ and docs/workflow/; the repository is not touched.
"""
import json
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import check_integration as ci  # noqa: E402


@pytest.fixture
def proj(tmp_path):
    shutil.copytree(ci.CLAUDE, tmp_path / ".claude")
    (tmp_path / "docs/workflow").mkdir(parents=True)
    shutil.copy(ci.STATE, tmp_path / "docs/workflow/workflow_state.json")
    return tmp_path


def errs(root):
    return ci.verify(root=root)[0]


def edit_state(root, fn):
    p = root / "docs/workflow/workflow_state.json"
    d = json.loads(p.read_text())
    fn(d)
    p.write_text(json.dumps(d))


def edit_stages(root, fn):
    p = root / ".claude/research-workflow/stages.json"
    d = json.loads(p.read_text())
    fn(d)
    p.write_text(json.dumps(d))


def test_repository_state_has_no_errors():
    e, _ = ci.verify()
    assert e == []


def test_entry_point_exists_with_frontmatter():
    p = ci.CLAUDE / "commands/research-workflow.md"
    assert ci.frontmatter_name(p) == "research-workflow"


def test_all_routed_components_exist():
    cfg = ci.load(ci.STAGES)
    for s in cfg["stages"]:
        for kind in ci.VENDORED_DIRS:
            for n in s["route"].get(kind, []):
                assert ci.component_path(ci.ROOT, kind, n).exists(), (s["id"], kind, n)


def test_pre_existing_commands_still_present():
    for c in ("analyze-results", "research-init", "rebuttal"):
        assert (ci.CLAUDE / "commands" / f"{c}.md").exists()


def test_missing_skill_is_reported(proj):
    shutil.rmtree(proj / ".claude/skills/results-analysis")
    assert any("results-analysis" in e and "S06" in e for e in errs(proj))


def test_missing_agent_is_reported(proj):
    (proj / ".claude/agents/literature-reviewer.md").unlink()
    assert any("literature-reviewer" in e for e in errs(proj))


def test_tampered_vendored_file_is_reported(proj):
    with open(proj / ".claude/skills/results-report/SKILL.md", "a") as f:
        f.write("\nedited\n")
    assert any("modified since lock" in e for e in errs(proj))


def test_cycle_is_reported(proj):
    edit_stages(proj, lambda d: d["stages"][0].update(requires=["S12"]))
    assert any("cycle" in e for e in errs(proj))


def test_unknown_dependency_is_reported(proj):
    edit_stages(proj, lambda d: d["stages"][5]["deps_required"].append("nonexistent"))
    assert any("nonexistent" in e for e in errs(proj))


def test_verified_without_evidence_is_rejected(proj):
    edit_state(proj, lambda d: d["stages"]["S01"].update(status="verified", verified_on="2026-10-26"))
    assert any("S01 is verified without evidence" in e for e in errs(proj))


def test_verified_with_missing_evidence_file_is_rejected(proj):
    edit_state(proj, lambda d: d["stages"]["S01"].update(
        status="verified", verified_on="2026-10-26", evidence=["does/not/exist.md"]))
    assert any("evidence path does not exist" in e for e in errs(proj))


def test_later_stage_cannot_be_verified_over_unassessed_prerequisite(proj):
    (proj / "ev.md").write_text("x")
    edit_state(proj, lambda d: d["stages"]["S06"].update(
        status="verified", verified_on="2026-10-26", evidence=["ev.md"]))
    e = errs(proj)
    assert any("S06 verified while prerequisite S05" in x for x in e)


def test_sample_chain_with_evidence_passes(proj):
    """Sample workflow: S01 -> S02 -> S03 verified in order with evidence passes the gate check."""
    (proj / "ev.md").write_text("x")
    def f(d):
        for sid in ("S01", "S02", "S03"):
            d["stages"][sid].update(status="verified", verified_on="2026-10-26", evidence=["ev.md"])
    edit_state(proj, f)
    assert errs(proj) == []


def test_degraded_and_blocked_need_explanations(proj):
    # start from records with no explanation, whatever the real progress record currently contains
    edit_state(proj, lambda d: d["stages"].update({"S08": {"status": "degraded"}, "S05": {"status": "blocked"}}))
    e = errs(proj)
    assert any("S08 is degraded without" in x for x in e)
    assert any("S05 is blocked without" in x for x in e)


def test_probe_detects_missing_dependency():
    cfg = ci.load(ci.STAGES)
    cfg["deps"]["fake"] = {"kind": "pymodule", "name": "definitely_not_a_module_xyz"}
    cfg["stages"][5]["deps_required"].append("fake")
    res = ci.probe(cfg)
    assert res["stages"]["S06"]["level"] == "blocked"
    assert res["stages"]["S06"]["missing_required"] == ["fake"]


def test_probe_marks_missing_optional_as_degraded():
    cfg = ci.load(ci.STAGES)
    cfg["deps"]["fake"] = {"kind": "binary", "name": "definitely-not-a-binary-xyz"}
    cfg["stages"][2]["deps_optional"].append("fake")
    assert ci.probe(cfg)["stages"]["S03"]["level"] == "degraded"


def test_figure_stage_requires_validated_analysis():
    cfg = ci.load(ci.STAGES)
    s08 = next(s for s in cfg["stages"] if s["id"] == "S08")
    assert "S06" in s08["requires"] and "S07" in s08["requires"]


def test_agent_frontmatter_is_valid_yaml():
    yaml = pytest.importorskip("yaml")
    import re
    # Agents only: upstream analyze-results.md has a strict-YAML error yet loads as a command,
    # so Claude Code tolerates at least some invalid frontmatter.
    for kind in ("agents",):
        for p in sorted((ci.CLAUDE / kind).glob("*.md")):
            m = re.match(r"---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S)
            assert m, p
            d = yaml.safe_load(m.group(1))
            assert isinstance(d, dict) and d.get("description"), p


def test_patched_vendored_files_are_documented():
    lock = ci.load(ci.LOCK)
    for rel, pat in lock.get("patches", {}).items():
        assert pat["upstream_sha256"] != lock["files"][rel]
        assert pat["reason"]
