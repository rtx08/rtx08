"""List the owner's public repositories (newest push first) for the cards and commits panels."""
from __future__ import annotations

import json
import os
from urllib.request import Request, urlopen

from profile_config import USERNAME

API = "https://api.github.com"


def api_json(path: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(f"{API}{path}", headers=headers), timeout=20) as response:
        return json.load(response)


def featured_repos(limit: int = 4) -> list[dict] | None:
    """Public, non-fork repositories, most recently pushed first (the profile repo itself is skipped).
    Returns None when the API cannot be reached, so callers can keep what is already rendered."""
    try:
        repos = api_json(f"/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed")
    except Exception as exc:  # network / rate limit: keep whatever is already rendered
        print(f"Could not list repositories: {exc}")
        return None
    keep = [r for r in repos
            if not r.get("private") and not r.get("fork") and not r.get("archived")
            and r["name"].lower() != USERNAME.lower()]
    keep.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    return keep[:limit]
