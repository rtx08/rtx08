#!/usr/bin/env python3
"""Generate compact phone layouts while keeping desktop artwork untouched."""

from io import BytesIO
from pathlib import Path
import cairosvg
from PIL import Image, ImageDraw, ImageOps
from profile_config import age_today, TELEGRAM
import xml.sax.saxutils as xml

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def colors(dark):
    return (("#090D08", "#202A21", "#344B32", "#C4E6A0", "#9ACB78", "#58734A")
            if dark else
            ("#F4F2E8", "#E9E8D7", "#BCC8AE", "#202A21", "#58734A", "#687B60"))


def shell(width, height, mode, title, right=""):
    bg, surface, border, primary, secondary, muted = colors(mode == "dark")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect x=".5" y=".5" width="{width-1}" height="{height-1}" fill="{bg}" stroke="{border}"/>
<rect x="1" y="1" width="{width-2}" height="28" fill="{surface}"/>
<circle cx="14" cy="15" r="3" fill="{border}"/><circle cx="25" cy="15" r="3" fill="{border}"/><circle cx="36" cy="15" r="3" fill="{border}"/>
<text x="49" y="19" font-family="monospace" font-size="12" font-weight="700" fill="{primary}">{xml.escape(title)}</text>
<text x="{width-14}" y="19" text-anchor="end" font-family="monospace" font-size="10" fill="{muted}">{xml.escape(right)}</text>'''


def save_svg(name, body):
    (ASSETS / name).write_text(body + "</svg>\n", encoding="utf-8")


def static_panels(mode):
    dark = mode == "dark"
    bg, surface, border, primary, secondary, muted = colors(dark)
    # Phone-first identity: no two-column squeeze, clear type, short readable rows.
    s = shell(418, 390, mode, "RTX08.exe", "PROFILE / 01")
    s += f'''<text x="20" y="62" font-family="monospace" font-size="12" fill="{muted}">rtx08@github ~ $ whoami</text>
