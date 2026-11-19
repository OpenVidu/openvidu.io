"""Preflight checks: dependencies, pins, git state and configuration. Read-only."""

from __future__ import annotations

import re
import shutil
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path

from .config import ConfigError, SiteConfig, load_site_config
from .discovery import known_versions, version_branches
from .expand import mirror_rule
from .gitrepo import Git, GitError
from .mikewrap import MKDOCS, ZENSICAL, Mike, executable_for
from .redirects import RedirectError, resolve_file_redirects
from .versions import parse

#: Every distribution that is a build input of the Zensical toolchain, pinned from the freeze of
#: a known-good build. Each is named in pyproject.toml (the `build` and `validate` extras), in
#: the Dockerfiles' pip install lines and in the lock compiled from pyproject.toml, so all the
#: places must agree. `mike` is squidfunk's fork for Zensical, not on PyPI: its "version" is the
#: commit of the archive it is installed from.
PINNED_DISTRIBUTIONS = (
    "zensical",
    "pymdown-extensions",
    "pygments",
    "beautifulsoup4",
    "mike",
)

#: The MkDocs toolchain the past `X.Y` branches still build with (`build-mkdocs` extra), checked
#: against its own lock. Installed in a separate environment, so not against this one.
LEGACY_DISTRIBUTIONS = (
    "mkdocs",
    "pymdown-extensions",
    "mkdocs-material",
    "mike",
    "mkdocs-glightbox",
    "mkdocs-llmstxt",
    "mkdocs-rss-plugin",
    "pygments",
    # Pulled in by mkdocs-rss-plugin; pinned because it has had security releases of its own.
    "gitpython",
)

#: The fork of mike, pinned by commit: `…/squidfunk/mike/archive/<sha>.tar.gz`.
MIKE_FORK = re.compile(r"squidfunk/mike/archive/([0-9a-f]{40})\.tar\.gz")

#: Build inputs every past version branch carries as a verbatim copy of this checkout's, each with
#: the first version whose branch needs it. MkDocs loads them by path from the checked-out branch,
#: so a past version is built with its branch's copy, never main's.
BRANCH_FILES = (
    ("publish-tool/pygments_fence_title_hook.py", "3.0"),
    # The llmstxt plugin, and with it the two files that shape its output, arrived in 3.4.
    ("publish-tool/llmstxt_entries_hook.py", "3.4"),
    ("publish-tool/llmstxt_preprocess.py", "3.4"),
)

DOCKERFILES = ("Dockerfile", "Dockerfile.mike")
#: The hash-locked resolution of the `build` extra that the publish workflow installs from.
LOCKFILE = "publish-tool/requirements-publish.txt"
#: The same for the `build-mkdocs` extra, installed into the past branches' MkDocs environment.
LEGACY_LOCKFILE = "publish-tool/requirements-publish-mkdocs.txt"


@dataclass
class Check:
    name: str
    ok: bool
    detail: str
    fatal: bool = True


def run_checks(
    *, repo: Git | None = None, repo_root: Path | None = None, pins_only: bool = False
) -> list[Check]:
    """Run the preflight checks and return them in reporting order."""
    checks: list[Check] = []

    if repo_root is None:
        # Every remaining check reads the checkout; without one there is nothing to certify.
        checks.append(
            Check(
                "repo", False, "not inside a git repository; run from the checkout or pass --repo"
            )
        )
        return checks

    checks += check_pins(repo_root)
    if pins_only:
        return checks

    checks += _check_dependencies()
    checks += _check_config(repo, repo_root=repo_root)
    if repo is not None:
        checks += _check_git(repo)
        checks += check_branch_files(repo, repo_root)
    return checks


def _extras(pyproject_text: str) -> dict[str, list[str]]:
    """The optional-dependency lists, by extra name (top-level lists are accepted too)."""
    try:
        data = tomllib.loads(pyproject_text)
    except tomllib.TOMLDecodeError:
        return {}
    extras = data.get("project", {}).get("optional-dependencies") or data
    return {name: value for name, value in extras.items() if isinstance(value, list)}


