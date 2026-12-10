"""Splice the *content* of one built releases page into another version's releases page.

The releases pages list the notes of every release, so every documentation version must serve the
same, most-recent list. The rest of the page must **not** travel: header, tabs, navigation, footer,
canonical URL, asset URLs and Material's runtime config all belong to the version folder they live
in, and copying the whole built HTML would navigate a visitor straight out of the version they
opened.

So only two regions are spliced:

1. The release notes body, ``<article class="md-content__inner md-typeset">…</article>``: one
   occurrence per page.
2. The table of contents, ``<nav class="md-nav md-nav--secondary" aria-label="…">…</nav>``: two
   byte-identical occurrences per page, the right-hand sidebar and the copy the theme embeds for
   the mobile drawer. Both are replaced, or the sidebar keeps listing the destination version's own
   shorter list. The label is the theme's translation of "toc": "Table of contents" in Material
   for MkDocs (the past `X.Y` builds), "On this page" in Zensical — either is accepted on either
   side, since the source is a Zensical build and most destinations are MkDocs ones.

The fragments need no link rewriting: by convention every link inside a release-notes section is an
absolute, version-pinned URL, and the table of contents holds only ``#anchor`` links. Both are
verified before splicing.

The page's Markdown export is its content and nothing else, so it is copied whole, after the same
check (:func:`check_releases_export`).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

ARTICLE_MARKER = '<article class="md-content__inner md-typeset">'
#: The table of contents as Material for MkDocs and as Zensical label it.
TOC_MARKERS = (
    '<nav class="md-nav md-nav--secondary" aria-label="Table of contents">',
    '<nav class="md-nav md-nav--secondary" aria-label="On this page">',
)
#: Kept for callers and messages that name one marker.
TOC_MARKER = TOC_MARKERS[0]

#: Any href/src that is neither an absolute URL nor a bare "#anchor" resolves against the folder the
#: page lives in, so it would point at the wrong version once the fragment is copied.
RELOCATABLE_LINK = re.compile(r'(?:href|src)="(?!https?://|mailto:|#)([^"]*)"')

#: The same, as a Markdown link or image target.
RELOCATABLE_TARGET = re.compile(r"\]\((?!https?://|mailto:|#)([^)\s]*)")


class RegionError(Exception):
    """A page does not expose the expected regions, or holds a relocatable link."""


class SourceRegionError(RegionError):
    """The problem is in the source page.

    Fatal: the source is the freshly built newest page, so every copy would be wrong.
    """


class DestinationRegionError(RegionError):
    """The problem is in the destination page.

    Recoverable: an old version folder may have been built by a theme version that named these
    regions differently, so the caller warns and leaves that page as built.
    """


@dataclass(frozen=True)
class SpliceResult:
    html: str
    article_bytes: int
    tocs_replaced: int


def splice_releases(source_html: str, destination_html: str) -> SpliceResult:
    """Return `destination_html` with the two regions taken from `source_html`."""
    try:
        article = _extract(source_html, ARTICLE_MARKER)
        _check_links(article, "the release notes body")
        toc = _extract(source_html, _present(source_html, TOC_MARKERS))
        _check_links(toc, "the table of contents")
    except RegionError as error:
        raise SourceRegionError(str(error)) from error

    try:
        start, end = find_region(destination_html, ARTICLE_MARKER)
    except RegionError as error:
        raise DestinationRegionError(str(error)) from error
    result = destination_html[:start] + article + destination_html[end:]

    # Every occurrence, wherever the theme placed it, under either theme's label.
    replaced = 0
    offset = 0
    while True:
        found = [
            (at, marker) for marker in TOC_MARKERS if (at := result.find(marker, offset)) != -1
        ]
        if not found:
            break
        _at, marker = min(found)
        start, end = find_region(result, marker, offset)
        result = result[:start] + toc + result[end:]
        offset = start + len(toc)
        replaced += 1

    if replaced == 0:
        raise DestinationRegionError(f"marker not found: {' or '.join(TOC_MARKERS)}")

    return SpliceResult(html=result, article_bytes=len(article), tocs_replaced=replaced)


def check_releases_export(text: str) -> str:
    """Return the newest releases page's Markdown export, checked for copying into another version.

    Raises :class:`SourceRegionError` when it holds a link relative to its version folder.
    """
    relocatable = sorted({match.group(1) for match in RELOCATABLE_TARGET.finditer(text)})
    if relocatable:
        raise SourceRegionError(
            f"the Markdown export holds {len(relocatable)} link(s) relative to the version "
            f"folder, which would break once copied into another version: {relocatable[:5]}. "
            "Links in the releases pages must be absolute and version-pinned."
        )
    return text


def _present(html: str, markers: tuple[str, ...]) -> str:
    """The first of `markers` that `html` holds; the first one when none does (to report it)."""
    return next((marker for marker in markers if marker in html), markers[0])


def find_region(html: str, marker: str, start: int = 0) -> tuple[int, int]:
    """Return `(start, end)` of the element opened by `marker`, closing tag included.

    The end tag is found by counting nested tags of the same name: the table of contents nests a
    ``<nav>`` per heading level, so searching for the first ``</nav>`` would cut it short. Raises
    :class:`RegionError` when the marker is absent or the element never closes.
    """
    open_at = html.find(marker, start)
    if open_at == -1:
        raise RegionError(f"marker not found: {marker}")

    tag_match = re.match(r"<(\w+)", marker)
    if tag_match is None:  # pragma: no cover - the markers are module constants
        raise RegionError(f"marker does not open a tag: {marker}")
    tag = tag_match.group(1)

    depth = 1
    position = open_at + len(marker)
    for match in re.finditer(rf"<(/?){tag}\b", html[position:]):
        depth += -1 if match.group(1) else 1
        if depth == 0:
            close_at = html.index(">", position + match.start()) + 1
            return open_at, close_at

    raise RegionError(f"unbalanced <{tag}> opened by: {marker}")


def _extract(html: str, marker: str) -> str:
    start, end = find_region(html, marker)
    return html[start:end]


def _check_links(fragment: str, what: str) -> None:
    relocatable = sorted({match.group(1) for match in RELOCATABLE_LINK.finditer(fragment)})
    if relocatable:
        raise RegionError(
            f"{what} holds {len(relocatable)} link(s) relative to the version folder, which "
            f"would break once copied into another version: {relocatable[:5]}. Links in the "
            "releases pages must be absolute and version-pinned."
        )
