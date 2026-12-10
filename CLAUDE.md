# CLAUDE.md

Source of https://openvidu.io — [Zensical](https://zensical.org) (pinned 0.1.2, reading
`mkdocs.yml`) + squidfunk's fork of mike, published to `gh-pages`. Past `X.Y` branches still
build with MkDocs Material + upstream mike.
Two versioned products: **OpenVidu Meet** (`docs/meet/`, served at `/{version}/meet/`) and
**OpenVidu Platform** (`docs/docs/`, served at `/{version}/docs/`), plus non-versioned root pages
(landing, pricing, support, blog, …). **Merging to `main` publishes nothing** — the live site only
changes when the manual [Publish Web workflow](.github/workflows/publish-web.yaml) runs, which
then redeploys the docs MCP server (`OpenVidu/openvidu-docs-mcp`) and waits for it.

Authoritative references — read the relevant one before working:

- [`contributing/`](contributing/) — the canonical contributor docs:
  [`authoring.md`](contributing/authoring.md) (pages, snippets, assets),
  [`link-rules.md`](contributing/link-rules.md),
  [`page-composition.md`](contributing/page-composition.md) (page features, overrides, HTML, light/dark),
  [`versioning.md`](contributing/versioning.md) (branches, releases pages, publishing),
  [`local-testing.md`](contributing/local-testing.md),
  [`checks.md`](contributing/checks.md) (lint, CI).
- [`publish-tool/README.md`](publish-tool/README.md) — the `ovweb` CLI and what a publish does;
  design internals in [`publish-tool/docs/`](publish-tool/docs/).
- [`shared/README.md`](shared/README.md) — snippet folder layout.
- [`README.md`](README.md) — the repo index (repository map + full documentation index).
- Skills: blog work → `blog-plan`/`blog-write`/`blog-review` (conventions in
  `.claude/skills/blog-write/references/conventions.md`); page edits → `edit-website`;
  release-day publishing → `release-version`; demo videos → `video-recording`. Commands:
  `/check-web`, `/publish-post`, `/serve`. Agents: PR review → `pr-reviewer`. A `PostToolUse`
  hook auto-lints every edit to `docs/`, `shared/` or the overrides — fix what it reports.

## Branches

- `next` — docs for the version in development (merged to `main` on release).
- `main` — fixes to published content and non-versioned pages.
- `X.Y` — past versions; fixes to an old minor are committed there, never to `main`.

## The build rule

`ovweb build --strict` (Zensical's strict mode plus ovweb's finishing step) must pass with
**zero warnings** (CI enforces it on every PR). Do not raise `validation.links.anchors` above
`info`: `pymdownx.tabbed` tab anchors are invisible to the link validator.

Zensical runs **no MkDocs `hooks:`**, and `mkdocs.yml` must not declare any: ovweb reads a
`hooks:` key as "this branch builds with MkDocs". What the hooks did lives in `ovweb.finish`
(sitemap `<lastmod>`, llms.txt titles/descriptions, blog-view metadata, export link form, run by
`ovweb build` and the publish), `ovweb.buildenv` (GitHub facts and build date via `!ENV OVWEB_*`)
and the `ovweb.mdext` Markdown extension (code-block filename links). Templates in `overrides/`
render with **MiniJinja**: no Python method calls (`strftime`, `startswith`, `split`…), no
`page.file` (use `page.url` / `page.meta.template`), and the search plugin key is `search`.

## Link rules (wrong form = broken page or failed publish)

| Context | Form | Example |
|---|---|---|
| Regular pages (Markdown) | relative, with `.md` | `[x](../../pricing.md)` |
| `shared/` snippets + blog posts (Markdown) | root-absolute, with `.md` | `[x](/docs/self-hosting/local.md)` |
| Raw HTML (`href`/`src`) | absolute URL form — **MkDocs never validates HTML; check targets by hand** | `href="/pricing/"`, `src="/assets/images/x.png"` |
| Releases pages + `Release` blog posts | full-domain, version-pinned, never `latest` | `https://openvidu.io/3.8/docs/...` |

Never hardcode a version (`/3.8/...`) outside the releases pages and Release blog posts. Full
rationale: [`contributing/link-rules.md`](contributing/link-rules.md).

## Frontmatter

Every page requires `title` (≤57 chars — Material appends `" - OpenVidu"`) and `description`
(100–160 chars, ending in a full stop), both unique site-wide. The build fails on any
llmstxt-selected page missing either (`publish-tool/llmstxt_entries_hook.py`), and the globs select
nearly every page.

