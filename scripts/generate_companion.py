#!/usr/bin/env python3
"""Composite the original-color animated mascot into the MinMax SVG panel."""

from __future__ import annotations

from io import BytesIO
from math import sqrt
from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SOURCE_GIF = ASSETS / "logo-ez.gif"
PANEL_SIZE = (846, 160)
ICON_BOX = (20, 40, 108, 128)
ICON_LIMIT = (80, 80)
MATTE = (255, 0, 255)
MATTE_CUTOFF = 30.0
MATTE_FADE = 105.0


def keyed_logo(frame: Image.Image) -> Image.Image:
    """Remove only the magenta source matte while preserving mascot colors."""
    image = frame.convert("RGBA")
    keyed = []

    for red, green, blue, alpha in image.getdata():
        distance = sqrt(
            (red - MATTE[0]) ** 2
            + (green - MATTE[1]) ** 2
            + (blue - MATTE[2]) ** 2
        )

        if alpha == 0 or distance <= MATTE_CUTOFF:
            keyed.append((red, green, blue, 0))
            continue

        if distance < MATTE_FADE:
            matte_alpha = (distance - MATTE_CUTOFF) / (MATTE_FADE - MATTE_CUTOFF)
            inverse = 1.0 - matte_alpha
            red = round((red - MATTE[0] * inverse) / matte_alpha)
            green = round((green - MATTE[1] * inverse) / matte_alpha)
            blue = round((blue - MATTE[2] * inverse) / matte_alpha)
            alpha = round(alpha * matte_alpha)

        keyed.append((
            max(0, min(255, red)),
            max(0, min(255, green)),
            max(0, min(255, blue)),
            alpha,
        ))

    image.putdata(keyed)
    bounds = image.getchannel("A").getbbox()
    if bounds is None:
        raise RuntimeError("The companion GIF contains no visible pixels.")
    return image.crop(bounds)


def render_base(svg_path: Path) -> Image.Image:
    png = cairosvg.svg2png(
        url=str(svg_path),
        output_width=PANEL_SIZE[0],
        output_height=PANEL_SIZE[1],
    )
    return Image.open(BytesIO(png)).convert("RGBA")


def shared_palette(
    frames: list[Image.Image],
    logos: list[Image.Image],
    background: str,
) -> Image.Image:
    """Give mascot colors enough weight in one stable palette for every frame."""
    sample_width = PANEL_SIZE[0] // 3
    sample_height = PANEL_SIZE[1] // 3
    logo_samples = [
        ImageOps.contain(
            Image.alpha_composite(
                Image.new("RGBA", logo.size, tuple(int(background[i:i + 2], 16) for i in (1, 3, 5)) + (255,)),
                logo.convert("RGBA"),
            ).convert("RGB"),
            (ICON_LIMIT[0] * 3, ICON_LIMIT[1] * 3),
            method=Image.Resampling.LANCZOS,
        )
        for logo in logos
    ]
    logo_height = max(image.height for image in logo_samples)
    logo_width = max(image.width for image in logo_samples)
    samples = Image.new(
        "RGB",
        (sample_width + logo_width, (sample_height + logo_height) * len(frames)),
        (0, 0, 0),
    )

    for index, frame in enumerate(frames):
        panel_sample = frame.resize(
            (sample_width, sample_height),
            Image.Resampling.LANCZOS,
        )
        y = index * (sample_height + logo_height)
        samples.paste(panel_sample, (0, y))
        samples.paste(logo_samples[index], (sample_width, y))

    return samples.quantize(colors=256, method=Image.Quantize.MEDIANCUT)


def build_variant(
    mode: str,
    palette: dict[str, str],
    logo_frames: list[Image.Image],
    durations: list[int],
) -> None:
    base = render_base(ASSETS / f"bento-under-hero-r1-{mode}.svg")
    rgb_frames: list[Image.Image] = []

    for logo in logo_frames:
        frame = base.copy()
        draw = ImageDraw.Draw(frame)

        x1, y1, x2, y2 = ICON_BOX
        draw.rectangle(
            (x1, y1, x2, y2),
            fill=palette["surface"],
            outline=palette["border"],
            width=1,
        )

        icon = ImageOps.contain(
            logo,
            ICON_LIMIT,
            method=Image.Resampling.LANCZOS,
        )
        icon_x = x1 + (x2 - x1 - icon.width) // 2
        icon_y = y1 + (y2 - y1 - icon.height) // 2
        frame.alpha_composite(icon, (icon_x, icon_y))
        rgb_frames.append(frame.convert("RGB"))

    colors = shared_palette(rgb_frames, logo_frames, palette["surface"])
    frames = [
        frame.quantize(palette=colors, dither=Image.Dither.NONE)
        for frame in rgb_frames
    ]

    output = ASSETS / f"companion-{mode}.gif"
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=False,
        disposal=2,
    )

    check = Image.open(output)
    frame_count = getattr(check, "n_frames", 1)
    if check.size != PANEL_SIZE or frame_count != len(logo_frames) or frame_count < 2:
        raise RuntimeError(f"Generated companion is invalid: {output}")

    sample_count = min(12, frame_count)
    indices = sorted({round(i * (frame_count - 1) / max(1, sample_count - 1))
                      for i in range(sample_count)})
    thumb_size = (PANEL_SIZE[0] // 2, PANEL_SIZE[1] // 2)
    bg = tuple(int(palette["surface"][i:i + 2], 16) for i in (1, 3, 5))
    sheet = Image.new("RGB", (thumb_size[0] * 2, thumb_size[1] * ((len(indices) + 1) // 2)), bg)
    for cell, frame_index in enumerate(indices):
        check.seek(frame_index)
        thumb = check.convert("RGB").resize(thumb_size, Image.Resampling.LANCZOS)
        sheet.paste(thumb, ((cell % 2) * thumb_size[0], (cell // 2) * thumb_size[1]))
    sheet.save(Path("/tmp") / f"companion-frames-{mode}.png", optimize=True)
    check.seek(0)
    print(
        f"{output.relative_to(ROOT)}: {check.size}, "
        f"{check.n_frames} frames, {output.stat().st_size} bytes"
    )


def main() -> None:
    if not SOURCE_GIF.is_file():
        raise FileNotFoundError(SOURCE_GIF)

    source = Image.open(SOURCE_GIF)
    logo_frames: list[Image.Image] = []
    durations: list[int] = []

    for index in range(getattr(source, "n_frames", 1)):
        source.seek(index)
        logo_frames.append(keyed_logo(source.copy()))
        durations.append(max(60, int(source.info.get("duration", 100))))

    if len(logo_frames) < 2:
        raise RuntimeError("The companion source must be an animated GIF.")

    # Forward then reverse: the last frame meets the first without a hard reset.
    logo_frames = logo_frames + logo_frames[-2:0:-1]
    durations = durations + durations[-2:0:-1]

    palettes = {
        "dark": {
            "surface": "#202A21",
            "border": "#344B32",
        },
        "light": {
            "surface": "#FBFAF2",
            "border": "#D7DECD",
        },
    }

    for mode, panel_palette in palettes.items():
        build_variant(mode, panel_palette, logo_frames, durations)


if __name__ == "__main__":
    main()
