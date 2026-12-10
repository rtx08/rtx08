#!/usr/bin/env python3
"""Generate the MinMax-styled latest-commits panel for the profile README."""

from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

from profile_config import USERNAME
from repos import featured_repos

OWNER = USERNAME
ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com/repos/{owner}/{repo}/commits?per_page=1"


def latest_commit(repo: str) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "RTX08-profile-latest-commits",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(API.format(owner=OWNER, repo=repo), headers=headers)
    try:
        with urlopen(request, timeout=20) as response:
            commits = json.load(response)
    except Exception:
        return None  # empty repository or temporary API error
    if not commits:
        return None

    commit = commits[0]
    metadata = commit["commit"]
    timestamp = metadata["author"].get("date") or metadata["committer"]["date"]
    date = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    subject = metadata["message"].splitlines()[0].strip()
    return {"repo": repo, "subject": subject, "date": date, "sha": commit["sha"][:7]}


def fit(text: str, limit: int = 48) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def render(commits: list[dict], dark: bool) -> str:
    if dark:
        bg, surface, border = "#090D08", "#202A21", "#344B32"
        primary, secondary, muted, amber = "#C4E6A0", "#9ACB78", "#58734A", "#D6A45D"
    else:
        bg, surface, border = "#F4F2E8", "#E9E8D7", "#BCC8AE"
        primary, secondary, muted, amber = "#202A21", "#58734A", "#687B60", "#A8793E"

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="418" height="160" viewBox="0 0 418 160" role="img" aria-label="Latest commits across selected repositories">',
        f'<rect x="0.5" y="0.5" width="417" height="159" fill="{bg}" stroke="{border}" stroke-width="1"/>',
        f'<rect x="1" y="1" width="416" height="24" fill="{surface}"/>',
        f'<line x1="1" y1="25.5" x2="417" y2="25.5" stroke="{border}" stroke-width="1"/>',
        f'<circle cx="14" cy="13" r="3.2" fill="{border}"/><circle cx="25" cy="13" r="3.2" fill="{border}"/><circle cx="36" cy="13" r="3.2" fill="{border}"/>',
        f'<text x="49" y="16.5" font-family="monospace" font-size="10" font-weight="700" fill="{primary}">[latest commits]</text>',
        f'<text x="403" y="16.5" text-anchor="end" font-family="monospace" font-size="9.5" fill="{muted}">@RTX08</text>',
    ]

    if not commits:
        lines.extend([
            f'<text x="16" y="62" font-family="monospace" font-size="10" fill="{primary}">no commits yet</text>',
            f'<text x="16" y="82" font-family="monospace" font-size="9" fill="{muted}">push to any repository and this panel fills itself</text>',
        ])

    for index, commit in enumerate(commits[:4]):
        top = 44 + index * 29
        date = commit["date"].astimezone(timezone.utc).strftime("%b %d")
        lines.extend([
            f'<text x="16" y="{top}" font-family="monospace" font-size="9" font-weight="700" fill="{secondary}">{escape(commit["repo"])}</text>',
            f'<text x="403" y="{top}" text-anchor="end" font-family="monospace" font-size="9" fill="{muted}">{date} UTC</text>',
            f'<text x="16" y="{top + 13}" font-family="monospace" font-size="10" fill="{primary}">{escape(fit(commit["subject"]))}</text>',
            f'<text x="403" y="{top + 13}" text-anchor="end" font-family="monospace" font-size="9" font-weight="700" fill="{amber}">{escape(commit["sha"])}</text>',
        ])
        if index < 3:
            lines.append(f'<line x1="16" y1="{top + 18}" x2="403" y2="{top + 18}" stroke="{border}" stroke-width="0.6"/>')

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main() -> None:
    found = (latest_commit(repo["name"]) for repo in (featured_repos(4) or []))
    commits = sorted((c for c in found if c), key=lambda item: item["date"], reverse=True)
    (ROOT / "assets/live-latest-commits-dark.svg").write_text(render(commits, True), encoding="utf-8")
    (ROOT / "assets/live-latest-commits-light.svg").write_text(render(commits, False), encoding="utf-8")


if __name__ == "__main__":
    main()