def _pin_pattern(distribution: str) -> re.Pattern[str]:
    if distribution == "mike":
        # Either upstream (`mike==2.2.0`) or the fork's archive (`mike @ …/<sha>.tar.gz`).
        return re.compile(rf"(?:\bmike==([A-Za-z0-9._-]+)|{MIKE_FORK.pattern})")
    return re.compile(rf"\b{re.escape(distribution)}(?:\[[^\]]*\])?==([A-Za-z0-9._-]+)")


def _versions(pattern: re.Pattern[str], text: str) -> list[str]:
    return [match.group(match.lastindex or 0) for match in pattern.finditer(text)]


def check_pins(
    repo_root: Path, *, installed_version: Callable[[str], str | None] | None = None
) -> list[Check]:
    """Assert that every place naming a pinned distribution names the same version.

    The pyproject pins, the Dockerfiles' pip install lines, the lock compiled from pyproject and
    the installed environment, for the Zensical toolchain; and, for the MkDocs toolchain of the
    past branches, its pyproject extra against its own lock. A different version builds different
    markup — which the release-notes splice matches on — so drift is an error, not a warning. A
    lock that lags pyproject is the same drift one step later: the publish workflow installs from
    the lock, not from pyproject.
    """
    pyproject = repo_root / "publish-tool" / "pyproject.toml"
    pyproject_text = pyproject.read_text(encoding="utf-8") if pyproject.is_file() else ""
    extras = _extras(pyproject_text)

    def read(rel: str) -> str:
        path = repo_root / rel
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    dockerfiles = {name: read(name) for name in DOCKERFILES if (repo_root / name).is_file()}
    lookup = installed_version or _distribution_version

    checks = _check_pin_set(
        PINNED_DISTRIBUTIONS,
        declared_text="\n".join([*extras.get("build", []), *extras.get("validate", [])]),
        pyproject_present=bool(pyproject_text),
        dockerfiles=dockerfiles,
        lock_name=LOCKFILE,
        lock_text=read(LOCKFILE),
        # The fork reports `2.2.0+zensical-…`, not the commit it was installed from.
        installed=lambda name: None if name == "mike" else lookup(name),
        label="",
    )
    if "build-mkdocs" in extras:
        checks += _check_pin_set(
            LEGACY_DISTRIBUTIONS,
            declared_text="\n".join(extras["build-mkdocs"]),
            pyproject_present=True,
            dockerfiles={},
            lock_name=LEGACY_LOCKFILE,
            lock_text=read(LEGACY_LOCKFILE),
            installed=lambda _name: None,
            label="mkdocs toolchain: ",
        )
    return checks


def _check_pin_set(
    distributions: tuple[str, ...],
    *,
    declared_text: str,
    pyproject_present: bool,
    dockerfiles: dict[str, str],
    lock_name: str,
    lock_text: str,
    installed: Callable[[str], str | None],
    label: str,
) -> list[Check]:
    checks = []
    for distribution in distributions:
        pin = _pin_pattern(distribution)
        found: dict[str, str] = {}

        declared = set(_versions(pin, declared_text))
        if len(declared) > 1:
            checks.append(
                Check(
                    "pins",
                    False,
                    f"{label}{distribution} is pinned to {len(declared)} different versions "
                    "inside publish-tool/pyproject.toml",
                )
            )
            continue
        if pyproject_present and not declared:
            # The pyproject pin is the source of truth; the other places agree *with it*.
            checks.append(
                Check(
                    "pins",
                    False,
                    f"{label}{distribution} is not pinned in publish-tool/pyproject.toml",
                )
            )
            continue
        if declared:
            found["publish-tool/pyproject.toml"] = declared.pop()

        for name, text in dockerfiles.items():
            versions = _versions(pin, text)
            if versions:
                found[name] = versions[0]

        if lock_text:
            versions = _versions(pin, lock_text)
            if not versions:
                checks.append(Check("pins", False, f"{label}{distribution} is not in {lock_name}"))
                continue
            found[lock_name] = versions[0]

        version = installed(distribution)
        if version:
            found["installed"] = version

        if not found:
            checks.append(Check("pins", False, f"{label}no {distribution} version found anywhere"))
            continue
        unique = set(found.values())
        if len(unique) == 1:
            checks.append(Check("pins", True, f"{label}{distribution} {unique.pop()} everywhere"))
            continue
        rendered = ", ".join(f"{where}={version}" for where, version in sorted(found.items()))
        checks.append(Check("pins", False, f"{label}{distribution} versions disagree: {rendered}"))
    return checks


