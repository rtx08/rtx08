#!/usr/bin/env python3
"""Generate the live GitHub contribution-streak panel."""

from datetime import date, datetime, timedelta, timezone
from html import escape
import json
import os
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

from profile_config import USERNAME

OWNER = USERNAME
ROOT = Path(__file__).resolve().parents[1]


def fetch_calendar():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        try:
            token = subprocess.check_output(
                ["gh", "auth", "token"],
                text=True,
                stderr=subprocess.PIPE,
            ).strip()
        except FileNotFoundError as exc:
            raise RuntimeError(
                "GITHUB_TOKEN is unset and GitHub CLI (gh) is not installed. "
                "Install gh and run `gh auth login`."
            ) from exc
        except subprocess.CalledProcessError as exc:
            detail = exc.stderr.strip() or "GitHub CLI authentication failed."
            raise RuntimeError(
                f"GITHUB_TOKEN is unset and `gh auth token` failed: {detail}"
            ) from exc
        if not token:
            raise RuntimeError(
                "GITHUB_TOKEN is unset and `gh auth token` returned an empty token. "
                "Run `gh auth login`."
            )
    now = datetime.now(timezone.utc)
    start = now.date() - timedelta(days=365)
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }
    """
    payload = {"query": query, "variables": {
        "login": OWNER,
        "from": datetime.combine(start, datetime.min.time(), timezone.utc).isoformat(),
        "to": now.isoformat(),
    }}
    request = Request("https://api.github.com/graphql",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {token}",
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json",
                 "User-Agent": "RTX08-profile-contribution-streak"},
        method="POST")
    with urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError(f"Could not read contribution calendar: {result.get('errors', result)}")
    calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [{"date": date.fromisoformat(d["date"]), "count": d["contributionCount"]}
            for week in calendar["weeks"] for d in week["contributionDays"]]
    return days, calendar["totalContributions"]


def metrics(days):
    counts = {d["date"]: d["count"] for d in days}
    today = datetime.now(timezone.utc).date()
    anchor = today if counts.get(today, 0) else today - timedelta(days=1)
    current, cursor = 0, anchor
    while counts.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    longest = run = 0
    previous = None
    for item in days:
        day = item["date"]
        if previous is not None and day != previous + timedelta(days=1):
            run = 0
        run = run + 1 if item["count"] else 0
        longest = max(longest, run)
        previous = day
    return current, longest, counts


def render(days, total, dark):
    if dark:
        bg, surface, border = "#090D08", "#202A21", "#344B32"
        primary, secondary, muted = "#C4E6A0", "#9ACB78", "#58734A"
        levels = ("#202A21", "#344B32", "#344B32", "#344B32", "#344B32")
        shape_dot = "#344B32"
    else:
        bg, surface, border = "#F4F2E8", "#E9E8D7", "#BCC8AE"
        primary, secondary, muted = "#202A21", "#58734A", "#687B60"
        levels = ("#E9E8D7", "#D7DECD", "#BCC8AE", "#BCC8AE", "#BCC8AE")
        shape_dot = "#BCC8AE"
    current, longest, counts = metrics(days)
    today = datetime.now(timezone.utc).date()
    recent = [counts.get(today - timedelta(days=n), 0) for n in range(13, -1, -1)]
    peak = max(recent, default=0)
    lines = [
      '<svg xmlns="http://www.w3.org/2000/svg" width="418" height="160" viewBox="0 0 418 160" role="img" aria-label="GitHub contribution streak for @RTX08">',
      '<title>GitHub Contribution Streak — @RTX08</title>',
      f'<rect x="0.5" y="0.5" width="417" height="159" fill="{bg}" stroke="{border}"/>',
      f'<rect x="1" y="1" width="416" height="24" fill="{surface}"/>',
      f'<line x1="1" y1="25.5" x2="417" y2="25.5" stroke="{border}"/>',
      f'<circle cx="14" cy="13" r="3.2" fill="{shape_dot}"/><circle cx="25" cy="13" r="3.2" fill="{shape_dot}"/><circle cx="36" cy="13" r="3.2" fill="{shape_dot}"/>',
      f'<text x="49" y="16.5" font-family="monospace" font-size="10" font-weight="700" fill="{primary}">[contribution streak]</text>',
      f'<text x="404" y="16.5" text-anchor="end" font-family="monospace" font-size="9.5" fill="{muted}">@RTX08</text>',
      f'<text x="18" y="48" font-family="monospace" font-size="8.5" font-weight="700" letter-spacing=".7" fill="{muted}">CURRENT STREAK</text>',
      f'<text x="16" y="99" font-family="monospace" font-size="43" font-weight="800" fill="{primary}">{current}</text>',
      f'<text x="20" y="116" font-family="monospace" font-size="9" font-weight="700" fill="{secondary}">DAYS</text>',
      f'<line x1="174" y1="40" x2="174" y2="119" stroke="{border}"/>',
      f'<text x="194" y="49" font-family="monospace" font-size="8.5" font-weight="700" fill="{muted}">LONGEST / 1Y</text>',
      f'<text x="194" y="77" font-family="monospace" font-size="22" font-weight="800" fill="{primary}">{longest}</text>',
      f'<text x="194" y="91" font-family="monospace" font-size="8" fill="{muted}">DAYS</text>',
      f'<text x="300" y="49" font-family="monospace" font-size="8" font-weight="700" fill="{muted}">CONTRIBUTIONS / 1Y</text>',
      f'<text x="300" y="77" font-family="monospace" font-size="22" font-weight="800" fill="{primary}">{total:,}</text>',
      f'<text x="300" y="91" font-family="monospace" font-size="8" fill="{muted}">TOTAL</text>',
      f'<line x1="18" y1="126" x2="400" y2="126" stroke="{border}"/>',
      f'<text x="18" y="145" font-family="monospace" font-size="8" font-weight="700" fill="{muted}">LAST 14 DAYS</text>',
    ]
    for i, count in enumerate(recent):
        level = 0 if count == 0 else min(4, 1 + count * 4 // max(1, peak))
        height = 4 + level * 2.5
        lines.append(f'<rect x="{126+i*19}" y="{147-height:.1f}" width="13" height="{height:.1f}" fill="{levels[level]}" shape-rendering="crispEdges"/>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main():
    days, total = fetch_calendar()
    for mode, dark in (("dark", True), ("light", False)):
        (ROOT / f"assets/live-commit-streak-{mode}.svg").write_text(render(days, total, dark), encoding="utf-8")


if __name__ == "__main__":
    main()
