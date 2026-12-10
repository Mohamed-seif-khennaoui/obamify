"""Sphinx configuration for obamify."""

import os
import sys

sys.path.insert(0, os.path.abspath("../src"))

project = "obamify"
author = "obamify contributors"
release = "0.1.0"

extensions = [
    "sphinx.ext.autodoc",      # pull documentation from docstrings
    "sphinx.ext.napoleon",     # understand NumPy-style docstrings
    "sphinx.ext.viewcode",     # "[source]" links next to every function
    "sphinx.ext.intersphinx",  # link to numpy / Pillow / Python docs
]

autodoc_member_order = "bysource"
autodoc_typehints = "description"
napoleon_numpy_docstring = True
napoleon_google_docstring = False

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable", None),
    "PIL": ("https://pillow.readthedocs.io/en/stable", None),
}

html_theme = "furo"
html_title = "obamify"
html_static_path = ["_static"]
