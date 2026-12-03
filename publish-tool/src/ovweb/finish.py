"""What the MkDocs hooks used to do, applied to Zensical's output after the build.

Zensical runs no MkDocs `hooks:` (and has no plugin API yet), so the four hooks this site carried
were replaced. Two needed nothing after the build: the GitHub facts and the build date reach the
templates through `!ENV` values that :mod:`ovweb.buildenv` sets, and the escaped code-block
filenames are restored while the page renders, by the :mod:`ovweb.mdext` Markdown extension. The
rest is here, as rewrites of the built tree:

* **llms.txt entries** (was `llmstxt_entries_hook.py`): Zensical writes each entry as
  `- [nav label](<url>)`; the published form is `- [frontmatter title](url): frontmatter
  description`, both read from the page itself. A listed page missing either fails the build,
  as before. Inside each section the entries are put back in the order MkDocs listed them (a
  folder's index first, its files before its subfolders); Zensical sorts plain paths.
* **Link form in the Markdown exports**: Zensical writes every link target in angle brackets,
  `[x](<https://…>)`. That is valid CommonMark, but the publish rewrites in
  :mod:`ovweb.rewrite.markdown` match `](https://…)`, so a target with no space in it loses the
  brackets (one with a space keeps them: it needs them).
* **Escaped ampersands in export link targets** (`?a=1&amp;b=2`) become `&`, as MkDocs wrote them.
* **Links between blog posts in the exports**: Zensical's converter resolves them from the
  source path (`/blog/posts/2026/05/x/index.md`), which no URL serves; they get the post's URL.
* **Blog view metadata** (was `mkdocs_hook.on_env`): an archive, category or paginated view has
  no source file and so no frontmatter; it gets a description, and a paginated copy a title of
  its own, derived from the view itself, in `<title>`, `og:title` and the header. A page of the
  blog index past the first gets the first page's heading back.
* **No lightbox on blog listings**: the excerpts' images on the index, archive and category
  views are not wrapped in a lightbox, as on the MkDocs build.
* **The blog views' footer sequence**: Previous/Next chained the archive months before the
  categories; MkDocs chained the categories first.
* **The blog index's structured data**: the template's `Blog` node lists the posts of its own
  page only; the MkDocs build listed every post, and so does the finished page.
* **sitemap `<lastmod>`** (was `mkdocs_hook.on_env`): the newest git date across a page and the
  snippets it includes. Left out when git cannot answer (a shallow clone, no git), as before.

:func:`finish` is the impure entry point; every rule it applies is a pure function below.
"""

from __future__ import annotations

import fnmatch
import gzip
import html
import json
import posixpath
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from .gitrepo import Git, GitError
from .sources import newest_dates, parse_git_log

# -- the Markdown exports ------------------------------------------------------------------------

#: `](<target>)` or `](<target> "title")`: an angle-bracketed link target with no whitespace
#: and no `>` inside, optionally followed by a title.
_BRACKETED_TARGET = re.compile(r'\]\(<([^<>\s]+)>((?:\s+"[^"]*")?)\)')

#: An HTML link inside an export, where its text holds no further link. Zensical's converter keeps
#: a table it cannot express in Markdown (lists or line breaks in a cell, `colspan`) as raw HTML,
#: and with it every `<a href>` inside; MkDocs' converter turned those tables into Markdown tables.
_HTML_LINK = re.compile(r"<a\s[^>]*?href=\"([^\"]+)\"[^>]*>((?:(?!</?a[\s>]).)*?)</a>", re.DOTALL)


def unbracket_targets(text: str) -> str:
    """`[x](<https://a/b>)` -> `[x](https://a/b)`; a target with whitespace keeps its brackets."""
    return _BRACKETED_TARGET.sub(r"](\1\2)", text)


def root_relative_again(text: str, *, site_url: str) -> str:
    """`](https://openvidu.io/docs/x/index.md)` -> `](/docs/x/index.md)` in a versioned build.

    Zensical resolves a root-absolute link from raw HTML (`href="/docs/x/"`) against the domain,
    not against the versioned `site_url` (`https://openvidu.io/3.10/`), so in an export it reads
    as an unversioned absolute URL that no publish rule recognises. MkDocs' converter left it
    root-relative, which :mod:`ovweb.rewrite.markdown` points at `/latest/` (versioned sections)
    or absolutises (root pages). So a link on the site's domain but outside this build's version
    goes back to root-relative. An unversioned build (`site_url` is the domain root) is left alone.
    """
    parts = urlsplit(site_url)
    version = parts.path.strip("/")
    if not version:
        return text
    domain = f"{parts.scheme}://{parts.netloc}"
    pattern = re.compile(rf"\]\({re.escape(domain)}/(?!{re.escape(version)}/)")
    return pattern.sub("](/", text)


