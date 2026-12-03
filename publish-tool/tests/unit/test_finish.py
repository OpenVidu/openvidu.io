"""The finishing rules that replace the MkDocs hooks on a Zensical build."""

from __future__ import annotations

import gzip
import json
import subprocess

import pytest

from ovweb.finish import (
    FinishError,
    PageInfo,
    add_lastmod,
    complete_blog_posting_list,
    describe_view,
    finish,
    footer_links,
    html_links_to_markdown,
    listed_posts,
    llmstxt_sections,
    mkdocs_file_order,
    mkdocs_view_sequence,
    order_llms_sections,
    post_links_to_urls,
    post_source_paths,
    rewrite_llms_txt,
    root_relative_again,
    set_footer_link,
    site_path_of_export,
    site_path_of_source,
    unbracket_targets,
    unescape_target_ampersands,
    unwrap_listing_lightboxes,
    view_base,
    view_kind,
)

SITE = "https://openvidu.io/"

# -- exports ---------------------------------------------------------------------------------------


def test_a_bracketed_target_loses_its_brackets():
    text = "[Docs](<https://openvidu.io/docs/index.md#x>) and ![i](<../a.png>)"
    assert unbracket_targets(text) == (
        "[Docs](https://openvidu.io/docs/index.md#x) and ![i](../a.png)"
    )


def test_a_target_with_a_space_keeps_its_brackets():
    text = "[x](<a b.md>)"
    assert unbracket_targets(text) == text


# -- llms.txt --------------------------------------------------------------------------------------


def test_mkdocs_file_order_walks_files_before_subfolders_and_index_first():
    paths = [
        "a/observability/grafana.md",
        "a/scalability.md",
        "a/index.md",
        "a/observability/index.md",
        "a/fault-tolerance.md",
        "a/performance.md",
    ]
    assert sorted(paths, key=mkdocs_file_order) == [
        "a/index.md",
        "a/fault-tolerance.md",
        "a/performance.md",
        "a/scalability.md",
        "a/observability/index.md",
        "a/observability/grafana.md",
    ]


def test_sections_go_back_to_the_mkdocs_order():
    base = "https://openvidu.io/3.10/"
    pages = {
        "pricing/": PageInfo("docs/pricing.md", "Pricing", "d"),
        "about-us/": PageInfo("docs/about-us.md", "About", "d"),
        "x/": PageInfo("docs/x/index.md", "X", "d"),
        "x/b/": PageInfo("docs/x/b.md", "B", "d"),
        "x/c/d/": PageInfo("docs/x/c/d.md", "D", "d"),
    }

    def entry(path):
        return f"- [{path}]({base}{path}index.md): d"

    text = "\n".join(
        [
            "# Site",
            "## Product",
            "",
            entry("about-us/"),
            entry("pricing/"),
            "",
            "## Docs",
            "",
            entry("x/b/"),
            entry("x/c/d/"),
            entry("x/"),
            "",
            "## Unknown",
            entry("x/b/"),
            entry("x/"),
        ]
    )
    sections = {"Product": ["pricing.md", "about-us.md"], "Docs": ["x/*.md"]}
    ordered = order_llms_sections(text, sections=sections, pages=pages, base=base).splitlines()
    assert ordered[3:5] == [entry("pricing/"), entry("about-us/")]
    assert ordered[8:11] == [entry("x/"), entry("x/b/"), entry("x/c/d/")]
    assert ordered[13:] == [entry("x/b/"), entry("x/")]


def test_llmstxt_sections_reads_through_tags(tmp_path):
    config = tmp_path / "mkdocs.yml"
    config.write_text(
        "site_url: https://x/\nextra:\n  a: !ENV [A, b]\n  f: !!python/name:os.path\n"
        "plugins:\n  - search\n  - llmstxt:\n      sections:\n        Product:\n"
        "        - index.md\n        - pricing.md\n"
    )
    assert llmstxt_sections(config) == {"Product": ["index.md", "pricing.md"]}
    assert llmstxt_sections(tmp_path / "missing.yml") == {}


