"""Turn mike's raw output for one version into the published site layout.

Takes the tree to work on as an argument and never touches git — the commit belongs to
:mod:`.publish` — which makes `ovweb postprocess --tree <copy>` a deterministic unit.

The steps fall into three groups, and the order matters:

1. Clean the version folder and rewrite everything that stays inside it.
2. Either build the site root from this version (when it becomes `latest`) or strip the
   root-served content out of the version folder (when it does not).
3. Write the redirects, including the mirror that answers the versioned pages' unversioned
   URLs; prune what is not published; pin the other versions' exports; sync the release notes;
   merge the version's shared media folder into the root's.

Group 2 has to precede the redirects, because promoting moves the version's `index.html` out to
the root and the generated redirect then takes its place.

Every page is published twice — as HTML and as the Markdown export the llmstxt plugin writes
beside it — so the two rewriting steps dispatch on the file's suffix. See
:mod:`ovweb.rewrite.markdown`.
"""

from __future__ import annotations

import filecmp
import os
from dataclasses import dataclass, field
from pathlib import Path

from .. import fsops
from ..config import SiteConfig
from ..discovery import latest_in_tree, release_post_exports, versions_in_tree
from ..expand import (
    alias_redirects,
    mirror_redirects,
    mirror_rule,
    scan_tree,
    version_redirects,
    wipe_owned,
)
from ..legacy_media import LEGACY, SHARED_MEDIA_SINCE, LegacyMediaError, dedupe_legacy_media
from ..redirects import is_generated_redirect, render_redirect
from ..releases import DestinationRegionError, check_releases_export, splice_releases
from ..report import Reporter
from ..rewrite import (
    promote_root_sitemap,
    promote_search_index,
    promote_search_index_relative,
    prune_version_sitemap,
    repair_export_links,
    rewrite_404,
    rewrite_feed,
    rewrite_non_versioned_file,
    rewrite_promoted_markdown,
    rewrite_search_index,
    rewrite_search_index_relative,
    rewrite_versioned_file,
    rewrite_versioned_markdown,
    sync_version_sitemap,
)
from ..rewrite.markdown import (
    RELEASES_EXPORT,
    is_releases_export,
    pin_versioned_markdown,
    point_versioned_markdown_at_latest,
    prune_version_llms,
)
from ..rewrite.markdown import SUFFIX as MARKDOWN
from ..versions import parse

#: Reserved inside the shared media folder for `ovweb dedupe-legacy-media`, which stores the
#: pre-3.10 versions' duplicate videos there; a build shipping a folder of that name collides.
LEGACY_MEDIA = LEGACY

SITEMAP = "sitemap.xml"
#: Where the search index is: Zensical writes `search.json` at the build root, MkDocs (the past
#: `X.Y` branches) `search/search_index.json`. Same `"location":` format in both, but the themes
#: resolve it differently (see :mod:`ovweb.rewrite.search_index`).
SEARCH_INDEXES = ("search.json", "search/search_index.json")


def search_index_of(root: Path) -> Path:
    """The search index under `root`, whichever builder wrote it (the Zensical one by default)."""
    for name in SEARCH_INDEXES:
        if (root / name).is_file():
            return root / name
    return root / SEARCH_INDEXES[0]


#: The index of the Markdown exports. Every version folder keeps its own, pruned to the pages
#: served under it; the root's is the newest version's full index, rewritten like a promoted page.
LLMS_TXT = "llms.txt"


class PostprocessError(Exception):
    """The tree cannot be post-processed."""


@dataclass
class PostprocessResult:
    version: str
    update_latest: bool
    counts: dict[str, int] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    redirects_written: list[str] = field(default_factory=list)