def html_links_to_markdown(text: str) -> str:
    """`<a href="https://a/b" target="_blank">x</a>` -> `[x](https://a/b)` in an export.

    The publish rewrites in :mod:`ovweb.rewrite.markdown` (version pinning, `/latest/`, links to
    exports that do not exist) match Markdown link syntax only, so a link left as HTML would keep
    whatever URL the versioned build wrote. As Markdown inside an HTML table it is not rendered by
    a strict CommonMark renderer, but an export is read as text, by assistants, not rendered.
    """

    def repl(match: re.Match[str]) -> str:
        label = " ".join(match.group(2).split())
        return f"[{label}]({html.unescape(match.group(1))})"

    # Code is left exactly as written: a tutorial's HTML sample holds `<a href>` of its own.
    out, last = [], 0
    for fence in _FENCE.finditer(text):
        out.append(_HTML_LINK.sub(repl, text[last : fence.start()]))
        out.append(fence.group(0))
        last = fence.end()
    out.append(_HTML_LINK.sub(repl, text[last:]))
    return "".join(out)


#: A Markdown link target holding an HTML-escaped ampersand.
_ESCAPED_AMP_TARGET = re.compile(r"\]\(([^)\s]*&amp;[^)\s]*)")


def unescape_target_ampersands(text: str) -> str:
    """`](https://a/?x=1&amp;y=2)` -> `](https://a/?x=1&y=2)` in an export, outside code.

    Zensical's converter copies the query string of a link from the page HTML, still escaped.
    A CommonMark renderer decodes it, but an export is read as text, and MkDocs' converter
    wrote the plain `&`.
    """

    def repl(match: re.Match[str]) -> str:
        return "](" + match.group(1).replace("&amp;", "&")

    out, last = [], 0
    for fence in _FENCE.finditer(text):
        out.append(_ESCAPED_AMP_TARGET.sub(repl, text[last : fence.start()]))
        out.append(fence.group(0))
        last = fence.end()
    out.append(_ESCAPED_AMP_TARGET.sub(repl, text[last:]))
    return "".join(out)


#: A link target that names a blog post by its source path, as Zensical's exports write it:
#: `…/blog/posts/2026/05/scale-in/index.md`, optionally with an anchor.
_POST_SOURCE_LINK = re.compile(r"(\]\([^)\s]*?/)(blog/posts/[^)\s#]+/)(index\.md)")


def post_links_to_urls(text: str, *, posts: dict[str, str]) -> str:
    """`](…/blog/posts/2026/05/x/index.md)` -> `](…/blog/2026/05/26/x/index.md)` in an export.

    A link from one post to another is written to the source file
    (`/blog/posts/2026/05/x.md`), as the link rules require. Zensical's page HTML resolves it to
    the post's URL, but its Markdown export resolves it from the source path, a URL that does not
    exist. `posts` maps that path (`blog/posts/2026/05/x/`) to the post's site path
    (`blog/2026/05/26/x/`); a path it does not know is left alone.
    """

    def repl(match: re.Match[str]) -> str:
        target = posts.get(match.group(2))
        return match.group(0) if target is None else match.group(1) + target + match.group(3)

    return _POST_SOURCE_LINK.sub(repl, text)


def post_source_paths(pages: dict[str, PageInfo], *, docs_dir: str = "docs") -> dict[str, str]:
    """`{"blog/posts/2026/05/x/": "blog/2026/05/26/x/"}` for every blog post in `pages`."""
    prefix = f"{docs_dir}/blog/posts/"
    return {
        info.src[len(docs_dir) + 1 : -len(".md")] + "/": site_path
        for site_path, info in pages.items()
        if info.src.startswith(prefix) and info.src.endswith(".md")
    }


#: A fenced code block, ``` or ~~~, closed by the same fence.
_FENCE = re.compile(r"^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$", re.DOTALL | re.MULTILINE)


# -- llms.txt --------------------------------------------------------------------------------------

#: An entry as Zensical writes it: `- [label](<url>)`, optionally already carrying a description.
_LLMS_ENTRY = re.compile(r"^- \[(?P<label>.*)\]\(<?(?P<url>[^)<>\s]+)>?\)(?P<rest>.*)$")


class FinishError(Exception):
    """The build output cannot be finished: a page lacks what the published site needs."""


@dataclass(frozen=True)
class PageInfo:
    """What the finishing rules need to know about one source page."""

    src: str  # repository-relative, e.g. "docs/pricing.md"
    title: str | None
    description: str | None


