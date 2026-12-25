"""Sphinx configuration for the standalone pemfrost English /api/ reference."""

from __future__ import annotations

import os
import sys
from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parents[1]
PEMFROST_REPO = (WEB_ROOT / os.environ.get("PEMFROST_REPO", "../pemfrost")).resolve()
PEMFROST_SRC = PEMFROST_REPO / "src"

if not PEMFROST_SRC.is_dir():
    raise RuntimeError(
        f"Cannot find upstream pemfrost src directory at {PEMFROST_SRC}. "
        "Set PEMFROST_REPO to a valid pemfrost checkout."
    )

sys.path.insert(0, str(PEMFROST_SRC))

import pemfrost  # noqa: E402

project = "pemfrost"
author = "LiuYang"
copyright = "2026, LiuYang"
version = pemfrost.__version__
release = pemfrost.__version__

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.mathjax",
    "sphinx.ext.viewcode",
    "sphinx_copybutton",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# Heavy optional dependencies are mocked so Sphinx builds inside pemfrostWeb/.venv
autodoc_mock_imports = ["casadi", "pyvista", "matplotlib", "networkx"]
autodoc_member_order = "bysource"
autodoc_typehints = "description"
autodoc_typehints_description_target = "documented"
autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
}
autosummary_generate = False

# NumPy-style docstrings + custom scientific sections used in pemfrost
napoleon_google_docstring = False
napoleon_numpy_docstring = True
napoleon_use_ivar = True
napoleon_use_param = True
napoleon_use_rtype = True
napoleon_preprocess_types = False
napoleon_custom_sections = [
    ("Equation", "notes_style"),
    ("Equations", "notes_style"),
    ("Sign convention", "notes_style"),
    ("Validity Note", "notes_style"),
]


def _normalize_rst_lists(
    app: object,
    what: str,
    name: str,
    obj: object,
    options: object,
    lines: list[str],
) -> None:
    """Insert blank lines before compact bullet/numbered lists in upstream docstrings for clean rST parsing."""
    import re

    bullet_re = re.compile(r"^(\s*)(?:[-*]|\d+[.)])\s+")
    out: list[str] = []
    for line in lines:
        m = bullet_re.match(line)
        if m and out:
            prev = out[-1]
            prev_stripped = prev.strip()
            if (
                prev_stripped
                and not bullet_re.match(prev)
                and not prev_stripped.startswith((":", ".. "))
                and not re.fullmatch(r"-{3,}", prev_stripped)
                and (prev_stripped.endswith(":") or len(m.group(1)) == len(prev) - len(prev.lstrip(" ")))
            ):
                out.append("")
        out.append(line)
    lines[:] = out


def setup(app: object) -> None:
    """Register Sphinx hooks."""
    app.connect("autodoc-process-docstring", _normalize_rst_lists, priority=400)

# Suppress harmless duplicate-object or mocked type-alias noise while keeping -W strict
nitpicky = False

# HTML theme: PyData Sphinx Theme harmonized with the Hextra portal
html_theme = "pydata_sphinx_theme"
html_title = f"pemfrost {release} API"
html_baseurl = "https://jaywillow0.github.io/pemfrost-site/api/"
html_static_path = ["_static"]
html_css_files = ["api_custom.css"]
html_favicon = "_static/favicon.ico"
html_logo = "_static/logo.png"
html_show_sourcelink = False
html_copy_source = False

html_theme_options = {
    "logo": {
        "text": "pemfrost API",
        "image_light": "_static/logo.png",
        "image_dark": "_static/logo.png",
    },
    "navbar_start": ["navbar-logo"],
    "navbar_center": ["navbar-nav"],
    "navbar_end": ["theme-switcher", "navbar-icon-links"],
    "external_links": [
        {"name": "← Website", "url": "https://jaywillow0.github.io/pemfrost-site/"},
        {"name": "Docs", "url": "https://jaywillow0.github.io/pemfrost-site/docs/"},
        {"name": "Examples", "url": "https://jaywillow0.github.io/pemfrost-site/examples/"},
        {"name": "References", "url": "https://jaywillow0.github.io/pemfrost-site/references/"},
    ],
    "icon_links": [
        {
            "name": "GitHub",
            "url": "https://github.com/JayWillow0/pemfrost",
            "icon": "fa-brands fa-github",
        },
    ],
    "header_links_before_dropdown": 6,
    "show_nav_level": 2,
    "navigation_depth": 3,
    "show_toc_level": 2,
    "footer_start": ["copyright"],
    "footer_end": ["sphinx-version", "theme-version"],
    "pygments_light_style": "default",
    "pygments_dark_style": "monokai",
}

copybutton_prompt_text = r">>> |\.\.\. |\$ "
copybutton_prompt_is_regexp = True
