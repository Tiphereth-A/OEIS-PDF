lang := $(patsubst tex/oeis-pdf-%.tex,%,$(wildcard tex/oeis-pdf-*.tex))
typst_lang := $(addprefix typst-,$(lang))
TYPST ?= typst
latexmk = latexmk -cd -xelatex -synctex=1 -interaction=nonstopmode -file-line-error -halt-on-error -outdir=out -time
filter = uv run --locked filter.py -l DEBUG
texgen = uv run --locked gen.py -l DEBUG

all: gentex pdf
.PHONY: all gentex pdf languages $(lang) clean gentypst typst $(typst_lang) clean-typst

pdf: $(lang)

languages:
	@echo $(lang)

gentex:
	$(filter) clean
	$(texgen) gen

gentypst:
	$(filter) clean
	$(texgen) gen --format typst

typst: $(typst_lang)

$(typst_lang): typst-%: gentypst
	$(TYPST) compile $(TYPSTFLAGS) typst/oeis-pdf-$*.typ typst/out/oeis-pdf-$*.pdf

clean-typst:
	$(RM) typst/oeis.json typst/oeis-pdf-*.typ typst/out/oeis-pdf-*.pdf

clean: clean-typst
	-rm -rf data
	-rm tex/oeis.tex
	-mkdir data
	-mkdir data/detail
	-touch data/.gitkeep
	-touch data/detail/.gitkeep
	cd tex && (latexmk -C -outdir=out *.tex; cd ..)

$(lang): % : tex/oeis-pdf-%.tex
	$(latexmk) $<