def one_line(value: object) -> str:
    """A frontmatter value as a single line, so it cannot break llms.txt's one-entry-per-line."""
    return " ".join(str(value).split())


def rewrite_llms_txt(text: str, *, site_url: str, pages: dict[str, PageInfo]) -> str:
    """Give every entry its page's own title and description, and unescape the summary line.

    `pages` maps a site path ("pricing/") to its source. An entry whose page cannot be found, or
    whose page lacks a title or a description, raises :class:`FinishError` — the same contract as
    the MkDocs hook: together they are the line that tells an assistant whether to read the page.
    """
    base = site_url.rstrip("/") + "/"
    out = []
    for line in text.splitlines():
        if line.startswith("> "):
            # Zensical HTML-escapes site_description here (`&amp;`); llms.txt is Markdown.
            out.append(html.unescape(line))
            continue
        match = _LLMS_ENTRY.match(line)
        if not match:
            out.append(line)
            continue
        url = match.group("url")
        path = site_path_of_export(url, base)
        info = pages.get(path) if path is not None else None
        if info is None:
            raise FinishError(f"llms.txt lists {url}, which no source page under docs/ builds.")
        for key in ("title", "description"):
            if not getattr(info, key):
                raise FinishError(
                    f"'{info.src}' is listed in the llmstxt sections but has no `{key}` in its "
                    f"frontmatter. Every exported page needs a `title` and a `description`: "
                    f"together they are the line that tells an assistant whether to read the page."
                )
        out.append(f"- [{info.title}]({url}): {info.description}")
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def mkdocs_file_order(src: str) -> tuple:
    """The position MkDocs gives a docs-relative source path when it lists the docs folder.

    MkDocs walks the folder: a directory's own files come first, `index.md` (or `README.md`)
    ahead of the rest in name order, then its subdirectories in name order, each walked the same
    way. The llmstxt plugin expands a section's glob in that order; Zensical sorts the plain paths,
    which puts `a/fault-tolerance.md` before `a/index.md` and `a/observability/x.md` before
    `a/performance.md`.
    """
    *dirs, name = src.split("/")
    first = name.lower() in ("index.md", "readme.md")
    return (*((1, d) for d in dirs), (0, not first, name))


def order_llms_sections(
    text: str,
    *,
    sections: dict[str, list[str]],
    pages: dict[str, PageInfo],
    base: str,
    docs_dir: str = "docs",
) -> str:
    """Put each section's entries back in the order the MkDocs llmstxt plugin wrote them.

    Inside a `## Section`, an entry goes by the first of the section's inputs it matches (the
    inputs keep the order mkdocs.yml gives them), then by :func:`mkdocs_file_order`. Entries are
    only moved, never added or dropped, and a section mkdocs.yml does not name is left alone.
    """
    prefix = docs_dir.rstrip("/") + "/"
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        i += 1
        if not line.startswith("## ") or line[3:].strip() not in sections:
            continue
        inputs = sections[line[3:].strip()]
        block: list[str] = []
        while i < len(lines) and not lines[i].startswith("## "):
            block.append(lines[i])
            i += 1
        entries = [n for n, b in enumerate(block) if _LLMS_ENTRY.match(b)]

        ranks = {
            n: _llms_entry_rank(block[n], inputs=inputs, pages=pages, base=base, prefix=prefix)
            for n in entries
        }
        ordered = [block[n] for n in sorted(entries, key=lambda n: (*ranks[n], n))]
        for n, entry in zip(entries, ordered, strict=True):
            block[n] = entry
        out.extend(block)
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def _llms_entry_rank(
    line: str, *, inputs: list[str], pages: dict[str, PageInfo], base: str, prefix: str
) -> tuple:
    """Where :func:`order_llms_sections` puts an entry: first matching input, then file order."""
    match = _LLMS_ENTRY.match(line)
    path = site_path_of_export(match.group("url"), base) if match else None
    info = pages.get(path) if path is not None else None
    if info is None or not info.src.startswith(prefix):
        return (len(inputs), ())
    src = info.src[len(prefix) :]
    rank = next((k for k, g in enumerate(inputs) if fnmatch.fnmatch(src, g)), len(inputs))
    return (rank, mkdocs_file_order(src))


