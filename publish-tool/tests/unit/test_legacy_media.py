"""`ovweb dedupe-legacy-media`: one copy of each video the pre-3.10 versions duplicate."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from ovweb.legacy_media import (
    LegacyMediaError,
    dedupe_legacy_media,
    legacy_versions,
    resolve_reference,
)

BASE = "https://openvidu.io"
DEMO = b"the demo video"
DIGEST = hashlib.sha256(DEMO).hexdigest()[:16]
STORE_URL = f"/media/legacy/{DIGEST}/demo.mp4"


def _write(tree: Path, path: str, data: bytes | str) -> None:
    target = tree / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data.encode() if isinstance(data, str) else data)


def _page(video: str) -> str:
    return (
        f'<a class="glightbox" href="{video}" data-type="video">'
        f'<video src="{video}#only-dark" muted loop></video></a>'
    )


@pytest.fixture
def tree(tmp_path):
    for version in ("3.8", "3.9"):
        _write(tmp_path, f"{version}/assets/videos/meet/demo.mp4", DEMO)
        _write(
            tmp_path, f"{version}/meet/index.html", _page(f"/{version}/assets/videos/meet/demo.mp4")
        )
    # Relative, as an older branch's Markdown-syntax link was built.
    _write(tmp_path, "3.8/docs/page/index.html", _page("../../assets/videos/meet/demo.mp4"))
    _write(tmp_path, "3.8/assets/videos/only-here.mp4", b"unique")
    _write(tmp_path, "3.8/docs/other/index.html", _page("/3.8/assets/videos/only-here.mp4"))
    # The newest version is not touched, nor is the alias pointing at it.
    _write(tmp_path, "3.10/meet/index.html", _page("/media/meet/demo.mp4"))
    _write(tmp_path, "media/meet/demo.mp4", DEMO)
    (tmp_path / "latest").symlink_to("3.10")
    return tmp_path


def test_lists_only_the_real_folders_older_than_the_limit(tree):
    _write(tree, "3.4.0/index.html", "")
    assert legacy_versions(tree, below="3.10") == ["3.8", "3.9"]


def test_keeps_one_copy_and_points_every_reference_at_it(tree, layout):
    result = dedupe_legacy_media(tree, layout=layout, below="3.10")

    assert (tree / STORE_URL.lstrip("/")).read_bytes() == DEMO
    assert not (tree / "3.8/assets/videos/meet/demo.mp4").exists()
    assert not (tree / "3.9/assets/videos/meet/demo.mp4").exists()
    assert (tree / "3.9/meet/index.html").read_text() == _page(STORE_URL)
    assert (tree / "3.8/docs/page/index.html").read_text() == _page(STORE_URL)
    assert (result.stored, result.copies_removed, result.references_rewritten) == (1, 1, 6)


def test_leaves_a_unique_video_and_the_newer_versions_alone(tree, layout):
    dedupe_legacy_media(tree, layout=layout, below="3.10")

    assert (tree / "3.8/assets/videos/only-here.mp4").is_file()
    assert "/3.8/assets/videos/only-here.mp4" in (tree / "3.8/docs/other/index.html").read_text()
    assert (tree / "3.10/meet/index.html").read_text() == _page("/media/meet/demo.mp4")
    assert (tree / "media/meet/demo.mp4").read_bytes() == DEMO


def test_is_idempotent(tree, layout):
    dedupe_legacy_media(tree, layout=layout, below="3.10")
    before = {p: p.read_bytes() for p in tree.rglob("*") if p.is_file()}

    again = dedupe_legacy_media(tree, layout=layout, below="3.10")

    assert (again.stored, again.copies_removed, again.files_rewritten) == (0, 0, 0)
    assert {p: p.read_bytes() for p in tree.rglob("*") if p.is_file()} == before


def test_a_republished_version_folds_back_into_the_existing_entry(tree, layout):
    """`ovweb publish past 3.9` rebuilds the folder with its own copy again."""
    dedupe_legacy_media(tree, layout=layout, below="3.10")
    _write(tree, "3.9/assets/videos/meet/demo.mp4", DEMO)
    _write(tree, "3.9/meet/index.html", _page("/3.9/assets/videos/meet/demo.mp4"))

    result = dedupe_legacy_media(tree, layout=layout, below="3.10")

    assert (result.stored, result.copies_removed) == (0, 1)
    assert (tree / "3.9/meet/index.html").read_text() == _page(STORE_URL)


def test_a_dry_run_changes_nothing(tree, layout):
    before = {p: p.read_bytes() for p in tree.rglob("*") if p.is_file()}

    result = dedupe_legacy_media(tree, layout=layout, below="3.10", dry_run=True)

    assert (result.stored, result.copies_removed, result.references_rewritten) == (1, 1, 6)
    assert {p: p.read_bytes() for p in tree.rglob("*") if p.is_file()} == before


def test_a_full_domain_reference_stays_full_domain(tree, layout):
    """The Markdown exports are read as text, where a root-relative link means nothing."""
    _write(tree, "3.9/meet/index.md", f"[Demo]({BASE}/3.9/assets/videos/meet/demo.mp4)\n")

    dedupe_legacy_media(tree, layout=layout, below="3.10")

    assert (tree / "3.9/meet/index.md").read_text() == f"[Demo]({BASE}{STORE_URL})\n"


def test_prose_naming_a_file_is_not_a_reference(tree, layout):
    text = "<code>recordings/my-room/demo.mp4</code> https://my-s3/bucket/demo.mp4"
    _write(tree, "3.9/docs/rec/index.html", text)

    dedupe_legacy_media(tree, layout=layout, below="3.10")

    assert (tree / "3.9/docs/rec/index.html").read_text() == text


def test_needs_a_shared_media_folder(tree, layout):
    from dataclasses import replace

    with pytest.raises(LegacyMediaError):
        dedupe_legacy_media(tree, layout=replace(layout, shared_media=None), below="3.10")


@pytest.mark.parametrize(
    ("url", "here", "expected"),
    [
        ("/3.9/assets/videos/a.mp4", "3.9/docs/p/index.html", "3.9/assets/videos/a.mp4"),
        ("../../assets/videos/a.mp4", "3.9/docs/p/index.html", "3.9/assets/videos/a.mp4"),
        (f"{BASE}/3.9/assets/videos/a.mp4", "3.9/docs/index.md", "3.9/assets/videos/a.mp4"),
        ("https://example.com/3.9/a.mp4", "3.9/docs/index.html", None),
        ("//cdn.example.com/a.mp4", "3.9/docs/index.html", None),
        ("../../../../a.mp4", "3.9/docs/index.html", None),
    ],
)
def test_resolves_every_reference_form(url, here, expected):
    assert resolve_reference(url, here=here, base_url=BASE) == expected
