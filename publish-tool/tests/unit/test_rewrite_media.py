"""The pure half of `share-media`: resolving a video reference and pointing it at the store."""

from __future__ import annotations

from functools import partial

import pytest

from ovweb.rewrite.media import (
    media_references,
    resolve_reference,
    rewrite_media_references,
    store_url,
)

BASE = "https://openvidu.io"
ALIASES = {"latest": "3.10"}


def resolve(url: str, here: str = "3.9/docs/page/index.html") -> str | None:
    return resolve_reference(url, here=here, base_url=BASE, aliases=ALIASES)


@pytest.mark.parametrize(
    ("url", "here", "expected"),
    [
        # Root-absolute, as `rewrite-versioned` pins it.
        ("/3.9/assets/videos/a.mp4", "3.9/docs/page/index.html", "3.9/assets/videos/a.mp4"),
        # Relative, as MkDocs writes a Markdown-syntax link and old branches' pages carry.
        ("../../assets/videos/a.mp4", "3.9/docs/page/index.html", "3.9/assets/videos/a.mp4"),
        # Root-absolute in a page served from the root (the blog, the landing).
        ("/assets/videos/a.mp4", "blog/index.html", "assets/videos/a.mp4"),
        # Full-domain.
        (f"{BASE}/3.9/assets/videos/a.mp4", "3.9/docs/index.html", "3.9/assets/videos/a.mp4"),
        # Through the alias symlink, to where the file really is.
        ("/latest/assets/videos/a.mp4", "blog/index.html", "3.10/assets/videos/a.mp4"),
    ],
)
def test_resolves_every_reference_form(url, here, expected):
    assert resolve(url, here) == expected


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/assets/videos/a.mp4",
        "//cdn.example.com/a.mp4",
        "../../../../a.mp4",
    ],
)
def test_a_reference_outside_the_tree_resolves_to_nothing(url):
    assert resolve(url) is None


def test_rewrites_href_and_src_and_keeps_the_fragment():
    stored = {"3.9/assets/videos/a-dark.mp4": store_url("ab" * 32, "a-dark.mp4")}
    html = (
        '<a class="glightbox" href="/3.9/assets/videos/a-dark.mp4" data-type="video">'
        '<video src="/3.9/assets/videos/a-dark.mp4#only-dark" muted loop></video></a>'
    )

    out = rewrite_media_references(html, resolve=resolve, stored=stored)

    assert out == (
        '<a class="glightbox" href="/media/abababababababab/a-dark.mp4" data-type="video">'
        '<video src="/media/abababababababab/a-dark.mp4#only-dark" muted loop></video></a>'
    )


def test_leaves_prose_and_unknown_files_alone():
    """Docs pages mention recording file names (`recordings/my-room/x.mp4`) that are no file of
    the site: only a reference resolving to a stored video changes."""
    stored = {"3.9/assets/videos/a.mp4": store_url("cd" * 32, "a.mp4")}
    text = (
        "<code>recordings/my-room/a.mp4</code> "
        '<video src="/3.9/assets/videos/other.mp4"></video> '
        "https://my-s3-endpoint/my-bucket/a.mp4"
    )

    assert rewrite_media_references(text, resolve=resolve, stored=stored) == text


def test_a_store_url_is_left_as_it_is():
    """The step runs on every publish over the whole tree, so it must be idempotent."""
    url = store_url("ef" * 32, "a.mp4")
    html = f'<video src="{url}"></video>'

    assert rewrite_media_references(html, resolve=resolve, stored={}) == html


def test_media_references_lists_store_urls():
    url = store_url("01" * 32, "a.webm")
    found = media_references(f'<a href="{url}"><video src="/x/b.mp4#t=1"></video></a>')

    assert found == [url, "/x/b.mp4"]


def test_a_file_without_media_is_returned_untouched():
    text = '<img src="/3.9/assets/logo.png">'
    rewrite = partial(rewrite_media_references, resolve=resolve, stored={})

    assert rewrite(text) is text
