"""Generate a dark-minimalist GitHub telemetry SVG card from live GitHub API data."""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "heyankit788")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUTPUT_PATH = Path(__file__).resolve().parents[2] / "assets" / "github-stats.svg"


def fetch_json(url: str) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-stats",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def format_member_since(iso_str: str) -> str:
    try:
        parsed = dt.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return parsed.strftime("%b %Y")
    except Exception:
        return "2026"


def render_svg(
    public_repos: int,
    total_stars: int,
    followers: int,
    member_since: str,
    updated_label: str,
) -> str:
    return f"""<svg width="1200" height="224" viewBox="0 0 1200 224" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="statsBg" x1="0" y1="0" x2="1200" y2="224" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0B0C10"/>
      <stop offset="100%" stop-color="#111319"/>
    </linearGradient>
    <linearGradient id="statsAccent" x1="0" y1="0" x2="1200" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0"/>
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#10B981" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="1198" height="222" rx="16" fill="url(#statsBg)" stroke="#27272A" stroke-width="1.5"/>
  <rect x="140" y="1" width="920" height="1.5" fill="url(#statsAccent)"/>

  <!-- Header -->
  <text x="34" y="38" fill="#A78BFA" font-family="'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="600" letter-spacing="1.4">03 / GITHUB TELEMETRY</text>
  <text x="34" y="66" fill="#FAFAFA" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="22" font-weight="700">Live Account Snapshot</text>

  <rect x="938" y="28" width="228" height="28" rx="14" fill="#14161E" stroke="#27272A" stroke-width="1"/>
  <circle cx="956" cy="42" r="3.5" fill="#10B981"/>
  <text x="968" y="46" fill="#A1A1AA" font-family="'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11">Synced · {updated_label}</text>

  <!-- Metric Cards -->
  <!-- Card 1: Public Repos -->
  <rect x="34" y="88" width="268" height="104" rx="12" fill="#14161E" stroke="#232630" stroke-width="1"/>
  <text x="56" y="116" fill="#71717A" font-family="'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="600" letter-spacing="0.8">PUBLIC REPOS</text>
  <text x="56" y="158" fill="#FAFAFA" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="34" font-weight="700">{public_repos}</text>
  <text x="56" y="178" fill="#38BDF8" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="12">Owned &amp; Forked</text>

  <!-- Card 2: Total Stars -->
  <rect x="322" y="88" width="268" height="104" rx="12" fill="#14161E" stroke="#232630" stroke-width="1"/>
  <text x="344" y="116" fill="#71717A" font-family="'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="600" letter-spacing="0.8">STARS EARNED</text>
  <text x="344" y="158" fill="#FAFAFA" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="34" font-weight="700">{total_stars}</text>
  <text x="344" y="178" fill="#F59E0B" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="12">Across Public Repos</text>

  <!-- Card 3: Followers -->
  <rect x="610" y="88" width="268" height="104" rx="12" fill="#14161E" stroke="#232630" stroke-width="1"/>
  <text x="632" y="116" fill="#71717A" font-family="'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="600" letter-spacing="0.8">FOLLOWERS</text>
  <text x="632" y="158" fill="#FAFAFA" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="34" font-weight="700">{followers}</text>
  <text x="632" y="178" fill="#10B981" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="12">GitHub Network</text>

  <!-- Card 4: Member Since -->
  <rect x="898" y="88" width="268" height="104" rx="12" fill="#14161E" stroke="#232630" stroke-width="1"/>
  <text x="920" y="116" fill="#71717A" font-family="'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="600" letter-spacing="0.8">MEMBER SINCE</text>
  <text x="920" y="158" fill="#FAFAFA" font-family="'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="32" font-weight="700">{member_since}</text>
  <text x="920" y="178" fill="#A78BFA" font-family="'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12">@{USERNAME}</text>
</svg>
"""


def main() -> None:
    try:
        user = fetch_json(f"https://api.github.com/users/{USERNAME}")
        repos = fetch_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
        public_repos = int(user.get("public_repos", 4))
        followers = int(user.get("followers", 1))
        total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos if isinstance(r, dict))
        member_since = format_member_since(str(user.get("created_at", "2026-04-25T00:08:02Z")))
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError):
        public_repos = 4
        total_stars = 0
        followers = 1
        member_since = "Apr 2026"

    now_utc = dt.datetime.now(dt.timezone.utc)
    updated_label = now_utc.strftime("%d %b %Y")
    svg = render_svg(public_repos, total_stars, followers, member_since, updated_label)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
