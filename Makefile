# Top-level interface. Nothing here downloads data except `reproduce-full`.
#
#   make quick-check      package tests and a compile check; uses only committed files, no network
#   make test             quick-check plus the figure and text consistency tests (these need the manuscript source and frozen inputs; skipped when the manuscript is absent)
#   make paper            clean build of the manuscript and supplement (needs the manuscript, which is not in this repository during the release review)
#   make submission       regenerate submission/ieee_access (needs the manuscript)
#   make figures          regenerate the current figures with the single driver (needs the frozen inputs; see docs/figure-pipeline.md)
#   make source-zip       build the release source ZIP of HEAD (tracked files only) and check it against the release boundary
#   make reproduce-full   the full chain from the public source (network, about 11 GB, hours); see README.md
PYTHON ?= python3

.PHONY: quick-check test paper submission reproduce-full clean-paper figures source-zip

quick-check:
	$(PYTHON) -m pytest -m "not slow" -q
	$(PYTHON) -m compileall -q src scripts analysis
	@if [ -f paper/src/ieee_access_manuscript.tex ]; then $(PYTHON) scripts/check_bibliography_order.py; else echo "bibliography check skipped: manuscript not in this repository"; fi

test: quick-check
	@if [ -f paper/src/ieee_access_manuscript.tex ]; then $(PYTHON) -m pytest analysis/figures -q; else echo "figure/text tests skipped: they read the manuscript, which is not in this repository"; fi

clean-paper:
	rm -f paper/build/*.aux paper/build/ieee_access_manuscript.pdf paper/build/supplement.pdf

paper: clean-paper
	@test -f paper/src/ieee_access_manuscript.tex || { echo "manuscript not included in this repository (release boundary)"; exit 1; }
	$(MAKE) -C paper pdf
	$(MAKE) -C paper supplement

figures:
	$(PYTHON) scripts/figures/build_current_figures.py

source-zip:
	$(PYTHON) scripts/release/make_source_zip.py HEAD

submission:
	@test -f paper/src/ieee_access_manuscript.tex || { echo "manuscript not included in this repository (release boundary)"; exit 1; }
	$(PYTHON) scripts/build_submission_folder.py

reproduce-full:
	$(PYTHON) scripts/fetch_v1_contents_meta.py
	$(PYTHON) -m lineage_era.ollb.roster_v1
	$(PYTHON) scripts/rebuild_frozen_lists.py
	$(PYTHON) scripts/compare_rosters.py
	$(PYTHON) scripts/download_ollb_v1.py
	$(PYTHON) scripts/validation_report.py
	$(PYTHON) scripts/run_exp04_final.py
	$(PYTHON) scripts/run_exp04_item_null.py
	$(PYTHON) scripts/run_pair_gate_audit.py --population primary --cap 40 --reps 500
	$(PYTHON) scripts/run_exp04_revision2.py
	$(PYTHON) scripts/run_exp04_heterogeneity.py
	$(PYTHON) scripts/build_item_map.py
	$(PYTHON) scripts/run_exp04_revision3.py
	$(PYTHON) scripts/run_exp04_matched_followup.py
	$(PYTHON) scripts/run_exp04_audit_followup.py
	$(PYTHON) -m analysis.figures.unified_bootstrap
	$(PYTHON) -m analysis.figures.jackknife_outcomes
	$(MAKE) -C paper tables figures
	@if [ -f paper/src/ieee_access_manuscript.tex ]; then $(MAKE) paper; else echo "manuscript build skipped: manuscript not in this repository"; fi
