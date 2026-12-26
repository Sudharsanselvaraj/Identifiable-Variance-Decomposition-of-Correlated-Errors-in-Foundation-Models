"""Read-only: which files import the legacy (withdrawn-study) modules of src/lineage_era? Output: audit/2026-10-27_repository-cleanup/legacy_dependencies.csv + summary."""
import ast, csv, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
tracked = subprocess.run(["git", "ls-files", "*.py"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
pkg = "src/lineage_era/"
legacy_names = {"analysis", "audit_16model", "audit_16model_full", "dgp", "estimator", "gen_all_figures", "gen_manuscript_figures", "generate_figures", "make_paper_figures",
                "metrics", "occupancy", "phase0_audit", "phase1_simulation"}
legacy = {Path(p).stem if Path(p).parent == Path(pkg.rstrip("/")) else Path(p).parts[2] for p in tracked
          if p.startswith(pkg) and not p.startswith(pkg + "ollb/") and (Path(p).stem in legacy_names or Path(p).stem.startswith("phase2_") or Path(p).parts[2] == "analysis")}
legacy = {l for l in legacy if l in legacy_names or l.startswith("phase2_")}
rows = []
for p in tracked:
    try:
        tree = ast.parse((ROOT / p).read_text())
    except Exception:
        continue
    mods = []
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module:
            mods.append((n.module, [a.name for a in n.names], n.level))
        elif isinstance(n, ast.Import):
            mods += [(a.name, [], 0) for a in n.names]
    for m, names, level in mods:
        parts = m.split(".")
        hit = None
        if parts[0] == "lineage_era" and len(parts) > 1 and parts[1] in legacy:
            hit = parts[1]
        elif parts[0] == "lineage_era" and len(parts) == 1:
            hit = next((n for n in names if n in legacy), None)
        elif level and m.split(".")[0] in legacy:
            hit = m.split(".")[0]
        if hit:
            importer_cls = ("legacy" if (p.startswith(pkg) and not p.startswith(pkg + "ollb/") and Path(p).stem in legacy | {"__init__"}) or Path(p).stem.startswith(("phase2_", "audit_16")) else
                            "ollb" if p.startswith(pkg + "ollb/") else "test" if "/test" in p or Path(p).name.startswith("test_") else "script/analysis")
            rows.append(dict(importer=p, imports_legacy_module=hit, importer_class=importer_cls))
with open(ROOT / "audit/2026-10-27_repository-cleanup/legacy_dependencies.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["importer", "imports_legacy_module", "importer_class"]); w.writeheader(); w.writerows(rows)
from collections import Counter
print("legacy modules:", sorted(legacy))
print("imports by importer class:", Counter(r["importer_class"] for r in rows))
print("non-legacy importers (these block a move):")
for r in rows:
    if r["importer_class"] != "legacy":
        print("  ", r["importer"], "->", r["imports_legacy_module"], f"({r['importer_class']})")
