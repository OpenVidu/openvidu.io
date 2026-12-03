"""SVG diagrams render as their author saw them: site fonts embedded, the official logo.

Both defects are invisible on the author's machine — a designer with Lexend installed sees it
in the diagram — and show for every visitor, so only a check catches them. See
:mod:`ovweb.diagrams` for why an `<img>` SVG needs its fonts embedded.
"""

from __future__ import annotations

from ..diagrams import problems
from .corpus import Corpus
from .findings import ERROR, Finding

FONT_HINT = "run `ovweb diagrams fix <file>` (needs the [diagrams] extra) to embed what it uses"
LOGO_HINT = (
    "embed the official logo from docs/assets/images/logos as an <image> instead "
    "(openvidu_vert_white_bg_trans_cropped.png on dark nodes, "
    "openvidu_vert_grey_bg_transp_cropped.png on light ones, "
    "openvidu_globe_bg_transp_cropped.png for the mark alone)"
)


def check_svg_diagrams(corpus: Corpus) -> list[Finding]:
    findings = []
    docs = corpus.root / "docs"
    if not docs.is_dir():
        return findings
    for path in sorted(docs.rglob("*.svg")):
        if path.is_symlink() or not path.is_file():
            continue
        relpath = path.relative_to(corpus.root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for problem in problems(text):
            if problem.kind == "logo":
                findings.append(
                    Finding("svg-logo", ERROR, relpath, problem.line, problem.message, LOGO_HINT)
                )
            else:
                findings.append(
                    Finding("svg-font", ERROR, relpath, problem.line, problem.message, FONT_HINT)
                )
    return findings
