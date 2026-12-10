"""The post-processing pipeline over a synthetic built tree.

Covers the wiring the unit tests cannot: step order, what moves versus what is copied, and
the difference between publishing the newest version and re-publishing an older one.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import posixpath
import re
from pathlib import Path

import pytest

from ovweb import fsops
from ovweb.legacy_media import unfolded_copies
from ovweb.pipeline.postprocess import PostprocessError, postprocess
from ovweb.plan import build_plan
from ovweb.redirects import RedirectError, is_generated_redirect, resolve_file_redirects
from ovweb.releases import ARTICLE_MARKER, TOC_MARKER, SourceRegionError
from ovweb.report import Reporter

VERSION = "3.9"
OLD_VERSION = "3.2"
#: An older version whose branch already carries the llmstxt plugin.
PAST_VERSION = "3.7"


class RecordingReporter(Reporter):
    """A reporter that remembers the name of every step it was told about."""

    def __init__(self):
        super().__init__(verbosity=0, color=False)
        self.steps: list[str] = []

    def step(self, name: str, text: str) -> None:
        self.steps.append(name)
        super().step(name, text)


def releases_page(notes: str, chrome: str) -> str:
    toc = f'{TOC_MARKER}<a href="#n">{notes}</a></nav>' * 2
    return (
        f'<html><head><link rel="canonical" href="https://openvidu.io/{chrome}/docs/releases/">'
        f"</head><body>{toc}{ARTICLE_MARKER}<h2>{notes}</h2></article>"
        f'<a class="chrome" href="/{chrome}/assets/logo.png">{chrome}</a></body></html>'
    )


def build_redirect_targets(root: Path, config, version: str) -> None:
    """Give every redirect rule that applies to `version` a page to point at.

    Derived from the rules rather than listed, for the same reason the rest of the fixture is
    derived from the layout: a rule added to ovweb.yaml gets its target here automatically, and
    `ovweb verify` asserts that no generated redirect points at a missing page. Existing files
    are left alone — several rules target pages this fixture writes properly, and the version
    root targets `docs/`, whose real content other tests assert on.
    """
    for redirect in resolve_file_redirects(config, version):
        redirect = redirect.__class__(**{**redirect.__dict__, "to": redirect.to.partition("#")[0]})
        if redirect.to.startswith("/"):
            target = root / redirect.to.lstrip("/")
        else:
            base = posixpath.dirname(redirect.path)
            target = root / posixpath.normpath(posixpath.join(base, redirect.to))
        page = target / "index.html" if redirect.to.endswith("/") else target
        if page.exists():
            continue
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(f"<html><body>target of {redirect.rule_id}</body></html>", encoding="utf-8")


def build_tree(root: Path, layout, *, version: str, modern: bool = True, config=None) -> None:
    """Write a folder shaped like raw `mike` output for one version.

    Driven by the real layout so the fixture cannot drift from the configuration: adding a
    page to ovweb.yaml automatically gets one here too. Pass `config` to also materialise the
    redirect rules' targets, which a tree has to have for `ovweb verify` to pass on it.
    """
    base = root / version
    (base / "docs" / "releases").mkdir(parents=True)
    for asset in layout.assets:
        if not asset.endswith(".json"):  # search.json is a file, written below
            (base / asset).mkdir()
    for page in layout.non_versioned_pages:
        (base / page).mkdir()
        # Every promoted page carries its own canonical URL and two links into versioned
        # sections, which is what the promotion rewrite has to fix: the relative one MkDocs
        # resolves a Markdown link to, and the root-absolute one raw HTML has to use.
        (base / page / "index.html").write_text(
            f'<link rel="canonical" href="https://openvidu.io/{version}/{page}/">'
            f'<a href="../docs/">Docs</a>'
            f'<a href="/meet/">Meet</a>',
            encoding="utf-8",
        )
        # ...and the Markdown export the llmstxt plugin writes beside it, where the same links
        # are already absolute — and therefore version-pinned by the build — except the
        # root-relative one, which is what the plugin leaves a raw-HTML anchor as.
        (base / page / "index.md").write_text(
            f"[Docs](https://openvidu.io/{version}/docs/index.md)\n"
            f"[Support](https://openvidu.io/{version}/support/index.md)\n"
            f"[Self-hosting](https://openvidu.io/{version}/docs/self-hosting/index.md)\n"
            f"[Meet](/meet/)\n",
            encoding="utf-8",
        )

    (base / "assets" / "logo.png").write_bytes(b"\x89PNG\x00binary")
    (base / "javascripts" / "app.js").write_text('fetch("/assets/x.json")', encoding="utf-8")
    (base / "stylesheets" / "extra.css").write_text("body{}", encoding="utf-8")

    (base / "docs" / "index.html").write_text(
        f'<link rel="canonical" href="https://openvidu.io/{version}/docs/">'
        f'<img src="/assets/logo.png">'
        f'<a href="../pricing/">Pricing</a>'
        f'<a href="..">Home</a>'
        f'<link rel="alternate" type="application/rss+xml" href="../feed_rss_created.xml">'
        f'<script>new URL("../..",location)</script>',
        encoding="utf-8",
    )
    # The export beside the page above. Its links are absolute where the HTML's are relative,
    # so the HTML patterns cannot reach them: a link into its own version stays pinned, a link
    # to a page served only from the root must lose the version. `releases` is a page this tree
    # really exports; `self-hosting` deliberately is not, so the repair step has something to fix.
    (base / "docs" / "index.md").write_text(
        f"[Releases](https://openvidu.io/{version}/docs/releases/index.md)\n"
        f"[Self-hosting](https://openvidu.io/{version}/docs/self-hosting/index.md)\n"
        f"[Pricing](https://openvidu.io/{version}/pricing/index.md)\n"
        f"[Home](https://openvidu.io/{version}/index.md)\n"
        "[PRO](/pricing/#openvidu-pro)\n",
        encoding="utf-8",
    )
    (base / "docs" / "releases" / "index.md").write_text("# Releases\n", encoding="utf-8")
    (base / "meet").mkdir()
    (base / "meet" / "index.html").write_text(
        f'<link rel="canonical" href="https://openvidu.io/{version}/meet/">', encoding="utf-8"
    )
    (base / "meet" / "index.md").write_text("# Meet\n", encoding="utf-8")
    (base / "docs" / "releases" / "index.html").write_text(
        releases_page(f"{version}.0 notes", version), encoding="utf-8"
    )
    (base / "index.html").write_text(
        f'<link rel="canonical" href="https://openvidu.io/{version}/"><a href="docs/">Docs</a>',
        encoding="utf-8",
    )
    (base / "index.md").write_text(
        f"# Home\n[Docs](https://openvidu.io/{version}/docs/index.md)\n"
        f"[Pricing](https://openvidu.io/{version}/pricing/index.md)\n",
        encoding="utf-8",
    )
    (base / "404.html").write_text(
        f'<a href="/{version}/pricing/">p</a><a href="/{version}/docs/">d</a>'
        f'<a href="/{version}">h</a>',
        encoding="utf-8",
    )
    # The blog additionally holds an author-pinned release-notes link, which must survive the
    # version strip applied to the rest of the page.
    (base / "blog" / "index.html").write_text(
        f'<link rel="canonical" href="https://openvidu.io/{version}/blog/">'
        f'<a href="https://openvidu.io/3.4/docs/releases/">3.4 notes</a>',
        encoding="utf-8",
    )
    # A Release post, whose links pin the version it announces on purpose, and the blog's listing
    # of that category, which is how the publish tells it from any other post.
    post = base / "blog" / "2026" / "09" / "30" / "release-390"
    post.mkdir(parents=True)
    (post / "index.html").write_text(
        f'<a href="https://openvidu.io/{version}/docs/">Docs</a>', encoding="utf-8"
    )
    (post / "index.md").write_text(
        f"[Docs](https://openvidu.io/{version}/docs/index.md)\n", encoding="utf-8"
    )
    (base / "blog" / "category" / "release").mkdir(parents=True)
    (base / "blog" / "category" / "release" / "index.html").write_text(
        '<a href="../../2026/09/30/release-390/">OpenVidu 3.9.0</a>', encoding="utf-8"
    )
    # Zensical's index: one file at the build root, its entries under `items`.
    (base / "search.json").write_text(
        json.dumps(
            {"items": [{"location": ""}, {"location": "docs/"}, {"location": "pricing/"}]},
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    # Both versioned sections and a page below the top of one, so the unversioned mirror has
    # something to nest, plus a root-served page it must leave alone.
    (base / "sitemap.xml").write_text(
        "<urlset>\n"
        f"    <url>\n         <loc>https://openvidu.io/{version}/</loc>\n    </url>\n"
        f"    <url>\n         <loc>https://openvidu.io/{version}/docs/</loc>\n    </url>\n"
        f"    <url>\n         <loc>https://openvidu.io/{version}/docs/releases/</loc>\n    </url>\n"
        f"    <url>\n         <loc>https://openvidu.io/{version}/meet/</loc>\n    </url>\n"
        f"    <url>\n         <loc>https://openvidu.io/{version}/pricing/</loc>\n    </url>\n"
        "</urlset>\n",
        encoding="utf-8",
    )

    if modern:
        # The plugin's index of the whole build: a section of root pages, and the versioned ones.
        (base / "llms.txt").write_text(
            "# OpenVidu\n\n> Summary.\n\n## Product and pricing\n\n"
            f"- [Home](https://openvidu.io/{version}/index.md): h\n"
            f"- [Pricing](https://openvidu.io/{version}/pricing/index.md): p\n\n"
            "## OpenVidu Platform\n\n"
            f"- [Docs](https://openvidu.io/{version}/docs/index.md): d\n"
            f"- [Releases](https://openvidu.io/{version}/docs/releases/index.md): r\n\n"
            "## OpenVidu Meet\n\n"
            f"- [Meet](https://openvidu.io/{version}/meet/index.md): m\n",
            encoding="utf-8",
        )
        for feed in (
            "feed_rss_created.xml",
            "feed_rss_updated.xml",
            "feed_json_created.json",
            "feed_json_updated.json",
        ):
            (base / feed).write_text(f"https://openvidu.io/{version}/blog/x/", encoding="utf-8")
        (base / "rss.xsl").write_text("<xsl/>", encoding="utf-8")

    if config is not None:
        build_redirect_targets(root, config, version)


@pytest.fixture
def report():
    return Reporter(verbosity=0, color=False)


@pytest.fixture
def latest_tree(tmp_path, layout, config):
    build_tree(tmp_path, layout, version=VERSION, config=config)
    (tmp_path / "versions.json").write_text(
        json.dumps([{"version": VERSION, "aliases": ["latest"]}]), encoding="utf-8"
    )
    return tmp_path


# -- publishing the newest version -------------------------------------------------------


def test_promotes_pages_and_files_to_the_root(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert (latest_tree / "pricing" / "index.html").is_file()
    assert (latest_tree / "blog" / "index.html").is_file()
    assert (latest_tree / "llms.txt").is_file()
    # No llms-full.txt: a single concatenation of every export reached 2.8 MB, which no model
    # can load, and duplicated content the exports already serve.
    assert not (latest_tree / "llms-full.txt").exists()
    # Moved, so gone from the version folder.
    assert not (latest_tree / VERSION / "pricing").exists()


def test_copies_assets_but_keeps_the_version_copy(latest_tree, config, report):
    """The version folder must keep its assets — that is what the pinning points at."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert (latest_tree / "assets" / "logo.png").is_file()
    assert (latest_tree / VERSION / "assets" / "logo.png").is_file()


