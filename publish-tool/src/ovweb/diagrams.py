"""What an SVG diagram needs to render in the site's own fonts, read with the standard library.

The site shows its diagrams through `<img>`. An SVG loaded that way is sandboxed: it cannot load
the page's web fonts, so a `font-family` naming one of them silently falls back to whatever the
visitor's system has — while looking right to an author who happens to have the font installed.
The fix is to embed each face the file uses as a base64 `@font-face`, cut down to the characters
it draws, with a `unicode-range` saying exactly which ones (`ovweb diagrams fix` writes them; see
:mod:`ovweb.diagram_fonts`). The lint (:mod:`ovweb.lint.diagrams`) reads that `unicode-range` back,
so an edited label that needs a new glyph is caught without decoding any font.

This module has no third-party dependency: the lint runs in CI with only the base install.
"""

from __future__ import annotations

import re
import xml.parsers.expat
from dataclasses import dataclass, field

#: The site's web fonts (overrides/main.html loads them from Google Fonts) and the file the
#: browser downloads for each: the `latin` slice of the upright variable font, which covers every
#: weight. The mkdocs privacy plugin caches these same URLs under `.cache/plugin/privacy/`.
SITE_FONTS: dict[str, str] = {
    "Lexend": "https://fonts.gstatic.com/s/lexend/v26/wlpwgwvFAVdoq2_v-6QU.woff2",
    "Instrument Sans": (
        "https://fonts.gstatic.com/s/instrumentsans/v4/"
        "pxiTypc9vsFDm051Uf6KVwgkfoSxQ0GsQv8ToedPibnr0SZe1Q.woff2"
    ),
    "JetBrains Mono": (
        "https://fonts.gstatic.com/s/jetbrainsmono/v24/"
        "tDbv2o-flEEny0FZhsfKu5WU4zr3E_BX0PnT8RD8yKwBNntkaToggR7BYRbKPxDcwg.woff2"
    ),
}

#: Families the site used to load, and what replaced them.
RETIRED_FONTS: dict[str, str] = {"Bricolage Grotesque": "Lexend"}

#: The first path of the hand-drawn approximation of the OpenVidu logo mark that the diagram
#: templates used to draw. Diagrams embed the official artwork from assets/images/logos instead.
DRAWN_LOGO_MARK = "M4 4 h22 a4 4 0 0 1 4 4"

#: Marks the `<style>` block `ovweb diagrams fix` owns, so a re-run replaces it.
GENERATED_MARKER = "ovweb diagrams fix"

_SKIPPED_CONTENT = {"style", "title", "desc", "metadata", "script"}
_TEXT_ELEMENTS = {"text", "tspan", "textPath"}
_WEIGHT_NAMES = {"normal": 400, "bold": 700}


@dataclass
class FaceUse:
    """One face (family, weight, style) a file draws text in, and the characters it draws."""

    family: str
    weight: int
    style: str
    chars: set[str] = field(default_factory=set)
    line: int = 0  # first line using it

    @property
    def key(self) -> tuple[str, int, str]:
        return (self.family, self.weight, self.style)


@dataclass
class EmbeddedFace:
    family: str
    weight: int
    style: str
    #: Code points the face declares, or None when it has no `unicode-range` (it then cannot be
    #: checked, and is trusted).
    codepoints: set[int] | None


@dataclass
class SvgFonts:
    """Every font fact about one SVG file."""

    uses: dict[tuple[str, int, str], FaceUse]
    embedded: dict[tuple[str, int, str], EmbeddedFace]
    retired: list[tuple[int, str]]  # (line, family) for each element naming a retired family
    styles: list[str]  # the text of each <style> element


def primary_family(stack: str) -> str:
    """The first family of a CSS `font-family` list, unquoted."""
    first = stack.split(",", 1)[0].strip()
    return first.strip("'\"").strip()


def normalise_weight(value: str | None) -> int:
    if not value:
        return 400
    value = value.strip().lower()
    if value in _WEIGHT_NAMES:
        return _WEIGHT_NAMES[value]
    try:
        return int(float(value))
    except ValueError:
        return 400


def _style_declarations(style: str | None) -> dict[str, str]:
    result = {}
    for declaration in (style or "").split(";"):
        name, _, value = declaration.partition(":")
        if value:
            result[name.strip().lower()] = value.strip()
    return result


_FACE_RULE = re.compile(r"@font-face\s*\{([^}]*)\}", re.IGNORECASE)
_DESCRIPTOR = re.compile(r"([a-z-]+)\s*:\s*((?:url\([^)]*\)|[^;])+)", re.IGNORECASE)


def parse_unicode_range(value: str) -> set[int]:
    """`U+20,U+41-5A,U+4??` as a set of code points."""
    points: set[int] = set()
    for part in value.split(","):
        part = part.strip().upper().removeprefix("U+")
        if not part:
            continue
        if "?" in part:
            low, high = int(part.replace("?", "0"), 16), int(part.replace("?", "F"), 16)
        elif "-" in part:
            low_text, high_text = part.split("-", 1)
            low, high = int(low_text, 16), int(high_text, 16)
        else:
            low = high = int(part, 16)
        points.update(range(low, high + 1))
    return points


def format_unicode_range(codepoints: set[int]) -> str:
    """The shortest `U+…` list naming exactly these code points."""
    ranges: list[str] = []
    ordered = sorted(codepoints)
    index = 0
    while index < len(ordered):
        start = end = ordered[index]
        while index + 1 < len(ordered) and ordered[index + 1] == end + 1:
            index += 1
            end = ordered[index]
        ranges.append(f"U+{start:X}" if start == end else f"U+{start:X}-{end:X}")
        index += 1
    return ",".join(ranges)