def llmstxt_sections(mkdocs_yml: Path) -> dict[str, list[str]]:
    """The `sections` of the llmstxt plugin in `mkdocs_yml`, or {} when it has none.

    Read with a loader that ignores every tag (`!ENV`, `!!python/name:`…): only plain lists of
    globs are wanted here.
    """

    class _Loader(yaml.SafeLoader):
        pass

    _Loader.add_multi_constructor("", lambda _loader, _suffix, _node: None)
    _Loader.add_multi_constructor("tag:yaml.org,2002:python/", lambda _l, _s, _n: None)
    try:
        config = yaml.load(mkdocs_yml.read_text(encoding="utf-8"), Loader=_Loader)
    except (OSError, yaml.YAMLError):
        return {}
    for plugin in (config or {}).get("plugins") or []:
        if isinstance(plugin, dict) and isinstance(plugin.get("llmstxt"), dict):
            sections = plugin["llmstxt"].get("sections") or {}
            return {str(k): [str(g) for g in v or []] for k, v in sections.items()}
    return {}


def site_path_of_export(url: str, base: str) -> str | None:
    """`https://openvidu.io/3.10/pricing/index.md` (base `…/3.10/`) -> `pricing/`; home -> ``."""
    if not url.startswith(base) or not url.endswith("index.md"):
        return None
    return url[len(base) : -len("index.md")]


# -- source pages ----------------------------------------------------------------------------------

_FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.DOTALL)


def frontmatter(text: str) -> dict:
    match = _FRONTMATTER.match(text)
    if not match:
        return {}
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return {}
    return data if isinstance(data, dict) else {}


def _as_date(value: object) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def site_path_of_source(rel: str, meta: dict, *, blog_dir: str = "blog") -> str | None:
    """The site path a page under docs/ is served at (directory URLs), or None if it is not a page.

    `pricing.md` -> `pricing/`, `meet/index.md` -> `meet/`, `index.md` -> ``. A blog post is
    served at `blog/YYYY/MM/DD/<slug>/` from its `date.created` and its `slug`, which every post
    on this site sets (`ovweb lint`); a post without either is not mapped.
    """
    if not rel.endswith(".md"):
        return None
    posts = f"{blog_dir}/posts/"
    if rel.startswith(posts):
        created = meta.get("date")
        created = created.get("created") if isinstance(created, dict) else created
        day = _as_date(created)
        slug = meta.get("slug")
        if day is None or not slug:
            return None
        return f"{blog_dir}/{day:%Y/%m/%d}/{slug}/"
    stem = rel[: -len(".md")]
    if stem == "index":
        return ""
    if stem.endswith("/index"):
        return stem[: -len("index")]
    return stem + "/"


def scan_sources(docs_dir: Path) -> dict[str, PageInfo]:
    """Every page under `docs_dir`, keyed by the site path it is served at."""
    root_name = docs_dir.name
    pages: dict[str, PageInfo] = {}
    for path in sorted(docs_dir.rglob("*.md")):
        rel = path.relative_to(docs_dir).as_posix()
        meta = frontmatter(path.read_text(encoding="utf-8"))
        site_path = site_path_of_source(rel, meta)
        if site_path is None:
            continue
        title = one_line(meta["title"]) if meta.get("title") else None
        description = one_line(meta["description"]) if meta.get("description") else None
        pages[site_path] = PageInfo(f"{root_name}/{rel}", title, description)
    return pages


# -- blog views ------------------------------------------------------------------------------------

#: Same wording as the MkDocs hook it replaces. Templates rather than a hard-coded list, because a
#: post a week means a new archive month every month.
VIEW_DESCRIPTIONS = {
    "archive": "Every OpenVidu Blog article published in {name}{page}: {posts}, on {topic}.",
    "category": "Every OpenVidu Blog article filed under {name}{page}: {posts}, on {topic}.",
    #: Page 1 of the blog index has its own frontmatter; only its paginated copies need this.
    "index": "Page {number} of the OpenVidu Blog: more articles on {topic}.",
}
VIEW_TOPIC = "self-hosted video conferencing and WebRTC engineering"

_PAGINATED = re.compile(r"/page/(\d+)/$")
_H1 = re.compile(r"<h1[^>]*>(.*?)</h1>", re.DOTALL)
_POST = re.compile(r'<article class="md-post[ "]')
_TITLE = re.compile(r"<title>(.*?)</title>", re.DOTALL)
_META_DESCRIPTION = re.compile(r'(<meta name="description" content=")[^"]*(")')
_OG_DESCRIPTION = re.compile(r'(<meta property="og:description" content=")[^"]*(")')
_OG_TITLE = re.compile(r'(<meta property="og:title" content=")[^"]*(")')
#: The page name the header shows once the page scrolls past its heading.
_HEADER_TOPIC = re.compile(
    r'(data-md-component="header-topic">\s*<span class="md-ellipsis">\s*)(.*?)(\s*</span>)',
    re.DOTALL,
)