def test_removes_a_stray_site_folder(latest_tree, config, report):
    (latest_tree / "site").mkdir()
    (latest_tree / "site" / "index.html").write_text("stale", encoding="utf8")
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)
    assert not (latest_tree / "site").exists()


def test_rewrites_the_versioned_pages(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    page = (latest_tree / VERSION / "docs" / "index.html").read_text()
    assert f'src="/{VERSION}/assets/logo.png"' in page
    assert 'href="/pricing/"' in page
    assert 'href="/"' in page
    assert 'new URL("/",location)' in page
    assert 'href="https://openvidu.io/latest/docs/"' in page
    # The feeds are promoted to the root, so a version-relative link would 404.
    assert 'href="/feed_rss_created.xml"' in page


def test_does_not_corrupt_a_binary_asset(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)
    assert (latest_tree / VERSION / "assets" / "logo.png").read_bytes() == b"\x89PNG\x00binary"


def test_installs_the_version_root_redirect_after_promotion(latest_tree, config, report):
    """The built home page is promoted to the root first; the redirect then takes its place."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    root_home = (latest_tree / "index.html").read_text()
    version_root = (latest_tree / VERSION / "index.html").read_text()

    assert "Generated by ovweb" not in root_home
    assert 'href="/latest/docs/"' in root_home
    assert "Generated by ovweb" in version_root
    assert '<meta http-equiv="refresh" content="0; url=docs/">' in version_root


def test_the_getting_started_redirect_is_gated_off_from_3_8(latest_tree, config, report):
    """From 3.8 the path holds a real page, so no stub may be installed over it."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert not (latest_tree / VERSION / "docs" / "getting-started").exists()


def test_installs_the_getting_started_redirect_in_the_gated_band(config):
    resolved = {item.rule_id: item for item in resolve_file_redirects(config, "3.5")}
    assert resolved["platform-getting-started"].to == "../"


def test_shields_an_author_pinned_link_in_the_blog(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    blog = (latest_tree / "blog" / "index.html").read_text()
    assert 'href="https://openvidu.io/3.4/docs/releases/"' in blog
    assert 'href="https://openvidu.io/blog/"' in blog


def test_points_a_raw_html_root_absolute_link_at_latest(latest_tree, config, report):
    """The form a blog excerpt has to use, which only the 404 page used to get right."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert '<a href="/latest/meet/">' in (latest_tree / "pricing" / "index.html").read_text()


def test_points_a_root_relative_export_target_at_latest(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    export = (latest_tree / "pricing" / "index.md").read_text()
    assert "[Meet](https://openvidu.io/latest/meet/)" in export


def test_rewrites_the_404_page(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    page = (latest_tree / "404.html").read_text()
    assert 'href="/pricing/"' in page
    assert 'href="/latest/docs/"' in page
    assert 'href="/"' in page
    assert VERSION not in page


def test_rewrites_llms_txt_three_ways(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    llms = (latest_tree / "llms.txt").read_text()
    assert "/latest/docs/" in llms
    assert "/pricing/" in llms
    assert f"/{VERSION}/" not in llms


def test_the_version_keeps_its_own_llms_txt_pruned_to_its_pages(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    own = (latest_tree / VERSION / "llms.txt").read_text()
    assert f"https://openvidu.io/{VERSION}/docs/index.md" in own
    assert f"https://openvidu.io/{VERSION}/meet/index.md" in own
    assert f"/{VERSION}/pricing/" not in own and "/latest/" not in own
    assert "## Product and pricing" not in own
    assert "are listed in https://openvidu.io/llms.txt" in own
    # The root keeps the full index.
    assert "/pricing/index.md" in (latest_tree / "llms.txt").read_text()


@pytest.fixture
def modern_past_tree(tmp_path, layout, config):
    """The newest version plus an older one whose branch already builds an llms.txt."""
    build_tree(tmp_path, layout, version=VERSION, config=config)
    build_tree(tmp_path, layout, version=PAST_VERSION, config=config)
    (tmp_path / "versions.json").write_text(
        json.dumps(
            [{"version": VERSION, "aliases": ["latest"]}, {"version": PAST_VERSION, "aliases": []}]
        ),
        encoding="utf-8",
    )
    (tmp_path / "latest").symlink_to(VERSION)
    return tmp_path


def test_a_past_version_keeps_its_own_llms_txt_and_leaves_the_root_alone(
    modern_past_tree, config, report
):
    postprocess(
        modern_past_tree, config=config, version=PAST_VERSION, update_latest=False, report=report
    )

    own = (modern_past_tree / PAST_VERSION / "llms.txt").read_text()
    assert f"https://openvidu.io/{PAST_VERSION}/docs/index.md" in own
    assert f"/{PAST_VERSION}/pricing/" not in own
    assert not (modern_past_tree / "llms.txt").exists()


def test_a_past_rebuild_pins_latest_urls_its_sources_print(modern_past_tree, config, report):
    """`/latest/` leads to the newest version, so an export of an older one must not name it,
    even where its source prints the URL as an example."""
    export = modern_past_tree / PAST_VERSION / "docs" / "example.md"
    export.write_text(
        "Add `index.md`, as in `https://openvidu.io/latest/docs/getting-started/index.md`.\n",
        encoding="utf-8",
    )

    postprocess(
        modern_past_tree, config=config, version=PAST_VERSION, update_latest=False, report=report
    )

    assert export.read_text() == (
        f"Add `index.md`, as in `https://openvidu.io/{PAST_VERSION}/docs/getting-started/index.md`.\n"
    )


def versioned_exports(tree: Path, version: str) -> dict[str, str]:
    return {
        path.relative_to(tree).as_posix(): path.read_text()
        for page in ("docs", "meet")
        for path in sorted((tree / version / page).rglob("*.md"))
    }


def test_a_past_publish_pins_its_exports_and_leaves_the_newest_alone(
    modern_past_tree, config, report
):
    newest = versioned_exports(modern_past_tree, VERSION)
    postprocess(
        modern_past_tree, config=config, version=PAST_VERSION, update_latest=False, report=report
    )

    export = (modern_past_tree / PAST_VERSION / "docs" / "index.md").read_text()
    assert f"https://openvidu.io/{PAST_VERSION}/docs/releases/index.md" in export
    assert "/latest/" not in export
    assert versioned_exports(modern_past_tree, VERSION) == newest


def test_a_past_publish_of_the_version_latest_points_at_links_through_latest(
    modern_past_tree, config, report
):
    """`past` rebuilds from the version branch and leaves the alias where it is, which may be on
    the version being rebuilt."""
    postprocess(
        modern_past_tree, config=config, version=VERSION, update_latest=False, report=report
    )

    export = (modern_past_tree / VERSION / "docs" / "index.md").read_text()
    assert "https://openvidu.io/latest/docs/releases/index.md" in export


def test_moving_latest_pins_the_previous_versions_exports_again(tmp_path, layout, config, report):
    """A `new` publish takes the alias from a version whose exports link to /latest/, which now
    leads to the new one. They end exactly as a `past` publish of their own version leaves them."""
    build_tree(tmp_path, layout, version=PAST_VERSION, config=config)
    (tmp_path / "versions.json").write_text(
        json.dumps([{"version": PAST_VERSION, "aliases": ["latest"]}]), encoding="utf-8"
    )
    postprocess(tmp_path, config=config, version=PAST_VERSION, update_latest=True, report=report)
    assert "/latest/docs/" in (tmp_path / PAST_VERSION / "docs" / "index.md").read_text()

    build_tree(tmp_path, layout, version=VERSION, config=config)
    (tmp_path / "versions.json").write_text(
        json.dumps(
            [{"version": VERSION, "aliases": ["latest"]}, {"version": PAST_VERSION, "aliases": []}]
        ),
        encoding="utf-8",
    )
    (tmp_path / "latest").symlink_to(VERSION)
    postprocess(tmp_path, config=config, version=VERSION, update_latest=True, report=report)

    reference = tmp_path / "reference"
    build_tree(reference, layout, version=VERSION, config=config)
    build_tree(reference, layout, version=PAST_VERSION, config=config)
    (reference / "versions.json").write_text((tmp_path / "versions.json").read_text())
    postprocess(reference, config=config, version=VERSION, update_latest=True, report=report)
    (reference / "latest").symlink_to(VERSION)
    postprocess(reference, config=config, version=PAST_VERSION, update_latest=False, report=report)

    assert versioned_exports(tmp_path, PAST_VERSION) == versioned_exports(reference, PAST_VERSION)
    assert "/latest/docs/" in (tmp_path / VERSION / "docs" / "index.md").read_text()


def test_rewrites_the_home_page_markdown_export(latest_tree, config, report):
    """`index.md` is a root file, so the walk over the promoted page folders misses it."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    home = (latest_tree / "index.md").read_text()
    assert "https://openvidu.io/latest/docs/index.md" in home
    assert "https://openvidu.io/pricing/index.md" in home
    assert f"/{VERSION}/" not in home


def test_rewrites_the_exports_of_promoted_pages(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    export = (latest_tree / "pricing" / "index.md").read_text()
    assert "https://openvidu.io/latest/docs/index.md" in export
    assert "https://openvidu.io/support/index.md" in export
    assert f"/{VERSION}/" not in export


def test_a_release_posts_export_keeps_the_version_it_announces(latest_tree, config, report):
    """Its HTML keeps the author's pins, and in Markdown they are the plugin's bytes too, so the
    post is known by the blog's Release listing; any other post points at /latest/."""
    other = latest_tree / VERSION / "blog" / "2026" / "09" / "29" / "howto"
    other.mkdir(parents=True)
    (other / "index.md").write_text(
        f"[Docs](https://openvidu.io/{VERSION}/docs/index.md)\n", encoding="utf-8"
    )
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    release = (latest_tree / "blog" / "2026" / "09" / "30" / "release-390" / "index.md").read_text()
    assert release == f"[Docs](https://openvidu.io/{VERSION}/docs/index.md)\n"
    howto = (latest_tree / "blog" / "2026" / "09" / "29" / "howto" / "index.md").read_text()
    assert howto == "[Docs](https://openvidu.io/latest/docs/index.md)\n"


def test_the_newest_versions_export_links_through_latest_but_not_to_root_pages(
    latest_tree, config, report
):
    """One file answers at /3.9/ and /latest/, and the root llms.txt hands assistants the
    /latest/ URL, so its links into the version follow the alias. A root-served page has no
    versioned URL at all."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    export = (latest_tree / VERSION / "docs" / "index.md").read_text()
    assert "https://openvidu.io/latest/docs/releases/index.md" in export
    assert f"/{VERSION}/" not in export
    assert "https://openvidu.io/pricing/index.md" in export
    assert "https://openvidu.io/index.md" in export
    # Root-relative targets are made absolute in every export, not just the llms files.
    assert "[PRO](https://openvidu.io/pricing/#openvidu-pro)" in export


def test_the_releases_exports_keep_their_pins(latest_tree, config, report):
    """Release notes link to the version they describe on purpose, in the HTML and the export."""
    notes = f"[{VERSION}.0 guide](https://openvidu.io/{VERSION}/docs/index.md)\n"
    (latest_tree / VERSION / "docs" / "releases" / "index.md").write_text(notes, encoding="utf-8")
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert (latest_tree / VERSION / "docs" / "releases" / "index.md").read_text() == notes


def test_repairs_links_to_exports_that_do_not_exist(latest_tree, config, report):
    """The plugin appends `index.md` to every directory link without checking it exists, so a page
    outside its `sections` list is advertised at a URL that 404s. Not all of them can be fixed by
    listing more pages — vendored HTML and JavaScript shells can never have an export — so the
    link is repaired against the tree instead."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    export = (latest_tree / VERSION / "docs" / "index.md").read_text()
    # This tree exports no docs/self-hosting page, so the link goes to the page itself.
    assert "https://openvidu.io/latest/docs/self-hosting/)" in export
    assert "self-hosting/index.md" not in export
    # ...while an export that does exist is left alone.
    assert "https://openvidu.io/latest/docs/releases/index.md" in export


def test_repair_reaches_the_promoted_exports_too(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    export = (latest_tree / "pricing" / "index.md").read_text()
    # Points into the docs, so it went to /latest/ first and was then repaired there.
    assert "https://openvidu.io/latest/docs/self-hosting/)" in export
    assert "self-hosting/index.md" not in export
    # A sibling root page's export does exist in this tree, so it keeps its .md link.
    assert "https://openvidu.io/support/index.md" in export


def test_promotes_the_root_sitemap(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    root = (latest_tree / "sitemap.xml").read_text()
    assert "https://openvidu.io/latest/docs/" in root
    assert "https://openvidu.io/pricing/" in root
    assert f"/{VERSION}/" not in root


def test_prunes_the_per_version_sitemap(latest_tree, config, report):
    """It stays, because the version selector fetches it to keep a reader on the same page across
    a version switch — but the pages that moved to the root have to go."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    sitemap = (latest_tree / VERSION / "sitemap.xml").read_text()
    assert f"<loc>https://openvidu.io/{VERSION}/</loc>" in sitemap
    assert f"/{VERSION}/docs/" in sitemap
    assert "/pricing/" not in sitemap
    # The .gz is regenerated from the pruned content, not left stale.
    gz = (latest_tree / VERSION / "sitemap.xml.gz").read_bytes()
    assert gzip.decompress(gz).decode() == sitemap


def test_lists_the_version_stubs_in_the_per_version_sitemap(latest_tree, config, report):
    """The version selector resolves a moved page only if its stub is an entry in this file."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    sitemap = (latest_tree / VERSION / "sitemap.xml").read_text()
    # The version root is a generated redirect after promotion, so it is listed as a stub.
    assert "<!-- ovweb:stub -->" in sitemap
    assert f"<loc>https://openvidu.io/{VERSION}/</loc>" in sitemap
    # Every marked entry names a generated redirect on disk.
    for urlpath in re.findall(
        r"<!-- ovweb:stub -->\s*<loc>https://openvidu.io/([^<]+)</loc>", sitemap
    ):
        served = latest_tree / (urlpath + "index.html" if urlpath.endswith("/") else urlpath)
        assert is_generated_redirect(served), urlpath
    # The crawler-facing root sitemap gained none of them.
    assert "ovweb:stub" not in (latest_tree / "sitemap.xml").read_text()


def test_gzips_the_root_sitemap_from_its_final_content(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    path = latest_tree / "sitemap.xml"
    assert gzip.decompress(path.with_suffix(".xml.gz").read_bytes()) == path.read_bytes()


def test_root_search_index_points_at_latest_but_the_version_keeps_its_version(
    latest_tree, config, report
):
    """A versioned page loads the index beside it, so in-version search must stay in the version;
    the root copy is served on the evergreen root pages and should not pin one."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    root = json.loads((latest_tree / "search.json").read_text())
    version = json.loads((latest_tree / VERSION / "search.json").read_text())

    # Zensical's index: locations relative to the folder the index is served from.
    assert [entry["location"] for entry in root["items"]] == ["", "latest/docs/", "pricing/"]
    assert [entry["location"] for entry in version["items"]] == ["../", "docs/", "../pricing/"]


# -- re-publishing an older version ------------------------------------------------------


@pytest.fixture
def mixed_tree(tmp_path, layout, config):
    """The newest version plus an older one built by an older configuration."""
    build_tree(tmp_path, layout, version=VERSION, config=config)
    build_tree(tmp_path, layout, version=OLD_VERSION, modern=False, config=config)
    (tmp_path / "versions.json").write_text(
        json.dumps(
            [{"version": VERSION, "aliases": ["latest"]}, {"version": OLD_VERSION, "aliases": []}]
        ),
        encoding="utf-8",
    )
    (tmp_path / "latest").symlink_to(VERSION)
    return tmp_path


# -- the unversioned mirror --------------------------------------------------------------


def mirror_stub(target: str) -> str:
    """A stub shaped like one this step wrote on an earlier publish."""
    return (
        '<!-- Generated by ovweb from the "unversioned-pages" rule -->'
        f'<meta http-equiv="refresh" content="0; url={target}">'
    )


def test_mirrors_every_advertised_page_at_its_unversioned_url(latest_tree, config, report):
    """The point of the step: /docs/releases/ answers instead of dead-ending on the 404 page."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    page = (latest_tree / "docs" / "releases" / "index.html").read_text()
    assert 'content="0; url=/latest/docs/releases/"' in page
    assert '<link rel="canonical" href="https://openvidu.io/latest/docs/releases/">' in page
    assert 'content="noindex, follow"' in page
    assert "unversioned-pages" in page
    # Both sections, and the section roots themselves — the two URLs a human types.
    assert (latest_tree / "docs" / "index.html").is_file()
    assert (latest_tree / "meet" / "index.html").is_file()


def test_the_mirror_collapses_a_versioned_stub_to_its_destination(latest_tree, config, report):
    """/docs/…/force-443-tls/ answers with one hop, not through the versioned stub."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    stub = "docs/self-hosting/how-to-guides/force-443-tls/index.html"
    page = (latest_tree / stub).read_text()
    assert 'content="0; url=/latest/docs/self-hosting/how-to-guides/force-single-port/"' in page


def test_the_mirror_leaves_the_root_served_pages_out(latest_tree, config, report):
    """`/pricing/` is served from the root already, so a stub there would shadow the real page."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert "Generated by ovweb" not in (latest_tree / "pricing" / "index.html").read_text()


def test_the_mirror_is_rebuilt_rather_than_reconciled(latest_tree, config, report):
    """A page that has since been renamed must not leave a stub redirecting into a 404."""
    (latest_tree / "docs" / "gone").mkdir(parents=True)
    (latest_tree / "docs" / "gone" / "index.html").write_text(
        mirror_stub("/latest/docs/gone/"), encoding="utf-8"
    )

    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert not (latest_tree / "docs" / "gone").exists()
    assert (latest_tree / "docs" / "releases" / "index.html").is_file()


def test_refuses_to_delete_content_it_did_not_write(latest_tree, config, report):
    """The step wipes /docs/ outright, so it first proves that everything there is its own."""
    (latest_tree / "docs").mkdir()
    (latest_tree / "docs" / "index.html").write_text("a real page", encoding="utf-8")

    with pytest.raises(RedirectError, match="not generated by ovweb"):
        postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)


def test_an_empty_mirror_is_a_failure_not_a_silent_skip(latest_tree, config, report):
    """Sections that scan empty mean the layout and the build disagree. Reinstating the 404s
    quietly is the one outcome worse than stopping."""
    from dataclasses import replace

    renamed = replace(config, layout=replace(config.layout, versioned_pages=("nonexistent",)))
    with pytest.raises(RedirectError, match="mirror would be empty"):
        postprocess(latest_tree, config=renamed, version=VERSION, update_latest=True, report=report)


def test_past_version_leaves_the_mirror_alone(mixed_tree, config, report):
    """The stubs point at `/latest/`, so a publish that does not move `latest` has no say in
    them."""
    stub = mirror_stub("/latest/docs/")
    (mixed_tree / "docs").mkdir()
    (mixed_tree / "docs" / "index.html").write_text(stub, encoding="utf-8")

    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)

    assert (mixed_tree / "docs" / "index.html").read_text() == stub


def test_past_version_leaves_the_root_alone(mixed_tree, config, report):
    (mixed_tree / "pricing").mkdir()
    (mixed_tree / "pricing" / "index.html").write_text("root pricing", encoding="utf-8")

    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)

    assert (mixed_tree / "pricing" / "index.html").read_text() == "root pricing"
    assert not (mixed_tree / "sitemap.xml").exists()


def test_past_version_strips_its_root_served_pages(mixed_tree, config, report):
    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)

    assert not (mixed_tree / OLD_VERSION / "pricing").exists()
    assert not (mixed_tree / OLD_VERSION / "index.md").exists()


def test_past_version_tolerates_files_it_never_built(mixed_tree, config, report):
    """An old branch's mkdocs.yml had no llms.txt or RSS plugins, so those files never existed."""
    assert not (mixed_tree / OLD_VERSION / "llms.txt").exists()
    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)
    assert not (mixed_tree / OLD_VERSION / "llms.txt").exists()


def test_past_version_gets_the_old_band_redirect(mixed_tree, config, report):
    """3.0–3.3 had no /docs/ landing page, so the version root goes to getting started."""
    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)

    root = (mixed_tree / OLD_VERSION / "index.html").read_text()
    assert '<meta http-equiv="refresh" content="0; url=docs/getting-started/">' in root

    docs_index = mixed_tree / OLD_VERSION / "docs" / "index.html"
    assert '<meta http-equiv="refresh" content="0; url=getting-started/">' in docs_index.read_text()
    # And it lands somewhere: the fixture materialises every rule's target, because a redirect
    # into a 404 is worse than the 404 it replaced and `ovweb verify` now rejects one.
    assert (mixed_tree / OLD_VERSION / "docs" / "getting-started" / "index.html").is_file()


