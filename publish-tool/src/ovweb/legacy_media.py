"""One-time dedupe of the videos the pre-3.10 versions carry, in an already published tree.

Up to 3.9 every version folder shipped its own copy of every video (`/3.8/assets/videos/…`), and
GitHub Pages counts each copy against its 1 GB artifact limit. From 3.10 on, videos live in the
non-versioned `/media/` folder (`merge-shared-media`); the older versions are left as they were
published, except for this: a video whose bytes appear more than once across those folders moves
to a single copy at `/media/legacy/<first 16 hex of its SHA-256>/<file name>`, and every reference
to one of the copies in the version's HTML pages, Markdown exports and search index is rewritten
to it. Nothing is rebuilt, and the `X.Y` branches are not involved.

Run it once by hand on a gh-pages worktree and commit the result. It is idempotent: a second run
finds no duplicates left. A later `ovweb publish past` of one of these versions rebuilds the folder
with its own copies again; the publish runs the same fold as its `fold-legacy-media` step, which
puts them back into the entries already in the store. `ovweb verify` fails on a copy left unfolded
once the store exists (:func:`unfolded_copies`).
"""

from __future__ import annotations

import hashlib
import os
import posixpath
import re
from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from . import fsops
from .model import SiteLayout
from .versions import MINOR_VERSION, parse

#: Inside the shared media folder. `merge-shared-media` refuses a build that ships this folder.
LEGACY = "legacy"

#: Hex characters of the SHA-256 kept in the store path: enough to never collide on this site.
DIGEST_LENGTH = 16

VIDEO_SUFFIXES = (".mp4", ".webm")

#: The first version that serves its videos from the shared media folder. The fold covers the
#: version folders older than this one.
SHARED_MEDIA_SINCE = "3.10"

#: The files whose references are rewritten: HTML pages, Markdown exports, the search index.
TEXT_SUFFIXES = (".html", ".md", ".json")

# A URL-ish token ending in a video extension: an attribute value, a Markdown link target, a string
# in a script. It stops before a `#fragment` or `?query`, which are carried over untouched
# (`#only-dark` selects the light/dark variant on several pages).
_VIDEO_URL = re.compile(
    r"(?P<url>(?:https?://[^\s\"'()<>`\\/]+)?[^\s\"'()<>`\\#?=,;]*\.(?:mp4|webm))"
    r"(?=[\s\"'()<>`\\#?&,;]|$)",
    re.IGNORECASE,
)


class LegacyMediaError(Exception):
    """The tree cannot be deduplicated."""


@dataclass
class DedupeResult:
    versions: list[str] = field(default_factory=list)
    stored: int = 0
    copies_removed: int = 0
    bytes_removed: int = 0
    files_rewritten: int = 0
    references_rewritten: int = 0
    left_in_place: int = 0


def legacy_versions(tree: Path, *, below: str) -> list[str]:
    """The real version folders older than `below`, oldest first. Aliases and symlinks are not."""
    limit = parse(below)
    return sorted(
        (
            path.name
            for path in tree.iterdir()
            if MINOR_VERSION.match(path.name)
            and path.is_dir()
            and not path.is_symlink()
            and parse(path.name) < limit
        ),
        key=parse,
    )


def dedupe_legacy_media(
    tree: Path, *, layout: SiteLayout, below: str, dry_run: bool = False
) -> DedupeResult:
    """Fold every duplicated video of the versions older than `below` into the legacy store."""
    if layout.shared_media is None:
        raise LegacyMediaError("ovweb.yaml sets no layout.shared_media folder to store videos in")
    store = tree / layout.shared_media / LEGACY
    result = DedupeResult(versions=legacy_versions(tree, below=below))

    # Every video copy, by content. Store entries already written by an earlier run count too,
    # so a version re-published since then folds back into the same entry.
    copies: dict[str, list[str]] = defaultdict(list)
    for version in result.versions:
        for path in _walk_files(tree / version):
            if path.suffix.lower() in VIDEO_SUFFIXES:
                copies[_sha256(path)].append(path.relative_to(tree).as_posix())
    existing = _store_entries(store, tree=tree)

    targets: dict[str, str] = {}  # tree-relative path of a copy -> its store URL
    for digest, paths in sorted(copies.items()):
        if digest in existing:
            url = "/" + existing[digest]
        elif len(paths) > 1:
            name = posixpath.basename(sorted(paths)[0])
            url = f"/{layout.shared_media}/{LEGACY}/{digest[:DIGEST_LENGTH]}/{name}"
        else:
            result.left_in_place += 1
            continue
        for path in paths:
            targets[path] = url

    base_url = layout.base_url
    for version in result.versions:
        for path in _walk_files(tree / version):
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            text = _text_or_none(path)
            if text is None:
                continue
            here = path.relative_to(tree).as_posix()
            updated, count = rewrite_video_references(
                text,
                resolve=lambda url, here=here: resolve_reference(url, here=here, base_url=base_url),
                targets=targets,
                base_url=base_url,
            )
            if updated != text:
                result.files_rewritten += 1
                result.references_rewritten += count
                if not dry_run:
                    fsops.write_text(path, updated)

    by_url: dict[str, list[str]] = defaultdict(list)
    for path, url in targets.items():
        by_url[url].append(path)
    for url, paths in sorted(by_url.items()):
        destination = tree / url.lstrip("/")
        paths = sorted(paths)
        # The first copy becomes the store entry, unless an earlier run already wrote it.
        moved = None if destination.exists() else paths[0]
        removed = [path for path in paths if path != moved]
        result.stored += int(moved is not None)
        result.copies_removed += len(removed)
        result.bytes_removed += sum((tree / path).stat().st_size for path in removed)
        if dry_run:
            continue
        if moved is not None:
            destination.parent.mkdir(parents=True, exist_ok=True)
            os.replace(tree / moved, destination)
        for path in removed:
            (tree / path).unlink()
    if not dry_run:
        for version in result.versions:
            _prune_empty_dirs(tree / version)
    return result


