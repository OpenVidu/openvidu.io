"""`ovweb diagrams fix`: embed the site's fonts in an SVG diagram, cut down to what it draws.

For every face (family, weight, style) the file draws text in, this writes one base64 WOFF2
`@font-face`: a static instance of the site's variable font at that weight, subset to the
characters the file's labels use plus the space, with a `unicode-range` naming them. A per-file
subset is about 1.5-2 KB a face where a whole Basic Latin subset is 7-9 KB, which matters on
pages carrying several small diagrams; the price is that a label edit can need a new glyph,
which the lint reports and a re-run of this command fixes.

Re-running is safe: the block this command wrote last time (and any `<style>` holding nothing
but `@font-face` rules for site fonts) is replaced, and the output is byte-for-byte stable.

Needs the `diagrams` extra (fontTools and brotli). The source fonts are the very files the
site loads, read from the cache below when an earlier run (or, on a branch that builds with
MkDocs, the privacy plugin) has filled it, and downloaded into it otherwise. Zensical's privacy
plugin keeps its own, differently laid out cache, so where Zensical builds the first run
downloads them.
"""

from __future__ import annotations

import base64
import io
import re
import urllib.request
from collections.abc import Callable
from pathlib import Path

from .diagrams import (
    GENERATED_MARKER,
    RETIRED_FONTS,
    SITE_FONTS,
    analyse,
    format_unicode_range,
    parse_font_faces,
)

CACHE = Path(".cache/plugin/privacy/assets/external")

NOTE = (
    f"<!-- {GENERATED_MARKER}: an SVG shown through <img> cannot load the page's web fonts, so"
    " the faces it uses are embedded below, cut down to the characters it draws. After editing"
    " a label, run `ovweb diagrams fix` on this file again. -->\n"
)


class FontSourceError(RuntimeError):
    pass


def cached_font(url: str, root: Path) -> bytes:
    """The site's font file at `url`, from the privacy plugin's cache, downloaded if absent."""
    relative = url.split("://", 1)[1]
    path = root / CACHE / relative
    if not path.is_file():
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                data = response.read()
        except OSError as error:
            raise FontSourceError(
                f"{url} is not in {CACHE} and could not be downloaded ({error}); "
                "run again with network access to fill the cache"
            ) from error
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path.read_bytes()


def subset_face(source: bytes, weight: int, chars: set[str]) -> bytes:
    """`source` (a font, variable or not) as a static WOFF2 at `weight` holding only `chars`."""
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
    except ImportError as error:  # pragma: no cover - environment problem
        raise FontSourceError(
            'fontTools is missing: pip install "./publish-tool[diagrams]"'
        ) from error

    font = TTFont(io.BytesIO(source), recalcTimestamp=False)
    options = subset.Options()
    options.layout_features = ["kern"]
    # Family and style names, plus the copyright and licence the OFL asks to travel with it.
    options.name_IDs = [0, 1, 2, 13, 14]
    options.notdef_outline = True
    options.hinting = False
    subsetter = subset.Subsetter(options)
    subsetter.populate(text="".join(sorted(chars)))
    subsetter.subset(font)
    if "fvar" in font:
        axes = {
            axis.axisTag: (weight if axis.axisTag == "wght" else axis.defaultValue)
            for axis in font["fvar"].axes
        }
        buffer = io.BytesIO()
        font.save(buffer)
        font = instancer.instantiateVariableFont(
            TTFont(io.BytesIO(buffer.getvalue()), recalcTimestamp=False), axes
        )
    font.flavor = "woff2"
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


_GENERATED_BLOCK = re.compile(
    r"<!-- " + re.escape(GENERATED_MARKER) + r":.*?-->\n?<style>.*?</style>\n?", re.DOTALL
)
_STYLE_BLOCK = re.compile(r"(<!--(?:(?!-->).)*?-->\n?)?<style>(.*?)</style>\n?", re.DOTALL)
_FONT_FACE = re.compile(r"@font-face\s*\{[^}]*\}", re.IGNORECASE)


def _strip_old_faces(svg: str) -> str:
    """Drop the block a previous run wrote, and any `<style>` holding only site font faces
    (with the comment right before it, which explains them)."""
    svg = _GENERATED_BLOCK.sub("", svg)

    def only_site_faces(match: re.Match[str]) -> str:
        css = match.group(2)
        faces = parse_font_faces(css)
        rest = _FONT_FACE.sub("", css).strip()
        if faces and not rest and all(face.family in SITE_FONTS for face in faces):
            return ""
        return match.group(0)

    return _STYLE_BLOCK.sub(only_site_faces, svg)


def _replace_retired(svg: str) -> str:
    def fix_stack(match: re.Match[str]) -> str:
        families = [family.strip() for family in match.group(2).split(",")]
        renamed: list[str] = []
        for family in families:
            new = RETIRED_FONTS.get(family.strip("'\""), family)
            if new not in renamed:
                renamed.append(new)
        return f"{match.group(1)}{', '.join(renamed)}{match.group(3)}"

    return re.sub(r'(font-family=")([^"]*)(")', fix_stack, svg)


def fix_svg(svg: str, font_source: Callable[[str], bytes]) -> str:
    """The SVG with retired families renamed and every site face it draws in embedded.

    `font_source(family)` returns the site's font file for a family.
    """
    svg = _replace_retired(_strip_old_faces(svg))
    fonts = analyse(svg)
    rules = []
    for key in sorted(fonts.uses):
        use = fonts.uses[key]
        if use.family not in SITE_FONTS:
            continue
        chars = use.chars | {" "}
        data = subset_face(font_source(use.family), use.weight, chars)
        encoded = base64.b64encode(data).decode("ascii")
        rules.append(
            f'@font-face{{font-family:"{use.family}";font-style:{use.style};'
            f"font-weight:{use.weight};"
            f"unicode-range:{format_unicode_range({ord(char) for char in chars})};"
            f'src:url(data:font/woff2;base64,{encoded}) format("woff2")}}'
        )
    if not rules:
        return svg
    block = NOTE + "<style>\n" + "\n".join(rules) + "\n</style>\n"
    title_end = svg.find("</title>")
    if title_end != -1:
        at = title_end + len("</title>")
        if svg[at : at + 1] == "\n":
            at += 1
    else:
        svg_open = re.search(r"<svg\b[^>]*>\n?", svg)
        if svg_open is None:
            raise ValueError("no <svg> element")
        at = svg_open.end()
    return svg[:at] + block + svg[at:]


def site_font_source(root: Path) -> Callable[[str], bytes]:
    cache: dict[str, bytes] = {}

    def source(family: str) -> bytes:
        if family not in cache:
            cache[family] = cached_font(SITE_FONTS[family], root)
        return cache[family]

    return source
