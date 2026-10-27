# paper/

The manuscript, supplement and submission package are not part of this repository while the release scope is under review.

What stays here:
- `figures/_archive/`: superseded figures of earlier versions that nothing uses (see its README).
- `figures/`: figure files used by the figure pipeline and its tests (`analysis/figures/`); the canonical generators are listed in `../audit/repository-cleanup/figure_asset_map.csv`.
- `tables/`: table rows generated from `../results/` by `scripts/make_exp04_tables.py` (`make -C paper tables`).
- `support/`: only redistributable files (IEEEtran, placeins); the IEEE Access class, logo and fonts were removed on 2026-10-27 and must be downloaded from the journal (see `support/README.md`).
- `Makefile`: `tables` and `figures` targets work without the manuscript; `pdf` and `supplement` need `src/ieee_access_manuscript.tex` and `src/supplement.tex`.

The earlier manuscript versions remain in git history and in the tag `manuscript-v1-16model`.
