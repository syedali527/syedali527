"""Generate self-hosted GitHub stats SVG (assets/github-stats.svg) via GitHub REST API.

Uses GITHUB_TOKEN when available (automatically provided in GitHub Actions).
Falls back cleanly to public unauthenticated reads for public metrics.
"""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

USERNAME = os.environ.get("GH_USERNAME", "syedali527")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
OUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "github-stats.svg"


def _fetch_json(url: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "syedali527-profile-stats",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    user = _fetch_json(f"https://api.github.com/users/{USERNAME}")
    repos = _fetch_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")

    assert isinstance(user, dict)
    assert isinstance(repos, list)

    public_repos = int(user.get("public_repos", len(repos)))
    followers = int(user.get("followers", 0))
    following = int(user.get("following", 0))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos if isinstance(r, dict))

    lang_counts: dict[str, int] = {}
    for r in repos:
        if isinstance(r, dict) and r.get("language"):
            lang = str(r["language"])
            lang_counts[lang] = lang_counts.get(lang, 0) + 1

    top_langs = sorted(lang_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:4]
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    colors = ["#22d3ee", "#8b5cf6", "#34d399", "#60a5fa"]
    if top_langs:
        total_l = sum(v for _, v in top_langs)
        bar_parts = []
        legend_parts = []
        x_cur = 0.0
        total_w = 500.0
        for idx, (lang, cnt) in enumerate(top_langs):
            w = max(8.0, (cnt / total_l) * total_w)
            color = colors[idx % len(colors)]
            bar_parts.append(
                f'<rect x="{x_cur:.1f}" y="0" width="{w:.1f}" height="10" rx="5" fill="{color}"/>'
            )
            lx = idx * 126
            pct = round((cnt / total_l) * 100)
            legend_parts.append(
                f'<circle cx="{lx + 5}" cy="26" r="4" fill="{color}"/>'
                f'<text x="{lx + 15}" y="30" class="mono" font-size="11.5" fill="#cbd5e1">{escape(lang)} {pct}%</text>'
            )
            x_cur += w
        lang_section = "".join(bar_parts) + "".join(legend_parts)
    else:
        lang_section = (
            '<rect x="0" y="0" width="500" height="10" rx="5" fill="#1e293b"/>'
            '<rect x="0" y="0" width="175" height="10" rx="5" fill="#22d3ee">'
            '<animate attributeName="width" values="120;240;120" dur="5s" repeatCount="indefinite"/>'
            "</rect>"
            '<text x="0" y="30" class="mono" font-size="11.5" fill="#94a3b8">'
            "Building repositories — languages auto-update daily via GitHub Actions"
            "</text>"
        )

    cards = [
        ("PUBLIC REPOS", str(public_repos), "#22d3ee"),
        ("TOTAL STARS", str(total_stars), "#a78bfa"),
        ("FOLLOWERS", str(followers), "#34d399"),
        ("FOLLOWING", str(following), "#60a5fa"),
    ]
    card_svg = []
    for i, (label, val, accent) in enumerate(cards):
        cx = 36 + i * 286
        card_svg.append(
            f'<g transform="translate({cx} 62)">'
            f'<rect width="268" height="84" rx="14" fill="#0d1528" fill-opacity="0.88" stroke="{accent}" stroke-opacity="0.35"/>'
            f'<line x1="18" y1="0" x2="90" y2="0" stroke="{accent}" stroke-width="2" stroke-opacity="0.9"/>'
            f'<text x="20" y="30" class="mono" font-size="10.5" fill="#94a3b8" letter-spacing="1.4">{label}</text>'
            f'<text x="20" y="64" class="display" font-size="32" font-weight="700" fill="#f8fafc">{val}</text>'
            f'<circle cx="242" cy="26" r="4" fill="{accent}" opacity="0.85"/>'
            f"</g>"
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 226" width="1200" height="226" role="img" aria-label="Live GitHub metrics for {escape(USERNAME)}">
  <defs>
    <linearGradient id="stbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#060a14"/>
      <stop offset="100%" stop-color="#0d0920"/>
    </linearGradient>
    <linearGradient id="stborder" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0.48"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace; }}
      .display {{ font-family: 'Space Grotesk', 'Segoe UI', -apple-system, sans-serif; }}
    </style>
  </defs>
  <rect width="1200" height="226" rx="20" fill="url(#stbg)" stroke="url(#stborder)" stroke-width="1.4"/>
  <text x="36" y="38" class="mono" font-size="11.5" fill="#22d3ee" letter-spacing="2">03 // LIVE GITHUB TELEMETRY</text>
  <text x="1164" y="38" text-anchor="end" class="mono" font-size="10.5" fill="#64748b" letter-spacing="1.2">@{escape(USERNAME)} • SYNCED {updated}</text>

  {"".join(card_svg)}

  <g transform="translate(36 168)">
    <text x="0" y="10" class="mono" font-size="10.5" fill="#94a3b8" letter-spacing="1.4">LANGUAGE MIX</text>
    <g transform="translate(130 1)">
      {lang_section}
    </g>
    <text x="1128" y="10" text-anchor="end" class="mono" font-size="10.5" fill="#34d399" letter-spacing="1.2">● AUTO-REFRESH ACTIVE</text>
  </g>
</svg>
"""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Updated {OUT_PATH}")


if __name__ == "__main__":
    main()
