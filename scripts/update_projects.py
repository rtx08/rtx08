#!/usr/bin/env python3
"""Build the four repository cards from the owner's latest public repositories."""
from __future__ import annotations

from html import escape
from pathlib import Path
import textwrap

from profile_config import USERNAME
from repos import featured_repos

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FONT = '"JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'

THEME = {
    "dark":  dict(bg="#090D08", bar="#202A21", line="#344B32", primary="#C4E6A0", secondary="#9ACB78", muted="#58734A"),
    "light": dict(bg="#FBFAF2", bar="#E9E8D7", line="#BCC8AE", primary="#202A21", secondary="#58734A", muted="#687B60"),
}


def fit(text: str, limit: int) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def card(index: int, repo: dict | None, mode: str) -> str:
    c = THEME[mode]
    if repo:
        name, lang = repo["name"], repo.get("language") or "—"
        url = f"github.com/{USERNAME}/{name}"
        desc = repo.get("description") or "No description yet."
        lic = (repo.get("license") or {}).get("spdx_id") or "No license"
        foot = f"{lang} · ★ {repo.get('stargazers_count', 0)} · Forks {repo.get('forks_count', 0)} · {lic}"
        right = lang
    else:
        name, right = "coming soon", "—"
        url = f"github.com/{USERNAME}"
        desc = "New repositories will appear here automatically."
        foot = "Create a public repository and this card fills itself"
    lines = textwrap.wrap(desc, 52)[:2] or [""]
    if len(textwrap.wrap(desc, 52)) > 2:
        lines[1] = fit(lines[1], 51) + "…" if not lines[1].endswith("…") else lines[1]
    desc_svg = "".join(
        f'<text x="16" y="{82 + 20 * i}" font-family=\'{FONT}\' font-size="11.5" fill="{c["secondary"]}">{escape(t)}</text>'
        for i, t in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="417" height="194" viewBox="0 0 417 194" role="img" aria-label="{escape(name)}">
  <rect x="0.5" y="0.5" width="416" height="193" fill="{c['bg']}" stroke="{c['line']}" stroke-width="1"/>
  <rect x="1" y="1" width="415" height="26" fill="{c['bar']}"/>
  <line x1="1" y1="27.5" x2="416" y2="27.5" stroke="{c['line']}" stroke-width="1"/>
  <circle cx="14" cy="14" r="3" fill="{c['line']}"/>
  <text x="24" y="17.5" font-family='{FONT}' font-size="10.5" font-weight="700" fill="{c['primary']}">[{index}] {escape(fit(name, 28))}</text>
  <text x="403" y="17.5" text-anchor="end" font-family='{FONT}' font-size="9.5" fill="{c['muted']}">{escape(right)}</text>
  <text x="16" y="54" font-family='{FONT}' font-size="10.5" fill="{c['secondary']}">&gt; {escape(fit(url, 48))}</text>
  {desc_svg}
  <line x1="14" y1="146" x2="403" y2="146" stroke="{c['line']}" stroke-width="1"/>
  <text x="16" y="170" font-family='{FONT}' font-size="10" fill="{c['muted']}">{escape(fit(foot, 56))}</text>
</svg>
'''


def main() -> None:
    repos = featured_repos(4)
    if repos is None:
        print("GitHub API unavailable; leaving existing cards untouched.")
        return
    for i in range(4):
        repo = repos[i] if i < len(repos) else None
        for mode in THEME:
            (ASSETS / f"card-{i + 1}-{mode}.svg").write_text(card(i + 1, repo, mode), encoding="utf-8")
    print(f"Built cards for {len(repos)} repositories.")


if __name__ == "__main__":
    main()
