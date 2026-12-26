"""Read-only inventory for the repository-cleanup review (27 Oct 2026).
Writes: audit/2026-10-27_repository-cleanup/file_release_classification.csv, audit/2026-10-27_repository-cleanup/figure_asset_map.csv, audit/2026-10-27_repository-cleanup/inventory_summary.json
Nothing in the repository is moved, edited or deleted by this script.
"""
import csv, hashlib, json, re, subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sh = lambda *a: subprocess.run(a, cwd=ROOT, capture_output=True, text=True).stdout
files = [f for f in sh("git", "ls-files").splitlines() if f and (ROOT / f).exists()]


def sha(p):
    h = hashlib.sha256()
    h.update((ROOT / p).read_bytes())
    return h.hexdigest()


def classify(p):
    """(family, status, release, note). release: public-ok | public-after-license | needs-rights-check | exclude-by-default | internal-only | generated"""
    if p.startswith(".claude/skills/ml-paper-writing/templates/"):
        return ("tooling", "vendored-third-party", "needs-rights-check", "conference templates (AAAI/ACL/ICLR/ICML/NeurIPS/COLM): redistribution terms unverified; not needed to reproduce the study")
    if p.startswith(".claude/"):
        return ("tooling", "optional-dev-tooling", "needs-rights-check", "agent skills/commands incl. vendored Claude Scholar copies (see .claude/research-workflow/VENDOR.lock.json); not required to run the analysis")
    if p == "IEEEtran.cls" or p.startswith("paper/support/"):
        return ("template-assets", "third-party", "needs-rights-check", "IEEE class/fonts/logos/placeholder photos: redistribution rules unverified")
    if p.startswith("submission/ieee_access/source/"):
        return ("submission", "generated-copy", "needs-rights-check", "flattened standalone source; contains IEEE class/style files")
    if p.startswith("submission/"):
        return ("submission", "generated-or-instructions", "generated", "regenerate with scripts/build_submission_folder.py; checksums and log are rebuilt with it")
    if p.startswith("paper/build/"):
        return ("paper", "generated", "generated", "build output of make -C paper")
    if p.startswith("paper/src/") or p in ("paper/Makefile", "paper/captions_split.md"):
        return ("paper", "canonical-current", "public-after-license", "manuscript/supplement source")
    if p.startswith("paper/tables/"):
        return ("paper", "canonical-current-generated", "public-after-license", "table rows generated from results by scripts/make_exp04_tables.py")
    if p.startswith("paper/figures/"):
        return ("paper-figures", "check-figure_asset_map.csv", "public-after-license", "referenced assets are canonical; unreferenced assets need dependency tracing before any move")
    if p.startswith("results/phase2") or p.startswith("results/phase1") or "/withdrawn" in p:
        return ("results", "historical-withdrawn", "public-after-license", "WITHDRAWN: invalid extraction of option-A likelihoods; not used for current inference")
    if p.startswith("results/figures/"):
        return ("results-figures", "generated-figure-rounds", "generated", "figure outputs of redesign rounds v3-v9; only those referenced by the manuscript are canonical")
    if p.startswith("results/exp04_bootstrap_unified/") or p.startswith("results/exp04"):
        return ("results", "current-primary-or-post-hoc", "public-after-license", "committed outputs behind the paper's numbers")
    if p.startswith("results/"):
        return ("results", "needs-status-label", "public-after-license", "label as primary / post hoc / validation / simulation / withdrawn in results/README.md")
    if p.startswith("datasets/eval_samples"):
        return ("datasets", "historical-withdrawn", "exclude-by-default", "model question/choice/answer records and synthetic fixtures of the withdrawn per-model evaluation; licensing/validity unresolved")
    if p.startswith("datasets/mmlu_redux"):
        return ("datasets", "third-party-CC-BY-4.0", "public-ok", "MMLU-Redux 2.0 annotations (CC BY 4.0, per the repository notes); keep attribution")
    if p.startswith("datasets/ollb/frozen/"):
        return ("datasets", "current-frozen-lists", "public-after-license", "public versions of frozen model lists (hashes recorded)")
    if p.startswith("datasets/ollb/") or p.startswith("datasets/"):
        return ("datasets", "needs-source-and-license-check", "needs-rights-check", "leaderboard-derived metadata/logs: the source declares no license; see docs/release/LICENSING_NOTES.md")
    if p.startswith("audit/2026-10-26_full-manuscript-repair/refs/"):
        return ("audit", "third-party-text-excerpts", "exclude-by-default", "extracted full text of other authors' papers: do not redistribute")
    if p.startswith("audit/"):
        return ("audit", "internal-or-historical-snapshot", "internal-only", "curate a public-safe summary; contains local paths and working drafts")
    if p.startswith("docs/history/withdrawn-per-model-study/archive/"):
        return ("docs", "historical", "public-after-license", "label as historical")
    if p.startswith("docs/"):
        return ("docs", "mixed-current-and-historical", "public-after-license", "needs the status index (docs/README.md); RESEARCH_STATUS.md lists superseded folders")
    if p.startswith("src/lineage_era/ollb/"):
        return ("code", "current", "public-after-license", "supported pair-level pipeline")
    if p.startswith("src/lineage_era/") and ("phase2" in p or "analysis/" in p or "eval" in p):
        return ("code", "legacy-withdrawn-study", "public-after-license", "per-model study code; keep, label as legacy")
    if p.startswith("src/"):
        return ("code", "needs-status-label", "public-after-license", "")
    if p.startswith("analysis/figures/"):
        return ("code", "figure-pipeline-and-tests", "public-after-license", "current pipeline: rd6-rd9, unified_bootstrap, jackknife_outcomes; older fe*/rd_* rounds overlap")
    if p.startswith("scripts/"):
        legacy = re.search(r"runpod|phase2|advanced_figure|figures_v2|audit_stage", p)
        return ("code", "legacy-or-overlapping" if legacy else "current", "public-after-license", "")
    if p in ("README.md", "RESEARCH_STATUS.md", "pyproject.toml", "requirements.txt", ".gitignore"):
        return ("root", "current", "public-after-license", "")
    return ("other", "unclassified", "needs-rights-check", "")


