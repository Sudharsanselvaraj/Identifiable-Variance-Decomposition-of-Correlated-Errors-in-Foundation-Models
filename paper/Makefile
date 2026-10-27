# IEEE Access manuscript build.
# NOTE: the manuscript source (src/) is not part of this repository during the release review; only the tables and figures targets work without it.
#
# Layout:
#   src/       ieee_access_manuscript.tex   (manuscript source)
#   figures/   figure PDFs / PNGs           (referenced via \graphicspath)
#   support/   class (.cls), style (.sty), .bst, fonts (.pfb/.tfm/.map/.fd), header logos
#   tables/    (optional data tables)
#   build/     generated .aux/.log/.pdf
#
# Usage:
#   make          build the PDF (two passes)
#   make pdf      same
#   make clean    remove build artifacts
#   make tables   regenerate table rows from results/
#   make figures  regenerate every figure from results/ (scripts/make_exp04_figures.py)
#
# TeX needs the class, style, font-map and font files to be resolvable from
# ../support, which is why TEXINPUTS / TEXFONTS / TEXFONTMAPS are set here.

TEX      := pdflatex
SRC      := src/ieee_access_manuscript.tex
OUTDIR   := build
PDF      := build/ieee_access_manuscript.pdf

export TEXINPUTS   := ../support:
export TEXFONTS    := ../support:
export TEXFONTMAPS := ../support:

.PHONY: all pdf clean tables figures supplement


all: pdf supplement

pdf: $(PDF)

# Rebuild when the source, any generated table or any figure changes.
DEPS     := $(SRC) $(wildcard tables/*.tex) $(wildcard figures/*.pdf) $(wildcard figures/*.png)

$(PDF): $(DEPS)
	cd $(dir $(SRC)) && $(TEX) -interaction=nonstopmode -halt-on-error -output-directory=../$(OUTDIR) $(notdir $(SRC))
	cd $(dir $(SRC)) && $(TEX) -interaction=nonstopmode -halt-on-error -output-directory=../$(OUTDIR) $(notdir $(SRC))

clean:
	rm -f build/*.aux build/*.log build/*.out build/*.pdf

# Regenerate table rows from the committed analysis outputs.
tables:
	cd .. && python3 scripts/make_exp04_tables.py

# Regenerate every figure from the committed analysis outputs.
figures:
	cd .. && python3 scripts/make_exp04_figures.py

# Supplementary material (moved per-model analysis, earlier-version record, gate audit table).
supplement: build/supplement.pdf

build/supplement.pdf: src/supplement.tex $(wildcard tables/*.tex) figures/precision_scaling.pdf
	cd src && $(TEX) -interaction=nonstopmode -halt-on-error -output-directory=../$(OUTDIR) supplement.tex
	cd src && $(TEX) -interaction=nonstopmode -halt-on-error -output-directory=../$(OUTDIR) supplement.tex