def postprocess(
    tree: Path,
    *,
    config: SiteConfig,
    version: str,
    update_latest: bool,
    report: Reporter,
    force: bool = False,
) -> PostprocessResult:
    """Turn mike's raw output for `version` into the published site layout."""
    layout = config.layout
    version_dir = tree / version
    if not version_dir.is_dir():
        raise PostprocessError(
            f"{version_dir} does not exist. mike should have created it — has the deploy run?"
        )

    result = PostprocessResult(version=version, update_latest=update_latest)

    _guard(version_dir, force=force)

    # 1. Drop what must never be published.
    # `site/` only exists when the tree came from a checkout rather than a fresh worktree.
    report.step("remove-stray-site", "Remove a stray site/ folder from checkout builds")
    removed = fsops.remove(tree / "site", required=False)
    report.result("remove-stray-site", removed=int(removed))

    # 2. Versioned pages: pin assets, absolutise root links, consolidate SEO URLs.
    report.step("rewrite-versioned", "Rewrite links in versioned pages")

    # On a latest publish `latest` is this version, whether or not mike has materialised the
    # symlink yet; otherwise the tree decides.
    holds_alias = update_latest or latest_in_tree(tree) == version

    def versioned(path: Path, text: str) -> str:
        if path.suffix != MARKDOWN:
            return rewrite_versioned_file(text, version=version, layout=layout)
        text = rewrite_versioned_markdown(text, version=version, layout=layout)
        if is_releases_export(path, version_dir=version_dir, layout=layout):
            return text
        if holds_alias:
            return point_versioned_markdown_at_latest(text, version=version, layout=layout)
        # A version without the alias must not send a reader to /latest/, which leads to another
        # version. A `latest` publish pins the superseded version's exports
        # (`_pin_superseded_exports`); a later `past` rebuild of that version must do the same, or
        # a literal `/latest/` URL its sources print (an example in inline code) comes back.
        return pin_versioned_markdown(text, version=version, layout=layout)

    changed = 0
    for directory in layout.versioned_pages:
        changed += fsops.rewrite_tree_per_file(version_dir / directory, versioned)
    result.counts["rewrite-versioned"] = changed
    report.result("rewrite-versioned", files_changed=changed)

    # 3. Search index: relative locations become absolute.
    report.step("rewrite-search-index", "Absolutise the search index locations")
    index = search_index_of(version_dir)
    # Zensical's theme resolves locations relative to the index; Material's took absolute ones.
    rule = rewrite_search_index_relative if index.name == "search.json" else rewrite_search_index
    changed = int(
        fsops.rewrite_single(index, lambda text: rule(text, version=version, layout=layout))
    )
    result.counts["rewrite-search-index"] = changed
    report.result("rewrite-search-index", files_changed=changed)

    # 4. llms.txt: the version keeps its own; the root gets the full index on a latest publish.
    _publish_llms_txt(tree, version=version, config=config, report=report, result=result)

    # Group 2: build the site root from this version, or strip the root-served content out of it.
    if update_latest:
        _rewrite_promoted_pages(tree, version=version, config=config, report=report, result=result)
        _promote_to_root(tree, version=version, config=config, report=report, result=result)
        _promote_sitemap(tree, version=version, config=config, report=report, result=result)
        _promote_search_index(tree, version=version, config=config, report=report, result=result)
    else:
        _strip_promoted_pages(tree, version=version, config=config, report=report, result=result)

    # Last of the rewrites, because it checks links against the tree as finally laid out.
    _repair_export_links(tree, version=version, config=config, report=report, result=result)

    # Group 3. The redirects come after promotion, which moves this version's index.html to the
    # root and leaves the version root free for the generated page.
    report.step("install-redirects", "Write the generated redirect pages")
    for redirect in version_redirects(tree, config, version):
        fsops.write_text(tree / redirect.path, render_redirect(redirect))
        result.redirects_written.append(redirect.path)
        report.detail(f"{redirect.path} -> {redirect.to} [{redirect.rule_id}]")
    report.result("install-redirects", written=len(result.redirects_written))

    if update_latest:
        _mirror_unversioned_pages(
            tree, version=version, config=config, report=report, result=result
        )

    _alias_versions(tree, version=version, config=config, report=report, result=result)
    _prune_version_sitemap(tree, version=version, config=config, report=report, result=result)
    _sync_version_sitemap(tree, version=version, config=config, report=report, result=result)
    if update_latest:
        _pin_superseded_exports(tree, version=version, config=config, report=report, result=result)
    _sync_releases(tree, version=version, config=config, report=report, result=result)
    _merge_shared_media(tree, version=version, config=config, report=report, result=result)
    _fold_legacy_media(tree, version=version, config=config, report=report, result=result)

    return result


def _guard(version_dir: Path, *, force: bool) -> None:
    """Refuse to post-process a tree that has already been post-processed.

    The pipeline is not idempotent, and a second run is silently destructive twice over: the
    sentinel that shields author-pinned `/X.Y/docs/` links is single-shot, so a re-run strips the
    version out of every release-notes link in the blog, and promotion moves directories, so it
    half-fails once they are gone.
    """
    index = version_dir / "index.html"
    if index.is_file() and is_generated_redirect(index) and not force:
        raise PostprocessError(
            f"{index} is already a generated redirect, so this tree has been post-processed "
            "before. Running the pipeline twice would strip the version out of author-pinned "
            "links and fail on the already-moved directories. Re-deploy the version with mike "
            "first, or pass --force if you know the tree is safe."
        )


