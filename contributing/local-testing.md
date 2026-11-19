# Local testing

## Dev server (Docker)

The dev image ([`Dockerfile`](../Dockerfile)) is Python with the pinned
[Zensical](https://zensical.org) and the Markdown extensions, with `publish-tool/src` on
`PYTHONPATH` (mkdocs.yml loads the `ovweb.mdext` extension from it). Build it once, then serve
with live reload:

```bash
docker build -t openvidu-io-zensical .
docker run --rm -it -p 8000:8000 -v ${PWD}:/docs openvidu-io-zensical
```

`zensical serve` rebuilds incrementally. It does not run ovweb's finishing step, so locally the
footer has no year, the header's GitHub widget shows no counts, and `llms.txt` lists nav labels
without descriptions; `ovweb build` (below) gives the published form.

Then open http://localhost:8000. Notes:

- Run from the repo root. When running non-interactively (scripts, agents), drop `-it`.
- If host port 8000 is taken, map another one, e.g. `-p 9100:8000` — do not stop whatever holds
  it.
- Watch the console: the build must report **no issues**. Broken links appear as warnings (and
  CI's `ovweb build --strict` turns them into hard failures). The built-site lint
  (`ovweb lint --site`) is the authoritative anchor check — see [link rules](link-rules.md).
- The dev server serves a **single unversioned site at the root** (`/meet/`, not
  `/latest/meet/`) and overrides `site_url`, so canonicals and JSON-LD show
  `http://0.0.0.0:8000/...` locally. Both are expected; version handling happens at publish time.
- Live reload rebuilds the whole site on each save; pages built from `shared/` snippets pick up
  snippet edits on rebuild too.

## Building and validating like CI

```bash
pip install "./publish-tool[validate]"
GOOGLE_ANALYTICS_KEY=G-XXXXXXXX ovweb build
```

`ovweb build` runs `zensical build --clean` into `site/` (Zensical has no `--site-dir`) and then
the finishing rules that replaced the MkDocs hooks (`ovweb finish site` reapplies them to an
existing build). `GOOGLE_ANALYTICS_KEY` is the web stream's **MEASUREMENT ID**; any placeholder
works locally.

What CI actually runs on every PR is the strict build plus the convention lint — reproduce it
with `ovweb lint` and `CI=false GOOGLE_ANALYTICS_KEY=G-XXXXXXXX ovweb build --strict --no-fetch`,
or the `/check-web full` command. The full check reference is [checks.md](checks.md).

## Testing versioning locally

The dev server is unversioned; the versioned layout only exists on `gh-pages`. To preview it,
serve the content of the `gh-pages` branch with squidfunk's fork of mike for Zensical
([`Dockerfile.mike`](../Dockerfile.mike) has it):

```bash
mike serve
```

Build a version without pushing anything — `mike` commits to the local `gh-pages` only:

```bash
mike deploy 3.9
```

A past `X.Y` branch (its `mkdocs.yml` declares `hooks:`) is built with MkDocs and upstream mike
instead, from a separate environment holding `requirements-publish-mkdocs.txt`; `ovweb` finds its
`mike` through `OVWEB_MIKE_MKDOCS` (default `mike-mkdocs`).

Or run a whole publish locally, post-processing included, and inspect the result:

```bash
ovweb publish latest 3.8 --no-push --keep-worktree
```
