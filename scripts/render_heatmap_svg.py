"""Render the saved contribution calendar as a compact SVG card."""

import argparse
import html
import json
from datetime import date
from pathlib import Path


PALETTE = ("#182536", "#164e63", "#0e7490", "#0891b2", "#67e8f9")


def render_heatmap(data_path: Path, output_path: Path) -> None:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    weeks = data.get("weeks", [])
    total = int(data.get("total_contributions", 0))
    username = html.escape(data.get("username", "GitHub"))
    width = 1000
    height = 205
    cell = 11
    gap = 3
    step = cell + gap
    grid_width = max(0, len(weeks) * step - gap)
    left = (width - grid_width) / 2
    grid_top = 67
    elements = []

    for row, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        elements.append(
            '<text x="24" y="{}" class="weekday">{}</text>'.format(
                grid_top + row * step + 9, label
            )
        )

    previous_month = None
    for week_index, week in enumerate(weeks):
        for day in week.get("days", []):
            day_date = date.fromisoformat(day["date"])
            count = max(0, int(day.get("count", 0)))
            if day_date.day <= 7 and day_date.month != previous_month:
                elements.append(
                    '<text x="{:.1f}" y="57" class="month">{}</text>'.format(
                        left + week_index * step,
                        day_date.strftime("%b"),
                    )
                )
                previous_month = day_date.month
            level = 0 if count == 0 else min(4, 1 + (count - 1) // 3)
            x = left + week_index * step
            y = grid_top + day_date.weekday() * step
            title = "{}: {} contribution{}".format(
                day_date.isoformat(), count, "" if count == 1 else "s"
            )
            elements.append(
                '<rect x="{:.1f}" y="{}" width="{}" height="{}" rx="2" fill="{}"><title>{}</title></rect>'.format(
                    x,
                    y,
                    cell,
                    cell,
                    PALETTE[level],
                    html.escape(title),
                )
            )

    if not weeks:
        elements.append(
            '<text x="500" y="120" text-anchor="middle" class="empty">Run the profile-art workflow to load your contribution calendar.</text>'
        )

    legend = []
    legend_x = 760
    for level, color in enumerate(PALETTE):
        legend.append(
            '<rect x="{}" y="176" width="11" height="11" rx="2" fill="{}"/>'.format(
                legend_x + level * 17, color
            )
        )

    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">
  <title id="title">{username}'s GitHub contributions</title>
  <desc id="description">{total} contributions over the last year.</desc>
  <rect width="100%" height="100%" rx="18" fill="#0b1220"/>
  <rect x="1" y="1" width="998" height="203" rx="17" fill="none" stroke="#243449"/>
  <text x="24" y="34" class="heading">CONTRIBUTIONS / LAST 12 MONTHS</text>
  <text x="976" y="34" class="total" text-anchor="end">{total} contributions</text>
  <g font-family="Arial, sans-serif" font-size="10">{elements}</g>
  <text x="737" y="186" class="legend-label">Less</text>
  {legend}
  <text x="858" y="186" class="legend-label">More</text>
  <style>
    .heading {{ fill: #cbd5e1; font-weight: 700; letter-spacing: 1.5px; }}
    .total {{ fill: #7dd3fc; font-size: 13px; }}
    .month, .weekday, .legend-label, .empty {{ fill: #94a3b8; }}
    .month {{ font-size: 10px; }}
    .weekday {{ font-size: 9px; }}
    .empty {{ font-size: 13px; }}
  </style>
</svg>
""".format(
        width=width,
        height=height,
        username=username,
        total=total,
        elements="\n  ".join(elements),
        legend="\n  ".join(legend),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=Path("data/contributions.json"),
        help="contribution JSON (default: data/contributions.json)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("cards/heatmap.svg"),
        help="destination SVG (default: cards/heatmap.svg)",
    )
    args = parser.parse_args()
    try:
        render_heatmap(args.input, args.output)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print("Created {}".format(args.output))


if __name__ == "__main__":
    main()
