#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
from subprocess import check_output, CalledProcessError, TimeoutExpired
from pathlib import Path
import traceback

from docutils import nodes
from sphinx.transforms import SphinxTransform
from semantic_version import Version

# needs_sphinx = '1.0'

def git_branch(cwd) -> str:
    """Returns the git branch name."""
    try:
        b = check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=cwd, text=True, timeout=5,
        ).strip()
    except CalledProcessError:
        return "unknown"

    return b

def git_exact_tag(cwd) -> str | None:
    """Returns the git exact tag name."""
    try:
        return check_output(
            ["git", "describe", "--tags", "--exact-match"],
            cwd=cwd, text=True, timeout=5,
        ).strip()
    except CalledProcessError:
        return None

extensions = [
    "sphinx-prompt",
    "sphinx.ext.autosectionlabel",
    "notfound.extension",
    "sphinx_copybutton",
    "sphinx.ext.mathjax",
    "sphinx.ext.napoleon",
    "sphinx_design",
    "myst_nb",
    "autoapi.extension",
    "sphinxcontrib.inkscapeconverter",
]

# >myst_nb settings
nb_execution_mode = "off"

source_suffix = {
    ".ipynb": "myst-nb",
}

autosectionlabel_prefix_document = True

# >Automatic API generation
autoapi_type = "python"
autoapi_dirs = [str(Path(__file__).resolve().parent.parent / "src" / "opi")]
autoapi_root = "contents/api"
autoapi_template_dir = str(Path(__file__).resolve().parent / "_templates" / "autoapi")
autoapi_keep_files = True
autoapi_add_toctree_entry = True
autoapi_options = [
    "members",
    "undoc-members",
    "private-members",
    "special-members",
    "show-inheritance",
    "show-module-summary",
    "imported-members",
]
autoapi_ignore = ["*/_pyscf_converter.py"]
# // Autodoc config
autodoc_typehints = "description"

# > Add any paths that contain templates here, relative to this directory.
templates_path = ["_templates"]

# > The suffix(es) of source filenames.
# > You can specify multiple suffix as a list of string:
source_suffix = [".md", ".rst"]

# > The master toctree document.
master_doc = "index"

# > General information about the project.
project = "ORCA Python 接口中文文档"
copyright = "2025, FACCTs"
author = "FACCTs"


origin = Path(__file__).resolve().parent
release_branch = "main"
version = "3.0"
release = "3.0.0"
version_short = version

# > Language
language = "zh_CN"

# > Exclude patterns
exclude_patterns = [
    "_build",
    "Thumbs.db",
    ".DS_Store",
    ".venv",
    "_tools",
    "README.md"
]

# > If true, `todo` and `todoList` produce output, else they produce nothing.
todo_include_todos = False

myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "dollarmath",
    "attrs_inline",
    "attrs_block",
]

# > Warnings
suppress_warnings = [
    "mystnb.unknown_mime_type"
]

# > -- Options for HTML output ----------------------------------------------
# > The theme to use for HTML and HTML Help pages.  See the documentation for
# > a list of builtin themes.
html_theme = "furo"

# > Theme options are theme-specific and customize the look and feel of a theme
# > further.  For a list of options available for each theme, see the
# > documentation.
html_title = f"OPI {version_short} 中文文档"
html_logo = "img/assets/opi_logo_thumbnail.svg"

html_show_sphinx = False
html_show_copyright = False

html_additional_pages = {
    "search": "search.html",
}

html_theme_options = {
    "light_css_variables": {
        "color-sidebar-background": "transparent",
        "color-sidebar-item-background--hover": "transparent",
        "color-sidebar-link-text--top-level": "#64757d",
        "color-sidebar-link-text": "#64757d",
        "color-brand-primary": "#579aca",
        "color-brand-content": "#579aca",
        "color-code-background": "#f8f8f8",
    },
}

pygments_style = "friendly"

# > Add any paths that contain custom static files (such as style sheets) here,
# > relative to this directory. They are copied after the builtin static files,
# > so a file named "default.css" will overwrite the builtin "default.css".
html_static_path = ["_static"]

html_css_files = [
    "css/custom.css",
]

# > -- Options for HTMLHelp output ------------------------------------------

# > Output file base name for HTML help builder.
htmlhelp_basename = "ORCA Python Interface Docs"

# > -- Options for LaTeX output ---------------------------------------------

latex_elements = {
    "papersize": "a4paper",
    # AutoAPI nests parameter descriptions inside method and class lists.
    "maxlistdepth": "20",
    "polyglossia": "",
    "babel": r"\usepackage{babel}",
    # Avoid requiring the operating system's FreeFont family.
    "fontpkg": r'''
\directlua{luaotfload.add_fallback("opi-symbols", {"file:DejaVuSans.ttf:mode=harf;"})}
\setmainfont{lmroman10-regular.otf}[RawFeature={fallback=opi-symbols},
  BoldFont=lmroman10-bold.otf, ItalicFont=lmroman10-italic.otf,
  BoldItalicFont=lmroman10-bolditalic.otf]
\setsansfont{lmsans10-regular.otf}[RawFeature={fallback=opi-symbols},
  BoldFont=lmsans10-bold.otf, ItalicFont=lmsans10-oblique.otf,
  BoldItalicFont=lmsans10-boldoblique.otf]
\setmonofont{lmmono10-regular.otf}[RawFeature={fallback=opi-symbols},
  BoldFont=lmmonolt10-bold.otf, ItalicFont=lmmono10-italic.otf,
  BoldItalicFont=lmmonolt10-boldoblique.otf]
''',
    "preamble": r'''
\usepackage[scheme=plain,fontset=fandol]{ctex}
\usepackage{newunicodechar}
\newfontfamily\opiliterals{DejaVuSans.ttf}
\newunicodechar{⁻}{{\opiliterals\char"207B}}
\newunicodechar{💡}{[提示]}
\newunicodechar{🔗}{[链接]}
\newunicodechar{📚}{[参考资料]}
\setlength{\headheight}{14pt}
''',
}