PAGES = {
    "": PageInfo("docs/index.md", "Self-hosted video", "Run video on your servers."),
    "pricing/": PageInfo("docs/pricing.md", "Pricing", "What it costs."),
}


def test_entries_take_the_pages_own_title_and_description():
    text = (
        "# OpenVidu\n\n> Video &amp; WebRTC.\n\n## Product\n\n"
        "- [Home](<https://openvidu.io/index.md>)\n"
        "- [Pricing](<https://openvidu.io/pricing/index.md>)\n"
    )
    assert rewrite_llms_txt(text, site_url=SITE, pages=PAGES) == (
        "# OpenVidu\n\n> Video & WebRTC.\n\n## Product\n\n"
        "- [Self-hosted video](https://openvidu.io/index.md): Run video on your servers.\n"
        "- [Pricing](https://openvidu.io/pricing/index.md): What it costs.\n"
    )


def test_rewriting_llms_txt_twice_changes_nothing():
    once = rewrite_llms_txt(
        "- [Home](<https://openvidu.io/index.md>)\n", site_url=SITE, pages=PAGES
    )
    assert rewrite_llms_txt(once, site_url=SITE, pages=PAGES) == once


def test_a_versioned_build_resolves_against_its_own_site_url():
    pages = {"docs/": PageInfo("docs/docs/index.md", "Platform", "SDKs.")}
    text = "- [OpenVidu Platform](<https://openvidu.io/3.10/docs/index.md>)\n"
    assert rewrite_llms_txt(text, site_url="https://openvidu.io/3.10/", pages=pages) == (
        "- [Platform](https://openvidu.io/3.10/docs/index.md): SDKs.\n"
    )


@pytest.mark.parametrize("missing", ["title", "description"])
def test_a_listed_page_without_title_or_description_fails(missing):
    info = {"title": "T", "description": "D", missing: None}
    pages = {"pricing/": PageInfo("docs/pricing.md", info["title"], info["description"])}
    with pytest.raises(FinishError, match=f"no `{missing}`"):
        rewrite_llms_txt(
            "- [P](<https://openvidu.io/pricing/index.md>)\n", site_url=SITE, pages=pages
        )


def test_an_entry_with_no_source_page_fails():
    with pytest.raises(FinishError, match="no source page"):
        rewrite_llms_txt("- [X](<https://openvidu.io/x/index.md>)\n", site_url=SITE, pages={})


def test_site_path_of_an_export():
    assert site_path_of_export("https://openvidu.io/index.md", SITE) == ""
    assert site_path_of_export("https://openvidu.io/meet/x/index.md", SITE) == "meet/x/"
    assert site_path_of_export("https://example.com/index.md", SITE) is None


# -- source pages ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("rel", "expected"),
    [
        ("index.md", ""),
        ("pricing.md", "pricing/"),
        ("meet/index.md", "meet/"),
        ("docs/self-hosting/local.md", "docs/self-hosting/local/"),
        ("logo.png", None),
    ],
)
def test_site_path_of_a_page(rel, expected):
    assert site_path_of_source(rel, {}) == expected


def test_a_blog_post_is_served_at_its_date_and_slug():
    meta = {"date": {"created": "2026-10-07"}, "slug": "openvidu-agent-plugin"}
    assert (
        site_path_of_source("blog/posts/2026/10/openvidu-agent-plugin.md", meta)
        == "blog/2026/10/07/openvidu-agent-plugin/"
    )


def test_a_blog_post_without_a_slug_is_not_mapped():
    assert (
        site_path_of_source("blog/posts/2026/10/x.md", {"date": {"created": "2026-10-07"}}) is None
    )


# -- blog views ------------------------------------------------------------------------------------