def check_branch_files(
    repo: Git, repo_root: Path, *, files: tuple[tuple[str, str], ...] = BRANCH_FILES
) -> list[Check]:
    """Every past version branch must hold the same copy of each file as this checkout.

    The newest version branch is skipped: `publish latest` builds it from `main` and rebases it
    onto `main`, so its copy is replaced on every publish. Every older branch is built from itself.
    """
    past = version_branches(repo)[1:]
    if not past:
        return [Check("branch-files", True, "no past version branches to compare", fatal=False)]

    checks = []
    for path, since in files:
        local = repo_root / path
        if not local.is_file():
            checks.append(Check("branch-files", False, f"{path} is missing from this checkout"))
            continue
        expected = repo.read("hash-object", str(local))

        same, differs, missing = [], [], []
        for version in past:
            if parse(version) < parse(since):
                continue
            blob = _branch_blob(repo, version, path)
            if blob is None:
                missing.append(version)
            elif blob == expected:
                same.append(version)
            else:
                differs.append(version)

        if differs or missing:
            problems = [f"differs on {', '.join(differs)}"] if differs else []
            problems += [f"missing on {', '.join(missing)}"] if missing else []
            checks.append(
                Check(
                    "branch-files",
                    False,
                    f"{path} {'; '.join(problems)} — copy this checkout's file onto each branch "
                    "(contributing/versioning.md, Branches)",
                )
            )
        elif same:
            checks.append(
                Check("branch-files", True, f"{path} matches this checkout on {', '.join(same)}")
            )
        else:
            checks.append(
                Check(
                    "branch-files",
                    True,
                    f"{path} is needed from {since}; no past branch that new to compare",
                    fatal=False,
                )
            )
    return checks


def _branch_blob(repo: Git, version: str, path: str) -> str | None:
    """The blob id of the file as the branch holds it: the remote-tracking ref when fetched, else
    the local one. Ids rather than text, so the comparison is byte for byte.
    """
    for ref in (f"{repo.remote}/{version}", version):
        try:
            return repo.read("rev-parse", "--verify", "--quiet", f"{ref}:{path}")
        except GitError:
            continue
    return None


def _distribution_version(name: str) -> str | None:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def _check_dependencies() -> list[Check]:
    missing_hint = 'not found — `pip install "./publish-tool[build]"`'
    legacy_hint = (
        f"`{executable_for(MKDOCS)}` not found — only needed to publish a past X.Y branch "
        "(see OVWEB_MIKE_MKDOCS in publish-tool/README.md)"
    )
    return [
        Check("mike", Mike.is_available(ZENSICAL), Mike.version(ZENSICAL) or missing_hint),
        Check(
            "zensical",
            _distribution_version("zensical") is not None,
            _distribution_version("zensical") or missing_hint,
        ),
        Check(
            "mike (mkdocs)",
            Mike.is_available(MKDOCS),
            Mike.version(MKDOCS) or legacy_hint,
            fatal=False,
        ),
        Check(
            "git",
            shutil.which("git") is not None,
            shutil.which("git") or "not found",
        ),
    ]


def _check_config(repo: Git | None, *, repo_root: Path | None = None) -> list[Check]:
    try:
        config = load_site_config()
    except ConfigError as error:
        return [Check("config", False, str(error))]

    checks = [
        Check(
            "config",
            True,
            f"{config.source} — {len(config.file_rules)} file redirect(s), "
            f"{len(config.expand_rules)} expansion rule(s), "
            f"{_mirror_summary(config)}",
        )
    ]
    checks.append(_check_redirects_resolve(config, repo))
    site_url_check = _check_site_url_agreement(config, repo_root=repo_root)
    if site_url_check is not None:
        checks.append(site_url_check)
    return checks


