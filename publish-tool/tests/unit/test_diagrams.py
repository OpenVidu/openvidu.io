"""The SVG diagram checks (`svg-font`, `svg-logo`) and `ovweb diagrams fix`."""

from __future__ import annotations

import base64
import io
import string

import pytest

from ovweb.diagrams import (
    DRAWN_LOGO_MARK,
    analyse,
    format_unicode_range,
    parse_unicode_range,
    problems,
)
from ovweb.lint import run_lint
from ovweb.model import SiteLayout

LAYOUT = SiteLayout(
    site_url="https://openvidu.io",
    versioned_pages=("docs", "meet"),
    non_versioned_pages=("pricing", "blog"),
    assets=("assets",),
    pinned_assets=("assets",),
    root_files=("index.html",),
    feeds=(),
)

LABELS = "Instrument Sans, system-ui, sans-serif"


def svg(body: str, head: str = "") -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50">\n'
        f"<title>A diagram</title>\n{head}{body}\n</svg>\n"
    )


def label(text: str, family: str = LABELS, weight: str = "600") -> str:
    return f'<text x="0" y="20" font-family="{family}" font-weight="{weight}">{text}</text>'


def face(family: str, weight: int, unicode_range: str | None = None) -> str:
    descriptor = f"unicode-range:{unicode_range};" if unicode_range else ""
    return (
        f'<style>@font-face{{font-family:"{family}";font-style:normal;font-weight:{weight};'
        f'{descriptor}src:url(data:font/woff2;base64,AAAA) format("woff2")}}</style>\n'
    )


# -- the analysis ----------------------------------------------------------------------------


def test_unicode_ranges_round_trip():
    points = {0x20, 0x41, 0x42, 0x43, 0x61, 0x2014}
    text = format_unicode_range(points)
    assert text == "U+20,U+41-43,U+61,U+2014"
    assert parse_unicode_range(text) == points
    assert parse_unicode_range("U+4?") == set(range(0x40, 0x50))


def test_font_properties_inherit_from_groups_and_inline_styles():
    fonts = analyse(
        svg(
            '<g font-family="Lexend, sans-serif" font-weight="bold">'
            '<text x="0" y="0">Ab</text>'
            '<text style="font-weight: 500">C<tspan font-family="JetBrains Mono">d</tspan></text>'
            "</g>"
        )
    )
    assert {key: use.chars for key, use in fonts.uses.items()} == {
        ("Lexend", 700, "normal"): set("Ab"),
        ("Lexend", 500, "normal"): {"C"},
        ("JetBrains Mono", 500, "normal"): {"d"},
    }


def test_title_text_is_not_drawn_text():
    assert analyse(svg(label("x"))).uses[("Instrument Sans", 600, "normal")].chars == {"x"}


# -- the lint --------------------------------------------------------------------------------


def lint(tmp_path, text: str, name: str = "docs/assets/images/x/diagram-light.svg"):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return [f for f in run_lint(tmp_path, layout=LAYOUT) if f.check.startswith("svg-")]


def test_a_site_font_that_is_not_embedded_fails(tmp_path):
    (finding,) = lint(tmp_path, svg(label("Media Node")))
    assert finding.check == "svg-font"
    assert finding.severity == "error"
    assert "Instrument Sans 600" in finding.message
    assert finding.line == 3


def test_an_embedded_face_covering_every_label_passes(tmp_path):
    head = face("Instrument Sans", 600, format_unicode_range({ord(c) for c in "Media Node "}))
    assert lint(tmp_path, svg(label("Media Node"), head)) == []


def test_a_label_edited_after_embedding_fails_on_the_new_glyph(tmp_path):
    head = face("Instrument Sans", 600, format_unicode_range({ord(c) for c in "Media Node "}))
    (finding,) = lint(tmp_path, svg(label("Media Nodes"), head))
    assert "lacks 1 character" in finding.message
    assert "'s'" in finding.message


def test_the_wrong_weight_embedded_fails(tmp_path):
    (finding,) = lint(tmp_path, svg(label("x", weight="500"), face("Instrument Sans", 600)))
    assert "Instrument Sans 500" in finding.message


def test_a_face_without_unicode_range_is_trusted(tmp_path):
    assert lint(tmp_path, svg(label("anything"), face("Instrument Sans", 600))) == []


def test_the_retired_font_fails_once_per_file(tmp_path):
    family = "Bricolage Grotesque, Instrument Sans, system-ui, sans-serif"
    (finding,) = lint(tmp_path, svg(label("One", family) + label("Two", family)))
    assert 'retired font "Bricolage Grotesque" (2 element(s))' in finding.message


def test_fonts_the_site_does_not_load_are_not_its_business(tmp_path):
    assert lint(tmp_path, svg(label("x", "Tomorrow, sans-serif"))) == []


def test_a_drawn_logo_mark_fails(tmp_path):
    mark = f'<g transform="translate(1 1)"><path d="{DRAWN_LOGO_MARK} v14z"/></g>'
    (finding,) = lint(tmp_path, svg(mark))
    assert finding.check == "svg-logo"
    assert finding.severity == "error"