def view(heading: str, posts: int, title: str = "AI - OpenVidu") -> str:
    articles = '<article class="md-post md-post--excerpt">x</article>' * posts
    return (
        f"<title>{title}</title>"
        '<meta name="description" content="Site default.">'
        '<meta property="og:title" content="AI" />'
        '<meta property="og:description" content="Site default." />'
        f'<h1 id="a">{heading}<a class="headerlink" href="#a" title="x">#</a></h1>{articles}'
    )


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("blog/archive/2026/10/", ("archive", "")),
        ("blog/category/ai/", ("category", "")),
        ("blog/category/ai/page/2/", ("category", "2")),
        ("blog/page/3/", ("index", "3")),
        ("blog/2026/10/07/post/", None),
        ("pricing/", None),
    ],
)
def test_view_kind(path, expected):
    assert view_kind(path) == expected


def test_a_category_view_is_described_by_its_name_and_post_count():
    out = describe_view(view("AI", 6), kind="category", number="")
    expected = (
        "Every OpenVidu Blog article filed under AI: 6 posts, on self-hosted video conferencing "
        "and WebRTC engineering."
    )
    assert f'<meta name="description" content="{expected}">' in out
    assert f'<meta property="og:description" content="{expected}" />' in out
    assert "<title>AI - OpenVidu</title>" in out


def test_a_single_post_is_not_pluralised():
    out = describe_view(view("October 2026", 1), kind="archive", number="")
    assert "published in October 2026: 1 post, on" in out


def test_a_view_counts_the_posts_of_all_its_pages():
    # MkDocs printed len(page.posts): the whole category on every page, not the ten listed.
    out = describe_view(view("Technology", 5), kind="category", number="2", posts=15)
    assert "filed under Technology, page 2: 15 posts, on" in out


@pytest.mark.parametrize(
    ("path", "base"),
    [
        ("blog/category/ai/page/2/", "blog/category/ai/"),
        ("blog/category/ai/", "blog/category/ai/"),
        ("blog/archive/2026/10/page/3/", "blog/archive/2026/10/"),
    ],
)
def test_view_base(path, base):
    assert view_base(path) == base


def test_a_paginated_view_gets_its_own_title():
    page = view("OpenVidu Blog", 10, title="OpenVidu Blog - OpenVidu")
    out = describe_view(page, kind="index", number="2")
    assert "<title>OpenVidu Blog — page 2 - OpenVidu</title>" in out
    assert '<meta property="og:title" content="OpenVidu Blog — page 2" />' in out
    assert "Page 2 of the OpenVidu Blog: more articles on" in out


def test_a_paginated_view_names_its_page_in_the_header():
    page = view("AI", 10).replace(
        "<h1",
        '<div class="md-header__topic" data-md-component="header-topic">\n'
        '  <span class="md-ellipsis">\n    AI\n  </span>\n</div><h1',
    )
    out = describe_view(page, kind="category", number="2")
    assert '<span class="md-ellipsis">\n    AI — page 2\n  </span>' in out


def test_a_page_of_the_blog_index_keeps_the_first_pages_heading():
    page = view("OpenVidu Blog: self-hosted WebRTC engineering", 10, title="B - OpenVidu")
    heading = '<h1 id="blog">Blog<a class="headerlink" href="#blog">#</a></h1>'
    out = describe_view(page, kind="index", number="2", heading=heading)
    assert heading in out
    assert "self-hosted WebRTC engineering<a" not in out


# -- lightboxes on blog listings --------------------------------------------------------------


def test_listing_images_lose_their_lightbox():
    page = (
        '<p><a class="glightbox" data-type="image" href="../a.png#only-light">'
        '<img alt="A" src="../a.png#only-light"></a></p><a class="md-meta__link" href="x/">x</a>'
    )
    assert unwrap_listing_lightboxes(page) == (
        '<p><img alt="A" src="../a.png#only-light"></p><a class="md-meta__link" href="x/">x</a>'
    )


# -- the blog views' footer sequence ------------------------------------------------------------