Blog posts date themselves with a `date:` mapping, `created` plus `updated`: **a change to what a
published post says sets `date.updated` to the day it merges** — automated release-review PRs
included; frontmatter-only changes do not.

## Structural invariants

- `nav` in `mkdocs.yml` is a literal tree: every new page goes in `nav` or in `not_in_nav`.
- Renaming, moving or deleting a published page requires a redirect rule in
  `publish-tool/ovweb.yaml` (`redirects:`). Never retire a URL silently.
- A new top-level content area must be registered in `ovweb.yaml` `layout`
  (`versioned_pages`/`non_versioned_pages`).
- `shared/` snippets render inside many pages — grep for the snippet's `--8<--` usages before
  editing one.
- The `page_features:` frontmatter loads per-page JS/CSS
  ([`contributing/page-composition.md`](contributing/page-composition.md)). Copying a visual
  pattern from another page → copy its feature keys too. `tags:` is blog taxonomy only.
- Tutorials are published twice: every edit under `docs/docs/tutorials/` or `shared/tutorials/`
  must be mirrored in `livekit-tutorials-docs` (LiveKit-first framing), whose
  `tools/sync-check.py` verifies the two stay in step —
  [`contributing/authoring.md`](contributing/authoring.md).
- The Zensical pins are named in four places (`publish-tool/pyproject.toml` `build`/`validate`
  extras, `Dockerfile`, `Dockerfile.mike`, `publish-tool/requirements-publish.txt`); the MkDocs
  toolchain of the past branches in the `build-mkdocs` extra and
  `publish-tool/requirements-publish-mkdocs.txt`. Each set must agree — `ovweb doctor --pins`
  checks both. mike is squidfunk's fork, pinned by commit archive. After changing a pin,
  regenerate the lock ([`publish-tool/README.md`](publish-tool/README.md), "Dependency pins").
- `publish-tool/pygments_fence_title_hook.py`, `publish-tool/llmstxt_entries_hook.py` and
  `publish-tool/llmstxt_preprocess.py` live on every past `X.Y` branch (the llmstxt pair from
  3.4) and in `livekit-tutorials-docs/hooks/` as verbatim copies of `main`'s — MkDocs loads them
  by path from the checked-out branch. `main` itself no longer runs the two hooks; Zensical uses
  `llmstxt_preprocess.py` through `zensical_llmstxt_preprocess.py`. Edit on
  `main`, re-copy; `ovweb doctor` reports a copy that differs
  ([`contributing/versioning.md`](contributing/versioning.md)).

## Versioning

Versions are grouped by minor (`X.Y`): one git branch, one gh-pages folder, one selector entry,
each serving its newest patch. "OpenVidu Platform" as a product name exists only from 3.4 — do
not use it in copy targeting older versions.

## Commands

| Task | Command |
|---|---|
| Build the dev image (once) | `docker build -t openvidu-io-zensical .` |
| Serve with live reload | `docker run --rm -p 8000:8000 -v ${PWD}:/docs openvidu-io-zensical` |
| Strict build (what CI runs) | `CI=false GOOGLE_ANALYTICS_KEY=G-XXXXXXXX ovweb build --strict` → `site/` (needs `pip install "./publish-tool[validate]"`; Zensical has no `--site-dir`) |
| Finishing rules on an existing build | `ovweb finish site` |
| publish-tool tests | `cd publish-tool && pytest && ruff check . && ruff format --check .` |
| Environment/pins check | `ovweb doctor` (`--pins` for the pin agreement only; needs a non-editable `pip install "./publish-tool[build]"` — the `[validate]` extra has no mike, so doctor reports it missing; the MkDocs mike for past branches is found through `OVWEB_MIKE_MKDOCS`, default `mike-mkdocs`) |
| Convention lint (what `--strict` can't see: raw-HTML links, link form, version pins, SEO budgets) | `ovweb lint` — or the `/check-web` command |
| Redirect rules check | `ovweb redirects check` |
| Published-tree invariants | `ovweb verify` |
| Versioned-layout preview | `mike serve` (the Zensical fork; `Dockerfile.mike`) — see [`contributing/local-testing.md`](contributing/local-testing.md) |

Non-interactive runs: drop `-it` from docker commands. The dev server serves an unversioned site
at the root with local canonicals — both expected; version handling happens at publish time.
