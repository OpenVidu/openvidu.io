"""Two preflight checks: the pins, where every place naming a build input — pyproject, the
Dockerfiles, the lock compiled from pyproject, the environment — must name the same version, and
the version branches' copies of the files MkDocs loads by path from the checkout.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from ovweb.doctor import (
    LEGACY_DISTRIBUTIONS,
    PINNED_DISTRIBUTIONS,
    check_branch_files,
    check_pins,
)
from ovweb.gitrepo import GitError

SHA = "2d4ad799442f4592db8ad53b179bfb33db8c69ac"
FORK = f"https://github.com/squidfunk/mike/archive/{SHA}.tar.gz"

PYPROJECT = f"""
build = [
    "zensical==0.1.2",
    "mike @ {FORK}",
    "pymdown-extensions==13.1",
    "pygments==2.21.0",
    "beautifulsoup4==4.15.0",
]
validate = [
    "zensical==0.1.2",
    "pymdown-extensions==13.1",
    "pygments==2.21.0",
    "beautifulsoup4==4.15.0",
]
"""

DOCKERFILE = (
    "FROM python:3.14-slim\n"
    "RUN pip install zensical==0.1.2 pymdown-extensions==13.1 pygments==2.21.0 "
    "beautifulsoup4==4.15.0\n"
)


def lock_of(pins) -> str:
    """What `uv pip compile --generate-hashes` writes: the pin, its hashes, who needs it."""
    return "".join(
        f"{pin} \\\n    --hash=sha256:{'0' * 64}\n    # via ovweb (pyproject.toml)\n"
        for pin in pins
    )


LOCK = lock_of(
    (
        "beautifulsoup4==4.15.0",
        f"mike @ {FORK}",
        "pygments==2.21.0",
        "pymdown-extensions==13.1",
        "zensical==0.1.2",
    )
)


def write_repo(
    root,
    *,
    pyproject=PYPROJECT,
    dockerfile=DOCKERFILE,
    mike_dockerfile=None,
    lock=LOCK,
    legacy_lock=None,
):
    (root / "publish-tool").mkdir()
    (root / "publish-tool" / "pyproject.toml").write_text(pyproject, encoding="utf-8")
    if lock is not None:
        (root / "publish-tool" / "requirements-publish.txt").write_text(lock, encoding="utf-8")
    if legacy_lock is not None:
        (root / "publish-tool" / "requirements-publish-mkdocs.txt").write_text(
            legacy_lock, encoding="utf-8"
        )
    (root / "Dockerfile").write_text(dockerfile, encoding="utf-8")
    if mike_dockerfile is None:
        mike_dockerfile = dockerfile + f"RUN pip install {FORK}\n"
    (root / "Dockerfile.mike").write_text(mike_dockerfile, encoding="utf-8")


#: Deterministic stand-in for the running environment, matching the fixture's declared pins.
#: The real lookup would make the tests depend on whatever this environment has installed.
INSTALLED = {
    "zensical": "0.1.2",
    "pymdown-extensions": "13.1",
    "pygments": "2.21.0",
    "beautifulsoup4": "4.15.0",
    "mike": "2.2.0+zensical-0.1.0",
}


def pins_of(root, installed=INSTALLED):
    return check_pins(root, installed_version=installed.get)


def by_distribution(checks):
    return {check.detail.split(" ")[0]: check for check in checks}


def test_agreeing_pins_pass_for_every_distribution(tmp_path):
    write_repo(tmp_path)

    checks = pins_of(tmp_path)

    assert len(checks) == len(PINNED_DISTRIBUTIONS)
    assert [check.detail for check in checks if not check.ok] == []


def test_the_fork_of_mike_is_pinned_by_its_commit(tmp_path):
    write_repo(tmp_path)

    assert by_distribution(pins_of(tmp_path))["mike"].detail == f"mike {SHA} everywhere"


def test_a_fork_commit_that_drifted_in_a_dockerfile_fails(tmp_path):
    other = FORK.replace(SHA, "f" * 40)
    write_repo(tmp_path, mike_dockerfile=DOCKERFILE + f"RUN pip install {other}\n")

    result = by_distribution(pins_of(tmp_path))

    assert not result["mike"].ok
    assert "Dockerfile.mike=" + "f" * 40 in result["mike"].detail


def test_a_drifted_installed_distribution_fails(tmp_path):
    write_repo(tmp_path)

    result = by_distribution(pins_of(tmp_path, {**INSTALLED, "pygments": "2.22.0"}))

    assert not result["pygments"].ok
    assert "installed=2.22.0" in result["pygments"].detail


def test_a_drifted_dockerfile_pin_fails_that_distribution_only(tmp_path):
    drifted = DOCKERFILE.replace("zensical==0.1.2", "zensical==0.2.0")
    write_repo(tmp_path, dockerfile=drifted)

    result = by_distribution(pins_of(tmp_path))

    assert not result["zensical"].ok
    assert "disagree" in result["zensical"].detail
    assert result["pygments"].ok


def test_pyproject_disagreeing_with_itself_fails(tmp_path):
    write_repo(
        tmp_path,
        pyproject=PYPROJECT.replace('"pygments==2.21.0",', '"pygments==2.18.0",', 1),
    )

    result = by_distribution(pins_of(tmp_path))

    assert not result["pygments"].ok


def test_a_distribution_missing_from_pyproject_fails(tmp_path):
    write_repo(
        tmp_path,
        pyproject=PYPROJECT.replace(f"mike @ {FORK}", "requests==1.0"),
        mike_dockerfile=DOCKERFILE,
    )

    result = by_distribution(pins_of(tmp_path))

    assert not result["mike"].ok
    assert "not pinned" in result["mike"].detail


def test_a_lock_lagging_a_pyproject_pin_fails_that_distribution_only(tmp_path):
    write_repo(
        tmp_path,
        pyproject=PYPROJECT.replace("beautifulsoup4==4.15.0", "beautifulsoup4==4.16.0"),
        dockerfile=DOCKERFILE.replace("beautifulsoup4==4.15.0", "beautifulsoup4==4.16.0"),
    )

    result = by_distribution(pins_of(tmp_path, {**INSTALLED, "beautifulsoup4": "4.16.0"}))

    assert not result["beautifulsoup4"].ok
    assert "publish-tool/requirements-publish.txt=4.15.0" in result["beautifulsoup4"].detail
    assert result["pygments"].ok


def test_a_distribution_missing_from_the_lock_fails(tmp_path):
    write_repo(tmp_path, lock=LOCK.replace(f"mike @ {FORK}", "requests==1.0"))

    result = by_distribution(pins_of(tmp_path))

    assert not result["mike"].ok
    assert "not in publish-tool/requirements-publish.txt" in result["mike"].detail


def test_no_lock_file_is_not_compared(tmp_path):
    write_repo(tmp_path, lock=None)

    assert [check.detail for check in pins_of(tmp_path) if not check.ok] == []


LEGACY = """
build-mkdocs = [
    "mike==2.2.0",
    "mkdocs==1.6.1",
    "pymdown-extensions==12.3",
    "mkdocs-material[imaging]==9.8.0",
    "pygments==2.21.0",
    "mkdocs-glightbox==0.5.3",
    "mkdocs-llmstxt==0.5.1",
    "mkdocs-rss-plugin==1.19.0",
    "gitpython==3.1.62",
]
"""
LEGACY_LOCK = lock_of(
    (
        "gitpython==3.1.62",
        "mike==2.2.0",
        "mkdocs==1.6.1",
        "mkdocs-glightbox==0.5.3",
        "mkdocs-llmstxt==0.5.1",
        "mkdocs-material==9.8.0",
        "mkdocs-rss-plugin==1.19.0",
        "pygments==2.21.0",
        "pymdown-extensions==12.3",
    )
)


def test_the_mkdocs_toolchain_is_checked_against_its_own_lock(tmp_path):
    write_repo(tmp_path, pyproject=PYPROJECT + LEGACY, legacy_lock=LEGACY_LOCK)

    checks = pins_of(tmp_path)

    assert len(checks) == len(PINNED_DISTRIBUTIONS) + len(LEGACY_DISTRIBUTIONS)
    assert [check.detail for check in checks if not check.ok] == []


def test_the_mkdocs_toolchain_lock_lagging_fails(tmp_path):
    write_repo(
        tmp_path,
        pyproject=PYPROJECT + LEGACY,
        legacy_lock=LEGACY_LOCK.replace("mkdocs-material==9.8.0", "mkdocs-material==9.7.7"),
    )

    failed = [check.detail for check in pins_of(tmp_path) if not check.ok]

    assert len(failed) == 1
    assert failed[0].startswith("mkdocs toolchain: mkdocs-material versions disagree")


def test_run_checks_outside_a_repository_is_fatal():
    from ovweb.doctor import run_checks

    checks = run_checks(repo=None, repo_root=None, pins_only=True)

    assert [check.ok for check in checks] == [False]
    assert checks[0].fatal
    assert "not inside a git repository" in checks[0].detail


def test_site_url_agreement_reads_mkdocs_yml_from_the_checkout(tmp_path, config):
    from ovweb.doctor import _check_site_url_agreement

    (tmp_path / "mkdocs.yml").write_text("site_url: https://example.invalid\n", encoding="utf-8")
    drifted = _check_site_url_agreement(config, repo_root=tmp_path)
    assert drifted is not None and not drifted.ok

    (tmp_path / "mkdocs.yml").write_text(f"site_url: {config.layout.site_url}\n", encoding="utf-8")
    agreeing = _check_site_url_agreement(config, repo_root=tmp_path)
    assert agreeing is not None and agreeing.ok

    missing = _check_site_url_agreement(config, repo_root=tmp_path / "elsewhere")
    assert missing is not None and not missing.ok


# -- the version branches' copies of the build inputs ---------------------------------------


HOOK = "publish-tool/pygments_fence_title_hook.py"
PREPROCESS = "publish-tool/llmstxt_preprocess.py"
#: Two of the production entries, so the tests describe the mechanism rather than the list.
FILES = ((HOOK, "3.0"), (PREPROCESS, "3.4"))


def blob(text: str) -> str:
    return hashlib.sha1(text.encode()).hexdigest()


class BranchRepo:
    """Version branches holding whatever `files` says ({branch: {path: text}}), read offline.

    Answers `hash-object` for the checkout's file and `rev-parse ref:path` for a branch's, both as
    blob ids of the text, which is all the check compares.
    """

    remote = "origin"

    def __init__(self, files):
        self.files = files

    def local_branches(self):
        return [*self.files, "main"]

    def read(self, *args):
        if args[0] == "hash-object":
            return blob(Path(args[1]).read_text(encoding="utf-8"))
        if args[0] == "rev-parse":
            ref, path = args[-1].split(":", 1)
            try:
                return blob(self.files[ref.removeprefix("origin/")][path])
            except KeyError:
                raise GitError(f"{args[-1]} does not exist") from None
        raise GitError("offline")


def checkout(root, *, hook="hook v2", preprocess="preprocess v2"):
    (root / "publish-tool").mkdir(exist_ok=True)
    (root / HOOK).write_text(hook, encoding="utf-8")
    (root / PREPROCESS).write_text(preprocess, encoding="utf-8")
    return root


def by_file(checks):
    return {check.detail.split(" ")[0]: check for check in checks}


def test_matching_copies_pass_and_name_the_branches_compared(tmp_path):
    repo = BranchRepo(
        {
            "3.8": {HOOK: "stale", PREPROCESS: "stale"},
            "3.7": {HOOK: "hook v2", PREPROCESS: "preprocess v2"},
            "3.4": {HOOK: "hook v2", PREPROCESS: "preprocess v2"},
            "3.0": {HOOK: "hook v2"},
        }
    )

    result = by_file(check_branch_files(repo, checkout(tmp_path), files=FILES))

    assert result[HOOK].ok and result[HOOK].detail.endswith("3.7, 3.4, 3.0")
    assert result[PREPROCESS].ok and result[PREPROCESS].detail.endswith("3.7, 3.4")


def test_the_newest_version_branch_is_not_compared(tmp_path):
    """`publish latest` rebases it onto main, so its copy is replaced on every publish."""
    repo = BranchRepo(
        {"3.8": {HOOK: "stale"}, "3.7": {HOOK: "hook v2", PREPROCESS: "preprocess v2"}}
    )

    assert all(check.ok for check in check_branch_files(repo, checkout(tmp_path), files=FILES))


def test_a_branch_whose_copy_differs_fails_that_file_only(tmp_path):
    repo = BranchRepo(
        {
            "3.8": {},
            "3.5": {HOOK: "hook v1", PREPROCESS: "preprocess v2"},
            "3.4": {HOOK: "hook v2", PREPROCESS: "preprocess v2"},
        }
    )

    result = by_file(check_branch_files(repo, checkout(tmp_path), files=FILES))

    assert not result[HOOK].ok
    assert "differs on 3.5" in result[HOOK].detail
    assert result[HOOK].fatal
    assert result[PREPROCESS].ok


def test_a_branch_missing_the_file_fails_it(tmp_path):
    repo = BranchRepo(
        {"3.8": {}, "3.6": {HOOK: "hook v2"}, "3.5": {HOOK: "hook v2", PREPROCESS: "x"}}
    )

    result = by_file(check_branch_files(repo, checkout(tmp_path), files=FILES))

    assert not result[PREPROCESS].ok
    assert "differs on 3.5" in result[PREPROCESS].detail
    assert "missing on 3.6" in result[PREPROCESS].detail


def test_branches_older_than_a_file_are_not_asked_for_it(tmp_path):
    """3.0–3.3 have no llmstxt plugin, so the preprocess is not theirs to carry."""
    repo = BranchRepo({"3.8": {}, "3.3": {HOOK: "hook v2"}, "3.0": {HOOK: "hook v2"}})

    result = by_file(check_branch_files(repo, checkout(tmp_path), files=FILES))

    assert result[HOOK].ok
    assert result[PREPROCESS].ok and not result[PREPROCESS].fatal


def test_a_file_missing_from_the_checkout_is_fatal(tmp_path):
    repo = BranchRepo({"3.8": {}, "3.7": {HOOK: "hook v2"}})

    result = by_file(check_branch_files(repo, tmp_path, files=FILES))

    assert not result[HOOK].ok and "missing from this checkout" in result[HOOK].detail


def test_no_past_version_branch_is_not_an_error(tmp_path):
    (check,) = check_branch_files(BranchRepo({"3.8": {}}), checkout(tmp_path), files=FILES)

    assert check.ok and not check.fatal
