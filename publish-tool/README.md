# `ovweb` — publishing openvidu.io

This folder holds **`ovweb`**, the command line tool that publishes and maintains the
versions of the [openvidu.io](https://openvidu.io) documentation website.

The site is built with [**Zensical**](https://zensical.org) (which reads `mkdocs.yml`) and
versioned with [**mike**](https://github.com/jimporter/mike) — squidfunk's
[fork for Zensical](https://github.com/squidfunk/mike) — which hosts every version in the
`gh-pages` branch of the repository (served through GitHub Pages). Past `X.Y` branches, written
for MkDocs Material, still build with MkDocs and upstream mike: `mikewrap.py` picks the
toolchain per checked-out branch (a `hooks:` key in its `mkdocs.yml` means MkDocs) and finds the
MkDocs `mike` through `OVWEB_MIKE_MKDOCS` (default `mike-mkdocs`). `ovweb` wraps `mike` to solve a problem
`mike` alone does not: keeping a set of **global, non-versioned pages** (pricing, blog,
support…) served once at the site root while the **versioned documentation** lives under
version-aliased paths.

```bash
pip install "./publish-tool[build]"

ovweb publish new    3.9   # a brand-new minor release
ovweb publish latest 3.8   # rebuild the newest version in place
ovweb publish past   3.7   # rebuild an older minor, root pages untouched
```

Versions are grouped by **minor** release (`X.Y`): one git branch, one `gh-pages` folder, one
version-selector entry, each serving its newest patch. The versioning model, the branch policy
and the releases-pages contract live in
[`contributing/versioning.md`](../contributing/versioning.md); this README covers the tool.

## Table of contents

- [Background concepts](#background-concepts)
- [The core problem this tool solves](#the-core-problem-this-tool-solves)
- [Commands](#commands)
- [What a publish does](#what-a-publish-does)
- [Testing](#testing)
- [Dependency pins](#dependency-pins)
- [Caveats and observations](#caveats-and-observations)

Design documentation, in [`docs/`](docs):

| Read when… | File |
| --- | --- |
| Adding or changing a redirect rule | [`docs/redirects.md`](docs/redirects.md) — the `files`/`expand` rule kinds, ownership, the generated page |
| Wondering what happens to a link at publish | [`docs/link-rewriting.md`](docs/link-rewriting.md) — the rewrite tables, the Markdown exports and `llms.txt` |
| Touching sitemaps, the version selector or search | [`docs/sitemaps-and-search.md`](docs/sitemaps-and-search.md) — the two sitemaps, `<lastmod>`, the two search indexes |
| Touching the releases pages machinery | [`docs/releases-splice.md`](docs/releases-splice.md) — the cross-version notes splice |
| Working on the tool's code or tests | [`docs/architecture.md`](docs/architecture.md), [`docs/testing-and-verify.md`](docs/testing-and-verify.md) |

The authoring conventions `ovweb lint` enforces are documented for contributors in
[`contributing/checks.md`](../contributing/checks.md).

## Background concepts

### `mike` and the `gh-pages` branch

`mike` builds each documentation version into its own subfolder of the `gh-pages` branch, named
after the version, and maintains **aliases** (friendly names that point to a version). This
project uses a single alias, `latest`, configured as the default in `mkdocs.yml`:

```yaml
extra:
    version:
        provider: mike
        default: latest
        alias: true
```

So after publishing version `3.9` as `latest`, `gh-pages` contains something like:

```
gh-pages/
├── 3.9/            # the built site for version 3.9
├── latest/         # alias → 3.9  (a real symlink, see docs/redirects.md)
├── versions.json   # mike's version index (drives the version selector)
└── ...
```

`mike` commits to `gh-pages` using git plumbing and never checks that branch out. `ovweb` relies
on that: it does the post-processing in a throwaway `git worktree`, so the main working tree
never leaves `main`.

### Versioned vs. non-versioned pages

Every page belongs to one of two groups, declared under the `layout:` key of
[`ovweb.yaml`](ovweb.yaml):

| Key (under `layout:`)        | Value                                                                                                                                 | Meaning                                                                                                       |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `layout.site_url`            | `https://openvidu.io`                                                                                                                 | The production origin every absolute URL is built against.                                                    |
| `layout.versioned_pages`     | `docs`, `meet`                                                                                                                        | Documentation tied to a release. Served under `/latest/docs/`, `/latest/meet/`, and `/X.Y/docs/`, etc.         |
| `layout.non_versioned_pages` | `account`, `pricing`, `support`, `openvidu-meet-vs-openvidu-platform`, `openvidu-vs-livekit`, `openvidu-vs-mediasoup`, `openvidu-vs-jitsi`, `openvidu-vs-janus`, `conditions`, `blog`, `about-us`, `research`, `acknowledgments` | Global pages shared across all versions. Served **once** at the site root (e.g. `/pricing/`).                 |
| `layout.assets`              | `assets`, `javascripts`, `stylesheets`, `search`                                                                                       | Static asset folders that also live at the root.                                                              |
| `layout.pinned_assets`       | `assets`, `javascripts`, `stylesheets`                                                                                                 | Of those, the ones whose root-absolute references inside versioned pages get pinned to the version folder.     |
| `layout.root_files`          | `index.html`, `index.md`, `404.html`, the four RSS/JSON feeds, `rss.xsl`                                                               | Individual files promoted to the root. `sitemap.xml` is absent on purpose: it is copied and rewritten, not moved. |
| `layout.feeds`               | the four RSS/JSON feed files                                                                                                          | Rewritten wholesale (every `/X.Y/` occurrence) when promoted to the root.                                     |
| `layout.shared_media`        | `media`                                                                                                                               | Built inside the version folder, then **merged** into the root — added to, never replaced. Videos, from 3.10 on. See [Shared media](#shared-media). |

`ovweb.yaml` is the single source of truth for publishing: the layout above, and every redirect
on the site.

**Adding a page.** If a new page starts a new non-versioned area, add its folder to
`layout.non_versioned_pages`; if it starts a new versioned section, add it to
`layout.versioned_pages`. Otherwise its links will not be rewritten and it will not be relocated
correctly.

## The core problem this tool solves

`mike` builds the **entire** site — versioned _and_ non-versioned pages — into each
version folder. Two things follow:

1. **Duplication.** The pricing page, blog, etc. would be published once per version. We want a
   single canonical copy served at the root (`/pricing/`), always reflecting the most recent
   release.
2. **Broken links.** The theme emits **relative** links (e.g. `../../pricing/`). Once
   files are relocated — non-versioned pages moved to the root, versioned docs left under
   `/latest/` — those relative links no longer resolve.

`ovweb` therefore **post-processes mike's output** on the `gh-pages` branch to:

- Rewrite relative links into **absolute** paths that match the final layout.
- Move the non-versioned pages and root files out of the version folder and into the root.
- Fix the auxiliary files: the search index, `sitemap.xml`, the RSS feeds, `404.html`, and the
  AI-facing channel — every page's Markdown export plus `llms.txt`.
- Write the [generated redirects](docs/redirects.md), so `/X.Y/` and `/latest/` land on the docs.

## Commands

```
ovweb publish new    X.Y   Publish a brand-new minor and move `latest` onto it
ovweb publish latest X.Y   Re-publish the newest version in place, from main
ovweb publish past   X.Y   Re-publish an older minor, leaving the site root alone
ovweb deploy         X.Y   The primitive the three presets configure

ovweb postprocess    X.Y   Run ONLY the gh-pages post-processing, on a tree
ovweb redirects render|check|apply
ovweb lint [PATHS...] [--site DIR] [--against REF]   Authoring conventions the strict build cannot see
ovweb diagrams fix [FILES]  Embed the site fonts SVG diagrams use (needs the [diagrams] extra)
ovweb verify               Assert the invariants of a published tree
ovweb dedupe-legacy-media --tree DIR   One-time: fold the videos 3.0-3.9 duplicate into /media/legacy/
ovweb versions list        What is published, and which version branches exist
ovweb doctor [--pins]      Dependencies, pins, configuration, git state, the branches' hook copies
```

Useful flags. `--dry-run`, `--verbose`/`-v`, `--json`, `--color`/`--no-color`, `--repo`, `--layout`
and `--remote` are **global**, and their canonical position is before the subcommand:
`ovweb --dry-run --verbose publish latest 3.8`. Writing them after the subcommand works too:
`ovweb` moves them to the front rather than failing with a parse error that is neither obvious
nor useful. Everything else in the table below belongs to a specific command.

| Flag                        | Effect                                                                                                                                                     |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--dry-run`                 | Resolve and print the plan — ordered steps, the redirects that would be installed, the git operations — and touch nothing. Implies `--no-push`.             |
| `--no-push`                 | Build and commit locally, push nothing. The everyday "let me look at it first" mode.                                                                        |
| `--tree PATH`               | `postprocess` (required) and `verify` (optional): work on a directory instead of a gh-pages worktree.                                                      |
| `--no-commit`               | `deploy` only: post-process the worktree and leave it dirty, with no commit — and therefore no push.                                                        |
| `--keep-worktree`           | Leave the gh-pages worktree behind for inspection.                                                                                                          |
| `--force`                   | Post-process a tree that has already been post-processed. See the idempotence note in [Caveats](#caveats-and-observations).                                  |
| `-v` / `-vv`                | `-vv` logs the argv of every git and mike call.                                                                                                              |
| `--json`                    | One JSON object per step, for machine consumption.                                                                                                           |
| `--layout FILE`             | Use a different `ovweb.yaml` — for local experiments only.                                                                                                   |

## What a publish does

```
publish
 ├── doctor-style preflight     # mike installed, working tree clean
 ├── prepare-branches           # fast-forward gh-pages and X.Y from the remote; check out the build source
 ├── mike delete                # `publish latest` / `publish past` only, tolerant of a missing version
 ├── mike deploy                # build the version and commit it to gh-pages
 ├── worktree gh-pages          # a throwaway checkout, outside the repository
 │    ├── finish                # Zensical builds only: what the MkDocs hooks did (ovweb.finish)
 │    └── postprocess           # the steps below
 ├── commit + push
 └── sync-branch                # `publish latest` only: rebase X.Y onto main, push with --force-with-lease
```

The post-processing steps, in order. `--dry-run` prints exactly this list, and
[`test_postprocess.py`](tests/unit/test_postprocess.py) asserts that it does.

| Step                   | When   | What                                                                                                                  |
| ---------------------- | ------ | --------------------------------------------------------------------------------------------------------------------- |
| `remove-stray-site`    | always | Delete a `site/` folder at the root of the gh-pages tree, present only when the tree came from a checkout rather than a fresh worktree. Tolerant of its absence. |
| `rewrite-versioned`    | always | Pin assets to the version, absolutise root links and `/media/` links, point `canonical`/`og:url` at `/latest/`. Also each page's Markdown export, whose links need different patterns; for the version `latest` points at, the exports' links into it go to `/latest/` — see [docs/link-rewriting.md](docs/link-rewriting.md). |
| `rewrite-search-index` | always | Make every search location absolute.                                                                                  |
| `publish-llms-txt`     | always | Keep the version's own `llms.txt`, pruned to the pages served under it and pinned to it; on a latest publish, also derive the root's full index from it, rewritten like a promoted export. |
| `rewrite-non-versioned`| latest | Point versioned links at `/latest/`, strip the version from the promoted pages' own URLs, fix `404.html`, the feeds and the promoted pages' Markdown exports, where a Release post keeps its version pins. |
| `promote-to-root`      | latest | Copy the asset folders and move the root files and non-versioned pages out to the site root.                          |
| `promote-sitemap`      | latest | Copy the version's sitemap to the root and rewrite it for the root URL scheme.                                        |
| `promote-search-index` | latest | Point the root index's versioned hits at `/latest/`. The version's own index keeps its version — see [docs/sitemaps-and-search.md](docs/sitemaps-and-search.md). |
| `repair-export-links`  | always | Point a link at the HTML page wherever the Markdown export it names does not exist. Checked against the finished tree, not the MkDocs config. |
| `strip-non-versioned`  | past   | Delete the root-served pages from the version folder instead. Tolerant: an old version may never have built some.     |
| `install-redirects`    | always | Write the generated redirect pages: the `files` rules plus the tree-resolved expansions, never shadowing a real page. |
| `mirror-unversioned`   | latest | Delete `/docs/` and `/meet/` and rebuild them as one redirect page per page of the newest version.                     |
| `alias-versions`       | always | Rebuild the legacy patch-version folders that alias the published minor as mirrors of its tree.                        |
| `prune-version-sitemap`| always | Drop the root-served pages from this version's sitemap and regenerate its `.gz`. The theme's version selector fetches this file — see [docs/sitemaps-and-search.md](docs/sitemaps-and-search.md). |
| `sync-version-sitemap` | always | List the version's generated redirects in that same sitemap, so the selector resolves a moved page through its stub.   |
| `pin-superseded-exports` | latest | Point every other version's Markdown exports back at their own version: the one that held `latest` linked them to `/latest/`, which now leads to this one. |
| `sync-releases`        | always | Splice the newest release notes across versions, and copy their Markdown exports — see [docs/releases-splice.md](docs/releases-splice.md).              |
| `merge-shared-media`   | always | Move the version's `media/` into the root's: add the files the root lacks, leave identical ones, and fail the publish — before moving anything — on a file whose bytes differ from the published one. See [Shared media](#shared-media). |
| `fold-legacy-media`    | past   | For a version older than 3.10: the `dedupe-legacy-media` fold, so the rebuilt version's videos go back into `/media/legacy/`. Nothing to do from 3.10 on. See [Shared media](#shared-media). |
| `commit`               | always | `git add --all` and commit — **locally**. The push happens afterwards, once the tree is known to be correct. |

Everything before `commit` touches no git at all, which is what makes
`ovweb postprocess --tree <copy>` a deterministic unit: that command runs every step except
`commit`. `--no-commit` belongs to `ovweb deploy`, where it stops the real pipeline at the same
point.

### Nothing is pushed until the tree is correct

`mike` output is only half a publish: the version folder still holds the pages that belong at the
site root, their relative links resolve nowhere, and there is no redirect at the version root. So
`ovweb` never passes `--push` to mike. Everything — the delete, the build, the post-processing and
the commit — happens on the local `gh-pages`, and a single push follows once the tree is right. If
anything fails first, the local branch is reset to where it started (or deleted, if this was the
first deployment) and the remote is never touched. There is nothing to restore from, and no backup
branch to maintain.

Two consequences worth knowing:

- **The version branch is pushed after the site, not before.** A failed publish therefore leaves
  no new branch on the remote either.
- **Steps after the push are bookkeeping.** Pushing the version branch and rebasing it onto main
  record *which source* produced the published site. If one fails, the site is already live and
  correct, so it is reported with the command to retry rather than aborting.

### Why a worktree

Post-processing needs the `gh-pages` content, and checking that branch out in the main working
tree has three problems:

- **The tool's own files vanish.** Its sources, config and templates are not on `gh-pages`, and
  for a past version they are not on that version's branch either.
- **`.gitignore` is a main-only file**, so `site/` and `.cache/` become untracked *and* unignored
  the moment `gh-pages` is checked out, and `git add .` publishes them.
- **A failure half-way strands you** on `gh-pages` mid-move.

A throwaway worktree avoids all three, and the main tree never leaves `main`.

### Shared media

The GitHub Pages artifact holds the whole `gh-pages` tree with the `latest` symlink dereferenced,
so the newest version is counted twice, and GitHub's limit for it is 1 GB. Up to 3.9 every
version folder carried its own copy of every video; that is what took the artifact to 1.9 GB.

From 3.10 on, videos live in `docs/media/` (`layout.shared_media`) and pages reference them as
`/media/<path>`. The build and the dev server serve `docs/media/` at `/media/`, and
`merge-shared-media` moves the built folder to the root of the tree, so the same URL works in the
local preview and in production. Zensical writes the raw-HTML `/media/…` as a path relative to the
page, which inside a version folder would climb to `/X.Y/media/`; `rewrite-versioned` and
`rewrite-non-versioned` turn it back into `/media/…`. The folder is out of `assets/` because
`promote-to-root` replaces the root `assets/` wholesale.

Every version from 3.10 on shares one file per path, so a published file must never change. The
merge only adds, and stops the publish on a file whose bytes differ from the published one at the
same path; a file deleted from the sources stays published. `ovweb lint` (`video-placement`) fails
a video anywhere under `docs/` but `docs/media/`. Contributor rules:
[`contributing/authoring.md`](../contributing/authoring.md#videos).

**3.0–3.9.** Those versions keep the copies they were published with, except for a one-time
dedupe that does not rebuild anything:

```bash
git worktree add /tmp/gh-pages gh-pages          # a gh-pages checkout to work on
ovweb dedupe-legacy-media --tree /tmp/gh-pages   # --dry-run first to see the counts
ovweb verify --tree /tmp/gh-pages
git -C /tmp/gh-pages add --all && git -C /tmp/gh-pages commit -m "chore: dedupe the 3.0-3.9 videos"
```

Every video whose bytes appear more than once across the version folders older than `--below`
(default `3.10`) moves to one copy at `/media/legacy/<first 16 hex of its SHA-256>/<file name>`,
and the references to it in those folders' HTML pages, Markdown exports and search indexes are
rewritten, keeping a full-domain reference full-domain. A video found only once stays where it is.
It is idempotent.

An `ovweb publish past` of one of those versions rebuilds the folder with its own copies again.
The publish folds them back itself: its `fold-legacy-media` step runs the same fold over every
pre-3.10 folder, which finds the existing store entries, so only the rebuilt version changes. It
does nothing for a `latest` publish or a version from 3.10 on. If the tree was never deduplicated,
the first such publish does the whole one-time fold.

`ovweb verify` fails (`legacy-media`) on a video duplicated across the pre-3.10 folders, or
duplicating a store entry, once `/media/legacy/` exists. A tree without the store (gh-pages before
the one-time dedupe) is not checked, so the check can ship before the dedupe runs.

## Testing

```bash
pip install -e "./publish-tool[dev]"
cd publish-tool
pytest
ruff check . && ruff format --check .
```

What the tests cover, the export preprocessor and its differential build, and everything
`ovweb verify` asserts: [`docs/testing-and-verify.md`](docs/testing-and-verify.md).

## How it runs in CI

The four workflows (the PR gate, the manual publish, the weekly external-link check and the tool
tests) are documented in [`contributing/checks.md`](../contributing/checks.md).

## Dependency pins

[`pyproject.toml`](pyproject.toml) is the single place the publishing dependencies are declared,
with three extras: `build` (the real publish: Zensical, squidfunk's fork of mike pinned by
commit archive, and the Markdown extensions), `validate` (the same minus mike) and
`build-mkdocs` (the MkDocs Material toolchain the past `X.Y` branches build with). The Zensical
pins are named again in the `pip install` lines of [`Dockerfile`](../Dockerfile) and
[`Dockerfile.mike`](../Dockerfile.mike) and in `requirements-publish.txt`; the MkDocs ones in
`requirements-publish-mkdocs.txt`. `ovweb doctor --pins` fails when any of those places
disagrees. A different version builds different markup, and the release-notes splice matches on
that markup.

The publish workflow does not install from the extras directly. It installs
[`requirements-publish.txt`](requirements-publish.txt) with `pip install --require-hashes`, and
[`requirements-publish-mkdocs.txt`](requirements-publish-mkdocs.txt) the same way into a
separate venv (both mikes are packaged as `mike`), exported as `OVWEB_MIKE_MKDOCS`. Each lock is the
`build` extra fully resolved, every transitive dependency pinned and every file hash listed, so a
job holding a write token never installs a release that differs from the one recorded here. The
tool itself is then installed with `--no-deps --no-build-isolation`, which is why `hatchling` is
part of the `build` extra. After changing a pin in `pyproject.toml`, regenerate the lock and
commit them:

```bash
uv pip compile pyproject.toml --extra build --universal --generate-hashes \
  --python-version 3.11.5 --no-header -o requirements-publish.txt
uv pip compile pyproject.toml --extra build-mkdocs --universal --generate-hashes \
  --python-version 3.11.5 --no-header -o requirements-publish-mkdocs.txt
```

`--universal` keeps the environment markers, so the same file installs on the 3.11.5 floor
(`pymdown-extensions` 13 needs it) and on the 3.14 the workflow runs. `test-tools.yaml` resolves
both locks with `--require-hashes` on every change under `publish-tool/`, so a lock pip cannot
satisfy fails there rather than in the publish.

Dependabot (`.github/dependabot.yml`) proposes updates only for the pins named in
`pyproject.toml`. Without a `requirements.in` it reads the lock as a plain manifest, so left to
itself it would bump transitive lines one at a time — which is how a lock stops resolving. Its
pull requests are notices, not merges: apply the bump in `pyproject.toml` and both Dockerfiles,
regenerate the lock, and close the pull request.

## Caveats and observations

- **Clean working tree required.** `mike` builds the site from the working tree, so a publish
  with uncommitted changes would ship them. `ovweb` refuses.
- **Post-processing is not idempotent.** A second pass would strip the version out of
  author-pinned links (the shield is single-shot) and fail on the already-moved directories.
  `ovweb` refuses to run on a tree whose version root is already a generated redirect; `--force`
  overrides it.
- **A publish only touches the version being published.** Two exceptions reach into every other
  version folder: the release-notes splice, and `pin-superseded-exports`, which rewrites only the
  `/latest/` links of their Markdown exports. So a change to the rewriting rules reaches an old
  version only when that version is re-published.
- **The releases-content splice is coupled to two Material markup strings.** A theme upgrade that
  renames the `md-content__inner` article or the `md-nav--secondary` table-of-contents
  `aria-label` breaks it. The label differs between the two builders ("Table of contents" in
  Material for MkDocs, "On this page" in Zensical); `ovweb.releases.TOC_MARKERS` accepts both. It fails loudly rather than silently — a source-side failure aborts the
  publish, a destination-side one warns and leaves that page as built — so treat a
  `could not splice release notes` line in a publish log as something to fix, not noise.
- **Per-version search indexes are not updated by the splice.** It rewrites the rendered
  `index.html`, but each version's search index (`search.json`; `search/search_index.json` in an MkDocs-built
  version) still holds that version's original
  releases text. The page a visitor sees is current; in-version search results for the releases
  page may lag until that version is rebuilt.
- **The branches before 3.4 do not generate `llms.txt` or the RSS feeds.** Their `mkdocs.yml`
  predates those plugins, so the past-version cleanup is tolerant of every root file it removes,
  and a past publish of one writes no version `llms.txt`.
- **A version can be published without a branch.** `ovweb versions list` flags it; such a version
  cannot be re-published, because the branch is the source of truth for its content.