def test_past_version_pulls_the_newest_release_notes_in(mixed_tree, config, report):
    """Rebuilding an old version must not regress its notes to what it shipped with."""
    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)

    page = (mixed_tree / OLD_VERSION / "docs" / "releases" / "index.html").read_text()
    assert f"{VERSION}.0 notes" in page
    assert f"{OLD_VERSION}.0 notes" not in page
    # ...while its chrome keeps pointing inside its own version, which is what keeps a visitor
    # who opens /3.2/docs/releases/ browsing the 3.2 documentation.
    assert f'<a class="chrome" href="/{OLD_VERSION}/assets/logo.png">{OLD_VERSION}</a>' in page


def test_latest_version_pushes_its_release_notes_out(mixed_tree, config, report):
    postprocess(mixed_tree, config=config, version=VERSION, update_latest=True, report=report)

    page = (mixed_tree / OLD_VERSION / "docs" / "releases" / "index.html").read_text()
    assert f"{VERSION}.0 notes" in page
    assert f'<a class="chrome" href="/{OLD_VERSION}/assets/logo.png">{OLD_VERSION}</a>' in page


def releases_exports(tree: Path, notes: str) -> tuple[Path, Path]:
    """The two versions' docs releases exports, the newest one holding `notes`."""
    newest = tree / VERSION / "docs" / "releases" / "index.md"
    newest.write_text(notes, encoding="utf-8")
    return newest, tree / OLD_VERSION / "docs" / "releases" / "index.md"