def view_kind(site_path: str, *, blog_dir: str = "blog") -> tuple[str, str] | None:
    """(`archive` | `category` | `index`, page number or "") for a generated blog view."""
    if not site_path.startswith(f"{blog_dir}/"):
        return None
    within = site_path[len(blog_dir) + 1 :]
    paginated = _PAGINATED.search("/" + within)
    number = paginated.group(1) if paginated else ""
    if within.startswith("archive/"):
        return "archive", number
    if within.startswith("category/"):
        return "category", number
    if within.startswith("page/") and paginated:
        return "index", number
    return None


_HEADERLINK = re.compile(r'<a class="headerlink"[^>]*>.*?</a>', re.DOTALL)


def _strip_tags(value: str) -> str:
    """Text of a heading: without the toc extension's permalink, then without markup."""
    value = _HEADERLINK.sub("", value)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", value)).split())


def view_base(site_path: str) -> str:
    """The view a paginated copy pages: `blog/category/ai/page/2/` → `blog/category/ai/`."""
    return _PAGINATED.sub("/", "/" + site_path)[1:]


def count_posts(page_html: str) -> int:
    """Posts listed on one page of a generated blog view."""
    return len(_POST.findall(page_html))


def describe_view(
    page_html: str,
    *,
    kind: str,
    number: str,
    posts: int | None = None,
    heading: str | None = None,
) -> str:
    """Rewrite one generated blog view's description, and a paginated view's title.

    `posts` is the number of posts in the whole view, every page of it, which is what the MkDocs
    hook printed (`len(page.posts)`); it defaults to the posts listed on this page. `heading`, the
    `<h1>` element of the view this page paginates, replaces this page's own: Zensical heads
    `/blog/page/2/` with the blog index's title where MkDocs repeated the index's own heading.
    """
    if heading:
        page_html = _H1.sub(lambda _m: heading, page_html, 1)
    if kind == "index":
        description = VIEW_DESCRIPTIONS[kind].format(number=number, topic=VIEW_TOPIC)
    else:
        heading = _H1.search(page_html)
        name = _strip_tags(heading.group(1)) if heading else ""
        count = count_posts(page_html) if posts is None else posts
        description = VIEW_DESCRIPTIONS[kind].format(
            name=name,
            page=f", page {number}" if number else "",
            posts=f"{count} post" if count == 1 else f"{count} posts",
            topic=VIEW_TOPIC,
        )
    escaped = html.escape(description, quote=True)
    page_html = _META_DESCRIPTION.sub(lambda m: m.group(1) + escaped + m.group(2), page_html, 1)
    page_html = _OG_DESCRIPTION.sub(lambda m: m.group(1) + escaped + m.group(2), page_html, 1)
    if number:
        # A paginated view is a copy of the view it pages; without this `/blog/page/2/` repeats
        # `/blog/`'s title exactly.
        match = _TITLE.search(page_html)
        if match:
            full = match.group(1)
            base, sep, site = full.rpartition(" - ")
            base = base if sep else full
            title = f"{base} — page {number}"
            page_html = (
                page_html[: match.start(1)]
                + (f"{title} - {site}" if sep else title)
                + page_html[match.end(1) :]
            )
            page_html = _OG_TITLE.sub(
                lambda m: m.group(1) + html.escape(title, quote=True) + m.group(2), page_html, 1
            )
            page_html = _HEADER_TOPIC.sub(
                lambda m: m.group(1) + html.escape(title, quote=False) + m.group(3), page_html, 1
            )
    return page_html


# -- lightboxes on blog listings --------------------------------------------------------------

_LIGHTBOX_IMAGE = re.compile(r'<a class="glightbox"[^>]*>\s*(<img\b[^>]*>)\s*</a>')


def unwrap_listing_lightboxes(page_html: str) -> str:
    """`<a class="glightbox" …><img …></a>` -> `<img …>` on a blog listing page.

    The MkDocs build never wrapped the images of the post excerpts a listing shows (the index,
    archive and category views), so a click on a cover did nothing; Zensical's wrapper opens a
    lightbox there. The posts themselves keep theirs.
    """
    return _LIGHTBOX_IMAGE.sub(r"\1", page_html)


# -- the blog views' footer sequence ------------------------------------------------------------

#: A footer Previous/Next link: href, direction, label and the title shown.
_FOOTER_LINK = re.compile(
    r'(<a\s+href=")([^"]*)("\s+class="md-footer__link md-footer__link--(prev|next)"\s+'
    r'aria-label="(?:Previous|Next): )([^"]*)(".*?<div class="md-ellipsis">\s*)(.*?)(\s*</div>)',
    re.DOTALL,
)
_HEAD_LINK = re.compile(r'(<link rel="(prev|next)" href=")([^"]*)(")')