def _publish_llms_txt(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Write this version's own llms.txt and, when the root is being rebuilt, the root's.

    The plugin writes one index for the whole build. The version folder keeps a copy pruned to the
    pages served under it, pinned to the version like its exports; the root gets the full index,
    rewritten like a promoted export, on a latest publish. A branch without the plugin never built
    the file, so a past publish of one has nothing to write.
    """
    layout = config.layout
    report.step("publish-llms-txt", "Write the version's llms.txt, and the root's for the newest")

    source = tree / version / LLMS_TXT
    if not source.is_file():
        if result.update_latest:
            raise PostprocessError(
                f"the build produced no {version}/{LLMS_TXT}, which the site root's is derived "
                "from. Is the llmstxt plugin enabled in mkdocs.yml?"
            )
        result.counts["publish-llms-txt"] = 0
        report.result("publish-llms-txt", written=0)
        return

    original = fsops.read_text(source)
    written = 0
    if result.update_latest:
        root_index = rewrite_promoted_markdown(original, version=version, layout=layout)
        fsops.write_text(tree / LLMS_TXT, root_index)
        written += 1
    own = prune_version_llms(original, version=version, layout=layout)
    fsops.write_text(source, rewrite_versioned_markdown(own, version=version, layout=layout))
    written += 1

    result.counts["publish-llms-txt"] = written
    report.result("publish-llms-txt", written=written)


def _rewrite_promoted_pages(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Rewrite the pages that are about to be served from the site root."""
    layout = config.layout
    version_dir = tree / version
    report.step("rewrite-non-versioned", "Rewrite links in pages promoted to the root")

    changed = int(
        fsops.rewrite_single(
            version_dir / "404.html",
            lambda text: rewrite_404(text, version=version, layout=layout),
        )
    )

    def promote_html(text: str) -> str:
        return rewrite_non_versioned_file(text, version=version, layout=layout)

    def promote_markdown(text: str, *, release_post: bool = False) -> str:
        return rewrite_promoted_markdown(
            text, version=version, layout=layout, keep_version_pins=release_post
        )

    # Read off the category listing before the walk below rewrites its HTML.
    release_posts = release_post_exports(version_dir)

    def promote(path: Path, text: str) -> str:
        if path.suffix != MARKDOWN:
            return promote_html(text)
        return promote_markdown(text, release_post=path in release_posts)

    for directory in layout.non_versioned_pages:
        changed += fsops.rewrite_tree_per_file(version_dir / directory, promote)

    # The home page is a root file rather than a folder, so the walk above misses both halves
    # of it.
    changed += int(fsops.rewrite_single(version_dir / "index.html", promote_html))
    changed += int(fsops.rewrite_single(version_dir / "index.md", promote_markdown, required=False))

    for feed in layout.feeds:
        changed += int(
            fsops.rewrite_single(
                version_dir / feed,
                lambda text: rewrite_feed(text, version=version, layout=layout),
                required=False,
            )
        )

    result.counts["rewrite-non-versioned"] = changed
    report.result("rewrite-non-versioned", files_changed=changed)


def _promote_to_root(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Move this version's root-served content out to the site root.

    Assets are **copied**, not moved: the version folder keeps its own copy, which is what the
    `/X.Y/assets/` pinning applied earlier points at. Everything else is moved.
    """
    layout = config.layout
    version_dir = tree / version
    report.step("promote-to-root", "Promote assets, root files and non-versioned pages")

    for asset in layout.assets:
        _require_built(version_dir / asset, key="assets", name=asset, version=version)
        fsops.copy_tree(version_dir / asset, tree / asset)
    for name in layout.root_files:
        _require_built(version_dir / name, key="root_files", name=name, version=version)
        fsops.move(version_dir / name, tree / name)
    for page in layout.non_versioned_pages:
        _require_built(version_dir / page, key="non_versioned_pages", name=page, version=version)
        fsops.move(version_dir / page, tree / page)

    result.counts["promote-to-root"] = (
        len(layout.assets) + len(layout.root_files) + len(layout.non_versioned_pages)
    )
    report.result(
        "promote-to-root",
        assets_copied=len(layout.assets),
        files_moved=len(layout.root_files),
        pages_moved=len(layout.non_versioned_pages),
    )


def _require_built(path: Path, *, key: str, name: str, version: str) -> None:
    """Fail with the config key at fault rather than a bare FileNotFoundError.

    Promotion is strict — silently skipping a page the config asks for would publish a site
    missing it — and the likely cause is a name in ovweb.yaml matching nothing the site builds.
    """
    if path.exists():
        return
    raise PostprocessError(
        f"ovweb.yaml lists {name!r} under layout.{key}, but the build produced no "
        f"{version}/{name}. Either the name is wrong, or the page is not in the MkDocs nav."
    )


def _strip_promoted_pages(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Delete the root-served content from a version folder without touching the root.

    Every removal is tolerant: an old version branch may never have built some of these files,
    because llms.txt and the RSS feeds need plugins its mkdocs.yml did not have. `index.html` is
    not removed — the generated redirect overwrites it.
    """
    layout = config.layout
    version_dir = tree / version
    report.step("strip-non-versioned", "Delete the promoted pages from the version folder")

    removed = fsops.remove_all(
        (version_dir / page for page in layout.non_versioned_pages), required=False
    )
    removed += fsops.remove_all(
        (version_dir / name for name in layout.files_removed_from_past_version), required=False
    )

    result.counts["strip-non-versioned"] = removed
    report.result("strip-non-versioned", removed=removed)


def _promote_sitemap(
    tree: Path,
    *,
    version: str,
    config: SiteConfig,
    report: Reporter,
    result: PostprocessResult,
) -> None:
    """Copy the version's sitemap to the root and rewrite it for the root URL scheme.

    This is the sitemap crawlers read: `robots.txt` names it, and it is a plain `urlset` rather
    than an index, so it has to list every URL itself.
    """
    report.step("promote-sitemap", "Copy the version sitemap to the root and rewrite it")

    source = tree / version / SITEMAP
    target = tree / SITEMAP
    text = promote_root_sitemap(fsops.read_text(source), version=version, layout=config.layout)
    fsops.write_text(target, text)
    fsops.write_gzip(target)

    result.counts["promote-sitemap"] = 1
    report.result("promote-sitemap", written=1)


def _promote_search_index(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Point the root search index's versioned hits at `/latest/`.

    The root index is a copy of this version's, taken by the promotion above, so its versioned
    locations still name the version they were rewritten for. Every other root-to-versioned
    reference uses `/latest/`, which does not go stale at the next release. The version's own
    index keeps its version, so searching inside a version returns that version's pages.
    """
    report.step("promote-search-index", "Point the root search index at /latest/")

    index = search_index_of(tree)
    rule = promote_search_index_relative if index.name == "search.json" else promote_search_index
    changed = int(
        fsops.rewrite_single(index, lambda text: rule(text, version=version, layout=config.layout))
    )

    result.counts["promote-search-index"] = changed
    report.result("promote-search-index", files_changed=changed)


def _mirror_unversioned_pages(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Make every versioned page answer at its unversioned URL too, with a redirect page.

    Wiped and rebuilt in full rather than reconciled page by page: a renamed or removed page
    would otherwise leave a stub redirecting into a 404, which is worse than the 404 it
    replaced. Regenerating from this publish's tree makes that state unrepresentable.

    Runs after `install-redirects` so a versioned page that is itself a redirect is mirrored as
    its final destination, and only on a latest publish, since the stubs send visitors to
    `/latest/`.
    """
    rule = mirror_rule(config)
    if rule is None:
        return

    report.step("mirror-unversioned", "Answer the versioned pages' unversioned URLs")

    redirects = mirror_redirects(tree, config, latest=version)
    removed = sum(
        int(wipe_owned(tree / section)) for section in getattr(config.layout, rule.for_each)
    )
    for redirect in redirects:
        fsops.write_text(tree / redirect.path, render_redirect(redirect))

    result.counts["mirror-unversioned"] = len(redirects)
    report.result("mirror-unversioned", removed=removed, written=len(redirects))


def _alias_versions(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Rebuild the legacy patch-version folders that alias the version being published.

    `3.4.0` and `3.4.1` mirror whatever `3.4` serves, so they are rebuilt whenever `3.4` is —
    wiped and regenerated like the unversioned mirror, and for the same reason. Folders aliasing
    other minors are left as their own publish produced them.
    """
    report.step("alias-versions", "Rebuild the legacy patch-version folders")

    written = 0
    rebuilt = []
    for folder, redirects in alias_redirects(tree, config, minors={version}):
        wipe_owned(tree / folder)
        for redirect in redirects:
            fsops.write_text(tree / redirect.path, render_redirect(redirect))
        written += len(redirects)
        rebuilt.append(folder)
        report.detail(f"{folder}/ -> {version}/ ({len(redirects)} pages)")

    result.counts["alias-versions"] = written
    report.result("alias-versions", folders=len(rebuilt), written=written)


def _repair_export_links(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Point every link at a Markdown export that does not exist back at its HTML page.

    Runs after promotion so the tree is in its final shape, which is what makes the check
    trustworthy: the set of real exports is read off disk rather than inferred from the MkDocs
    configuration. See :func:`ovweb.rewrite.markdown.repair_export_links` for why the links need
    repairing at all.

    Scope follows the rest of the pipeline — this version's exports, plus the root's when the root
    is being rebuilt. Another version's folder is left as its own publish produced it.
    """
    report.step("repair-export-links", "Point links at the HTML page where no export exists")

    # On a latest publish `latest` is this version, whether or not mike has materialised the
    # symlink yet; otherwise the tree decides.
    alias = version if result.update_latest else latest_in_tree(tree)
    if alias is None:
        # Every promoted export links to `/latest/…`. Without knowing what that resolves to, those
        # links cannot be checked, and guessing would strip `index.md` from all of them at once.
        message = "could not resolve the 'latest' alias; export links were left as built"
        result.warnings.append(message)
        report.warn(message)
        result.counts["repair-export-links"] = 0
        return

    exports = _published_exports(tree, alias=alias)

    def repair(text: str) -> str:
        return repair_export_links(text, exports=exports, layout=config.layout)

    # Named explicitly rather than walking the tree root: a walk from there descends into every
    # other version folder, and repairing those would reach outside this publish.
    directories = [tree / version]
    files = []
    if result.update_latest:
        directories += [tree / page for page in config.layout.non_versioned_pages]
        files = [tree / f"index{MARKDOWN}", tree / LLMS_TXT]

    changed = 0
    for directory in directories:
        for path in directory.rglob(f"*{MARKDOWN}"):
            changed += int(fsops.rewrite_file(path, repair))
    for path in files:
        changed += int(fsops.rewrite_single(path, repair, required=False))

    result.counts["repair-export-links"] = changed
    report.result("repair-export-links", files_changed=changed, exports=len(exports))


def _published_exports(tree: Path, *, alias: str) -> frozenset[str]:
    """Every Markdown export in the tree, as a site-root-relative path.

    `latest` is a symlink to a version folder, so that folder's exports are reachable under both
    names and both have to be in the set: a promoted export links to `/latest/docs/…`.
    """
    paths = {
        path.relative_to(tree).as_posix()
        for path in tree.rglob(f"*{MARKDOWN}")
        if path.is_file() and not path.is_symlink()
    }
    return frozenset(
        paths | {f"latest/{p[len(alias) + 1 :]}" for p in paths if p.startswith(f"{alias}/")}
    )


def _prune_version_sitemap(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Drop the root-served pages from this version's sitemap and regenerate its `.gz`.

    This file is what makes the version selector keep a reader on the same page across a version
    switch: the theme fetches it at runtime and resolves the current path against it. See
    :mod:`ovweb.rewrite.sitemap` for the properties that have to hold.
    """
    report.step("prune-version-sitemap", "Drop the root-served pages from this version's sitemap")

    target = tree / version / SITEMAP
    changed = int(
        fsops.rewrite_single(
            target,
            lambda text: prune_version_sitemap(text, version=version, layout=config.layout),
        )
    )
    fsops.write_gzip(target)

    result.counts["prune-version-sitemap"] = changed
    report.result("prune-version-sitemap", files_changed=changed)


def _sync_version_sitemap(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """List this version's generated redirects in its sitemap.

    The version selector resolves a reader's page by exact lookup in this file, so a moved
    page keeps working across a version switch only if its old URL — now a stub — is listed.
    Runs after the pruning, which this must not disturb, and after every step that writes or
    removes stubs in the version folder.
    """
    report.step("sync-version-sitemap", "List the generated redirects in the version sitemap")

    stubs = scan_tree(tree, (version,)).stub_targets
    target = tree / version / SITEMAP
    fsops.rewrite_single(
        target,
        lambda text: sync_version_sitemap(text, base_url=config.layout.base_url, stubs=stubs),
    )
    fsops.write_gzip(target)

    result.counts["sync-version-sitemap"] = len(stubs)
    report.result("sync-version-sitemap", listed=len(stubs))


def _pin_superseded_exports(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Pin every other version's exports back to that version.

    The exports of the version `latest` points at link to `/latest/` (`rewrite-versioned`). Once
    this publish moves the alias, those links in the version that held it lead here instead, so
    they are pinned again: the folder ends as a `past` publish of its own version would leave it.
    Every other version is a no-op, which also repairs one an interrupted publish left behind.
    """
    layout = config.layout
    report.step("pin-superseded-exports", "Pin the other versions' exports to their own version")

    changed = 0
    for other in versions_in_tree(tree):
        other_dir = tree / other
        if other == version or not other_dir.is_dir():
            continue

        def pin(path: Path, text: str, *, other: str = other, other_dir: Path = other_dir) -> str:
            if path.suffix != MARKDOWN or is_releases_export(
                path, version_dir=other_dir, layout=layout
            ):
                return text
            return pin_versioned_markdown(text, version=other, layout=layout)

        files = sum(
            fsops.rewrite_tree_per_file(other_dir / page, pin) for page in layout.versioned_pages
        )
        if files:
            report.detail(f"{other}: {files} export(s)")
        changed += files

    result.counts["pin-superseded-exports"] = changed
    report.result("pin-superseded-exports", files_changed=changed)


def _sync_releases(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Make every version's releases pages show the newest release notes.

    Publishing the newest version pushes its notes out to every other version folder;
    re-publishing an older version pulls the current newest notes back in, so a rebuild does
    not regress it to the notes that version shipped with. The Markdown exports travel with the
    HTML, since the docs MCP server indexes every version's.
    """
    report.step("sync-releases", "Splice the newest release notes across versions")

    if result.update_latest:
        pairs = [(version, other) for other in versions_in_tree(tree)]
    else:
        newest = latest_in_tree(tree)
        if newest is None:
            message = "could not resolve the 'latest' alias; the releases pages were left as built"
            result.warnings.append(message)
            report.warn(message)
        pairs = [] if newest is None else [(newest, version)]

    spliced = copied = 0
    for source, destination in pairs:
        if source == destination:
            continue
        spliced += _splice_pair(
            tree,
            source=source,
            destination=destination,
            config=config,
            report=report,
            result=result,
        )
        copied += _copy_releases_exports(
            tree, source=source, destination=destination, config=config, report=report
        )

    result.counts["sync-releases"] = spliced
    result.counts["sync-releases-exports"] = copied
    report.result("sync-releases", pages_spliced=spliced, exports_copied=copied)


def _splice_pair(
    tree: Path,
    *,
    source: str,
    destination: str,
    config: SiteConfig,
    report: Reporter,
    result: PostprocessResult,
) -> int:
    spliced = 0
    for page in config.layout.versioned_pages:
        source_file = tree / source / page / "releases" / "index.html"
        destination_file = tree / destination / page / "releases" / "index.html"
        # Only copy when both sides have this releases page: OpenVidu Meet's documentation
        # did not exist before 3.4.
        if not source_file.is_file() or not destination_file.is_file():
            continue
        try:
            outcome = splice_releases(
                fsops.read_text(source_file), fsops.read_text(destination_file)
            )
        except DestinationRegionError as error:
            # An old version folder may have been built by a theme version that named these
            # regions differently: warn rather than abort a publish that is already half done. A
            # problem in the *source* is fatal and propagates.
            message = f"could not splice release notes into {destination}/{page}: {error}"
            result.warnings.append(message)
            report.warn(f"{message} — left as built")
            continue
        fsops.write_text(destination_file, outcome.html)
        report.detail(
            f"{source}/{page} -> {destination}/{page}: "
            f"{outcome.article_bytes} bytes, {outcome.tocs_replaced} table(s) of contents"
        )
        spliced += 1
    return spliced


def _copy_releases_exports(
    tree: Path, *, source: str, destination: str, config: SiteConfig, report: Reporter
) -> int:
    """Copy the source version's releases exports over the destination's, whole.

    Only where the destination has one: the versions before 3.4 build no exports.
    """
    copied = 0
    for page in config.layout.versioned_pages:
        source_file = tree / source / page / RELEASES_EXPORT
        destination_file = tree / destination / page / RELEASES_EXPORT
        if not source_file.is_file() or not destination_file.is_file():
            continue
        fsops.write_text(destination_file, check_releases_export(fsops.read_text(source_file)))
        report.detail(f"{source}/{page} -> {destination}/{page}: Markdown export")
        copied += 1
    return copied


def _merge_shared_media(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """Merge this version's shared media folder into the root's and delete it from the version.

    Pages reference these files root-absolute (`/media/meet/x.mp4`), with no version, which is
    what makes one copy serve every version from 3.10 on. That only holds while a published file
    never changes: so the merge adds and never replaces or removes, and a file this build carries
    with different bytes from the published one stops the publish before anything is moved. An
    older version keeps the file it was built with; a changed video ships under a new name.

    Runs on every publish, latest or past, so a past version that ships a video the root does not
    have yet still gets it. A version built before the folder existed has none and is left alone.
    """
    name = config.layout.shared_media
    if name is None:
        return
    report.step("merge-shared-media", f"Merge the version's {name}/ into the root's")

    source = tree / version / name
    if not source.is_dir():
        result.counts["merge-shared-media"] = 0
        report.result("merge-shared-media", added=0, unchanged=0)
        return
    target = tree / name

    files = sorted(path for path in source.rglob("*") if path.is_file() or path.is_symlink())
    reserved = [p for p in files if p.relative_to(source).parts[0] == LEGACY_MEDIA]
    changed = [
        p
        for p in files
        if (target / p.relative_to(source)).exists()
        and not _same_file(p, target / p.relative_to(source))
    ]
    if reserved or changed:
        lines = [f"{name}/{p.relative_to(source).as_posix()}" for p in reserved + changed]
        raise PostprocessError(
            f"{version}/{name}/ cannot be merged into the published /{name}/, which every version "
            "from 3.10 on shares: "
            + (
                f"{len(changed)} file(s) differ from the published ones. A published file never "
                "changes — give the new version of a file a new name. "
                if changed
                else ""
            )
            + (f"{name}/{LEGACY_MEDIA}/ is reserved for dedupe-legacy-media. " if reserved else "")
            + "Offending: "
            + ", ".join(lines)
        )

    added = unchanged = 0
    for path in files:
        destination = target / path.relative_to(source)
        if destination.exists():
            unchanged += 1
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        os.replace(path, destination)
        added += 1
    fsops.remove(source)

    result.counts["merge-shared-media"] = added
    report.result("merge-shared-media", added=added, unchanged=unchanged)


def _fold_legacy_media(
    tree: Path, *, version: str, config: SiteConfig, report: Reporter, result: PostprocessResult
) -> None:
    """After a `past` rebuild of a pre-3.10 version, fold its videos into /media/legacy/.

    The rebuilt folder carries its own copy of every video again, and each copy counts against the
    1 GB Pages artifact. This is the `dedupe-legacy-media` fold over every pre-3.10 folder: it
    finds the store entries already written, so only the rebuilt version changes, and a second
    run changes nothing. A latest publish, or a version that serves its videos from the shared
    folder, has nothing to fold.
    """
    if config.layout.shared_media is None or result.update_latest:
        return
    report.step("fold-legacy-media", "Fold the pre-3.10 videos into /media/legacy/")
    if parse(version) >= parse(SHARED_MEDIA_SINCE):
        result.counts["fold-legacy-media"] = 0
        report.result("fold-legacy-media", skipped=f"{version} serves its videos from /media/")
        return
    try:
        folded = dedupe_legacy_media(tree, layout=config.layout, below=SHARED_MEDIA_SINCE)
    except LegacyMediaError as error:
        raise PostprocessError(str(error)) from error
    # Every copy that left the version folders: moved in as a new store entry, or deleted.
    result.counts["fold-legacy-media"] = folded.stored + folded.copies_removed
    report.result(
        "fold-legacy-media",
        copies_folded=folded.stored + folded.copies_removed,
        new_store_entries=folded.stored,
        references_rewritten=folded.references_rewritten,
    )


def _same_file(a: Path, b: Path) -> bool:
    return b.is_file() and not b.is_symlink() and filecmp.cmp(a, b, shallow=False)
