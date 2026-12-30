PDFLATEX ?= pdflatex
BIBTEX ?= bibtex
FLAGS = -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error
.PHONY: all clean
all:
	@mkdir -p build
	@set -eu; dest="$$(pwd)/build"; tmp=$$(mktemp -d); trap 'rm -rf "$$tmp"' EXIT; \
	cp manuscript.tex title_page.tex tables_snippet.tex references.bib "$$tmp/"; \
	for f in sn-jnl.cls sn-basic.bst; do if test -f "$$f"; then cp "$$f" "$$tmp/"; fi; done; \
	cd "$$tmp" && \
	$(PDFLATEX) $(FLAGS) manuscript.tex && $(BIBTEX) manuscript && \
	$(PDFLATEX) $(FLAGS) manuscript.tex && $(PDFLATEX) $(FLAGS) manuscript.tex && \
	$(PDFLATEX) $(FLAGS) title_page.tex && \
	cp manuscript.pdf title_page.pdf "$$dest/"
clean:
	rm -f build/manuscript.pdf build/title_page.pdf manuscript.aux manuscript.log manuscript.out manuscript.bbl manuscript.blg title_page.aux title_page.log title_page.out