def footer_links(page_html: str, *, page_dir: str) -> dict[str, tuple[str, str]]:
    """{"prev"|"next": (site path, title)} of a page's footer, paths resolved from `page_dir`."""
    out = {}
    for m in _FOOTER_LINK.finditer(page_html):
        path = posixpath.normpath(posixpath.join(page_dir, html.unescape(m.group(2))))
        path = "" if path == "." else path.strip("/") + "/"
        out[m.group(4)] = (path, html.unescape(m.group(5)))
    return out


def set_footer_link(page_html: str, *, kind: str, page_dir: str, target: str, title: str) -> str:
    """Point a page's footer `kind` link (and its `<link rel>`) at `target`, titled `title`."""
    href = posixpath.relpath(target or ".", page_dir.rstrip("/") or ".")
    href = "./" if href == "." else href.rstrip("/") + "/"
    label = html.escape(title, quote=True)

    def footer(m: re.Match) -> str:
        if m.group(4) != kind:
            return m.group(0)
        return (
            m.group(1)
            + href
            + m.group(3)
            + label
            + m.group(6)
            + html.escape(title, quote=False)
            + m.group(8)
        )

    def head(m: re.Match) -> str:
        return m.group(1) + href + m.group(4) if m.group(2) == kind else m.group(0)

    return _HEAD_LINK.sub(head, _FOOTER_LINK.sub(footer, page_html))


def mkdocs_view_sequence(
    links: dict[str, dict[str, tuple[str, str]]], *, blog_dir: str = "blog"
) -> dict[str, dict[str, str]] | None:
    """The footer targets MkDocs gave the blog views, from the ones Zensical gave them.

    `links` maps each view's site path (the blog index and every archive and category view, first
    pages only) to its :func:`footer_links`. Zensical chains index → archives → categories → the
    next page of the nav; MkDocs chained index → categories → archives → that same page. Returns
    {site path: {"prev"|"next": target}} for the pages whose links change, or None when the chain
    is not the Zensical one (nothing is then changed).
    """
    index = f"{blog_dir}/"
    chain, current = [], links.get(index, {}).get("next", (None,))[0]
    while current in links and current != index and current not in chain:
        chain.append(current)
        current = links[current].get("next", (None,))[0]
    after = current
    archives = [p for p in chain if p.startswith(f"{blog_dir}/archive/")]
    categories = [p for p in chain if p.startswith(f"{blog_dir}/category/")]
    if not archives or not categories or chain != archives + categories:
        return None
    order = [index, *categories, *archives]
    targets: dict[str, dict[str, str]] = {}
    for i, path in enumerate(order):
        wanted = {"next": order[i + 1] if i + 1 < len(order) else after}
        if i > 0:
            wanted["prev"] = order[i - 1]
        current_links = links.get(path, {})
        changed = {k: v for k, v in wanted.items() if v and current_links.get(k, (None,))[0] != v}
        if changed:
            targets[path] = changed
    return targets


# -- the blog index's structured data -------------------------------------------------------------

#: A post listed on a blog view: its title link (`toclink`) and its creation date.
_LISTED_POST = re.compile(
    r'<article class="md-post[ "].*?<time datetime="(\d{4}-\d{2}-\d{2})[^"]*".*?'
    r'<a class="toclink" href="([^"]+)"',
    re.DOTALL,
)
_JSON_LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.DOTALL)


def listed_posts(page_html: str, *, page_dir: str) -> list[tuple[str, str]]:
    """(site path, `YYYY-MM-DD`) of every post a blog view's page lists, in its order.

    `page_dir` is the page's own site path ("blog/page/2/"), which the post links are relative to.
    """
    out = []
    for created, href in _LISTED_POST.findall(page_html):
        path = posixpath.normpath(posixpath.join(page_dir, html.unescape(href)))
        out.append((path.strip("/") + "/", created))
    return out