def test_malformed_markup_is_reported_not_raised():
    (problem,) = problems("<svg><text>unclosed</svg>")
    assert "not well-formed" in problem.message


# -- the fixer -------------------------------------------------------------------------------

pytest.importorskip("fontTools")
pytest.importorskip("brotli")


def tiny_font() -> bytes:
    """A static TrueType font with a square glyph for every ASCII letter, digit and space."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    chars = string.ascii_letters + string.digits
    names = [".notdef", "space", *(f"g{ord(c)}" for c in chars)]
    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(names)
    builder.setupCharacterMap({32: "space", **{ord(c): f"g{ord(c)}" for c in chars}})
    glyphs = {}
    for name in names:
        pen = TTGlyphPen(None)
        if name != "space":
            pen.moveTo((100, 0))
            pen.lineTo((100, 700))
            pen.lineTo((500, 700))
            pen.lineTo((500, 0))
            pen.closePath()
        glyphs[name] = pen.glyph()
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics(dict.fromkeys(names, (600, 100)))
    builder.setupHorizontalHeader(ascent=800, descent=-200)
    builder.setupNameTable({"familyName": "Tiny", "styleName": "Regular"})
    builder.setupOS2()
    builder.setupPost()
    out = io.BytesIO()
    builder.save(out)
    return out.getvalue()


@pytest.fixture(scope="module")
def source():
    data = tiny_font()
    return lambda family: data


def test_the_fixer_embeds_each_face_cut_down_to_its_labels(tmp_path, source):
    from ovweb.diagram_fonts import fix_svg

    original = svg(
        label("Media Node")
        + label("Clients", weight="500")
        + label("Title", "Bricolage Grotesque, Instrument Sans, system-ui, sans-serif", "700")
    )
    fixed = fix_svg(original, source)

    assert "Bricolage" not in fixed
    assert 'font-family="Lexend, Instrument Sans, system-ui, sans-serif"' in fixed
    fonts = analyse(fixed)
    assert set(fonts.embedded) == {
        ("Instrument Sans", 600, "normal"),
        ("Instrument Sans", 500, "normal"),
        ("Lexend", 700, "normal"),
    }
    assert fonts.embedded[("Lexend", 700, "normal")].codepoints == {ord(c) for c in "Title "}
    assert fixed.index("<style>") > fixed.index("</title>")
    assert lint(tmp_path, fixed) == []


def test_the_embedded_font_is_a_woff2_holding_only_the_labels_glyphs(source):
    from fontTools.ttLib import TTFont

    from ovweb.diagram_fonts import fix_svg

    fixed = fix_svg(svg(label("ab")), source)
    encoded = fixed.split("base64,", 1)[1].split(")", 1)[0]
    data = base64.b64decode(encoded)
    assert data[:4] == b"wOF2"
    assert set(TTFont(io.BytesIO(data)).getBestCmap()) == {32, ord("a"), ord("b")}


def test_the_fixer_is_stable_and_follows_label_edits(source):
    from ovweb.diagram_fonts import fix_svg

    once = fix_svg(svg(label("Node")), source)
    assert fix_svg(once, source) == once
    edited = fix_svg(once.replace(">Node<", ">Nodes<"), source)
    assert edited.count("<style>") == 1
    assert ord("s") in analyse(edited).embedded[("Instrument Sans", 600, "normal")].codepoints


def test_the_fixer_replaces_hand_embedded_site_faces(source):
    from ovweb.diagram_fonts import fix_svg

    hand = svg(label("x"), "<!-- fonts embedded by hand -->\n" + face("Instrument Sans", 600))
    fixed = fix_svg(hand, source)
    assert "by hand" not in fixed
    assert fixed.count("@font-face") == 1
    assert "unicode-range:U+20,U+78" in fixed


def test_the_fixer_leaves_other_styles_alone(source):
    from ovweb.diagram_fonts import fix_svg

    other = "<style>.a{fill:red}</style>\n"
    assert other in fix_svg(svg(label("x"), other), source)


def test_a_file_without_site_fonts_is_unchanged(source):
    from ovweb.diagram_fonts import fix_svg

    plain = svg('<rect width="1" height="1"/>')
    assert fix_svg(plain, source) == plain


def test_the_fix_command_accepts_files_outside_the_checkout(tmp_path, source, monkeypatch):
    """Another worktree's diagrams can be fixed with this checkout's tool."""
    import subprocess

    from typer.testing import CliRunner

    import ovweb.diagram_fonts
    from ovweb.cli import app

    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    outside = tmp_path / "elsewhere" / "diagram.svg"
    outside.parent.mkdir()
    outside.write_text(svg(label("Media Node")), encoding="utf-8")
    monkeypatch.setattr(ovweb.diagram_fonts, "site_font_source", lambda root: source)

    result = CliRunner().invoke(app, ["--repo", str(repo), "diagrams", "fix", str(outside)])

    assert result.exit_code == 0, result.output
    assert problems(outside.read_text(encoding="utf-8")) == []