NOTES_EXPORT = (
    f"# Releases\n\n## {VERSION}.0\n\n[Guide](https://openvidu.io/{VERSION}/docs/index.md)\n\n"
    "## 3.2.0\n\n[Guide](https://openvidu.io/3.2/docs/index.md) · [3.2.0](#320)\n"
)


def test_latest_version_pushes_its_release_notes_export_out(mixed_tree, config, report):
    """The docs MCP server indexes every version's export, so it carries the same notes as the
    HTML beside it."""
    _, old = releases_exports(mixed_tree, NOTES_EXPORT)
    postprocess(mixed_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert old.read_text() == NOTES_EXPORT


def test_past_version_pulls_the_newest_release_notes_export_in(mixed_tree, config, report):
    _, old = releases_exports(mixed_tree, NOTES_EXPORT)
    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)

    assert old.read_text() == NOTES_EXPORT


def test_a_version_without_a_releases_export_gets_none(mixed_tree, config, report):
    """The versions before 3.4 build no exports at all."""
    _, old = releases_exports(mixed_tree, NOTES_EXPORT)
    old.unlink()
    postprocess(mixed_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert not old.exists()


def test_a_relocatable_link_in_the_newest_releases_export_fails_the_publish(
    mixed_tree, config, report
):
    releases_exports(mixed_tree, "## 3.9.0\n\n[Guide](../getting-started/)\n")

    with pytest.raises(SourceRegionError, match="relative to the version folder"):
        postprocess(mixed_tree, config=config, version=VERSION, update_latest=True, report=report)


def test_prunes_only_the_published_version_sitemap(mixed_tree, config, report):
    """A publish's blast radius stays its own folder: another version's sitemap is left as its
    own last publish produced it."""
    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)

    assert "/pricing/" not in (mixed_tree / OLD_VERSION / "sitemap.xml").read_text()
    assert f"/{VERSION}/pricing/" in (mixed_tree / VERSION / "sitemap.xml").read_text()