def footer(prev=None, nxt=None):
    out = ""
    for kind, link in (("prev", prev), ("next", nxt)):
        if link:
            out += f'<link rel="{kind}" href="{link[0]}">'
    for kind, word, link in (("prev", "Previous", prev), ("next", "Next", nxt)):
        if link:
            out += (
                f'<a\n  href="{link[0]}"\n  class="md-footer__link md-footer__link--{kind}"\n'
                f'  aria-label="{word}: {link[1]}"\n>\n<div class="md-footer__title">'
                f'<span>{word}</span><div class="md-ellipsis">\n  {link[1]}\n</div></div></a>'
            )
    return out


def test_footer_links_resolve_from_the_page():
    page = footer(("../technology/", "Technology"), ("../../../support/", "Support & help"))
    assert footer_links(page, page_dir="blog/category/vertical/") == {
        "prev": ("blog/category/technology/", "Technology"),
        "next": ("support/", "Support & help"),
    }


def test_set_footer_link_rewrites_the_link_its_label_and_the_head_link():
    page = footer(("../technology/", "Technology"), ("../../../support/", "Support"))
    out = set_footer_link(
        page,
        kind="next",
        page_dir="blog/category/vertical/",
        target="blog/archive/2026/12/",
        title="December 2026",
    )
    assert footer_links(out, page_dir="blog/category/vertical/") == {
        "prev": ("blog/category/technology/", "Technology"),
        "next": ("blog/archive/2026/12/", "December 2026"),
    }
    assert '<link rel="next" href="../../archive/2026/12/">' in out
    assert "\n  December 2026\n" in out


def test_mkdocs_view_sequence_puts_categories_before_archives():
    links = {
        "blog/": {"next": ("blog/archive/2026/12/", "Dec")},
        "blog/archive/2026/12/": {"prev": ("blog/", "Blog"), "next": ("blog/archive/2026/11/", "")},
        "blog/archive/2026/11/": {
            "prev": ("blog/archive/2026/12/", ""),
            "next": ("blog/category/ai/", "AI"),
        },
        "blog/category/ai/": {
            "prev": ("blog/archive/2026/11/", ""),
            "next": ("blog/category/web/", ""),
        },
        "blog/category/web/": {"prev": ("blog/category/ai/", ""), "next": ("support/", "S")},
    }
    assert mkdocs_view_sequence(links) == {
        "blog/": {"next": "blog/category/ai/"},
        "blog/category/ai/": {"prev": "blog/"},
        "blog/category/web/": {"next": "blog/archive/2026/12/"},
        "blog/archive/2026/12/": {"prev": "blog/category/web/"},
        "blog/archive/2026/11/": {"next": "support/"},
    }


def test_mkdocs_view_sequence_leaves_an_unexpected_chain_alone():
    links = {
        "blog/": {"next": ("blog/category/ai/", "AI")},
        "blog/category/ai/": {"prev": ("blog/", ""), "next": ("blog/archive/2026/12/", "")},
        "blog/archive/2026/12/": {"prev": ("blog/category/ai/", ""), "next": ("support/", "")},
    }
    assert mkdocs_view_sequence(links) is None


# -- the blog index's structured data -------------------------------------------------------------


def listed(day, href):
    return (
        '<article class="md-post md-post--excerpt"><header>'
        f'<time datetime="{day} 00:00:00+00:00">x</time></header>'
        f'<h2><a class="toclink" href="{href}">T</a></h2></article>'
    )


def test_listed_posts_resolves_each_post_against_its_page():
    page = listed("2026-09-22", "../../2026/09/22/a/") + listed("2026-09-15", "../../2026/09/15/b/")
    assert listed_posts(page, page_dir="blog/page/2/") == [
        ("blog/2026/09/22/a/", "2026-09-22"),
        ("blog/2026/09/15/b/", "2026-09-15"),
    ]


