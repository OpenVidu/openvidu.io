"""Rewrites for the Markdown exports published alongside the HTML.

The `llmstxt` plugin writes an `index.md` next to every `index.html` and indexes them all in
`llms.txt`. They need their own rules because the plugin makes every link **absolute**, resolved
against the build's `site_url` — which mike makes versioned. So every internal link comes out
pinned to the version that produced it, and the HTML patterns cannot reach any of them: those
match `href="…"` and `src="…"`, which Markdown link syntax does not have.

The rules mirror the HTML ones, so a page and its export send a reader to the same place, and
which one applies depends on where the export is served from:

* :func:`rewrite_versioned_markdown` — the export of a versioned page. Links into the same version
  stay pinned; anything served from the root loses the version.
* :func:`point_versioned_markdown_at_latest` — on top of that, for the version `latest` points at:
  its links into the version go to `/latest/`, and :func:`pin_versioned_markdown` pins them back
  once another version takes the alias.
* :func:`rewrite_promoted_markdown` — the export of a page promoted to the root, and the root
  `llms.txt`. Neither has a version of its own, so links into versioned documentation go to
  `/latest/`.
* :func:`prune_version_llms` — the version's own `llms.txt`, cut down to the pages served under
  it; the versioned rules then apply to it like to any versioned export.

Two more rules apply to every export wherever it is served from, because they are about the *form*
of a link rather than its target: :func:`absolutise_root_relative_targets` and
:func:`repair_export_links`.
"""

from __future__ import annotations

import re
from pathlib import Path

from ..model import SiteLayout

#: Markdown link or image target that is root-relative. `](//host/…)` is excluded: a
#: protocol-relative URL already names a host.
ROOT_RELATIVE_TARGET = re.compile(r"\]\(/(?!/)")

#: A Markdown link or image target naming a page's Markdown export on this site, with any
#: fragment and an optional title (Zensical keeps a link's title). The plugin only ever writes
#: `<directory>/index.md`, so that is the only shape to look for. Anchored to the site's own base
#: URL, so an external `.md` link is not a candidate.
_EXPORT_TARGET = (
    r"\]\({base}(?P<page>(?:[^)\s#]*/)?)index\.md(?P<frag>#[^)\s]*)?(?P<title>\s+\"[^\"]*\")?\)"
)

#: The suffix of the exports. Used by the pipeline to pick between these rules and the HTML ones.
SUFFIX = ".md"

#: A releases page's export, relative to its versioned section.
RELEASES_EXPORT = f"releases/index{SUFFIX}"

#: An llms.txt entry: `- [Title](url): description`. The title is matched lazily rather than as
#: "anything but a bracket", so a title carrying its own `]` is read whole; stopping at the first
#: `](` is also what keeps a Markdown link *in the description* from being taken for the URL.
LLMS_ENTRY = re.compile(r"^\s*-\s*\[.*?\]\((?P<url>[^)\s]+)\)", re.MULTILINE)

#: What a version's own llms.txt says about the pages it does not list.
VERSION_LLMS_NOTE = (
    "> The pages that are not tied to a version — pricing, support, the product comparisons and "
    "the blog — are listed in {base}/llms.txt."
)


def rewrite_versioned_markdown(text: str, *, version: str, layout: SiteLayout) -> str:
    """Rewrite the Markdown export of a page inside a version's versioned-page folder.

    Mirrors :func:`ovweb.rewrite.versioned.rewrite_versioned_file`: links that stay inside the
    version folder are left pinned to it, and links to anything served from the site root lose
    the version segment they were built with.
    """
    text = _drop_version_from_page_urls(text, version=version, pages=layout.non_versioned_pages)
    text = _drop_version_from_file_urls(text, version=version, files=layout.root_files)
    return absolutise_root_relative_targets(text, layout=layout)


def point_versioned_markdown_at_latest(text: str, *, version: str, layout: SiteLayout) -> str:
    """`https://openvidu.io/3.9/docs/…` -> `https://openvidu.io/latest/docs/…`.

    For the exports of the version `latest` points at, after :func:`rewrite_versioned_markdown`.
    `latest` is a symlink to that version's folder, so one file answers at both URLs, and the
    root `llms.txt` hands assistants the `/latest/` one: a pinned link in it is a URL they keep
    citing after the next release. The version's own `llms.txt` is not passed through here, since
    it is what the docs MCP server indexes the version from and has to list the version's URLs.
    """
    base = layout.base_url
    for page in layout.versioned_pages:
        text = text.replace(f"{base}/{version}/{page}/", f"{base}/latest/{page}/")
    return text


