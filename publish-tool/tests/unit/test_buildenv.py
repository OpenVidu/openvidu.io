"""The build-time facts handed to Zensical through the environment."""

from __future__ import annotations

from datetime import UTC, datetime

import yaml

from ovweb.buildenv import build_env, github_facts, round_count

NOW = datetime(2026, 11, 19, 23, 59, tzinfo=UTC)


def fake_get(url: str) -> dict:
    if url.endswith("/releases/latest"):
        return {"tag_name": "v3.9.0"}
    return {"stargazers_count": 2160, "forks_count": 482}


def test_counts_are_rounded_as_material_does():
    assert [round_count(n) for n in (482, 999, 2160, 1000, 12345)] == [
        "482",
        "999",
        "2.2k",
        "1k",
        "12.3k",
    ]


def test_the_facts_come_from_the_repository_and_its_latest_release():
    assert github_facts(fake_get) == {
        "OVWEB_GITHUB_STARS": "2.2k",
        "OVWEB_GITHUB_FORKS": "482",
        "OVWEB_GITHUB_VERSION": "v3.9.0",
    }


def test_an_unreachable_api_leaves_the_facts_out_and_the_build_going():
    def failing(url: str) -> dict:
        raise OSError("no network")

    assert github_facts(failing) == {}
    assert build_env(now=NOW, get=failing) == {"OVWEB_BUILD_DATE": "2026-11-19 UTC"}


def test_the_build_date_stays_a_string_when_yaml_reads_it():
    """mkdocs.yml reads it with !ENV, which applies YAML's implicit types: a bare date would
    become a date object, which MiniJinja cannot slice."""
    value = build_env(now=NOW, fetch=False)["OVWEB_BUILD_DATE"]
    assert yaml.safe_load(value) == "2026-11-19 UTC"
