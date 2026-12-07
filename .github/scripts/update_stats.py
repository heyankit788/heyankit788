"""Generate a GitHub-Dark Contribution Graph SVG from real GitHub contribution calendar data."""

from __future__ import annotations

import datetime as dt
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "heyankit788")
DISPLAY_NAME = os.environ.get("DISPLAY_NAME", "Ankit")
OUTPUT_PATH = Path(__file__).resolve().parents[2] / "assets" / "contribution-graph.svg"


def fetch_daily_contributions(username: str, days: int = 31) -> list[tuple[dt.date, int]]:
    today = dt.datetime.now(dt.timezone.utc).date()
    start_day = today - dt.timedelta(days=days - 1)
    counts_by_date: dict[str, int] = {}

    try:
        req = urllib.request.Request(
            f"https://github.com/users/{username}/contributions",
            headers={"User-Agent": f"{username}-profile-graph"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8")

        id_to_date: dict[str, str] = {}
        for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
            dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
            im = re.search(r'id="(contribution-day-component-\d+-\d+)"', tag)
            if dm and im:
                id_to_date[im.group(1)] = dm.group(1)

        for tid, text in re.findall(
            r'for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]+)<', html
        ):
            date_str = id_to_date.get(tid)
            if date_str:
                m = re.match(r"(\d+)\s+contribution", text.strip())
                counts_by_date[date_str] = int(m.group(1)) if m else 0
    except (urllib.error.URLError, TimeoutError, ValueError):
        pass

    series: list[tuple[dt.date, int]] = []
    for i in range(days):
        day = start_day + dt.timedelta(days=i)
        series.append((day, counts_by_date.get(day.isoformat(), 0)))
    return series


def build_smooth_path(points: list[tuple[float, float]]) -> str:
    if not points:
        return ""
    if len(points) == 1:
        return f"M {points[0][0]:.2f} {points[0][1]:.2f}"
    parts = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        cx = (x0 + x1) / 2.0
        parts.append(f"C {cx:.2f} {y0:.2f}, {cx:.2f} {y1:.2f}, {x1:.2f} {y1:.2f}")
    return " ".join(parts)


def render_graph_svg(series: list[tuple[dt.date, int]]) -> str:
    width = 960
    height = 350
    pad_left = 74
    pad_right = 38
    pad_top = 64
    pad_bottom = 66
    plot_w = width - pad_left - pad_right
    plot_h = height - pad_top - pad_bottom

    max_val = max((c for _, c in series), default=0)
    # Clean nice ceiling (multiples of 5, at least 10)
    y_max = max(10, ((max_val + 4) // 5) * 5)
    y_ticks = 5

    grid_lines = []
    y_labels = []
    for t in range(y_ticks + 1):
        val = int(round(y_max * t / y_ticks))
        y = pad_top + plot_h - (plot_h * t / y_ticks)
        grid_lines.append(
            f'<line x1="{pad_left}" y1="{y:.2f}" x2="{pad_left + plot_w}" y2="{y:.2f}" '
            f'stroke="#21262D" stroke-width="1" />'
        )
        y_labels.append(
            f'<text x="{pad_left - 12}" y="{y + 4:.2f}" text-anchor="end" fill="#8B949E" '
            f'font-family="\'Segoe UI\', Ubuntu, sans-serif" font-size="11">{val}</text>'
        )

    n = len(series)
    points: list[tuple[float, float]] = []
    x_labels = []
    v_lines = []
    for idx, (day, count) in enumerate(series):
        x = pad_left + (plot_w * idx / max(1, n - 1))
        y = pad_top + plot_h - (plot_h * count / y_max)
        points.append((x, y))
        v_lines.append(
            f'<line x1="{x:.2f}" y1="{pad_top}" x2="{x:.2f}" y2="{pad_top + plot_h}" '
            f'stroke="#161B22" stroke-width="1" />'
        )
        if idx % 2 == 0 or idx == n - 1:
            x_labels.append(
                f'<text x="{x:.2f}" y="{pad_top + plot_h + 22}" text-anchor="middle" fill="#8B949E" '
                f'font-family="\'Segoe UI\', Ubuntu, sans-serif" font-size="10.5">{day.day}</text>'
            )

    line_d = build_smooth_path(points)
    area_d = (
        f"{line_d} L {points[-1][0]:.2f} {pad_top + plot_h:.2f} "
        f"L {points[0][0]:.2f} {pad_top + plot_h:.2f} Z"
    )
    dots = "\n    ".join(
        f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.2" fill="#58A6FF" stroke="#0D1117" stroke-width="1.6"/>'
        for x, y in points
    )

    return f"""<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="areaFill" x1="0" y1="{pad_top}" x2="0" y2="{pad_top + plot_h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#58A6FF" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#58A6FF" stop-opacity="0.02"/>
    </linearGradient>
    <filter id="lineGlow" x="-10%" y="-20%" width="120%" height="140%">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="6" fill="#0D1117" stroke="#30363D" stroke-width="1"/>
  <text x="{width / 2:.1f}" y="34" text-anchor="middle" fill="#58A6FF" font-family="'Segoe UI', Ubuntu, sans-serif" font-size="16" font-weight="600">{DISPLAY_NAME}'s Contribution Graph</text>

  <!-- Grid -->
  {chr(10).join("  " + g for g in v_lines)}
  {chr(10).join("  " + g for g in grid_lines)}
  {chr(10).join("  " + l for l in y_labels)}
  {chr(10).join("  " + l for l in x_labels)}

  <!-- Axis Labels -->
  <text x="22" y="{pad_top + plot_h / 2:.1f}" text-anchor="middle" transform="rotate(-90 22 {pad_top + plot_h / 2:.1f})" fill="#8B949E" font-family="'Segoe UI', Ubuntu, sans-serif" font-size="12" font-weight="600">Contributions</text>
  <text x="{pad_left + plot_w / 2:.1f}" y="{height - 16}" text-anchor="middle" fill="#8B949E" font-family="'Segoe UI', Ubuntu, sans-serif" font-size="12" font-weight="600">Days</text>

  <!-- Area & Line -->
  <path d="{area_d}" fill="url(#areaFill)"/>
  <path d="{line_d}" fill="none" stroke="#58A6FF" stroke-width="2.6" stroke-linecap="round" filter="url(#lineGlow)"/>

  <!-- Points -->
  <g>
    {dots}
  </g>
</svg>
"""


def main() -> None:
    series = fetch_daily_contributions(USERNAME, days=31)
    svg = render_graph_svg(series)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
