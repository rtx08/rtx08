#!/usr/bin/env python3
"""Build side-by-side desktop and stacked mobile profile panels."""

from base64 import b64encode
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def image(path: Path, x: int, y: int, width: int, height: int) -> str:
    encoded = b64encode(path.read_bytes()).decode("ascii")
    return (f'<image x="{x}" y="{y}" width="{width}" height="{height}" '
            f'href="data:image/svg+xml;base64,{encoded}"/>')


def compose(name: str, left: str, right: str, width: int, height: int,
            mobile: bool, dark: bool) -> None:
    bg = "#090D08" if dark else "#F4F2E8"
    border = "#344B32" if dark else "#BCC8AE"
    if mobile:
        markup = image(ASSETS / left, 0, 0, 418, 160) + image(ASSETS / right, 0, 166, 418, 160)
        view_height = 326
    else:
        markup = image(ASSETS / left, 0, 0, 418, 160) + image(ASSETS / right, 428, 0, 418, 160)
        view_height = 160
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{view_height}" '
           f'viewBox="0 0 {width} {view_height}" role="img">'
           f'<rect width="100%" height="100%" fill="{bg}"/>'
           f'<rect x=".5" y=".5" width="{width-1}" height="{view_height-1}" fill="none" stroke="{border}"/>'
           f'{markup}</svg>')
    (ASSETS / name).write_text(svg + "\n", encoding="utf-8")


def cards(name: str, filenames: list[str], dark: bool, mobile: bool) -> None:
    bg = "#090D08" if dark else "#F4F2E8"
    border = "#344B32" if dark else "#BCC8AE"
    if mobile:
        width, height = 418, 4 * 194 + 30
        coords = [(0, i * 194) for i in range(4)]
    else:
        width, height = 846, 2 * 194 + 10
        coords = [(0, 0), (429, 0), (0, 204), (429, 204)]
    markup = "".join(image(ASSETS / filename, x, y, 417, 194)
                     for filename, (x, y) in zip(filenames, coords))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-label="Selected repositories">'
           f'<rect width="100%" height="100%" fill="{bg}"/>'
           f'<rect x=".5" y=".5" width="{width-1}" height="{height-1}" fill="none" stroke="{border}"/>'
           f'{markup}</svg>')
    (ASSETS / name).write_text(svg + "\n", encoding="utf-8")


for mode, dark in (("dark", True), ("light", False)):
    compose(f"mobile-stats-{mode}.svg",
            f"live-github-stats-{mode}.svg", f"live-commit-streak-{mode}.svg",
            418, 326, True, dark)
    compose(f"desktop-stats-{mode}.svg",
            f"live-github-stats-{mode}.svg", f"live-commit-streak-{mode}.svg",
            846, 160, False, dark)
    compose(f"mobile-activity-{mode}.svg",
            f"live-recent-activity-{mode}.svg", f"live-latest-commits-{mode}.svg",
            418, 326, True, dark)
    compose(f"desktop-activity-{mode}.svg",
            f"live-recent-activity-{mode}.svg", f"live-latest-commits-{mode}.svg",
            846, 160, False, dark)
    cards(f"mobile-projects-{mode}.svg",
          [f"card-1-{mode}.svg", f"card-2-{mode}.svg",
           f"card-3-{mode}.svg", f"card-4-{mode}.svg"], dark, True)
    cards(f"desktop-projects-{mode}.svg",
          [f"card-1-{mode}.svg", f"card-2-{mode}.svg",
           f"card-3-{mode}.svg", f"card-4-{mode}.svg"], dark, False)
print("Built responsive stats, activity, and project panels.")
