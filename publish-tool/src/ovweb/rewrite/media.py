"""Point video references at the shared, content-addressed media store.

mike builds every version with its own copy of `assets/`, and `rewrite-versioned` pins each
version's pages to that copy (`/3.8/assets/…`). For pages and images that is right — they change
between releases. For videos it is ruinous: the same 69 MB demo shipped once per version, and
GitHub Pages counts every copy against its 1 GB artifact limit (twice for the version `latest`
points at, because the artifact dereferences the alias symlink).

So the `share-media` step moves every video in the tree to one store at the site root, named by
its content — `/media/<digest>/<file name>` — and rewrites each reference to it. Identical files
collapse to one; a video that changes in a later release gets a new digest, so an old version
keeps pointing at the bytes it was built with. The functions here are the pure half of that step:
resolving a reference to the file it names, and substituting the store URL. The moving lives in
:mod:`ovweb.pipeline.postprocess`.
"""

from __future__ import annotations

import posixpath
import re
from collections.abc import Callable, Mapping

#: The site-root folder holding the shared videos. Outside `assets/`, which `promote-to-root`
#: replaces wholesale on every latest publish.
STORE = "media"

#: What the store holds. Videos only: nothing else is large and identical across versions, and an
#: image has reference forms (`og:image`, `srcset`, CSS) a video does not.
EXTENSIONS = (".mp4", ".webm")

#: Hex characters of the SHA-256 kept in the store path: enough to never collide on this site.
DIGEST_LENGTH = 16

# A URL-ish token ending in a media extension: an attribute value, a Markdown link target, a
# string in a script. It stops before a `#fragment` or `?query`, which are carried over untouched
# (`#only-dark` selects the light/dark variant on several pages).
_MEDIA_URL = re.compile(
    r"(?P<url>(?:https?://[^\s\"'()<>`\\/]+)?[^\s\"'()<>`\\#?=,;]*\.(?:mp4|webm))"
    r"(?=[\s\"'()<>`\\#?&,;]|$)",
    re.IGNORECASE,
)


def store_url(digest: str, name: str) -> str:
    """The root-absolute URL a stored video is served at."""
    return f"/{STORE}/{digest[:DIGEST_LENGTH]}/{name}"


def is_store_url(url: str, *, base_url: str = "") -> bool:
    """Whether `url` points into the store, root-relative or (given `base_url`) full-domain."""
    if base_url and url.startswith(base_url + "/"):
        url = url[len(base_url) :]
    return url.startswith(f"/{STORE}/")


def resolve_reference(
    url: str, *, here: str, base_url: str, aliases: Mapping[str, str]
) -> str | None:
    """The tree-relative path `url` names when found in the file at tree-relative path `here`.

    `None` when it names nothing in the tree: another host, or a relative path that climbs out of
    it. An alias folder (`latest`) resolves to the version it points at, since that is where the
    file is.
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

    head, _, rest = path.partition("/")
    if head in aliases and rest:
        path = f"{aliases[head]}/{rest}"
    return path


def rewrite_media_references(
    text: str, *, resolve: Callable[[str], str | None], stored: Mapping[str, str], base_url: str
) -> str:
    """Replace every reference to a stored video with its store URL.

    `resolve` turns a reference into the tree-relative path it names (bound to the file being
    rewritten); `stored` maps such paths to their store URL. A reference to anything else —
    including prose that merely mentions a file name — is left as it is.

    A full-domain reference stays full-domain: the Markdown exports are read as text, by AI
    assistants and `llms.txt` consumers, where a root-relative link leads nowhere.
    """
    if ".mp4" not in text and ".webm" not in text and ".MP4" not in text:
        return text

    def substitute(match: re.Match[str]) -> str:
        url = match.group("url")
        if is_store_url(url, base_url=base_url):
            return url
        path = resolve(url)
        if path is None or path not in stored:
            return url
        prefix = base_url if url.startswith(base_url + "/") else ""
        return prefix + stored[path]

    return _MEDIA_URL.sub(substitute, text)


def media_references(text: str) -> list[str]:
    """Every URL-ish media token in `text`, store URLs included."""
    if ".mp4" not in text and ".webm" not in text and ".MP4" not in text:
        return []
    return [match.group("url") for match in _MEDIA_URL.finditer(text)]


def store_references(text: str, *, base_url: str) -> set[str]:
    """The root-relative store URLs `text` references, whichever form it writes them in.

    What keeps a store entry alive: a reference written full-domain counts like any other.
    """
    found = set()
    for url in media_references(text):
        if url.startswith(base_url + "/"):
            url = url[len(base_url) :]
        if is_store_url(url):
            found.add(url)
    return found