def test_only_the_published_version_gets_its_links_rewritten(mixed_tree, config, report):
    """Post-processing touches the version being published and nothing else.

    Publishing 3.9 rewrites 3.9's canonical to /latest/, and reaches into 3.2 only to splice
    the release notes — 3.2's own canonical, assets and navigation are whatever its last
    publish produced. That is what makes a publish's blast radius predictable, and it is why
    an older version has to be re-published for a rewrite change to reach it.
    """
    postprocess(mixed_tree, config=config, version=VERSION, update_latest=True, report=report)

    published = (mixed_tree / VERSION / "docs" / "releases" / "index.html").read_text()
    untouched = (mixed_tree / OLD_VERSION / "docs" / "releases" / "index.html").read_text()

    assert 'rel="canonical" href="https://openvidu.io/latest/docs/releases/"' in published
    assert f'rel="canonical" href="https://openvidu.io/{OLD_VERSION}/docs/releases/"' in untouched
    # ...but the notes themselves did travel.
    assert f"{VERSION}.0 notes" in untouched


# -- the legacy patch-version folders ------------------------------------------------------


def test_publishing_a_minor_rebuilds_its_alias_folders(mixed_tree, config, report):
    """The real config aliases 3.2.0 to 3.2, so a past publish of 3.2 materialises it."""
    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)

    # The minor's own version root is a stub into the docs, so the alias collapses through it.
    root = (mixed_tree / "3.2.0" / "index.html").read_text()
    assert 'content="0; url=/3.2/docs/getting-started/"' in root

    page = (mixed_tree / "3.2.0" / "docs" / "releases" / "index.html").read_text()
    assert 'content="0; url=/3.2/docs/releases/"' in page
    assert '<link rel="canonical" href="https://openvidu.io/3.2/docs/releases/">' in page


