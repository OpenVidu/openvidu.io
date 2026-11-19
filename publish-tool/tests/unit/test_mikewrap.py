"""Which mike builds a branch: the Zensical fork, or upstream mike with MkDocs."""

from __future__ import annotations

from ovweb.mikewrap import MKDOCS, ZENSICAL, builder_of, executable_for


def test_a_branch_declaring_hooks_builds_with_mkdocs(tmp_path):
    (tmp_path / "mkdocs.yml").write_text("site_name: x\nhooks:\n  - a.py\n", encoding="utf-8")
    assert builder_of(tmp_path) == MKDOCS


def test_a_branch_without_hooks_builds_with_zensical(tmp_path):
    (tmp_path / "mkdocs.yml").write_text(
        "site_name: x\n# Do NOT add a `hooks:` key back\nnav:\n  - Webhooks: w.md\n",
        encoding="utf-8",
    )
    assert builder_of(tmp_path) == ZENSICAL


def test_the_executables_can_be_pointed_elsewhere(monkeypatch):
    assert executable_for(ZENSICAL) == "mike"
    assert executable_for(MKDOCS) == "mike-mkdocs"
    monkeypatch.setenv("OVWEB_MIKE_MKDOCS", "/opt/mkdocs/bin/mike")
    assert executable_for(MKDOCS) == "/opt/mkdocs/bin/mike"