<text x="20" y="98" font-family="monospace" font-size="27" font-weight="800" fill="{primary}">RTX08</text>
<text x="20" y="124" font-family="monospace" font-size="13" fill="{secondary}">Cybersecurity student · bots &amp; apps</text>
<line x1="20" y1="146" x2="398" y2="146" stroke="{border}"/>
<text x="20" y="174" font-family="monospace" font-size="11" font-weight="700" fill="{muted}">AGE</text>
<text x="20" y="196" font-family="monospace" font-size="13" fill="{primary}">{age_today()} years old</text>
<text x="20" y="234" font-family="monospace" font-size="11" font-weight="700" fill="{muted}">STACK</text>
<text x="20" y="256" font-family="monospace" font-size="13" fill="{primary}">Python · Kotlin · C++ · HTML · CSS</text>
<text x="20" y="294" font-family="monospace" font-size="11" font-weight="700" fill="{muted}">CONTACT</text>
<text x="20" y="316" font-family="monospace" font-size="13" fill="{primary}">Telegram @{TELEGRAM}</text>
<rect x="20" y="342" width="378" height="28" fill="{surface}" stroke="{border}"/>
<text x="32" y="361" font-family="monospace" font-size="12" font-weight="700" fill="{secondary}">STATUS: RUNNING  //  CYBER-POWERED</text>'''
    save_svg(f"mobile-hero-{mode}.svg", s)

    s = shell(418, 300, mode, "rtx08(1)", "MANUAL / 01")
    rows = [
        ("NAME", "RTX08.exe studies security, builds bots & apps."),
        ("SYNOPSIS", "rtx08 [--learn-security] [--build-bots]"),
        ("DESCRIPTION", "Cybersecurity student who writes Python"),
        ("", "bots and Kotlin Android apps."),
        ("ENVIRONMENT", "Windows · Linux · VS Code · Git"),
        ("BUGS", "Sleep is optional. Scope creep is a feature."),
        ("EXIT STATUS", "0: shipped. 1: one more feature."),
    ]
    y = 62
    for label, value in rows:
        if label:
            s += f'<text x="20" y="{y}" font-family="monospace" font-size="10" font-weight="700" fill="{muted}">{label}</text>'
        s += f'<text x="20" y="{y+19}" font-family="monospace" font-size="12" fill="{primary}">{xml.escape(value)}</text>'
        y += 34
    save_svg(f"mobile-manual-{mode}.svg", s)

    s = shell(418, 216, mode, "toolchain", "SECURITY FIRST")
    s += f'<text x="20" y="66" font-family="monospace" font-size="19" font-weight="800" fill="{primary}">Daily Drivers</text>'
    values = [("LANGUAGE", "Python"), ("SYSTEM", "Win · Linux"), ("IDE", "VS Code"), ("MOBILE", "Android Studio")]
    for i, (label, value) in enumerate(values):
        x = 20 + (i % 2) * 192
        y = 92 + (i // 2) * 54
        s += f'<rect x="{x}" y="{y}" width="182" height="42" fill="{surface}" stroke="{border}"/>'
        s += f'<text x="{x+10}" y="{y+15}" font-family="monospace" font-size="9" font-weight="700" fill="{muted}">{label}</text>'
        s += f'<text x="{x+10}" y="{y+32}" font-family="monospace" font-size="13" font-weight="700" fill="{primary}">{value}</text>'
    save_svg(f"mobile-toolchain-{mode}.svg", s)

    s = shell(418, 48, mode, "[04] REPOSITORIES", "AUTO")
    save_svg(f"mobile-work-header-{mode}.svg", s)
    s = shell(418, 48, mode, "[05] CONTRIBUTION ACTIVITY", "@RTX08")
    save_svg(f"mobile-activity-header-{mode}.svg", s)

    for key, title, right in (("lang", "[01] LANGUAGES", "PY · KT · C++ · WEB"),
                              ("tools", "[02] TOOLS & SYSTEMS", "GIT · IDE · OS"),
                              ("contact", "[03] CONTACT", "TELEGRAM")):
        save_svg(f"mobile-{key}-header-{mode}.svg", shell(418, 48, mode, title, right))

    # Mobile heartbeat keeps the identity and ECG at readable scale.
    s = shell(418, 64, mode, "RTX08", "SYSTEM ONLINE")
    stroke = secondary
    s += f'<path d="M 18 47 L 92 47 L 101 45 L 108 47 L 118 47 L 126 33 L 135 59 L 145 39 L 153 47 L 184 47 L 194 44 L 202 47 L 229 47 L 237 34 L 246 58 L 256 39 L 264 47 L 400 47" fill="none" stroke="{stroke}" stroke-width="2" stroke-linejoin="miter"/>'
    save_svg(f"mobile-heartbeat-{mode}.svg", s)


def mobile_companion(mode, source_frames, durations):
    dark = mode == "dark"
    bg, surface, border, primary, secondary, muted = colors(dark)
    svg = shell(418, 214, mode, "[companion]", "RTX08.EXE / ONLINE")
    svg += f'''<rect x="18" y="46" width="104" height="104" fill="{surface}" stroke="{border}"/>
<text x="140" y="68" font-family="monospace" font-size="21" font-weight="700" fill="{primary}">RTX08</text>
<text x="140" y="94" font-family="monospace" font-size="12" fill="{secondary}">Cyber-powered companion</text>
<text x="140" y="120" font-family="monospace" font-size="12" fill="{primary}">Always learning.</text>
<text x="140" y="139" font-family="monospace" font-size="12" fill="{primary}">Occasionally debugging.</text>
<line x1="18" y1="166" x2="400" y2="166" stroke="{border}"/>
<text x="20" y="190" font-family="monospace" font-size="11" fill="{muted}">CLASS: CYBER-DEV     STATUS: ONLINE</text></svg>'''
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=418, output_height=214)
    base = Image.open(BytesIO(png)).convert("RGBA")
    frames = []
    for logo in source_frames:
        frame = base.copy()
        icon = ImageOps.contain(logo, (88, 88), method=Image.Resampling.LANCZOS)
        frame.alpha_composite(icon, (26 + (88-icon.width)//2, 54 + (88-icon.height)//2))
        frames.append(frame.convert("RGB"))
    sampled = Image.new("RGB", (418, 214 * min(12, len(frames))))
    sample_count = min(12, len(frames))
    for index in range(sample_count):
        frame_index = round(index * (len(frames) - 1) / max(1, sample_count - 1))
        sampled.paste(frames[frame_index], (0, index * 214))
    palette = sampled.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    quantized = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    out = ASSETS / f"companion-mobile-{mode}.gif"
    quantized[0].save(out, save_all=True, append_images=quantized[1:], duration=durations,
                      loop=0, optimize=False, disposal=2)
    check = Image.open(out)
    if check.size != (418, 214) or check.n_frames != len(frames):
        raise RuntimeError(f"Invalid mobile companion animation: {out}")


def main():
    for mode in ("dark", "light"):
        static_panels(mode)

    source = Image.open(ASSETS / "logo-ez.gif")
    logos, durations = [], []
    from generate_companion import keyed_logo
    for index in range(getattr(source, "n_frames", 1)):
        source.seek(index)
        logos.append(keyed_logo(source.copy()))
        durations.append(max(60, int(source.info.get("duration", 100))))
    logos = logos + logos[-2:0:-1]
    durations = durations + durations[-2:0:-1]
    for mode in ("dark", "light"):
        mobile_companion(mode, logos, durations)
    print("Generated phone-first hero, companion, manual, headers, and toolchain.")
    

if __name__ == "__main__":
    main()
