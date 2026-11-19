"""Wrapper around the `mike` CLI.

`mike` builds the site from the current working tree and commits the result into the gh-pages
branch using git plumbing — it never checks that branch out. That is what lets the post-processing
run in a separate worktree afterwards.

**Two toolchains.** `main` and `next` build with Zensical, through squidfunk's fork of mike
(`2.2.0+zensical-*`, which runs `zensical build`); the past `X.Y` branches were written for MkDocs
and still build with MkDocs and upstream mike 2.2.0. The two cannot share an environment — the
fork is also packaged as `mike` — so each is its own executable, picked per checked-out branch:

* `OVWEB_MIKE_ZENSICAL` (default `mike`) — the fork, for a branch whose `mkdocs.yml` has no
  `hooks:` key.
* `OVWEB_MIKE_MKDOCS` (default `mike-mkdocs`) — upstream mike in a MkDocs environment, for a
  branch whose `mkdocs.yml` declares `hooks:`. Every MkDocs-era branch does (the sitemap and
  llms.txt hooks), and Zensical cannot run them, so their presence is exactly the question.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from collections.abc import Sequence
from pathlib import Path

from .buildenv import build_env

ZENSICAL = "zensical"
MKDOCS = "mkdocs"

#: A top-level `hooks:` key in mkdocs.yml.
_HOOKS_KEY = re.compile(r"^hooks\s*:", re.MULTILINE)


class MikeError(Exception):
    """A mike command failed, or mike is not installed."""


def builder_of(root: Path) -> str:
    """Which toolchain builds the branch checked out at `root`: `zensical` or `mkdocs`."""
    config = root / "mkdocs.yml"
    try:
        text = config.read_text(encoding="utf-8")
    except OSError:
        return ZENSICAL
    return MKDOCS if _HOOKS_KEY.search(text) else ZENSICAL


def executable_for(builder: str) -> str:
    if builder == MKDOCS:
        return os.environ.get("OVWEB_MIKE_MKDOCS", "mike-mkdocs")
    return os.environ.get("OVWEB_MIKE_ZENSICAL", "mike")


def run_env(executable: str, extra: dict[str, str] | None = None) -> dict[str, str]:
    """The environment to run `executable` in: its own directory first on PATH.

    mike runs the builder by name (`mkdocs`/`properdocs`, `zensical`) from PATH, so a mike in
    another environment — the MkDocs venv of the past branches — must find that environment's
    builder, not whatever the calling environment has.
    """
    environ = {**os.environ, **(extra or {})}
    resolved = shutil.which(executable)
    if resolved:
        directory = str(Path(resolved).parent)
        environ["PATH"] = os.pathsep.join([directory, environ.get("PATH", "")])
    return environ


class Mike:
    def __init__(
        self,
        root: Path,
        *,
        dry_run: bool = False,
        log: object = None,
    ) -> None:
        self.root = root
        self.dry_run = dry_run
        self._log = log

    @staticmethod
    def is_available(builder: str = ZENSICAL) -> bool:
        return shutil.which(executable_for(builder)) is not None

    @staticmethod
    def require(builder: str = ZENSICAL) -> None:
        if not Mike.is_available(builder):
            raise MikeError(
                f"`{executable_for(builder)}` not found: the {builder} build of mike. "
                + (
                    "Install the publishing dependencies with "
                    '`pip install "./publish-tool[build]"`.'
                    if builder == ZENSICAL
                    else "Install mike 2.2.0 and the MkDocs pins in a separate environment and "
                    "point OVWEB_MIKE_MKDOCS at its `mike` (see publish-web.yaml)."
                )
            )

    def builder(self) -> str:
        return builder_of(self.root)

    def _run(self, args: Sequence[str], *, env: dict[str, str] | None = None) -> None:
        builder = self.builder()
        command = [executable_for(builder), *args]
        if self._log is not None:
            self._log.command(command, cwd=self.root, skipped=self.dry_run)  # type: ignore[attr-defined]
        if self.dry_run:
            return
        Mike.require(builder)
        result = subprocess.run(command, cwd=self.root, check=False, env=run_env(command[0], env))
        if result.returncode != 0:
            raise MikeError(f"`{' '.join(command)}` failed with exit code {result.returncode}")

    # Neither command below ever passes `--push`. mike's output is only half a publish — the
    # version folder still holds the pages that belong at the site root, their links resolve
    # nowhere, and there is no redirect at the version root — so pushing it would put that on the
    # live site. `pipeline/publish.py` pushes once the tree is correct, which also keeps rolling
    # back a failure a purely local operation.

    def deploy(self, version: str, *, alias: str | None = None) -> None:
        """Build `version` and commit it to the local gh-pages, optionally moving an alias.

        A Zensical build gets the build-time facts its templates read through `!ENV`
        (:mod:`ovweb.buildenv`); a MkDocs build computes its own in its hooks.
        """
        args = ["deploy"]
        if alias:
            args.append("--update-aliases")
        args.append(version)
        if alias:
            args.append(alias)
        env = build_env() if self.builder() == ZENSICAL and not self.dry_run else None
        self._run(args, env=env)

    def delete(self, version: str) -> None:
        """Remove `version` from the local gh-pages.

        The caller decides whether the version is published (`discovery.published_versions`);
        here any failure is a failure, so a broken delete cannot be followed by a deploy on top
        of the stale folder.
        """
        self._run(["delete", version])

    @staticmethod
    def version(builder: str = ZENSICAL) -> str | None:
        if not Mike.is_available(builder):
            return None
        result = subprocess.run(
            [executable_for(builder), "--version"], capture_output=True, text=True, check=False
        )
        return result.stdout.strip() or result.stderr.strip() or None