def pin_versioned_markdown(text: str, *, version: str, layout: SiteLayout) -> str:
    """`https://openvidu.io/latest/docs/…` -> `https://openvidu.io/3.9/docs/…`.

    The inverse of :func:`point_versioned_markdown_at_latest`, for an export whose version no
    longer holds the alias: a link to `/latest/` would now lead to another version. Exact because
    the sources never link to `/latest/` themselves (`ovweb lint`, `latest-in-versioned-page`).
    """
    base = layout.base_url
    for page in layout.versioned_pages:
        text = text.replace(f"{base}/latest/{page}/", f"{base}/{version}/{page}/")
    return text


def is_releases_export(path: Path, *, version_dir: Path, layout: SiteLayout) -> bool:
    """True for the export of a releases page, whose links pin versions on purpose."""
    return any(path == version_dir / page / RELEASES_EXPORT for page in layout.versioned_pages)


def rewrite_promoted_markdown(
    text: str, *, version: str, layout: SiteLayout, keep_version_pins: bool = False
) -> str:
    """Rewrite the Markdown export of a page promoted to the site root.

    Mirrors :func:`ovweb.rewrite.nonversioned.rewrite_non_versioned_file`: the page is served from
    the root, so it carries no version of its own and its links into versioned documentation point
    at `/latest/`.

    In Markdown a hand-written pin and the plugin's absolutised link are the same bytes, so the
    HTML's shield for author-pinned links cannot be applied link by link. `keep_version_pins` is
    for a Release post, the one promoted page whose links pin versions on purpose (`ovweb lint`,
    `release-post-unpinned-link`), and leaves every link into versioned documentation pinned. A
    pin to a *different* version is untouched either way.
    """
    if not keep_version_pins:
        for page in layout.versioned_pages:
            text = text.replace(f"/{version}/{page}/", f"/latest/{page}/")
    text = _drop_version_from_page_urls(text, version=version, pages=layout.non_versioned_pages)
    text = _drop_version_from_file_urls(text, version=version, files=layout.root_files)
    text = _point_root_relative_targets_at_latest(text, layout=layout)
    return absolutise_root_relative_targets(text, layout=layout)


def prune_version_llms(text: str, *, version: str, layout: SiteLayout) -> str:
    """Keep only this version's own pages in its `llms.txt`, and say where the rest are.

    The plugin writes one index for the whole build, root-served pages included; served under
    `/X.Y/` that index would advertise `/X.Y/pricing/`, a URL that never exists. Every entry
    outside the version's versioned-page folders goes, a section left without entries goes with
    its heading, and a note before the first section points at the root index for the rest.
    """
    prefixes = tuple(f"{layout.base_url}/{version}/{page}/" for page in layout.versioned_pages)
    note = [VERSION_LLMS_NOTE.format(base=layout.base_url), ""]

    preamble: list[str] = []
    kept: list[str] = []
    section: list[str] = []
    dropped: list[str] = []
    in_sections = False

    def flush() -> None:
        if any(LLMS_ENTRY.match(line) for line in section):
            kept.extend(section)
        elif section:
            dropped.append(section[0][len("## ") :].strip())
        section.clear()

    for line in text.splitlines():
        if line.startswith("## "):
            in_sections = True
            flush()
            section.append(line)
        elif not in_sections:
            preamble.append(line)
        else:
            entry = LLMS_ENTRY.match(line)
            if entry is None or entry.group("url").startswith(prefixes):
                section.append(line)
    flush()
    body = _drop_sentences_naming(preamble, dropped) + note + kept
    return "\n".join(body).rstrip("\n") + "\n"


