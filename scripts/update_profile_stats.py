#!/usr/bin/env python3
"""Generate accurate, daily refreshed GitHub profile statistics."""

from __future__ import annotations

from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

from profile_config import USERNAME, age_today

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com"


def api_json(path: str):
    # These endpoints expose public profile and repository metadata. No token
    # is needed, and avoiding GITHUB_TOKEN keeps the workflow permission-light.
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "RTX08-profile-stats",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(f"{API}{path}", headers=headers)
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def fetch_stats() -> dict[str, int]:
    user = api_json(f"/users/{USERNAME}")
    repositories = api_json(f"/users/{USERNAME}/repos?per_page=100&type=owner")
    public_repositories = [repo for repo in repositories if not repo.get("private", True)]
    return {
        "stars": sum(int(repo.get("stargazers_count", 0)) for repo in public_repositories),
        "repos": int(user["public_repos"]),
        "followers": int(user["followers"]),
    }


def render(stats: dict[str, int], dark: bool) -> str:
    if dark:
        bg, surface, border = "#090D08", "#202A21", "#344B32"
        primary, secondary, muted = "#C4E6A0", "#9ACB78", "#58734A"
        tile, guide = "#090D08", "#344B32"
        shape_dot = shape_mark = "#344B32"
    else:
        bg, surface, border = "#F4F2E8", "#E9E8D7", "#BCC8AE"
        primary, secondary, muted = "#202A21", "#58734A", "#687B60"
        tile, guide = "#FBFAF2", "#D7DECD"
        shape_dot = shape_mark = "#BCC8AE"

    values = (str(stats["stars"]), str(stats["repos"]), str(stats["followers"]), str(age_today()))
    labels = ("STARS", "PUBLIC REPOS", "FOLLOWERS", "AGE")
    xs = (16.0, 114.5, 213.0, 311.5)

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="418" height="160" viewBox="0 0 418 160" role="img" aria-label="Live GitHub profile statistics for @RTX08">',
        '<title>GitHub Profile Snapshot — @RTX08</title>',
        f'<rect x="0.5" y="0.5" width="417" height="159" fill="{bg}" stroke="{border}"/>',
        f'<rect x="1" y="1" width="416" height="24" fill="{surface}"/>',
        f'<line x1="1" y1="25.5" x2="417" y2="25.5" stroke="{border}"/>',
        f'<circle cx="14" cy="13" r="3.2" fill="{shape_dot}"/><circle cx="25" cy="13" r="3.2" fill="{shape_dot}"/><circle cx="36" cy="13" r="3.2" fill="{shape_dot}"/>',
        f'<text x="49" y="16.5" font-family="monospace" font-size="10" font-weight="700" fill="{primary}">[github stats]</text>',
        f'<text x="404" y="16.5" text-anchor="end" font-family="monospace" font-size="9.5" fill="{muted}">@RTX08</text>',
    ]

    for index, (x, label, value) in enumerate(zip(xs, labels, values)):
        dot = shape_dot
        lines.extend([
            f'<rect x="{x}" y="41" width="90.5" height="46" fill="{tile}" stroke="{guide}"/>',
            f'<rect x="{x + 8}" y="50" width="5" height="5" fill="{dot}" shape-rendering="crispEdges"/>',
            f'<text x="{x + 17}" y="55.5" font-family="monospace" font-size="7.8" font-weight="700" fill="{muted}">{escape(label)}</text>',
            f'<text x="{x + 8}" y="77" font-family="monospace" font-size="16.5" font-weight="800" fill="{primary}">{escape(value)}</text>',
        ])

    lines.extend([
        f'<line x1="16" y1="103" x2="402" y2="103" stroke="{border}"/>',
        f'<rect x="16" y="120" width="6" height="6" fill="{shape_mark}" shape-rendering="crispEdges"/>',
        f'<text x="27" y="126.5" font-family="monospace" font-size="9.5" fill="{primary}">CYBERSEC</text>',
        f'<rect x="145" y="120" width="6" height="6" fill="{shape_mark}" shape-rendering="crispEdges"/>',
        f'<text x="156" y="126.5" font-family="monospace" font-size="9.5" fill="{primary}">BOTS</text>',
        f'<rect x="245" y="120" width="6" height="6" fill="{shape_mark}" shape-rendering="crispEdges"/>',
        f'<text x="256" y="126.5" font-family="monospace" font-size="9.5" fill="{primary}">ANDROID</text>',
        f'<text x="402" y="145" text-anchor="end" font-family="monospace" font-size="8" fill="{muted}">PUBLIC PROFILE · DAILY SYNC</text>',
        "</svg>",
    ])
    return "\n".join(lines) + "\n"


def main() -> None:
    stats = fetch_stats()
    for mode, dark in (("dark", True), ("light", False)):
        path = ROOT / f"assets/live-github-stats-{mode}.svg"
        path.write_text(render(stats, dark), encoding="utf-8")
    print(f"Updated profile statistics: {stats}")


if __name__ == "__main__":
    main()