def complete_blog_posting_list(
    page_html: str, *, posts: list[tuple[str, str]], site_url: str, pages: dict[str, PageInfo]
) -> str:
    """Give the blog index's `Blog` node one `BlogPosting` per post of the whole index.

    The template only sees the posts of its own page (the first ten); the MkDocs build listed every
    post, newest first, each with its frontmatter title. `posts` comes from :func:`listed_posts`
    over every page of the index, in order. A page without a `Blog` node is returned unchanged.
    """
    base = site_url.rstrip("/") + "/"

    def rewrite(match: re.Match) -> str:
        try:
            data = json.loads(match.group(2))
        except ValueError:
            return match.group(0)
        changed = False
        for node in data.get("@graph", []) if isinstance(data, dict) else []:
            if isinstance(node, dict) and node.get("@type") == "Blog":
                node["blogPost"] = [
                    {
                        "@type": "BlogPosting",
                        "headline": (pages[path].title if path in pages else None) or path,
                        "url": base + path,
                        "datePublished": created,
                    }
                    for path, created in posts
                ]
                changed = True
        if not changed:
            return match.group(0)
        body = json.dumps(data, indent=2, ensure_ascii=False).replace("</", "<\\/")
        return match.group(1) + "\n" + body + "\n" + match.group(3)

    return _JSON_LD.sub(rewrite, page_html)


# -- sitemap ---------------------------------------------------------------------------------------

_URL_ENTRY = re.compile(r"(<url>\s*<loc>([^<]+)</loc>)(\s*</url>)")


def add_lastmod(sitemap: str, *, dates: dict[str, str], site_url: str) -> str:
    """Add `<lastmod>` to every entry whose site path has a date. Others are left without one."""
    base = site_url.rstrip("/") + "/"

    def repl(match: re.Match[str]) -> str:
        loc = html.unescape(match.group(2))
        if not loc.startswith(base):
            return match.group(0)
        day = dates.get(loc[len(base) :])
        if not day:
            return match.group(0)
        return f"{match.group(1)}\n         <lastmod>{day}</lastmod>{match.group(3)}"

    return _URL_ENTRY.sub(repl, sitemap)


def _site_url_of_sitemap(sitemap: str) -> str | None:
    """The base URL of the build, read off the home page's entry: the shortest `<loc>`."""
    locs = [html.unescape(loc) for loc in re.findall(r"<loc>([^<]+)</loc>", sitemap)]
    return min(locs, key=len) if locs else None


def view_pages_of(site: Path, blog_dir: str = "blog") -> dict[str, list[tuple[Path, str]]]:
    """{view base: [(file, site path), …]} for the blog index and every generated blog view."""
    out: dict[str, list[tuple[Path, str]]] = {}
    root = site / blog_dir
    for path in sorted(root.rglob("index.html")) if root.is_dir() else []:
        site_path = path.parent.relative_to(site).as_posix() + "/"
        if site_path == f"{blog_dir}/" or view_kind(site_path, blog_dir=blog_dir):
            out.setdefault(view_base(site_path), []).append((path, site_path))
    return out


# -- the impure entry point --------------------------------------------------------------------


@dataclass
class FinishResult:
    exports_changed: int = 0
    views_described: int = 0
    pages_dated: int = 0
    notes: list[str] = field(default_factory=list)


def _source_dates(root: Path, trees: Iterable[str]) -> dict[str, str] | None:
    git = Git(root)
    try:
        if git.is_shallow():
            return None
        return parse_git_log(git.log_dates_for(*trees))
    except (GitError, OSError):
        return None


