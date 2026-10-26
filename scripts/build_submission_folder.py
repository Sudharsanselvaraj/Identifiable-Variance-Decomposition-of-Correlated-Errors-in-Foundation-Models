#!/usr/bin/env python3
"""Assemble the IEEE Access submission folder: submission/ieee_access/.

Requirements are those of the IEEE Access "Submission Guidelines for Authors" and the IEEE Author Center
policy on AI-generated content (both read 16 Oct 2026; see submission/ieee_access/checks/SUBMISSION_CHECKLIST.md):
a LaTeX (or Word) source and a PDF whose content matches exactly, files <= 40 MB, abstract 150-250 words,
3-10 keywords, biographies of all authors, AI disclosure in the Acknowledgment plus a citation to the AI system in
the sections that use AI-generated text, supplementary material ready.

Steps (repo root, after `make -C paper tables figures && make -C paper`):
  1. scripts/make_submission_package.py builds a flat, standalone-compiling package and checks that its PDF text equals
     the repository PDF (paper/submission_package, gitignored);
  2. this script copies it into submission/ieee_access/{upload,source}, zips the source, and writes
     metadata/ (portal answers generated from the tex), checks/verification_log.txt and checks/SHA256SUMS.txt.

Fields only the authors can supply (ORCID, degrees, opposed reviewers, confirmations) are written as
"NEEDS AUTHOR INPUT"; nothing is invented.

Usage: python3 scripts/build_submission_folder.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import re
import shutil
import sys
import zipfile
from datetime import date
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "paper" / "submission_package"
DEST = ROOT / "submission" / "ieee_access"
SRC = ROOT / "paper" / "src" / "ieee_access_manuscript.tex"
TEMPLATE = Path.home() / "Downloads" / "ACCESS_latex_template_20260513"
NAME = "ieee_access_manuscript"
NEEDS = "**NEEDS AUTHOR INPUT**"


def plain(tex: str) -> str:
    s = tex.replace("{,}", ",").replace("\\%", "%").replace("--", "\u2013")
    s = re.sub(r"\\emph\{([^}]*)\}", r"\1", s)
    s = re.sub(r"[{}]|~", "", s)
    return re.sub(r"\s+", " ", s).strip()


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    spec = importlib.util.spec_from_file_location("msp", ROOT / "scripts" / "make_submission_package.py")
    msp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(msp)
    if msp.main() != 0:
        print("package build/verification failed; submission folder not written")
        return 1

    tex = SRC.read_text()
    title = plain(re.search(r"\\title\{(.*?)\}\s*\n\s*\n", tex, re.S).group(1))
    abstract = plain(re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S).group(1))
    keywords = [k.strip() for k in plain(re.search(r"\\begin\{keywords\}(.*?)\\end\{keywords\}", tex, re.S).group(1)).split(",")]
    n_words = len(abstract.split())
    ack_raw = re.search(r"\\section\*\{Acknowledgment\}(.*?)\\begin\{thebibliography\}", tex, re.S).group(1)
    ack_raw = re.sub(r"~?\\cite\{claude2026\}", " [4]", ack_raw)
    ack_raw = ack_raw.replace("\\ref{sec:introduction}", "I").replace("\\ref{sec:conclusion}", "VIII")
    ack = plain(ack_raw)
    authors = ["Sudharsan S", "S. Kanaga Suba Raja", "Shree Harish V", "Chin-Shiuh Shieh", "Mong-Fong Horng", "Lavanya R"]
    for a in authors:
        assert a.upper() in tex.upper(), a
    bios = re.findall(r"\\begin\{IEEEbiographynophoto\}\{([^}]*)\}\s*(.*?)\\end\{IEEEbiographynophoto\}", tex, re.S)
    ai_sections = len(re.findall(r"Drafted with AI assistance", tex)) + len(re.findall(r"drafted with artificial intelligence", tex))

    if DEST.exists():
        shutil.rmtree(DEST)
    for sub in ("upload", "source", "metadata", "checks"):
        (DEST / sub).mkdir(parents=True)
    for f in sorted(PKG.iterdir()):
        # the compiled manuscripts go to upload/; every other file, including figure PDFs, belongs to the source
        # (an earlier version skipped all PDFs and shipped a source that could not compile without the figures)
        if f.name not in (f"{NAME}.pdf", "supplement.pdf"):
            shutil.copy(f, DEST / "source" / f.name)
    shutil.copy(PKG / f"{NAME}.pdf", DEST / "upload" / f"{NAME}.pdf")
    shutil.copy(PKG / "supplement.pdf", DEST / "upload" / "supplementary_material.pdf")
    zpath = DEST / "upload" / f"{NAME}_source.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted((DEST / "source").iterdir()):
            z.write(f, f.name)

    pages = len(pymupdf.open(DEST / "upload" / f"{NAME}.pdf"))
    sup_pages = len(pymupdf.open(DEST / "upload" / "supplementary_material.pdf"))
    sizes = {p.name: p.stat().st_size / 1e6 for p in (DEST / "upload").iterdir()}
    incomplete = [n for n, b in bios if re.search(r"received the degree\b", b)]
    template_same = {}
    for cls in ("ieeeaccess.cls", "IEEEtran.cls", "spotcolor.sty"):
        a, b = DEST / "source" / cls, TEMPLATE / cls
        template_same[cls] = (a.exists() and b.exists() and a.read_bytes() == b.read_bytes()) if b.exists() else None

    log = [
        f"IEEE Access submission folder, built {date.today().isoformat()}",
        f"title: {title}",
        f"abstract words: {n_words} (IEEE Access: 150-250) -> {'OK' if 150 <= n_words <= 250 else 'OUT OF RANGE'}",
        f"keywords: {len(keywords)} (IEEE Access: 3-10) -> {'OK' if 3 <= len(keywords) <= 10 else 'OUT OF RANGE'}: {keywords}",
        f"manuscript PDF pages: {pages} (recommended under 20); supplementary PDF pages: {sup_pages}",
        "upload file sizes (MB; limit 40 each): " + ", ".join(f"{k} {v:.2f}" for k, v in sorted(sizes.items())),
        "LaTeX source compiles standalone and its PDF text equals the repository PDF: verified by scripts/make_submission_package.py (exit 0)",
        "class/style files byte-identical to the official 13 May 2026 template in ~/Downloads: "
        + (", ".join(f"{k}={v}" for k, v in template_same.items())),
        f"authors on the source: {len(authors)}; biographies present: {len(bios)}; biographies still lacking a degree: {incomplete or 'none'}",
        f"AI-assistance citation markers in the main source (sections + introduction): {ai_sections}",
    ]
    (DEST / "checks" / "verification_log.txt").write_text("\n".join(log) + "\n")
    with open(DEST / "checks" / "SHA256SUMS.txt", "w") as fh:
        for f in sorted(DEST.rglob("*")):
            if f.is_file() and "checks" not in f.parts:
                fh.write(f"{sha256(f)}  {f.relative_to(DEST)}\n")

    meta = f"""# Portal answers for the IEEE Access submission form