def unfolded_copies(tree: Path, *, layout: SiteLayout, below: str) -> dict[str, list[str]]:
    """The video copies a fold would move, by SHA-256: what a missed fold leaves behind.

    Empty until the store exists: a tree that was never deduplicated is not checked, since every
    pre-3.10 publish carries its duplicates. Once it exists, any video duplicated across the
    version folders older than `below`, or with the bytes of a store entry, is unfolded.
    """
    if layout.shared_media is None:
        return {}
    store = tree / layout.shared_media / LEGACY
    if not store.is_dir():
        return {}
    copies: dict[str, list[str]] = defaultdict(list)
    for version in legacy_versions(tree, below=below):
        for path in _walk_files(tree / version):
            if path.suffix.lower() in VIDEO_SUFFIXES:
                copies[_sha256(path)].append(path.relative_to(tree).as_posix())
    existing = _store_entries(store, tree=tree)
    return {
        digest: sorted(paths)
        for digest, paths in copies.items()
        if len(paths) > 1 or digest in existing
    }


def resolve_reference(url: str, *, here: str, base_url: str) -> str | None:
    """The tree-relative path `url` names when found in the file at tree-relative path `here`.

    `None` for another host, or a relative path that climbs out of the tree.
    """
    if url.startswith(base_url + "/"):
        url = url[len(base_url) :]
    elif "://" in url or url.startswith("//"):
        return None
    path = posixpath.normpath(
        url.lstrip("/") if url.startswith("/") else posixpath.join(posixpath.dirname(here), url)
    )
    if path.startswith("../") or path in {"..", "."}:
        return None
    return path


def rewrite_video_references(
    text: str,
    *,
    resolve: Callable[[str], str | None],
    targets: Mapping[str, str],
    base_url: str,
) -> tuple[str, int]:
    """Point every reference to a deduplicated copy at its store URL; return the count too.

    A full-domain reference stays full-domain: the Markdown exports are read as text, by AI
    assistants and `llms.txt` consumers, where a root-relative link leads nowhere.
    """
    if not any(suffix in text.lower() for suffix in VIDEO_SUFFIXES):
        return text, 0
    count = 0

    def substitute(match: re.Match[str]) -> str:
        nonlocal count
        url = match.group("url")
        path = resolve(url)
        if path is None or path not in targets:
            return url
        count += 1
        prefix = base_url if url.startswith(base_url + "/") else ""
        return prefix + targets[path]

    return _VIDEO_URL.sub(substitute, text), count


def _store_entries(store: Path, *, tree: Path) -> Mapping[str, str]:
    """Digest -> tree-relative path of every entry already in the legacy store."""
    entries = {}
    if store.is_dir():
        for path in _walk_files(store):
            entries[_sha256(path)] = path.relative_to(tree).as_posix()
    return entries


def _walk_files(root: Path):
    """Every regular file under `root`, without following symlinks."""
    for directory, _dirs, names in os.walk(root):
        for name in sorted(names):
            path = Path(directory) / name
            if path.is_file() and not path.is_symlink():
                yield path


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _text_or_none(path: Path) -> str | None:
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None


def _prune_empty_dirs(root: Path) -> None:
    for directory, _dirs, _names in sorted(os.walk(root), key=lambda e: -len(e[0])):
        path = Path(directory)
        if path != root and not any(path.iterdir()):
            path.rmdir()
