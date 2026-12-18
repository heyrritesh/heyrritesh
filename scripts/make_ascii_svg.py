"""Render a photo as a compact ASCII-art SVG card."""

import argparse
import html
from pathlib import Path

from PIL import Image, ImageOps


def render_ascii_svg(input_path: Path, output_path: Path, columns: int) -> None:
    with Image.open(input_path) as source:
        image = ImageOps.exif_transpose(source)
        if "A" in image.getbands():
            rgba = image.convert("RGBA")
            background = Image.new("RGBA", rgba.size, "white")
            background.alpha_composite(rgba)
            image = background.convert("RGB")
        else:
            image = image.convert("RGB")

        rows = max(1, round(columns * image.height / image.width * 0.58))
        image = ImageOps.fit(
            image,
            (columns, rows),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        ).convert("L")

    characters = "@%#*+=-:. "
    palette = ("#e2e8f0", "#cbd5e1", "#94a3b8", "#64748b", "#475569")
    width = max(520, columns * 8 + 48)
    height = rows * 12 + 72
    left = (width - columns * 8) // 2
    top = 46

    lines = []
    for row in range(rows):
        pieces = []
        for column in range(columns):
            brightness = image.getpixel((column, row))
            char_index = round((255 - brightness) / 255 * (len(characters) - 1))
            color_index = min(len(palette) - 1, char_index * len(palette) // len(characters))
            char = html.escape(characters[char_index])
            pieces.append('<tspan fill="{}">{}</tspan>'.format(palette[color_index], char))
        baseline = top + row * 12
        lines.append(
            '<text x="{}" y="{}" xml:space="preserve">{}</text>'.format(
                left, baseline, "".join(pieces)
            )
        )

    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">
  <title id="title">ASCII portrait</title>
  <desc id="description">A GitHub avatar rendered as light ASCII characters on a dark card.</desc>
  <rect width="100%" height="100%" rx="18" fill="#0b1220"/>
  <rect x="1" y="1" width="{inner_width}" height="{inner_height}" rx="17" fill="none" stroke="#243449"/>
  <text x="24" y="28" fill="#7dd3fc" font-family="Arial, sans-serif" font-size="11" letter-spacing="2">PROFILE / PIXEL STUDY</text>
  <g font-family="Consolas, 'Courier New', monospace" font-size="12">{lines}</g>
</svg>
""".format(
        width=width,
        height=height,
        inner_width=width - 2,
        inner_height=height - 2,
        lines="\n  ".join(lines),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="source photo")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("cards/avatar-ascii.svg"),
        help="destination SVG (default: cards/avatar-ascii.svg)",
    )
    parser.add_argument("--columns", type=int, default=64, help="ASCII width (default: 64)")
    args = parser.parse_args()
    if args.columns < 8:
        parser.error("--columns must be at least 8")

    try:
        render_ascii_svg(args.input, args.output, args.columns)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("Created {}".format(args.output))


if __name__ == "__main__":
    main()
