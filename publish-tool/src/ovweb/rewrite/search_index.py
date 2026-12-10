"""Rewrites applied to `search/search_index.json`.

Two indexes exist and they say different things, because a page loads the index beside it: Material
records the folder to resolve against in its runtime config (`"base": "../.."`), which the publish
leaves relative, so a page under `/3.4/docs/` fetches `/3.4/search/search_index.json` while a root
page fetches `/search/search_index.json`.

:func:`rewrite_search_index` prepares a version's own index, where a hit on versioned documentation
stays **inside that version** — searching the 3.4 docs must return 3.4 results.
:func:`promote_search_index` then adjusts the copy that becomes the root index, where such a hit
points at `/latest/`, like every other root-to-versioned reference: the root pages are evergreen,
and a pinned version goes stale at the next release.
"""

from __future__ import annotations

from ..model import SiteLayout


def rewrite_search_index(text: str, *, version: str, layout: SiteLayout) -> str:
    """Make every location in a version's own index absolute.

    Material writes locations relative to the folder the index lives in, which stops resolving
    once the pages those locations describe are moved to the site root.
    """
    for page in layout.versioned_pages:
        text = text.replace(f'"location":"{page}/', f'"location":"/{version}/{page}/')
    for page in layout.non_versioned_pages:
        text = text.replace(f'"location":"{page}/', f'"location":"/{page}/')
    return text.replace('"location":""', '"location":"/"')


def promote_search_index(text: str, *, version: str, layout: SiteLayout) -> str:
    """Point the root index's versioned hits at `/latest/`.

    Only `"location":` values are touched: a blanket version replace would also rewrite the indexed
    page *text*, which legitimately holds version numbers in command samples and release notes.
    """
    for page in layout.versioned_pages:
        text = text.replace(f'"location":"/{version}/{page}/', f'"location":"/latest/{page}/')
    return text


# -- Zensical's index ---------------------------------------------------------------------------
#
# Zensical writes `search.json` and its theme resolves every hit as
# `new URL("./" + location, base)`, so a location must stay *relative to the folder the index is
# served from*: an absolute `/3.9/docs/…` becomes `/latest//3.9/docs/…`. A version's index answers
# at `/X.Y/search.json` and, through the `latest` symlink, at `/latest/search.json` — both one
# folder below the root — so a page served from the root is one `../` away from either.


def rewrite_search_index_relative(text: str, *, version: str, layout: SiteLayout) -> str:
    """Point a version's own index at the pages that are served from the root.

    Versioned hits (`docs/…`) already resolve inside the version folder. The home page and the
    non-versioned pages are moved to the site root, one folder up.
    """
    del version  # the index never names its own version; the folder it is served from does
    for page in layout.non_versioned_pages:
        text = text.replace(f'"location":"{page}/', f'"location":"../{page}/')
    text = text.replace('"location":"#', '"location":"../#')  # anchors on the home page
    return text.replace('"location":""', '"location":"../"')


def promote_search_index_relative(text: str, *, version: str, layout: SiteLayout) -> str:
    """The root copy of :func:`rewrite_search_index_relative`'s index.

    Served from `/`: the root pages lose their `../`, and versioned hits go to `/latest/`, like
    every other root-to-versioned reference.
    """
    del version
    text = text.replace('"location":"../', '"location":"')
    for page in layout.versioned_pages:
        text = text.replace(f'"location":"{page}/', f'"location":"latest/{page}/')
    return text
