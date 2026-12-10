#!/usr/bin/env python3
"""Rebuild the pixelated profile picture in the hero panel from your GitHub avatar.

Source order:
  1. assets/avatar.png (or .jpg)  - drop your own picture here to override
  2. https://github.com/<USERNAME>.png
If neither can be read, the picture already in the hero is left untouched.
"""
from __future__ import annotations

import re
import sys
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image

from profile_config import USERNAME

ASSETS = Path(__file__).resolve().parents[1] / "assets"
GRID = 24          # 24 x 24 pixels, drawn at scale(5) = 120 px
STEP = 28          # colour steps: the same coarse CRT-style palette as the original


def load_source() -> Image.Image | None:
    for name in ("avatar.png", "avatar.jpg", "avatar.jpeg"):
        path = ASSETS / name
        if path.is_file():
            return Image.open(path)
    try:
        request = Request(f"https://github.com/{USERNAME}.png?size=240", headers={"User-Agent": f"{USERNAME}-profile"})
        with urlopen(request, timeout=20) as response:
            return Image.open(BytesIO(response.read()))
    except Exception as exc:
        print(f"Could not download the avatar: {exc}")
        return None


def to_pixels(image: Image.Image) -> list[list[str]]:
    image = image.convert("RGBA")
    flat = Image.new("RGBA", image.size, (9, 13, 8, 255))
    flat.alpha_composite(image)
    side = min(flat.size)
    left, top = (flat.width - side) // 2, (flat.height - side) // 2
    small = flat.crop((left, top, left + side, top + side)).convert("RGB").resize((GRID, GRID), Image.Resampling.LANCZOS)
    rows = []
    for y in range(GRID):
        row = []
        for x in range(GRID):
            r, g, b = small.getpixel((x, y))
            row.append("#%02x%02x%02x" % tuple(min(252, round(v / STEP) * STEP) for v in (r, g, b)))
        rows.append(row)
    return rows


def placeholder() -> list[list[str]]:
    """A hooded-terminal silhouette, used until a real avatar can be fetched."""
    rows = [["#090d08"] * GRID for _ in range(GRID)]
    for y in range(GRID):
        for x in range(GRID):
            dx, dy = (x - 11.5) / 9.5, (y - 10.5) / 10.0
            hood = dx * dx + dy * dy <= 1
            fx, fy = (x - 11.5) / 5.6, (y - 12.5) / 6.4
            face = fx * fx + fy * fy <= 1
            shoulders = y >= 19 and abs(x - 11.5) <= 4 + (y - 19) * 2.6
            if hood:
                rim = dx * dx + dy * dy > 0.72
                rows[y][x] = "#344b32" if rim else "#202a21"
            if shoulders:
                rows[y][x] = "#202a21" if (x + y) % 5 else "#344b32"
            if face:
                rows[y][x] = "#000000"
    for x, y in ((9, 11), (10, 11), (13, 11), (14, 11)):      # eyes
        rows[y][x] = "#9acb78"
    for x in range(9, 15):                                      # prompt-style mouth: >_
        rows[16][x] = "#1c381c"
    rows[16][9], rows[17][10], rows[16][11] = "#c4e6a0", "#c4e6a0", "#c4e6a0"
    for x in (13, 14, 15):
        rows[17][x] = "#9acb78"
    return rows


def to_group(rows: list[list[str]]) -> str:
    runs: dict[str, list[str]] = {}
    for y, row in enumerate(rows):
        x = 0
        while x < GRID:
            colour, start = row[x], x
            while x < GRID and row[x] == colour:
                x += 1
            if colour != "#090d08":
                runs.setdefault(colour, []).append(f"M{start} {y}h{x - start}v1h-{x - start}z")
    paths = "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in runs.items())
    return f'<g transform="translate(90, 77) scale(5)" shape-rendering="crispEdges">{paths}</g>'


def patch(group: str) -> None:
    pattern = re.compile(r'<g transform="translate\(90, 77\) scale\(5\)" shape-rendering="crispEdges">.*?</g>', re.S)
    for mode in ("dark", "light"):
        path = ASSETS / f"hero-{mode}.svg"
        text = path.read_text(encoding="utf-8")
        new, n = pattern.subn(lambda _m: group, text)
        if n != 1:
            raise SystemExit(f"avatar block not found in {path.name}")
        path.write_text(new, encoding="utf-8")


def main() -> None:
    if "--placeholder" in sys.argv:
        patch(to_group(placeholder()))
        print("placeholder avatar written")
        return
    source = load_source()
    if source is None:
        return
    patch(to_group(to_pixels(source)))
    print("avatar pixelated")


if __name__ == "__main__":
    main()