def finish(
    site: Path,
    *,
    source_root: Path,
    docs_dir: str = "docs",
    snippets_dir: str = "shared",
    blog_dir: str = "blog",
    log: Callable[[str], None] | None = None,
) -> FinishResult:
    """Apply every rule above to the built tree at `site`, built from `source_root`."""
    say = log or (lambda _message: None)
    result = FinishResult()
    pages = scan_sources(source_root / docs_dir)

    sitemap_path = site / "sitemap.xml"
    sitemap = sitemap_path.read_text(encoding="utf-8") if sitemap_path.is_file() else ""
    site_url = _site_url_of_sitemap(sitemap) or ""

    # Markdown exports: link form, and links between blog posts.
    posts = post_source_paths(pages, docs_dir=docs_dir)
    for path in site.rglob("index.md"):
        text = path.read_text(encoding="utf-8")
        updated = html_links_to_markdown(unbracket_targets(text))
        updated = post_links_to_urls(updated, posts=posts)
        updated = unescape_target_ampersands(updated)
        updated = root_relative_again(updated, site_url=site_url)
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            result.exports_changed += 1

    # llms.txt: titles and descriptions from the pages.
    llms = site / "llms.txt"
    if llms.is_file():
        if not site_url:
            raise FinishError("sitemap.xml lists no URL, so llms.txt entries cannot be resolved.")
        text = rewrite_llms_txt(llms.read_text(encoding="utf-8"), site_url=site_url, pages=pages)
        sections = llmstxt_sections(source_root / "mkdocs.yml")
        text = order_llms_sections(
            text,
            sections=sections,
            pages=pages,
            base=site_url.rstrip("/") + "/",
            docs_dir=docs_dir,
        )
        llms.write_text(text, encoding="utf-8")

    # Generated blog views: description, and a title for the paginated ones. A view's post count
    # covers all its pages, so every page is read before any is described.
    views: list[tuple[Path, str, tuple[str, str], str]] = []
    totals: dict[str, int] = {}
    for path in sorted(site.rglob("index.html")):
        site_path = path.parent.relative_to(site).as_posix() + "/"
        if site_path in pages:
            continue
        kind = view_kind(site_path)
        if kind is None:
            continue
        text = path.read_text(encoding="utf-8")
        views.append((path, site_path, kind, text))
        base = view_base(site_path)
        totals[base] = totals.get(base, 0) + count_posts(text)
    for path, site_path, kind, text in views:
        heading = None
        if kind[0] == "index":
            base_page = site / view_base(site_path) / "index.html"
            found = (
                _H1.search(base_page.read_text(encoding="utf-8")) if base_page.is_file() else None
            )
            heading = found.group(0) if found else None
        updated = describe_view(
            text,
            kind=kind[0],
            number=kind[1],
            posts=totals[view_base(site_path)],
            heading=heading,
        )
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            result.views_described += 1

    # Blog listings: no lightbox on the excerpts' images.
    for copies in view_pages_of(site, blog_dir).values():
        for path, _site_path in copies:
            text = path.read_text(encoding="utf-8")
            updated = unwrap_listing_lightboxes(text)
            if updated != text:
                path.write_text(updated, encoding="utf-8")

    # Blog views' footer: categories before archives, as on the MkDocs build.
    view_pages = view_pages_of(site, blog_dir)
    links = {
        base: footer_links(base_path.read_text(encoding="utf-8"), page_dir=base)
        for base, copies in view_pages.items()
        for base_path, site_path in copies
        if site_path == base
    }
    titles = {target: title for found in links.values() for target, title in found.values()}
    sequence = mkdocs_view_sequence(links, blog_dir=blog_dir) or {}
    for base, changes in sequence.items():
        for path, site_path in view_pages.get(base, []):
            text = path.read_text(encoding="utf-8")
            updated = text
            for kind, target in changes.items():
                if target in titles:
                    updated = set_footer_link(
                        updated, kind=kind, page_dir=site_path, target=target, title=titles[target]
                    )
            if updated != text:
                path.write_text(updated, encoding="utf-8")

    # The blog index's structured data lists every post, not only its first page's.
    index = site / blog_dir / "index.html"
    if index.is_file() and site_url:
        numbered = sorted(
            (int(p.parent.name), p)
            for p in (site / blog_dir / "page").glob("*/index.html")
            if p.parent.name.isdigit()
        )
        posts = listed_posts(index.read_text(encoding="utf-8"), page_dir=f"{blog_dir}/")
        for number, path in numbered:
            posts += listed_posts(
                path.read_text(encoding="utf-8"), page_dir=f"{blog_dir}/page/{number}/"
            )
        text = index.read_text(encoding="utf-8")
        updated = complete_blog_posting_list(text, posts=posts, site_url=site_url, pages=pages)
        if updated != text:
            index.write_text(updated, encoding="utf-8")

    # sitemap <lastmod>.
    if sitemap:
        dates_by_source = _source_dates(source_root, (docs_dir, snippets_dir))
        if dates_by_source is None:
            result.notes.append("git cannot date the sources here: sitemap.xml has no <lastmod>.")
        else:

            def read(rel: str) -> str | None:
                candidate = source_root / rel
                try:
                    return candidate.read_text(encoding="utf-8") if candidate.is_file() else None
                except OSError:
                    return None

            by_src = newest_dates(
                (info.src for info in pages.values()), dates=dates_by_source, read=read
            )
            dates = {p: by_src[i.src] for p, i in pages.items() if i.src in by_src}
            sitemap = add_lastmod(sitemap, dates=dates, site_url=site_url)
            result.pages_dated = len(dates)
        sitemap_path.write_text(sitemap, encoding="utf-8")
        # MkDocs shipped a gzipped copy beside it; keep publishing one.
        (site / "sitemap.xml.gz").write_bytes(gzip.compress(sitemap.encode("utf-8"), mtime=0))

    say(
        f"finish: {result.exports_changed} exports relinked, {result.views_described} blog views "
        f"described, {result.pages_dated} pages dated in sitemap.xml"
    )
    for note in result.notes:
        say(f"finish: {note}")
    return result