def test_the_blog_node_lists_every_post_with_its_frontmatter_title():
    page = (
        '<script type="application/ld+json">{"@context": "https://schema.org", "@graph": ['
        '{"@type": "Organization"}, {"@type": "Blog", "name": "B", "blogPost": [{"x": 1}]}]}'
        "</script>"
    )
    pages = {"blog/2026/09/22/a/": PageInfo("docs/blog/posts/2026/09/a.md", "A </title>", "d")}
    posts = [("blog/2026/09/22/a/", "2026-09-22"), ("blog/2026/09/15/b/", "2026-09-15")]
    out = complete_blog_posting_list(page, posts=posts, site_url=SITE, pages=pages)
    data = json.loads(out.split(">", 1)[1].rsplit("<", 1)[0])
    assert data["@graph"][1]["blogPost"] == [
        {
            "@type": "BlogPosting",
            "headline": "A </title>",
            "url": "https://openvidu.io/blog/2026/09/22/a/",
            "datePublished": "2026-09-22",
        },
        {
            "@type": "BlogPosting",
            "headline": "blog/2026/09/15/b/",
            "url": "https://openvidu.io/blog/2026/09/15/b/",
            "datePublished": "2026-09-15",
        },
    ]
    assert "</title>" not in out
    assert data["@graph"][0] == {"@type": "Organization"}


def test_a_page_without_a_blog_node_is_left_alone():
    page = '<script type="application/ld+json">{"@graph": [{"@type": "WebSite"}]}</script>'
    assert complete_blog_posting_list(page, posts=[], site_url=SITE, pages={}) == page


# -- sitemap ---------------------------------------------------------------------------------------


def test_lastmod_is_added_where_a_date_is_known():
    sitemap = (
        "<urlset>\n    <url>\n         <loc>https://openvidu.io/</loc>\n    </url>\n"
        "    <url>\n         <loc>https://openvidu.io/blog/archive/2026/10/</loc>\n    </url>\n"
        "</urlset>"
    )
    out = add_lastmod(sitemap, dates={"": "2026-11-19"}, site_url=SITE)
    assert "<loc>https://openvidu.io/</loc>\n         <lastmod>2026-11-19</lastmod>" in out
    assert out.count("<lastmod>") == 1


# -- the whole step ------------------------------------------------------------------------------


