"""Replaces author-machine absolute paths in six tracked Markdown files with neutral descriptions (text-only edits)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EDITS = {
    "audit/2026-10-17_runpod-verification/RUNPOD_AUDIT_VERIFICATION_REPORT.md": [("(`~/Downloads/audit-logs-2026-10-17.json`)", "(the provider audit-log export of 2026-10-17, kept outside the repository)")],
    "audit/2026-10-26_full-manuscript-repair/repository_inventory.md": [("Path `/Users/sudharsan/Downloads/sudharsan2ndpaper`.", "Working copy: the repository root.")],
    "audit/2026-10-27_paperpal-review/15_paperpal_language_review.md": [("`~/Downloads/ieee_access_manuscript (Paperpal Edit).pdf`", "the Paperpal report PDF (`ieee_access_manuscript (Paperpal Edit).pdf`, kept outside the repository)")],
    "docs/figure-engineering/redesign-plan.md": [("`/Users/sudharsan/Downloads/reference figures ` (26 images", "the author's reference-figure folder (kept outside the repository; 26 images")],
    "docs/figure-engineering/reference-image-analysis.md": [("`/Users/sudharsan/Downloads/reference figures ` (the folder name ends with a space)", "the author's reference-figure folder (kept outside the repository; its name ends with a space)")],
    "submission/SUBMISSION_CHECKLIST.md": [("the files in `~/Downloads` (", "the template files downloaded from IEEE Access (")],
}
for rel, pairs in EDITS.items():
    p = ROOT / rel
    s = p.read_text()
    for a, b in pairs:
        assert s.count(a) == 1, (rel, a)
        s = s.replace(a, b)
    p.write_text(s)
print("edited", len(EDITS), "files")