def _check_site_url_agreement(config: SiteConfig, *, repo_root: Path | None = None) -> Check | None:
    """mkdocs.yml and ovweb.yaml both name the site URL; a drift breaks every rewrite.

    `mkdocs.yml` is looked up in the checkout, not next to the config file: the installed
    package ships its own copy of ovweb.yaml, so the config's location says nothing about
    where the site sources are.
    """
    if repo_root is not None:
        mkdocs_yml = repo_root / "mkdocs.yml"
    else:
        source = Path(config.source)
        if not source.is_file():  # config parsed from memory (tests)
            return None
        mkdocs_yml = source.resolve().parent.parent / "mkdocs.yml"
    if not mkdocs_yml.is_file():
        return Check("config", False, f"{mkdocs_yml} not found; cannot compare site_url")
    match = re.search(r"^site_url:\s*(\S+)", mkdocs_yml.read_text(encoding="utf-8"), re.MULTILINE)
    if match is None:
        return Check("config", False, "mkdocs.yml has no site_url")
    mkdocs_url = match.group(1).strip("\"'").rstrip("/")
    ovweb_url = config.layout.site_url.rstrip("/")
    if mkdocs_url != ovweb_url:
        return Check(
            "config",
            False,
            f"site_url disagrees: mkdocs.yml has {mkdocs_url}, {config.source} has {ovweb_url}",
        )
    return Check("config", True, f"site_url agrees across mkdocs.yml and ovweb.yaml ({ovweb_url})")


def _mirror_summary(config: SiteConfig) -> str:
    """Which sections the mirror covers.

    Not how many stubs it writes: that is only known at publish time, from the tree.
    """
    mirror = mirror_rule(config)
    if mirror is None:
        return "no unversioned mirror"
    sections = getattr(config.layout, mirror.for_each)
    return "unversioned mirror of " + ", ".join(f"/{section}/" for section in sections)


def _check_redirects_resolve(config: SiteConfig, repo: Git | None) -> Check:
    """Every version that could be published must resolve every rule unambiguously."""
    versions = known_versions(repo) if repo is not None else []
    if not versions:
        return Check("redirects", True, "no versions discovered to validate against", fatal=False)

    problems = []
    for version in versions:
        try:
            resolve_file_redirects(config, version)
        except RedirectError as error:
            problems.append(f"{version}: {error}")
    if problems:
        return Check("redirects", False, "; ".join(problems))
    return Check("redirects", True, f"resolve unambiguously for {', '.join(versions)}")


def _check_git(repo: Git) -> list[Check]:
    checks: list[Check] = []
    try:
        branch = repo.current_branch()
    except GitError as error:
        return [Check("git-branch", False, str(error))]
    checks.append(Check("git-branch", True, f"on '{branch}'", fatal=False))

    dirty = repo.status_porcelain()
    checks.append(
        Check(
            "git-clean",
            dirty == "",
            "clean"
            if dirty == ""
            else f"{len(dirty.splitlines())} uncommitted change(s) — mike builds from the "
            "working tree, so a publish would ship them",
        )
    )

    for name in ("main", "gh-pages"):
        exists = repo.remote_branch_exists(name)
        checks.append(
            Check(
                f"remote-{name}",
                exists,
                f"{repo.remote}/{name}" + ("" if exists else " missing"),
                fatal=name == "main",
            )
        )

    checks.append(_check_editable_install(repo))
    return checks


def _check_editable_install(repo: Git) -> Check:
    """Warn when ovweb is being imported from inside the repository it publishes.

    Publishing a past version checks out that version's branch, which does not contain this
    package, so an editable install or a PYTHONPATH checkout would disappear mid-run.
    """
    from . import __file__ as package_file

    location = Path(package_file).resolve().parent
    try:
        location.relative_to(repo.root.resolve())
    except ValueError:
        return Check("install", True, f"imported from outside the repository ({location})")
    return Check(
        "install",
        False,
        f"imported from inside the repository ({location}). Publishing a past version checks "
        "out that version's branch, where this package does not exist. Install it "
        'non-editable: `pip install "./publish-tool[build]"`.',
        fatal=False,
    )