# > Grouping the document tree into LaTeX files. List of tuples
# > (source start file, target name, title,
# >  author, documentclass [howto, manual, or own class]).
latex_documents = [
    (master_doc, "OPI-zh.tex", "OPI 中文手册", "FACCTS", "manual"),
]

# > -- Options for manual page output ---------------------------------------

# > One entry per manual page. List of tuples
# > (source start file, name, description, authors, manual section).
man_pages = [(master_doc, "OPI Docs", "OPI Documentation", [author], 1)]

# > -- Options for Texinfo output -------------------------------------------

# > Grouping the document tree into Texinfo files. List of tuples
# > (source start file, target name, title, author,
# >  dir menu entry, description, category)
texinfo_documents = [
    (
        master_doc,
        "DOCS",
        "DOCS Documentation",
        author,
        "DOCS",
        "One line description of project.",
        "Miscellaneous",
    ),
]

# > -- Options for notfound ------------------------------------------------
notfound_urls_prefix = None


# > Inject Download Buttons
class InjectNotebookButtons(SphinxTransform):
    default_priority = 5

    def apply(self):
        docname = self.env.docname

        html = ""
        if docname.startswith("contents/notebooks/"):
            ipynb_file = f"_static/{docname}.ipynb"
            github_url = f"https://github.com/xiaoyuleiba/opi/blob/{release_branch}/docs_zh_opi3/{docname}.ipynb"
            html = f"""
            <div class="button-row">
                <a href="{github_url}" class="orca-btn">在 GitHub 查看 <i class="fab fa-github"></i></a>
            </div>
            """

        if html:
            self.document.insert(0, nodes.raw('', html, format='html'))


def normalize_uvvis_math(app, docname, source):
    """Keep MyST from parsing the UV/Vis sum rule as inline math.

    Normalize only the source supplied to Sphinx. The original notebook,
    including its code, metadata, and stored results, stays untouched.
    """
    if not app.config.opi_uvvis_math_fix or docname != "contents/notebooks/uvvis_spectrum":
        return
    notebook = json.loads(source[0])
    for cell in notebook["cells"]:
        if cell["cell_type"] == "markdown" and cell.get("id") == "25fbca3f":
            lines = cell["source"]
            for index, line in enumerate(lines):
                math = line.strip()
                if math.startswith("$$ ") and math.endswith(" $$") and "2.3151" in math:
                    lines[index] = f"\n$$\n{math[3:-3]}\n$$\n\n"
                    source[0] = json.dumps(notebook, ensure_ascii=False)
                    return


def setup(app):
    app.add_config_value("opi_uvvis_math_fix", True, "env", types=[bool])
    app.connect("source-read", normalize_uvvis_math)
    app.connect("autodoc-process-docstring", translate_api_docstring, priority=100)
    app.add_transform(InjectNotebookButtons)
    app.add_css_file("fontawesome/css/all.min.css")


# Translate documentation only; the OPI runtime source remains unchanged.
import json
_API_TRANSLATIONS = json.loads(
    (Path(__file__).resolve().parent / "_translations" / "api_lines.json").read_text(encoding="utf-8")
)

def translate_api_docstring(app, what, name, obj, options, lines):
    # Repair inherited reStructuredText formatting in generated documentation.
    if name in {"opi.external_methods", "opi.input"}:
        for index in range(len(lines) - 1, 0, -1):
            if lines[index].lstrip().startswith("* ") and lines[index - 1].strip() and not lines[index - 1].lstrip().startswith("* "):
                lines.insert(index, "")
    if name.endswith("_wait_for_port"):
        for index in range(len(lines) - 1, -1, -1):
            if lines[index].strip() == "Parameters" and (index + 1 == len(lines) or not lines[index + 1].strip().startswith("---")):
                lines.insert(index + 1, "----------")
    if name.endswith("get_final_energy_components"):
        # Separate and dedent the list in the upstream Notes section for Docutils.
        for start, line in enumerate(lines):
            if line.lstrip().startswith("- **VdW**"):
                offset = len(line) - len(line.lstrip())
                if offset:
                    for end in range(start, len(lines)):
                        if not lines[end].strip():
                            break
                        lines[end] = lines[end][offset:]
                if start and lines[start - 1].strip():
                    lines.insert(start, "")
                break
    if name.endswith("get_fcidump"):
        normalized = []
        in_code = False
        for line in lines:
            if line.strip().startswith("```"):
                if not in_code:
                    normalized.extend(["", ".. code-block:: text", ""])
                else:
                    normalized.append("")
                in_code = not in_code
            elif in_code:
                normalized.append("    " + line)
            else:
                normalized.append(line)
        lines[:] = normalized
    for index, line in enumerate(lines):
        source = line.strip()
        if source in _API_TRANSLATIONS:
            indent = line[:len(line) - len(line.lstrip())]
            lines[index] = indent + _API_TRANSLATIONS[source]


# Metadata for translated export formats.
epub_title = html_title
epub_language = "zh-CN"
latex_engine = "lualatex"
# Use makeindex, including on installations without xindy.
latex_use_xindy = False
