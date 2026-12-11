SPHINXOPTS    ?=
LATEXMKOPTS  ?= -interaction=nonstopmode -halt-on-error -file-line-error
INKSCAPE     ?= $(or $(wildcard /Applications/Inkscape.app/Contents/MacOS/inkscape),inkscape)
SOURCEDIR     = .
BUILDDIR      = _build
VENV_DIR      = .venv
VENV_ACTIVATE = $(VENV_DIR)/bin/activate
PYTHON        = $(VENV_DIR)/bin/python3
SPHINXPROJ    = ORCA Python Interface tutorials
SPHINXBUILD   = $(PYTHON) -m sphinx
SPHINXAUTO    = $(PYTHON) -m sphinx_autobuild

SHELL := /bin/bash

clean_api:
	rm -rf "$(SOURCEDIR)/contents/api"
	rm -rf $(SOURCEDIR)/contents/scripts/*.sha256

clean:
	rm -rf "$(BUILDDIR)/html"

distclean: clean clean_api
	rm -rf "$(BUILDDIR)"
	rm -rf $(VENV_DIR)/

$(VENV_DIR)/bin/uv:
	@if [ ! -f "$(VENV_DIR)/bin/activate" ]; then \
		python3 -m venv $(VENV_DIR); \
		source $(VENV_ACTIVATE) && $(PYTHON) -m pip install --upgrade pip; \
	fi
	@if [ ! -f "$(VENV_DIR)/bin/uv" ]; then \
		source $(VENV_ACTIVATE) && $(PYTHON) -m pip install --upgrade uv; \
	fi

sphinx: $(VENV_DIR)/bin/uv
	source $(VENV_ACTIVATE) && $(VENV_DIR)/bin/uv sync --active --group docs --no-editable --locked --no-python-downloads

auto: sphinx
	source $(VENV_ACTIVATE) && $(SPHINXAUTO) --re-ignore $(BUILDDIR) $(SOURCEDIR) $(BUILDDIR)/html

html: sphinx
	source $(VENV_ACTIVATE) && $(SPHINXBUILD) $(SPHINXOPTS) . $(BUILDDIR)/html

latex: sphinx
	source $(VENV_ACTIVATE) && $(SPHINXBUILD) $(SPHINXOPTS) -D "inkscape_converter_bin=$(INKSCAPE)" -b latex . "$(BUILDDIR)/latex"

latexpdf: pdf

pdf: check-pdf-tools latex
	$(MAKE) -C "$(BUILDDIR)/latex" all-pdf LATEXMKOPTS="-lualatex $(LATEXMKOPTS)"

check-pdf-tools:
	@for tool in latexmk lualatex makeindex "$(INKSCAPE)"; do \
		command -v "$$tool" >/dev/null || { echo "PDF build requires $$tool. See docs/README.md." >&2; exit 1; }; \
	done

# > Phony targets
.PHONY: auto clean clean_api distclean html sphinx latex latexpdf pdf check-pdf-tools