rows = []
for p in files:
    fam, st, rel, note = classify(p)
    rows.append(dict(path=p, size_bytes=(ROOT / p).stat().st_size, sha256=sha(p), family=fam, status=st, release_class=rel, note=note))
out = ROOT / "audit" / "file_release_classification.csv"
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# duplicate groups
by_hash = {}
for r in rows:
    by_hash.setdefault(r["sha256"], []).append(r["path"])
dups = {h: v for h, v in by_hash.items() if len(v) > 1}

# figure/table assets referenced by main TeX and supplement vs stored
def refs(tex):
    s = (ROOT / tex).read_text()
    return set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", s)), set(re.findall(r"\\tabinput\{\.\./tables/([^}]+)\}", s))
main_f, main_t = refs("paper/src/ieee_access_manuscript.tex")
sup_f, sup_t = refs("paper/src/supplement.tex")
used = main_f | sup_f
stored = sorted(Path(p).name for p in files if p.startswith("paper/figures/"))
# generator lookup from panel manifests
gen = {}
for m in (ROOT / "results" / "figures").rglob("*.manifest.json"):
    try:
        d = json.loads(m.read_text())
    except Exception:
        continue
    key = (d.get("panel") or d.get("figure") or m.name.replace(".manifest.json", "")) + ".pdf"
    gen[key] = d.get("script", "")
fa = ROOT / "audit" / "repository-cleanup" / "figure_asset_map.csv"
with open(fa, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["asset", "in_main_tex", "in_supplement_tex", "generator_script_from_manifest", "status"])
    for a in stored:
        stem = a
        w.writerow([a, a in main_f, a in sup_f, gen.get(a, ""), "referenced" if a in used else "UNREFERENCED: trace dependencies before moving"])
    for a in sorted(used - set(stored)):
        w.writerow([a, a in main_f, a in sup_f, "", "REFERENCED BUT MISSING from paper/figures"])

summary = dict(tracked_files=len(files), markdown=len([p for p in files if p.endswith(".md")]), total_bytes=sum(r["size_bytes"] for r in rows),
               by_release_class=Counter(r["release_class"] for r in rows), by_family=Counter(r["family"] for r in rows),
               duplicate_groups=len(dups), duplicate_extra_files=sum(len(v) - 1 for v in dups.values()),
               figure_assets_stored=len(stored), figure_assets_referenced=len(used & set(stored)), figure_assets_unreferenced=len(set(stored) - used),
               figure_assets_missing=sorted(used - set(stored)), main_tables_referenced=len(main_t), supplement_tables_referenced=len(sup_t))
(ROOT / "audit" / "repository-cleanup" / "inventory_summary.json").write_text(json.dumps(summary, indent=1, default=dict))
print(json.dumps(summary, indent=1, default=dict))
