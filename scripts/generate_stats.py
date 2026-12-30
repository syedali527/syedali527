"""Generate self-hosted developer-mode htop/terminal GitHub stats SVG via GitHub REST API."""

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

    colors = ["#00ff88", "#38bdf8", "#fbbf24", "#34d399"]
    if top_langs:
        total_l = sum(v for _, v in top_langs)
        bar_parts = []
        legend_parts = []
        x_cur = 0.0
        total_w = 500.0
        for idx, (lang, cnt) in enumerate(top_langs):
            w = max(10.0, (cnt / total_l) * total_w)
            color = colors[idx % len(colors)]
            bar_parts.append(
                f'<rect x="{x_cur:.1f}" y="0" width="{w:.1f}" height="10" rx="3" fill="{color}"/>'
            )
            lx = idx * 126
            pct = round((cnt / total_l) * 100)
            legend_parts.append(
                f'<rect x="{lx}" y="22" width="8" height="8" rx="1" fill="{color}"/>'
                f'<text x="{lx + 14}" y="30" class="mono" font-size="11.5" fill="#d1fae5">{escape(lang)} {pct}%</text>'
            )
            x_cur += w
        lang_section = "".join(bar_parts) + "".join(legend_parts)
    else:
        lang_section = (
            '<rect x="0" y="0" width="500" height="10" rx="3" fill="#13221c"/>'
            '<rect x="0" y="0" width="160" height="10" rx="3" fill="#00ff88">'
            '<animate attributeName="width" values="110;260;110" dur="5s" repeatCount="indefinite"/>'
            "</rect>"
            '<text x="0" y="30" class="mono" font-size="11.5" fill="#94a3b8">'
            "indexing repos — language mix auto-refreshes daily"
            "</text>"
        )

    cards = [
        ("REPOS", str(public_repos), "#00ff88"),
        ("STARS", str(total_stars), "#fbbf24"),
        ("FOLLOWERS", str(followers), "#38bdf8"),
        ("FOLLOWING", str(following), "#34d399"),
    ]
    card_svg = []
    for i, (label, val, accent) in enumerate(cards):
        cx = 32 + i * 288
        card_svg.append(
            f'<g transform="translate({cx} 60)">'
            f'<rect width="270" height="86" rx="10" fill="#0a1411" stroke="{accent}" stroke-opacity="0.38"/>'
            f'<rect x="0" y="0" width="4" height="86" rx="2" fill="{accent}" opacity="0.85"/>'
            f'<text x="20" y="28" class="mono" font-size="10.5" fill="#6ee7b7" letter-spacing="1.4">$ gh --{label.lower()}</text>'
            f'<text x="20" y="65" class="mono" font-size="32" font-weight="700" fill="#f0fdf4">{val}</text>'
            f'<text x="250" y="28" text-anchor="end" class="mono" font-size="10" fill="{accent}">[OK]</text>'
            f"</g>"
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 226" width="1200" height="226" role="img" aria-label="Developer telemetry stats for {escape(USERNAME)}">
  <defs>
    <linearGradient id="stbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#050908"/>
      <stop offset="100%" stop-color="#07110e"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace; }}
    </style>
  </defs>
  <rect width="1200" height="226" rx="16" fill="url(#stbg)" stroke="#00ff88" stroke-opacity="0.34" stroke-width="1.4"/>
  <text x="32" y="36" class="mono" font-size="11.5" fill="#00ff88" letter-spacing="1.4">03_TELEMETRY.LOG // LIVE METRICS</text>
  <text x="1168" y="36" text-anchor="end" class="mono" font-size="10.5" fill="#64748b">@{escape(USERNAME)} • SYNCED {updated}</text>

  {"".join(card_svg)}

  <g transform="translate(32 168)">
    <text x="0" y="10" class="mono" font-size="10.5" fill="#6ee7b7" letter-spacing="1.2">LANG_MAP:</text>
    <g transform="translate(106 1)">
      {lang_section}
    </g>
    <text x="1136" y="10" text-anchor="end" class="mono" font-size="10.5" fill="#00ff88" letter-spacing="1.1">● CRON_ACTIVE</text>
  </g>
</svg>
"""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Updated {OUT_PATH}")


if __name__ == "__main__":
    main()