def _git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def test_finish_applies_every_rule(tmp_path):
    source = tmp_path / "src"
    (source / "docs").mkdir(parents=True)
    (source / "shared").mkdir()
    (source / "docs" / "index.md").write_text(
        "---\ntitle: Home page\ndescription: The home page.\n---\n# Home\n", encoding="utf-8"
    )
    _git(source, "init", "-q")
    _git(source, "-c", "user.name=t", "-c", "user.email=t@t", "add", ".")
    _git(source, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x")

    site = tmp_path / "site"
    (site / "blog" / "category" / "ai" / "page" / "2").mkdir(parents=True)
    (site / "index.md").write_text("[Home](<https://openvidu.io/index.md>)\n", encoding="utf-8")
    (site / "llms.txt").write_text("- [Home](<https://openvidu.io/index.md>)\n", encoding="utf-8")
    (site / "blog" / "category" / "ai" / "index.html").write_text(view("AI", 10), encoding="utf-8")
    (site / "blog" / "category" / "ai" / "page" / "2" / "index.html").write_text(
        view("AI", 2), encoding="utf-8"
    )
    (site / "sitemap.xml").write_text(
        "<urlset>\n    <url>\n         <loc>https://openvidu.io/</loc>\n    </url>\n</urlset>",
        encoding="utf-8",
    )

    result = finish(site, source_root=source)

    assert (site / "index.md").read_text() == "[Home](https://openvidu.io/index.md)\n"
    assert (site / "llms.txt").read_text() == (
        "- [Home page](https://openvidu.io/index.md): The home page.\n"
    )
    assert "filed under AI: 12 posts" in (site / "blog/category/ai/index.html").read_text()
    assert (
        "filed under AI, page 2: 12 posts"
        in (site / "blog/category/ai/page/2/index.html").read_text()
    )
    sitemap = (site / "sitemap.xml").read_text()
    assert sitemap.count("<lastmod>") == 1
    assert gzip.decompress((site / "sitemap.xml.gz").read_bytes()).decode() == sitemap
    assert (result.exports_changed, result.views_described, result.pages_dated) == (1, 2, 1)


def test_a_link_to_a_post_source_becomes_the_post_url():
    posts = {"blog/posts/2026/05/scale-in/": "blog/2026/05/26/scale-in/"}
    text = (
        "[a](https://openvidu.io/blog/posts/2026/05/scale-in/index.md) "
        "[b](/blog/posts/2026/05/scale-in/index.md#why) "
        "[c](https://openvidu.io/blog/posts/2026/05/unknown/index.md)"
    )
    assert post_links_to_urls(text, posts=posts) == (
        "[a](https://openvidu.io/blog/2026/05/26/scale-in/index.md) "
        "[b](/blog/2026/05/26/scale-in/index.md#why) "
        "[c](https://openvidu.io/blog/posts/2026/05/unknown/index.md)"
    )


def test_escaped_ampersands_in_targets_are_unescaped_outside_code():
    text = "[a](https://x.io/?a=1&amp;b=2) Tom &amp; Jerry\n```html\n[c](https://x.io/?a=1&amp;b)\n```\n"
    assert unescape_target_ampersands(text) == (
        "[a](https://x.io/?a=1&b=2) Tom &amp; Jerry\n```html\n[c](https://x.io/?a=1&amp;b)\n```\n"
    )


def test_post_source_paths_maps_only_posts():
    pages = {
        "blog/2026/05/26/scale-in/": PageInfo("docs/blog/posts/2026/05/scale-in.md", "t", "d"),
        "pricing/": PageInfo("docs/pricing.md", "t", "d"),
    }
    assert post_source_paths(pages) == {"blog/posts/2026/05/scale-in/": "blog/2026/05/26/scale-in/"}


def test_a_titled_bracketed_target_keeps_its_title():
    text = '[Trial](<https://openvidu.io/account/index.md> "Get a licence")'
    assert (
        unbracket_targets(text) == '[Trial](https://openvidu.io/account/index.md "Get a licence")'
    )


def test_an_html_link_in_an_export_becomes_a_markdown_link():
    text = (
        '<td>Get one <a href="https://openvidu.io/account/index.md" target="_blank">here </a>.</td>'
    )
    assert html_links_to_markdown(text) == (
        "<td>Get one [here](https://openvidu.io/account/index.md).</td>"
    )


def test_an_html_link_inside_a_code_block_is_left_alone():
    text = (
        'See <a href="https://x/a">this</a>.\n\n```html\n<a href="#">Leave</a>\n```\n'
        '<a href="https://x/b"><strong>B</strong></a>\n'
    )
    assert html_links_to_markdown(text) == (
        'See [this](https://x/a).\n\n```html\n<a href="#">Leave</a>\n```\n'
        "[<strong>B</strong>](https://x/b)\n"
    )


def test_a_root_link_in_a_versioned_build_becomes_root_relative_again():
    text = (
        "[A](https://openvidu.io/docs/x/index.md#y) "
        "[B](https://openvidu.io/3.10/docs/x/index.md) "
        "[C](https://example.com/docs/)"
    )
    assert root_relative_again(text, site_url="https://openvidu.io/3.10/") == (
        "[A](/docs/x/index.md#y) [B](https://openvidu.io/3.10/docs/x/index.md) "
        "[C](https://example.com/docs/)"
    )


def test_an_unversioned_build_keeps_its_absolute_links():
    text = "[A](https://openvidu.io/docs/x/index.md)"
    assert root_relative_again(text, site_url="https://openvidu.io/") == text
