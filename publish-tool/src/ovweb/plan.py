"""Build the ordered description of what a publish will do.

Pure: :func:`build_plan` decides everything up front, so `--dry-run` prints the exact sequence
without touching git, mike or the filesystem.
"""

from __future__ import annotations

from .config import SiteConfig
from .model import PublishPlan, ResolvedRedirect, Step
from .redirects import resolve_file_redirects

#: The post-processing steps, in execution order, as `(name, scope, title, detail)`. `scope` is
#: `always`, `latest` (only when the root pages are refreshed) or `past` (only when they are
#: left alone). Kept in step with the pipeline by `tests/unit/test_plan.py`, which runs it.
POSTPROCESS_STEPS: tuple[tuple[str, str, str, str], ...] = (
    (
        "remove-stray-site",
        "always",
        "Remove a stray site/ folder from checkout builds",
        "site/",
    ),
    (
        "rewrite-versioned",
        "always",
        "Rewrite links in versioned pages and their Markdown exports",
        "pin assets to the version, absolutise root links, point canonical/og:url at /latest/",
    ),
    ("rewrite-search-index", "always", "Absolutise the search index locations", ""),
    (
        "publish-llms-txt",
        "always",
        "Write the version's own llms.txt and, for the newest version, the root's",
        "the version's lists only the pages served under it, pinned to it; the root's points "
        "versioned pages at /latest/",
    ),
    (
        "rewrite-non-versioned",
        "latest",
        "Rewrite links in pages promoted to the root",
        "point versioned links at /latest/, strip the version from self URLs",
    ),
    (
        "promote-to-root",
        "latest",
        "Promote assets, root files and non-versioned pages",
        "assets are copied, everything else is moved",
    ),
    ("promote-sitemap", "latest", "Copy the version sitemap to the root and rewrite it", ""),
    (
        "promote-search-index",
        "latest",
        "Point the root search index at /latest/",
        "the version's own index keeps its version, so in-version search stays in the version",
    ),
    (
        "strip-non-versioned",
        "past",
        "Delete the promoted pages from the version folder",
        "tolerant: an old version may never have built some of them",
    ),
    (
        "repair-export-links",
        "always",
        "Point links at the HTML page where no Markdown export exists",
        "checked against the tree as finally laid out, not against the MkDocs configuration",
    ),
    (
        "install-redirects",
        "always",
        "Write the generated redirect pages",
        "the `files` rules plus the tree-resolved expansions, never shadowing a real page",
    ),
    (
        "mirror-unversioned",
        "latest",
        "Answer the versioned pages' unversioned URLs",
        "one redirect page per page of the newest version; deleted and rebuilt in full",
    ),
    (
        "alias-versions",
        "always",
        "Rebuild the legacy patch-version folders",
        "folders aliasing the published minor mirror its tree; others are left alone",
    ),
    (
        "prune-version-sitemap",
        "always",
        "Drop the root-served pages from this version's sitemap",
        "the version selector fetches it to keep a reader on the same page across a switch",
    ),
    (
        "sync-version-sitemap",
        "always",
        "List the generated redirects in the version sitemap",
        "so the version selector resolves a moved page through its stub instead of falling "
        "back to the version root",
    ),
    (
        "pin-superseded-exports",
        "latest",
        "Pin the other versions' exports to their own version",
        "the version that held `latest` linked its exports to /latest/, which now leads here",
    ),
    ("sync-releases", "always", "Splice the newest release notes across versions", ""),
    (
        "merge-shared-media",
        "always",
        "Merge the version's media/ into the root's",
        "added only: a published file is never replaced or removed, and a changed one fails the "
        "publish",
    ),
    (
        "fold-legacy-media",
        "past",
        "Fold the pre-3.10 videos into /media/legacy/",
        "the dedupe-legacy-media fold, for a version older than 3.10: its rebuilt copies go back "
        "into the store; nothing to do from 3.10 on",
    ),
    (
        "commit",
        "always",
        "Commit the gh-pages branch",
        "locally; the push happens afterwards, once the tree is known to be correct",
    ),
)


def build_plan(
    config: SiteConfig,
    *,
    version: str,
    update_latest: bool,
    delete_first: bool = False,
    create_branch: bool = False,
    sync_branch: bool = False,
    push: bool = True,
) -> PublishPlan:
    """Resolve the full publish description for one invocation."""
    redirects = resolve_file_redirects(config, version)
    scope_now = "latest" if update_latest else "past"

    steps = tuple(
        Step(name=name, title=title, detail=detail)
        for name, scope, title, detail in POSTPROCESS_STEPS
        if scope in ("always", scope_now)
    )

    return PublishPlan(
        version=version,
        update_latest=update_latest,
        # mike builds the site from the working tree, so the branch checked out at build
        # time decides the content: main for the newest version, the version's own branch
        # for a past one.
        source_branch="main" if update_latest else version,
        delete_first=delete_first,
        create_branch=create_branch,
        sync_branch=sync_branch,
        push=push,
        steps=steps,
        redirects=redirects,
        notes=_notes(redirects, version=version, update_latest=update_latest),
    )


def _notes(
    redirects: tuple[ResolvedRedirect, ...], *, version: str, update_latest: bool
) -> tuple[str, ...]:
    notes = []
    if update_latest:
        notes.append(
            f"`latest` will point at {version}, and the pages served from the site root "
            "will be replaced by this version's build."
        )
        notes.append("The newest release notes will be spliced into every other version folder.")
    else:
        notes.append(
            "The pages served from the site root will not be touched, and `latest` will not move."
        )
        notes.append(
            "This version's releases pages will be overwritten with the current newest ones."
        )
    if not redirects:
        notes.append(f"No redirect rule applies to version {version}.")
    return tuple(notes)
