"""Build-time facts the templates show, handed to Zensical as environment variables.

Zensical renders templates with MiniJinja and runs no MkDocs hooks, so a template can neither call
Python nor read a value a hook put in `config.extra`. `mkdocs.yml` reads these instead, with
`!ENV [NAME, ""]`, and :func:`build_env` computes them once per build:

* `OVWEB_BUILD_DATE` — the build day in UTC, as `YYYY-MM-DD UTC` (the suffix keeps YAML from
  turning it into a date object). The footer prints its year; the announcement bar compares it
  with its end date.
* `OVWEB_GITHUB_VERSION`, `OVWEB_GITHUB_STARS`, `OVWEB_GITHUB_FORKS` — the repository widget in
  the header (`overrides/partials/header.html`), fetched from api.github.com at build time so the
  visitor's browser contacts nobody. This was `github_facts_hook.py`. Set GITHUB_TOKEN to avoid
  the API's 60-requests-per-hour limit for anonymous calls. When the API cannot be reached the
  variables are left empty and the widget shows the repository name only; the build carries on.

A plain `zensical serve` sets none of them: the footer then has no year and the header widget no
counts, which is fine for a preview.
"""

from __future__ import annotations

import json
import os
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime

REPO = "OpenVidu/openvidu"
API = "https://api.github.com/repos/" + REPO


def _get(url: str) -> dict:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "openvidu.io-build"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.load(response)


def round_count(value: int) -> str:
    """Material's own number formatting (javascripts/utilities/round): 2160 -> 2.2k."""
    if value > 999:
        digits = 1 if (value - 950) % 1000 > 99 else 0
        return f"{(value + 0.000001) / 1000:.{digits}f}k"
    return str(value)


def github_facts(get: Callable[[str], dict] = _get) -> dict[str, str]:
    """`{version, stars, forks}` as display strings, or `{}` when GitHub cannot be reached."""
    try:
        repo = get(API)
        return {
            "OVWEB_GITHUB_STARS": round_count(repo["stargazers_count"]),
            "OVWEB_GITHUB_FORKS": round_count(repo["forks_count"]),
            "OVWEB_GITHUB_VERSION": get(API + "/releases/latest")["tag_name"],
        }
    except Exception:  # the facts are decoration; never fail the build
        return {}


def build_env(
    *, now: datetime | None = None, get: Callable[[str], dict] = _get, fetch: bool = True
) -> dict[str, str]:
    """The variables to add to the build's environment."""
    day = (now or datetime.now(UTC)).strftime("%Y-%m-%d")
    env = {"OVWEB_BUILD_DATE": f"{day} UTC"}
    if fetch:
        env.update(github_facts(get))
    return env