def test_a_publish_leaves_other_minors_alias_folders_alone(mixed_tree, config, report):
    postprocess(mixed_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert not (mixed_tree / "3.2.0").exists()


def test_a_stale_alias_folder_is_rebuilt_not_patched(mixed_tree, config, report):
    (mixed_tree / "3.2.0" / "docs" / "gone").mkdir(parents=True)
    (mixed_tree / "3.2.0" / "docs" / "gone" / "index.html").write_text(
        mirror_stub("/3.2/docs/gone/"), encoding="utf-8"
    )

    postprocess(mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report)

    assert not (mixed_tree / "3.2.0" / "docs" / "gone").exists()
    assert (mixed_tree / "3.2.0" / "docs" / "releases" / "index.html").is_file()


def test_an_alias_folder_holding_content_stops_the_publish(mixed_tree, config, report):
    (mixed_tree / "3.2.0").mkdir()
    (mixed_tree / "3.2.0" / "index.html").write_text("a real page", encoding="utf-8")

    with pytest.raises(RedirectError, match="not generated by ovweb"):
        postprocess(
            mixed_tree, config=config, version=OLD_VERSION, update_latest=False, report=report
        )


# -- the plan matches the work -----------------------------------------------------------


@pytest.mark.parametrize("update_latest", [True, False])
def test_the_planned_steps_are_the_steps_that_run(mixed_tree, config, update_latest):
    """`--dry-run` prints the plan, so a step the pipeline runs and the plan omits is a lie.

    Compared in order, since the order is behaviour. `commit` is excluded because the pipeline
    commits from `pipeline/publish.py`, outside the post-processing.
    """
    recorder = RecordingReporter()
    version = VERSION if update_latest else OLD_VERSION

    postprocess(
        mixed_tree, config=config, version=version, update_latest=update_latest, report=recorder
    )

    planned = [
        step.name
        for step in build_plan(config, version=version, update_latest=update_latest).steps
        if step.name != "commit"
    ]
    assert recorder.steps == planned


# -- guards ------------------------------------------------------------------------------


def test_refuses_to_run_twice(latest_tree, config, report):
    """A second pass would strip the version out of author-pinned links and fail on the
    already-moved directories."""
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    with pytest.raises(PostprocessError, match="already a generated redirect"):
        postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)


