"""Zensical's `llmstxt` `preprocess` script: `llmstxt_preprocess.py` behind Zensical's signature.

The `mkdocs-llmstxt` plugin hands its `preprocess` hook a BeautifulSoup tree to modify in place.
Zensical's built-in llmstxt module calls `preprocess(html, output)` with the page's HTML as a
string and converts the string it gets back. This adapter parses, runs the very same rules, and
serialises.

The rules stay in `llmstxt_preprocess.py`, untouched, because that file is copied verbatim onto
the MkDocs-built `X.Y` branches and `ovweb doctor` requires every copy to match this checkout's.

Zensical loads this file with `runpy.run_path`, which puts nothing on the import path, so the
sibling module is loaded by its location.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

from bs4 import BeautifulSoup

_spec = importlib.util.spec_from_file_location(
    "llmstxt_preprocess", Path(__file__).with_name("llmstxt_preprocess.py")
)
_rules = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_rules)


def preprocess(html: str, output: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    _rules.preprocess(soup, output)
    return str(soup)