def parse_font_faces(css: str) -> list[EmbeddedFace]:
    faces = []
    for rule in _FACE_RULE.finditer(css):
        descriptors = {
            name.lower(): value.strip() for name, value in _DESCRIPTOR.findall(rule.group(1))
        }
        family = primary_family(descriptors.get("font-family", ""))
        if not family:
            continue
        weight = normalise_weight(descriptors.get("font-weight"))
        style = descriptors.get("font-style", "normal").lower()
        unicode_range = descriptors.get("unicode-range")
        faces.append(
            EmbeddedFace(
                family,
                weight,
                style,
                parse_unicode_range(unicode_range) if unicode_range else None,
            )
        )
    return faces


def analyse(svg: str) -> SvgFonts:
    """The faces an SVG draws text in, the faces it embeds, and any retired family it names.

    Font properties are inherited down the tree from attributes and `style=""` alike; text
    whitespace is collapsed to a space, the way SVG renders it. Raises ValueError on markup
    that is not well-formed XML.
    """
    uses: dict[tuple[str, int, str], FaceUse] = {}
    retired: list[tuple[int, str]] = []
    styles: list[str] = []
    stack: list[tuple[str, str, str, str]] = []  # (element, family, weight, style)
    style_chunks: list[str] | None = None
    parser = xml.parsers.expat.ParserCreate()

    def start(name: str, attributes: dict[str, str]) -> None:
        nonlocal style_chunks
        local = name.rsplit(":", 1)[-1]
        parent = stack[-1] if stack else ("", "", "400", "normal")
        inline = _style_declarations(attributes.get("style"))
        family = inline.get("font-family") or attributes.get("font-family") or parent[1]
        weight = inline.get("font-weight") or attributes.get("font-weight") or parent[2]
        style = inline.get("font-style") or attributes.get("font-style") or parent[3]
        named = inline.get("font-family") or attributes.get("font-family")
        if named:
            for candidate in named.split(","):
                if candidate.strip().strip("'\"") in RETIRED_FONTS:
                    retired.append((parser.CurrentLineNumber, candidate.strip().strip("'\"")))
        stack.append((local, family, weight, style))
        if local == "style":
            style_chunks = []

    def end(name: str) -> None:
        nonlocal style_chunks
        local, *_ = stack.pop()
        if local == "style" and style_chunks is not None:
            styles.append("".join(style_chunks))
            style_chunks = None

    def characters(data: str) -> None:
        if style_chunks is not None:
            style_chunks.append(data)
            return
        if not stack:
            return
        if any(element in _SKIPPED_CONTENT for element, *_ in stack):
            return
        local, family, weight, style = stack[-1]
        if local not in _TEXT_ELEMENTS:
            return
        text = re.sub(r"\s", " ", data)
        if not text.strip():
            return
        name = primary_family(family)
        if not name:
            return
        face = FaceUse(name, normalise_weight(weight), style.strip().lower() or "normal")
        face = uses.setdefault(face.key, face)
        if not face.line:
            face.line = parser.CurrentLineNumber
        face.chars.update(text)

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = characters
    try:
        parser.Parse(svg, True)
    except xml.parsers.expat.ExpatError as error:
        raise ValueError(f"not well-formed XML: {error}") from error

    embedded = {}
    for css in styles:
        for face in parse_font_faces(css):
            embedded[(face.family, face.weight, face.style)] = face
    return SvgFonts(uses=uses, embedded=embedded, retired=retired, styles=styles)


@dataclass(frozen=True)
class Problem:
    kind: str  # "font" or "logo"
    line: int
    message: str


def problems(svg: str) -> list[Problem]:
    """Why this SVG will not render as its author saw it: fonts the `<img>` cannot load, a
    label with a glyph its embedded subset lacks, a retired family, a drawn logo mark."""
    try:
        fonts = analyse(svg)
    except ValueError as error:
        return [Problem("font", 1, str(error))]
    found = []
    for family in sorted({family for _, family in fonts.retired}):
        lines = [line for line, name in fonts.retired if name == family]
        found.append(
            Problem(
                "font",
                lines[0],
                f'names the retired font "{family}" ({len(lines)} element(s)); the site uses '
                f'"{RETIRED_FONTS[family]}" instead',
            )
        )
    for key, use in sorted(fonts.uses.items()):
        if use.family not in SITE_FONTS:
            continue
        label = f"{use.family} {use.weight}" + ("" if use.style == "normal" else f" {use.style}")
        face = fonts.embedded.get(key)
        if face is None:
            found.append(
                Problem(
                    "font",
                    use.line,
                    f"draws text in {label} without embedding it: an <img> cannot load the "
                    "page's web fonts, so it falls back to the visitor's system font",
                )
            )
            continue
        if face.codepoints is None:
            continue
        missing = sorted(char for char in use.chars if ord(char) not in face.codepoints)
        if missing:
            shown = "".join(missing)
            found.append(
                Problem(
                    "font",
                    use.line,
                    f"the embedded {label} subset lacks {len(missing)} character(s) its "
                    f"labels use: {shown!r}",
                )
            )
    if DRAWN_LOGO_MARK in svg:
        line = svg.count("\n", 0, svg.index(DRAWN_LOGO_MARK)) + 1
        found.append(Problem("logo", line, "draws an approximation of the OpenVidu logo mark"))
    return found
