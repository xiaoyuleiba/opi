# Build the English OPI 3 documentation

From the repository root, run:

```sh
make -C docs html     # docs/_build/html/index.html
make -C docs latex    # generate TeX only: docs/_build/latex/OPI-en.tex
make -C docs pdf      # generate and compile: docs/_build/latex/OPI-en.pdf
```

`make -C docs latexpdf` is an alias for `make -C docs pdf`.

The build uses Python 3.11 or newer and the locked `docs` dependency group via uv.
PDF builds also need Inkscape, LuaLaTeX and latexmk. Install a full TeX Live
distribution with the Latin Modern and DejaVu fonts (for example, MacTeX plus
Inkscape on macOS). The DejaVu font supplies Greek letters and symbols that
Latin Modern does not cover. Inkscape is used
headlessly to convert SVG figures to vector PDFs. The Makefile looks for the
macOS Inkscape application first, then `inkscape` on your PATH; to select a
different executable, pass `INKSCAPE=/path/to/inkscape` to make.

The documentation build renders existing notebook outputs without executing
the notebook cells. It does not need ORCA installed.
HTML-only notebook outputs, such as interactive molecular viewers, are not
included in the PDF; use the HTML build for those outputs.
