#!/usr/bin/env python3
"""Generate the icon buttons (languages, tools, systems, contact) in the profile's terminal style."""
from pathlib import Path
from xml.sax.saxutils import escape

from icons_data import ICONS
from profile_config import TELEGRAM

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FONT = '"JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'

THEME = {
    "dark":  {"bg": "#090D08", "border": "#344B32", "text": "#C4E6A0"},
    "light": {"bg": "#FBFAF2", "border": "#BCC8AE", "text": "#202A21"},
}

# key: (label, icon, icon colour on dark, icon colour on light)
BUTTONS = {
    "python":   ("Python",              "python",   "#5FA3DA", "#3776AB"),
    "kotlin":   ("Kotlin",              "kotlin",   "#9A78FF", "#7F52FF"),
    "cpp":      ("C++",                 "cpp",      "#3C8DD0", "#00599C"),
    "html":     ("HTML",                "html",     "#E34F26", "#E34F26"),
    "css":      ("CSS",                 "css",      "#8A5CD6", "#663399"),
    "git":      ("Git",                 "git",      "#F05033", "#F03C2E"),
    "github":   ("GitHub",              "github",   "#F0F6F0", "#181717"),
    "vscode":   ("VS Code",             "vscode",   "#2FA3F2", "#007ACC"),
    "android":  ("Android Studio",      "android",  "#3DDC84", "#2E9E5E"),
    "cisco":    ("Cisco Packet Tracer", "cisco",    "#1BA0D7", "#1BA0D7"),
    "windows":  ("Windows",             "windows",  "#00ADEF", "#00ADEF"),
    "linux":    ("Linux",               "linux",    "#FCC624", "#B8920A"),
    "telegram": (f"Telegram @{TELEGRAM}", "telegram", "#26A5E4", "#1E96D1"),
}


def button(key: str, mode: str) -> str:
    label, icon, dark_color, light_color = BUTTONS[key]
    c = THEME[mode]
    color = dark_color if mode == "dark" else light_color
    viewbox, body = ICONS[icon]
    h, pad, size, gap = 30, 10, 16, 8
    w = pad + size + gap + round(len(label) * 6.9) + pad
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="{c['bg']}" stroke="{c['border']}" stroke-width="1"/>
  <svg x="{pad}" y="{(h - size) // 2}" width="{size}" height="{size}" viewBox="{viewbox}"><g fill="{color}">{body}</g></svg>
  <text x="{pad + size + gap}" y="19" font-family='{FONT}' font-size="11" font-weight="700" fill="{c['text']}">{escape(label)}</text>
</svg>
'''


def main() -> None:
    for key in BUTTONS:
        for mode in THEME:
            (ASSETS / f"btn-{key}-{mode}.svg").write_text(button(key, mode), encoding="utf-8")
    print(f"built {len(BUTTONS) * 2} buttons")


if __name__ == "__main__":
    main()
