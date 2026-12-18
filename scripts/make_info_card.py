"""Generate the profile hero card as an SVG."""

import argparse
import html
from pathlib import Path


def make_info_card(
    username: str, name: str, tagline: str, output_path: Path
) -> None:
    safe_name = html.escape(name)
    safe_tagline = html.escape(tagline)
    safe_username = html.escape(username)
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="250" viewBox="0 0 1000 250" role="img" aria-labelledby="title description">
  <title id="title">Hey, I'm {name}</title>
  <desc id="description">{tagline}</desc>
  <defs>
    <linearGradient id="background" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#101c2c"/>
      <stop offset="1" stop-color="#0b1220"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#38bdf8"/>
      <stop offset="1" stop-color="#a78bfa"/>
    </linearGradient>
  </defs>
  <rect width="1000" height="250" rx="20" fill="url(#background)"/>
  <rect x="1" y="1" width="998" height="248" rx="19" fill="none" stroke="#26364a"/>
  <circle cx="850" cy="40" r="115" fill="#38bdf8" opacity=".06"/>
  <circle cx="930" cy="210" r="105" fill="#a78bfa" opacity=".07"/>
  <path d="M56 52h34" stroke="url(#accent)" stroke-width="4" stroke-linecap="round"/>
  <text x="56" y="84" fill="#8fa3b8" font-family="Arial, sans-serif" font-size="13" letter-spacing="3">BUILDING, LEARNING, ITERATING</text>
  <text x="54" y="145" fill="#f8fafc" font-family="Arial, sans-serif" font-size="46" font-weight="700">Hey, I'm {name}.</text>
  <text x="57" y="184" fill="#cbd5e1" font-family="Arial, sans-serif" font-size="21">{tagline}</text>
  <text x="57" y="222" fill="#7dd3fc" font-family="Consolas, monospace" font-size="15">@{username}</text>
  <text x="944" y="224" fill="#64748b" font-family="Arial, sans-serif" font-size="12" text-anchor="end">HELLO / WORLD</text>
</svg>
""".format(name=safe_name, tagline=safe_tagline, username=safe_username)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", default="heyrritesh")
    parser.add_argument("--name", default="Ritesh")
    parser.add_argument(
        "--tagline",
        default="Hey, I'm Ritesh — I build software and explore new ideas.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("cards/hero.svg"),
        help="destination SVG (default: cards/hero.svg)",
    )
    args = parser.parse_args()
    make_info_card(args.username, args.name, args.tagline, args.output)
    print("Created {}".format(args.output))


if __name__ == "__main__":
    main()