def test_force_overrides_the_guard(latest_tree, config, report):
    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)
    postprocess(
        latest_tree,
        config=config,
        version=VERSION,
        update_latest=False,
        report=report,
        force=True,
    )


def test_refuses_a_tree_without_the_version(tmp_path, config, report):
    with pytest.raises(PostprocessError, match="does not exist"):
        postprocess(tmp_path, config=config, version="9.9", update_latest=True, report=report)


def test_a_layout_naming_an_unbuilt_page_fails_with_the_config_key(latest_tree, config, report):
    """The likely cause is a typo in ovweb.yaml, so the message names the key, not the syscall."""
    from dataclasses import replace

    broken = replace(
        config,
        layout=replace(
            config.layout,
            non_versioned_pages=(*config.layout.non_versioned_pages, "no-such-page"),
        ),
    )
    with pytest.raises(PostprocessError, match=r"layout\.non_versioned_pages"):
        postprocess(latest_tree, config=broken, version=VERSION, update_latest=True, report=report)


# -- shared media -------------------------------------------------------------------------


def _add_media(tree: Path, version: str, files: dict[str, bytes]) -> None:
    for name, data in files.items():
        path = tree / version / "media" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def test_merges_the_shared_media_into_the_root(latest_tree, config, report):
    """The page references `/media/…` as written: the file has to be at the root, and only there."""
    _add_media(latest_tree, VERSION, {"meet/demo.mp4": b"demo"})

    postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert (latest_tree / "media" / "meet" / "demo.mp4").read_bytes() == b"demo"
    assert not (latest_tree / VERSION / "media").exists()


def test_a_past_publish_merges_its_media_too_and_keeps_the_rest(modern_past_tree, config, report):
    """Merging only adds: a file another version published stays, whatever this build ships."""
    _add_media(modern_past_tree, VERSION, {"a.mp4": b"a"})
    postprocess(modern_past_tree, config=config, version=VERSION, update_latest=True, report=report)
    _add_media(modern_past_tree, PAST_VERSION, {"b.mp4": b"b"})

    postprocess(
        modern_past_tree, config=config, version=PAST_VERSION, update_latest=False, report=report
    )

    assert (modern_past_tree / "media" / "a.mp4").read_bytes() == b"a"
    assert (modern_past_tree / "media" / "b.mp4").read_bytes() == b"b"
    assert not (modern_past_tree / PAST_VERSION / "media").exists()


