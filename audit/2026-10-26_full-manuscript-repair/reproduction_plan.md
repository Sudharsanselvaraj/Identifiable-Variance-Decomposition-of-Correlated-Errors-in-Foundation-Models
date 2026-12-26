# Reproduction plan

1. Copy repo to a scratch directory (done: excludes .git, builds, audit) so committed results are never overwritten.
2. `python3 scripts/run_exp04_final.py` (done; ~1 min).
3. Remaining scripts to run the same way: `run_exp04_item_null.py`, `run_exp04_revision2.py`, `run_exp04_heterogeneity.py`, `run_exp04_revision3.py`, `run_pair_gate_audit.py` (500 reps; cost to be estimated first), `make_exp04_tables.py`.
4. Diff each output against the committed `results/` file and record the first differing column.
5. Rebuild the manuscript with `pdflatex` twice in a scratch output dir and compare.