Generated from `paper/src/ieee_access_manuscript.tex` by `scripts/build_submission_folder.py`
({date.today().isoformat()}). Do not edit by hand: change the source and rebuild.

| Field | Answer |
|---|---|
| Manuscript type | Research Article |
| Title | {title} |
| Abstract ({n_words} words, one paragraph) | see below |
| Keywords ({len(keywords)}; portal accepts 3-10) | {"; ".join(keywords)} |
| Authors, in order | {"; ".join(authors)} |
| Corresponding author (only one allowed) | S. Kanaga Suba Raja, kanagass@srmist.edu.in |
| Submitting author | {NEEDS} (the portal account holder; IEEE Access requires a public, populated ORCID iD for this person) |
| ORCID of the submitting author | {NEEDS} |
| Funding / support | The Acknowledgment states support by the two departments; no grant numbers are given. {NEEDS}: add any grant or sponsor, or confirm there is none |
| Prior publication / similar work | An earlier per-model version of this study (a 16-model evaluation) was public in the project repository (tag `manuscript-v1-16model`) and its findings are withdrawn; it was not published or submitted elsewhere. {NEEDS}: confirm |
| Concurrent submission | {NEEDS}: confirm that the article is not under consideration elsewhere |
| Conflicts of interest | {NEEDS}: confirm none |
| Human or animal subjects | Not applicable (public leaderboard predictions of language models; no participants) |
| Supplementary material | `supplementary_material.pdf` (S1-S8) |
| Video | none |
| Opposed reviewers | {NEEDS} (optional list) |
| Data and code availability | https://github.com/Sudharsanselvaraj/Identifiable-Variance-Decomposition-of-Correlated-Errors-in-Foundation-Models (the repository name refers to an earlier withdrawn study; the README says so); version: git tag `submission-candidate` or its successor. Code licence: {NEEDS} (pending co-author and institutional approval) |

## Abstract

{abstract}

## AI disclosure (Acknowledgment of the manuscript)

{ack}

Sections that carry the citation to the AI system: Introduction, Related Work, Data and Lineage, Study Design,
Results, Discussion, Limitations, Conclusion, and the supplementary material (IEEE Access requires a citation to the
AI system in the sections that use AI-generated text).
"""
    (DEST / "metadata" / "submission_form_answers.md").write_text(meta)
    print("\n".join(log))
    print(f"wrote {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