def test_an_identical_file_is_left_as_published(latest_tree, config, report):
    (latest_tree / "media").mkdir()
    (latest_tree / "media" / "a.mp4").write_bytes(b"same")
    _add_media(latest_tree, VERSION, {"a.mp4": b"same"})

    result = postprocess(
        latest_tree, config=config, version=VERSION, update_latest=True, report=report
    )

    assert result.counts["merge-shared-media"] == 0
    assert (latest_tree / "media" / "a.mp4").read_bytes() == b"same"


def test_a_changed_file_fails_the_publish_and_moves_nothing(latest_tree, config, report):
    """Every version from 3.10 on shares the file, so changing it would change them all."""
    (latest_tree / "media").mkdir()
    (latest_tree / "media" / "a.mp4").write_bytes(b"published")
    _add_media(latest_tree, VERSION, {"a.mp4": b"re-encoded", "new.mp4": b"new"})

    with pytest.raises(PostprocessError, match=r"media/a\.mp4"):
        postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)

    assert (latest_tree / "media" / "a.mp4").read_bytes() == b"published"
    assert not (latest_tree / "media" / "new.mp4").exists()


def test_the_legacy_folder_is_reserved(latest_tree, config, report):
    _add_media(latest_tree, VERSION, {"legacy/x.mp4": b"x"})

    with pytest.raises(PostprocessError, match="reserved"):
        postprocess(latest_tree, config=config, version=VERSION, update_latest=True, report=report)


def test_a_version_without_shared_media_is_left_alone(latest_tree, config, report):
    """Versions before 3.10 build no media/ folder."""
    result = postprocess(
        latest_tree, config=config, version=VERSION, update_latest=True, report=report
    )

    assert result.counts["merge-shared-media"] == 0
    assert not (latest_tree / "media").exists()


# -- fold-legacy-media (a `past` publish of a pre-3.10 version) ---------------------------

DEMO = b"the demo video"
DEMO_STORE = "media/legacy/" + hashlib.sha256(DEMO).hexdigest()[:16] + "/demo.mp4"


def _add_legacy_video(tree: Path, version: str) -> None:
    """A video and the page showing it, as a pre-3.10 branch builds them (raw HTML, unpinned)."""
    video = tree / version / "assets" / "videos" / "demo.mp4"
    video.parent.mkdir(parents=True, exist_ok=True)
    video.write_bytes(DEMO)
    page = tree / version / "docs" / "demo" / "index.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text('<video src="/assets/videos/demo.mp4#only-dark"></video>', encoding="utf-8")


def _video_src(tree: Path, version: str) -> str:
    html = (tree / version / "docs" / "demo" / "index.html").read_text(encoding="utf-8")
    return re.search(r'src="([^"#]+)', html).group(1)


@pytest.fixture
def legacy_tree(modern_past_tree):
    """3.9 (latest) and 3.7, plus a 3.6 published earlier: all three ship the same video."""
    _add_legacy_video(modern_past_tree, "3.6")
    (modern_past_tree / "3.6" / "docs" / "demo" / "index.html").write_text(
        '<video src="/3.6/assets/videos/demo.mp4"></video>', encoding="utf-8"
    )
    _add_legacy_video(modern_past_tree, PAST_VERSION)
    return modern_past_tree


def _publish_past(tree: Path, config, report, version: str = PAST_VERSION):
    return postprocess(tree, config=config, version=version, update_latest=False, report=report)


def test_a_past_publish_folds_the_pre_3_10_videos_into_the_legacy_store(
    legacy_tree, config, report
):
    result = _publish_past(legacy_tree, config, report)

    assert (legacy_tree / DEMO_STORE).read_bytes() == DEMO
    assert result.counts["fold-legacy-media"] == 2
    for version in ("3.6", PAST_VERSION):
        assert not (legacy_tree / version / "assets" / "videos" / "demo.mp4").exists()
        src = _video_src(legacy_tree, version)
        assert src == "/" + DEMO_STORE
        assert (legacy_tree / src.lstrip("/")).is_file()


def test_a_second_past_publish_folds_back_into_the_same_entry(legacy_tree, layout, config, report):
    """The rebuild ships its own copy again; the fold puts it back and nothing else changes."""
    _publish_past(legacy_tree, config, report)
    store = sorted(p.relative_to(legacy_tree) for p in (legacy_tree / "media").rglob("*"))
    other = (legacy_tree / "3.6" / "docs" / "demo" / "index.html").read_text(encoding="utf-8")

    fsops.remove(legacy_tree / PAST_VERSION)
    build_tree(legacy_tree, layout, version=PAST_VERSION, config=config)
    _add_legacy_video(legacy_tree, PAST_VERSION)
    result = _publish_past(legacy_tree, config, report)

    assert result.counts["fold-legacy-media"] == 1
    assert sorted(p.relative_to(legacy_tree) for p in (legacy_tree / "media").rglob("*")) == store
    assert (legacy_tree / "3.6" / "docs" / "demo" / "index.html").read_text(
        encoding="utf-8"
    ) == other
    assert _video_src(legacy_tree, PAST_VERSION) == "/" + DEMO_STORE
    assert unfolded_copies(legacy_tree, layout=layout, below="3.10") == {}


def test_a_latest_publish_folds_nothing(tmp_path, layout, config, report):
    build_tree(tmp_path, layout, version=VERSION, config=config)
    for version in ("3.5", "3.6"):
        _add_legacy_video(tmp_path, version)

    result = postprocess(
        tmp_path, config=config, version=VERSION, update_latest=True, report=report
    )

    assert "fold-legacy-media" not in result.counts
    assert not (tmp_path / "media" / "legacy").exists()
    assert (tmp_path / "3.5" / "assets" / "videos" / "demo.mp4").is_file()


def test_a_past_publish_from_3_10_on_folds_nothing(tmp_path, layout, config, report):
    build_tree(tmp_path, layout, version="3.11", config=config)
    build_tree(tmp_path, layout, version="3.10", config=config)
    (tmp_path / "latest").symlink_to("3.11")
    for version in ("3.5", "3.6"):
        _add_legacy_video(tmp_path, version)

    result = _publish_past(tmp_path, config, report, version="3.10")

    assert result.counts["fold-legacy-media"] == 0
    assert not (tmp_path / "media" / "legacy").exists()
    assert (tmp_path / "3.5" / "assets" / "videos" / "demo.mp4").is_file()
