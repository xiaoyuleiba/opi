#!/usr/bin/env python3
"""Render the pinned OPI 2 documentation with one PDF-only Sphinx profile."""

import argparse
import os
import shutil
import subprocess
from pathlib import Path

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.config import Config

OPI2 = "ab7cad88803cde630ddfee07dfcc269d2d5920f4"
ROOT = Path(__file__).resolve().parents[2]
FONTS = r"""
\directlua{luaotfload.add_fallback("opi-symbols", {"file:DejaVuSans.ttf:mode=harf;"})}
\setmainfont{lmroman10-regular.otf}[
  BoldFont=lmroman10-bold.otf, ItalicFont=lmroman10-italic.otf,
  BoldItalicFont=lmroman10-bolditalic.otf, RawFeature={fallback=opi-symbols}]
\setsansfont{lmsans10-regular.otf}[
  BoldFont=lmsans10-bold.otf, ItalicFont=lmsans10-oblique.otf,
  BoldItalicFont=lmsans10-boldoblique.otf, RawFeature={fallback=opi-symbols}]
\setmonofont{lmmono10-regular.otf}[
  BoldFont=lmmonolt10-bold.otf, ItalicFont=lmmono10-italic.otf,
  BoldItalicFont=lmmonolt10-boldoblique.otf, RawFeature={fallback=opi-symbols}]
"""
PREAMBLE = r"""
\usepackage{newunicodechar}
\newfontfamily\opiliterals{DejaVuSans.ttf}
\newunicodechar{⁻}{{\opiliterals\char"207B}}
\setlength{\headheight}{14pt}
% The generated index also contains dotted Python paths, in narrower columns.
\renewcommand{\sphinxstyleindexentry}[1]{\texttt{\sphinxupquote{#1}}}
\renewcommand{\sphinxstyleindexextra}[1]{ (\emph{\sphinxupquote{#1}})}
% Avoid a default Sphinx break after a decimal point in text output.
% Keep dot breaks in inline literals and fully qualified API signatures.
\AddToHook{env/sphinxVerbatim/begin}{%
  \renewcommand*{\sphinxbreaksafteractivelist}{\do\,\do\;\do\?\do\!\do\/}%
}
% Sphinx normally reserves a separate box for the arguments, so a long
% fully qualified class name can leave the argument box no usable width.
% Let the whole signature reflow within the normal description width.
\renewcommand{\pysiglinewithargsret}[3]{%
  \pysigline{#1\allowbreak\pysigarglistopen#2\pysigarglistclose#3}%
}
"""
LABELS = {
    "en": ("Tip", "Link", "Reference"),
    "zh": ("提示", "链接", "参考资料"),
}


LINK_CARDS = {
    "opi_api", "opi_orca_manual", "opi_orca_tutorials",
    "opi_notebooks", "opi_github", "opi_pypi",
}


def size_print_link_cards(app, doctree, docname):
    """Keep web navigation tiles from occupying a page each in print."""
    if docname == "index":
        for image in doctree.findall(nodes.image):
            if Path(image["uri"]).stem in LINK_CARDS:
                image["width"] = "42mm"


def build(language, output, inkscape, tex_only):
    src = ROOT / ("docs" if language == "en" else "docs_zh_opi2")
    name = f"OPI-2-{language}"
    title = "OPI 2 · ORCA Python Interface" if language == "en" else "OPI 2 中文手册"
    labels = "\n".join(
        rf"\newunicodechar{{{icon}}}{{[{label}]}}"
        for icon, label in zip("💡🔗📚", LABELS[language])
    )
    cjk = r"\usepackage[scheme=plain,fontset=fandol]{ctex}" if language == "zh" else ""
    # The English OPI 2 config resolves its API paths against the docs directory.
    os.chdir(src)
    config = Config.read(src)
    app = Sphinx(
        src, src, output, output / ".doctrees", "latex",
        confoverrides={
            "project": title,
            "version": "2.0",
            "release": "2.0",
            "language": "en" if language == "en" else "zh_CN",
            "extensions": [*config.extensions, "sphinxcontrib.inkscapeconverter"],
            "inkscape_converter_bin": inkscape,
            "nb_execution_mode": "off",
            "latex_engine": "lualatex",
            "latex_use_xindy": False,
            "latex_documents": [("index", f"{name}.tex", title, "FACCTS", "manual")],
            "latex_elements": {
                "papersize": "a4paper",
                "maxlistdepth": "20",
                "polyglossia": "",
                "babel": r"\usepackage[english]{babel}" if language == "en" else r"\usepackage{babel}",
                "fontpkg": FONTS,
                "preamble": "\n".join((cjk, PREAMBLE, labels)),
                # Sphinx's own wrapping respects code indentation and works
                # inside notebook output, literal blocks and API listings.
                "sphinxsetup": (
                    "verbatimwrapslines=true,verbatimforcewraps=true,"
                    "verbatimmaxoverfull=0,verbatimmaxunderfull=1000,"
                    "inlineliteralwraps=true"
                ),
            },
        },
    )
    app.connect("doctree-resolved", size_print_link_cards)
    app.build(force_all=True)
    if app.statuscode:
        raise SystemExit(app.statuscode)
    if not tex_only:
        subprocess.run(
            ["latexmk", "-lualatex", "-interaction=nonstopmode", "-halt-on-error",
             "-file-line-error", f"{name}.tex"],
            cwd=output, check=True,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("en", "zh"))
    parser.add_argument("--output", type=Path)
    mac_inkscape = Path("/Applications/Inkscape.app/Contents/MacOS/inkscape")
    parser.add_argument("--inkscape", default=str(mac_inkscape) if mac_inkscape.is_file() else "inkscape")
    parser.add_argument("--tex-only", action="store_true")
    args = parser.parse_args()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if head != OPI2:
        parser.error(f"copy docs_zh_opi2 into a clean checkout of {OPI2} first (see README.md)")
    commands = [args.inkscape]
    if not args.tex_only:
        commands.extend(["latexmk", "lualatex", "makeindex"])
    if missing := [cmd for cmd in commands if not shutil.which(cmd)]:
        parser.error(f"missing commands: {', '.join(missing)}")
    output = args.output or ROOT / "_build_opi2_pdf" / args.language
    build(args.language, output.resolve(), args.inkscape, args.tex_only)


if __name__ == "__main__":
    main()
