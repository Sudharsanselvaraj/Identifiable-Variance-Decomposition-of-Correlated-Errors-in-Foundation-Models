# Top-level interface. Nothing here downloads data except `reproduce-full`.
#
#   make quick-check      package tests and a compile check; uses only committed files, no network
#   make test             quick-check plus the figure and text consistency tests (need the paper source and frozen inputs)
#   make paper            clean build of the manuscript and supplement (removes stale .aux files first)
#   make submission       regenerate submission/ieee_access from the current source
#   make reproduce-full   the full chain from the public source (network, about 11 GB, hours); see README.md
PYTHON ?= python3

.PHONY: quick-check test paper submission reproduce-full clean-paper

quick-check:
	$(PYTHON) -m pytest -m "not slow" -q
	$(PYTHON) -m compileall -q src scripts analysis
	$(PYTHON) scripts/check_bibliography_order.py

test: quick-check
	$(PYTHON) -m pytest analysis/figures -q

clean-paper:
	rm -f paper/build/*.aux paper/build/ieee_access_manuscript.pdf paper/build/supplement.pdf

paper: clean-paper
	$(MAKE) -C paper pdf
	$(MAKE) -C paper supplement

submission:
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
	$(MAKE) paper