def _drop_sentences_naming(preamble: list[str], sections: list[str]) -> list[str]:
    """Drop preamble sentences that name a section this file no longer carries.

    The description above the sections is written for the root index, which lists every one of
    them; a version's index keeps only its own. Left as written it would tell a reader — a
    documentation MCP server, mostly — to look for a section that pruning just removed, as the
    sentence about the "Optional" section did. Only a sentence naming a dropped section in quotes
    goes: prose that merely happens to use the same word is left alone.
    """
    quoted = [q for name in sections for q in (f'"{name}"', f"\u201c{name}\u201d")]
    if not quoted:
        return preamble
    out = []
    for line in preamble:
        if any(q in line for q in quoted):
            sentences = re.split(r"(?<=[.!?])\s+", line)
            line = " ".join(s for s in sentences if not any(q in s for q in quoted))
            if not line.strip():
                continue
        out.append(line)
    return out


def _drop_version_from_page_urls(text: str, *, version: str, pages: tuple[str, ...]) -> str:
    """`https://openvidu.io/3.8/pricing/` -> `https://openvidu.io/pricing/`.

    These pages are built inside the version folder but published once at the site root, so the
    versioned URL the plugin wrote has never existed and returns a hard 404.
    """
    for page in pages:
        text = text.replace(f"/{version}/{page}/", f"/{page}/")
    return text


def _drop_version_from_file_urls(text: str, *, version: str, files: tuple[str, ...]) -> str:
    """`https://openvidu.io/3.8/index.md` -> `https://openvidu.io/index.md`.

    Same reasoning as the folders above, for the individual files promoted to the root. `index.md`
    is the one that occurs in practice: it is the home page's export, which every section links
    back to.
    """
    for name in files:
        text = text.replace(f"/{version}/{name}", f"/{name}")
    return text


def _point_root_relative_targets_at_latest(text: str, *, layout: SiteLayout) -> str:
    """`](/docs/self-hosting/)` -> `](/latest/docs/self-hosting/)`.

    The export's counterpart to
    :func:`ovweb.rewrite.nonversioned.point_root_absolute_links_at_latest`. A root-relative target
    is what the plugin leaves behind when the source wrote a raw-HTML anchor, which a blog excerpt
    must: absolutising it as it stands would advertise the unversioned URL, which only the
    redirect stub answers.

    Anchored to Markdown link syntax like the absolutiser it runs before, so a root-relative path
    in prose or a code sample is left alone.
    """
    for page in layout.versioned_pages:
        text = text.replace(f"](/{page}/", f"](/latest/{page}/")
    return text


def absolutise_root_relative_targets(text: str, *, layout: SiteLayout) -> str:
    """`](/pricing/#openvidu-pro)` -> `](https://openvidu.io/pricing/#openvidu-pro)`.

    The plugin absolutises a relative link but returns a root-relative one untouched, so whether an
    export hands out a resolvable URL would otherwise depend on how the author wrote the link.

    This cannot be done in the build: the plugin resolves against `site_url`, which mike makes
    versioned, so absolutising there yields `/3.8/pricing/` — a page served only from the root, and
    therefore a 404. Only the publish knows the final layout.

    Anchored to Markdown link syntax, so a root-relative path in prose or a code sample is left
    alone.
    """
    return ROOT_RELATIVE_TARGET.sub(lambda _match: f"]({layout.base_url}/", text)


def repair_export_links(text: str, *, exports: frozenset[str], layout: SiteLayout) -> str:
    """Point a link at the HTML page when the Markdown export it names does not exist.

    The plugin appends `index.md` to every relative directory link **without checking that the
    target has an export**, and only pages in its `sections` get one, so every export linking to a
    page outside that list advertises a URL that 404s.

    Listing more pages shrinks the problem but cannot close it: `docs/reference-docs/` is vendored
    TypeDoc output with no Markdown source, and a JavaScript shell like `/account/` would export as
    a bare heading. `exports` is read from the tree that was just built, so this needs no list to
    keep in step, and a repaired link gives an assistant the HTML rather than nothing.
    """
    base = f"{layout.base_url}/"
    pattern = re.compile(_EXPORT_TARGET.format(base=re.escape(base)))

    def repair(match: re.Match[str]) -> str:
        page = match.group("page")
        if f"{page}index.md" in exports:
            return match.group(0)
        return f"]({base}{page}{match.group('frag') or ''}{match.group('title') or ''})"

    return pattern.sub(repair, text)
