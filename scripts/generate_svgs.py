"""Generate developer-mode / computer-terminal 3D-styled animated SVGs for syedali527.

Pure Python stdlib — zero external dependencies.
"""

from __future__ import annotations

import math
import os
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _rot_xyz(pt: tuple[float, float, float], ax: float, ay: float, az: float) -> tuple[float, float, float]:
    x, y, z = pt
    cx, sx = math.cos(ax), math.sin(ax)
    y, z = y * cx - z * sx, y * sx + z * cx
    cy, sy = math.cos(ay), math.sin(ay)
    x, z = x * cy + z * sy, -x * sy + z * cy
    cz, sz = math.cos(az), math.sin(az)
    x, y = x * cz - y * sz, x * sz + y * cz
    return x, y, z


def _project(pt: tuple[float, float, float], cx: float, cy: float, scale: float, dist: float = 4.4) -> tuple[float, float, float]:
    x, y, z = pt
    f = dist / (dist - z)
    return cx + x * scale * f, cy + y * scale * f, z


def _build_3d_cube_wire(cx: float, cy: float, scale: float, stroke: str, dur: str = "14s") -> str:
    """True perspective-projected rotating 3D wireframe cube (for terminal hologram accent)."""
    verts = [
        (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
        (-1, -1,  1), (1, -1,  1), (1, 1,  1), (-1, 1,  1),
    ]
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    frames = 36
    kt = ";".join(f"{k / frames:.4f}" for k in range(frames + 1))
    proj_frames = []
    for k in range(frames + 1):
        t = k / frames
        ay = t * 2.0 * math.pi
        ax = 0.45 + 0.16 * math.sin(t * 2.0 * math.pi)
        az = 0.15 * math.cos(t * 2.0 * math.pi)
        proj_frames.append([_project(_rot_xyz(v, ax, ay, az), cx, cy, scale) for v in verts])

    parts: list[str] = []
    for i, j in edges:
        x1 = ";".join(f"{pf[i][0]:.1f}" for pf in proj_frames)
        y1 = ";".join(f"{pf[i][1]:.1f}" for pf in proj_frames)
        x2 = ";".join(f"{pf[j][0]:.1f}" for pf in proj_frames)
        y2 = ";".join(f"{pf[j][1]:.1f}" for pf in proj_frames)
        op = ";".join(f"{max(0.22, min(0.95, 0.52 + 0.28 * (pf[i][2] + pf[j][2]) * 0.5)):.2f}" for pf in proj_frames)
        parts.append(
            f'<line x1="{proj_frames[0][i][0]:.1f}" y1="{proj_frames[0][i][1]:.1f}" '
            f'x2="{proj_frames[0][j][0]:.1f}" y2="{proj_frames[0][j][1]:.1f}" '
            f'stroke="{stroke}" stroke-width="1.4" stroke-linecap="round" opacity="0.6">'
            f'<animate attributeName="x1" values="{x1}" keyTimes="{kt}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y1" values="{y1}" keyTimes="{kt}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" values="{x2}" keyTimes="{kt}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{y2}" keyTimes="{kt}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{op}" keyTimes="{kt}" dur="{dur}" repeatCount="indefinite"/>'
            f'</line>'
        )
    return "\n      ".join(parts)


def generate_hero_svg() -> None:
    # Perspective terminal PCB grid
    grid_lines: list[str] = []
    horizon_y = 266
    vp_x = 600
    for i in range(-12, 13):
        bx = vp_x + i * 115
        grid_lines.append(
            f'<line x1="{vp_x}" y1="{horizon_y}" x2="{bx}" y2="395" stroke="url(#gridFade)" stroke-width="1"/>'
        )
    h_lines: list[str] = []
    for k in range(7):
        delay = -k * 0.85
        h_lines.append(
            f'<line x1="0" y1="{horizon_y}" x2="1200" y2="{horizon_y}" stroke="#00ff88" stroke-width="1" opacity="0">'
            f'<animate attributeName="y1" values="266;274;288;312;346;392" keyTimes="0;0.2;0.4;0.6;0.8;1" dur="6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="266;274;288;312;346;392" keyTimes="0;0.2;0.4;0.6;0.8;1" dur="6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.14;0.28;0.38;0.28;0" keyTimes="0;0.2;0.45;0.75;0.92;1" dur="6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'</line>'
        )

    # Subtle falling matrix code glyphs in background
    rain_cols = [
        (82, 42, "01", 6.5, -0.4), (156, 30, "{}", 8.0, -2.1), (294, 52, "=>", 7.2, -1.3),
        (428, 38, "10", 9.0, -3.5), (562, 44, "/>", 6.8, -0.9), (668, 34, "0x", 7.8, -2.6),
        (760, 48, "fn", 8.6, -1.7), (1126, 40, "11", 7.4, -0.5), (1162, 60, ";", 6.2, -3.0),
    ]
    rain_svg = "\n    ".join(
        f'<text x="{rx}" y="{ry}" class="mono" font-size="11" fill="#00ff88" opacity="0.16">{txt}'
        f'<animate attributeName="y" values="{ry};{ry+195}" dur="{dur}s" begin="{bg}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0.26;0.12;0" dur="{dur}s" begin="{bg}s" repeatCount="indefinite"/>'
        f'</text>'
        for rx, ry, txt, dur, bg in rain_cols
    )

    holo_cube = _build_3d_cube_wire(cx=1092, cy=96, scale=28, stroke="#38bdf8", dur="13s")

    # Keycap grid rows for the isometric laptop keyboard
    keys = []
    for row in range(3):
        for col in range(8):
            kx = -60 + col * 15 - row * 4
            ky = 28 + row * 9
            keys.append(
                f'<polygon points="{kx},{ky} {kx+11},{ky-2} {kx+9},{ky+4} {kx-2},{ky+6}" '
                f'fill="#111a17" stroke="#00ff88" stroke-opacity="0.28" stroke-width="0.6"/>'
            )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 390" width="1200" height="390" role="img" aria-labelledby="heroTitle heroDesc">
  <title id="heroTitle">Syed Ali — Full-Stack Developer Terminal</title>
  <desc id="heroDesc">Developer-mode terminal hero banner with animated isometric 3D laptop displaying live code, holographic cube, and phosphor green matrix grid.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#050807"/>
      <stop offset="55%" stop-color="#08100d"/>
      <stop offset="100%" stop-color="#070c12"/>
    </linearGradient>
    <radialGradient id="glowGreen" cx="77%" cy="48%" r="36%">
      <stop offset="0%" stop-color="#00ff88" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#10b981" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#00ff88" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowAmber" cx="20%" cy="35%" r="42%">
      <stop offset="0%" stop-color="#f59e0b" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#f0fdf4"/>
      <stop offset="52%" stop-color="#6ee7b7"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>
    <linearGradient id="gridFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#00ff88" stop-opacity="0.02"/>
      <stop offset="60%" stop-color="#00ff88" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0.34"/>
    </linearGradient>
    <linearGradient id="borderGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#00ff88" stop-opacity="0.62"/>
      <stop offset="50%" stop-color="#1e293b" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.58"/>
    </linearGradient>
    <linearGradient id="screenGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#07120e"/>
      <stop offset="100%" stop-color="#0a1622"/>
    </linearGradient>
    <linearGradient id="deckGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#182220"/>
      <stop offset="100%" stop-color="#0c1210"/>
    </linearGradient>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="3.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1.5" fill="#00ff88" fill-opacity="0.025"/>
    </pattern>
    <clipPath id="clipCard">
      <rect x="2" y="2" width="1196" height="386" rx="18"/>
    </clipPath>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .role {{ opacity: 0; font-weight: 500; }}
      .r1 {{ animation: c1 12s infinite; opacity: 1; }}
      .r2 {{ animation: c2 12s infinite; }}
      .r3 {{ animation: c3 12s infinite; }}
      @keyframes c1 {{
        0%, 29% {{ opacity: 1; }}
        33%, 95% {{ opacity: 0; }}
        98%, 100% {{ opacity: 1; }}
      }}
      @keyframes c2 {{
        0%, 33% {{ opacity: 0; }}
        38%, 62% {{ opacity: 1; }}
        66%, 100% {{ opacity: 0; }}
      }}
      @keyframes c3 {{
        0%, 66% {{ opacity: 0; }}
        71%, 95% {{ opacity: 1; }}
        99%, 100% {{ opacity: 0; }}
      }}
      .blink {{ animation: blink 1s steps(1) infinite; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    </style>
  </defs>

  <g clip-path="url(#clipCard)">
    <rect width="1200" height="390" fill="url(#bg)"/>
    <rect width="1200" height="390" fill="url(#glowGreen)"/>
    <rect width="1200" height="390" fill="url(#glowAmber)"/>

    <!-- Background matrix code rain -->
    {rain_svg}

    <!-- Perspective Floor Grid -->
    <g opacity="0.88">
      {"".join(grid_lines)}
      {"".join(h_lines)}
      <line x1="0" y1="266" x2="1200" y2="266" stroke="#00ff88" stroke-opacity="0.34" stroke-width="1.2"/>
    </g>

    <!-- IDE Top Chrome Bar -->
    <rect width="1200" height="38" fill="#0b110f" fill-opacity="0.92"/>
    <line x1="0" y1="38" x2="1200" y2="38" stroke="#00ff88" stroke-opacity="0.22" stroke-width="1"/>
    <circle cx="24" cy="19" r="5" fill="#ef4444"/>
    <circle cx="42" cy="19" r="5" fill="#f59e0b"/>
    <circle cx="60" cy="19" r="5" fill="#10b981"/>
    <text x="86" y="23" class="mono" font-size="11.5" fill="#94a3b8">syedali527@dev-station: <tspan fill="#00ff88">~/portfolio</tspan> — zsh (webgl)</text>
    <text x="1174" y="23" text-anchor="end" class="mono" font-size="11" fill="#64748b">git:(<tspan fill="#fbbf24">main</tspan>) • 200 OK</text>

    <!-- Holographic Rotating 3D Code Cube -->
    <g filter="url(#glow)">
      {holo_cube}
    </g>

    <!-- 3D Isometric Animated Developer Laptop Rig -->
    <g transform="translate(922 198)">
      <animateTransform attributeName="transform" type="translate" values="922 198;922 189;922 198" dur="4.8s" repeatCount="indefinite"/>

      <!-- Floor glow halo under laptop -->
      <ellipse cx="0" cy="72" rx="145" ry="26" fill="#00ff88" opacity="0.12" filter="url(#glow)"/>

      <!-- Laptop Screen Lid -->
      <polygon points="-108,-112 108,-126 118,16 -96,24" fill="#182220" stroke="#00ff88" stroke-opacity="0.52" stroke-width="1.5"/>
      <!-- Inner Display Panel -->
      <polygon points="-98,-102 98,-114 106,8 -88,16" fill="url(#screenGrad)" stroke="#00ff88" stroke-opacity="0.3" stroke-width="1"/>
      <!-- Webcam LED -->
      <circle cx="0" cy="-114" r="2.2" fill="#00ff88"/>

      <!-- Live Code Lines on 3D Screen -->
      <g transform="translate(-76 -84) skewY(-3.4)">
        <text x="0" y="0" class="mono" font-size="9.5" fill="#64748b">01  <tspan fill="#f59e0b">const</tspan> <tspan fill="#38bdf8">dev</tspan> = &#123;</text>
        <text x="0" y="15" class="mono" font-size="9.5" fill="#64748b">02    <tspan fill="#e2e8f0">name:</tspan> <tspan fill="#00ff88">&quot;Syed Ali&quot;</tspan>,</text>
        <text x="0" y="30" class="mono" font-size="9.5" fill="#64748b">03    <tspan fill="#e2e8f0">mode:</tspan> <tspan fill="#00ff88">&quot;full-stack&quot;</tspan>,</text>
        <text x="0" y="45" class="mono" font-size="9.5" fill="#64748b">04    <tspan fill="#e2e8f0">render:</tspan> <tspan fill="#38bdf8">&quot;3D-WebGL&quot;</tspan>,</text>
        <text x="0" y="60" class="mono" font-size="9.5" fill="#64748b">05  &#125;;</text>
        <text x="0" y="79" class="mono" font-size="9" fill="#00ff88">$ npm run build<tspan class="blink"> █</tspan></text>
        <!-- Progress bar inside screen -->
        <rect x="0" y="88" width="142" height="3.5" rx="1.5" fill="#0f291e"/>
        <rect x="0" y="88" width="90" height="3.5" rx="1.5" fill="#00ff88">
          <animate attributeName="width" values="18;142;142;18" keyTimes="0;0.55;0.82;1" dur="5.2s" repeatCount="indefinite"/>
        </rect>
      </g>

      <!-- Laptop Keyboard Base -->
      <polygon points="-96,24 118,16 146,66 -126,74" fill="url(#deckGrad)" stroke="#00ff88" stroke-opacity="0.48" stroke-width="1.4"/>
      <!-- Front chamfer thickness -->
      <polygon points="-126,74 146,66 146,74 -126,82" fill="#0a0f0e" stroke="#00ff88" stroke-opacity="0.32" stroke-width="1"/>
      <!-- Keycaps -->
      <g transform="translate(-32 2)">
        {"".join(keys)}
      </g>
      <!-- Trackpad -->
      <polygon points="-16,58 34,56 38,68 -20,70" fill="#0d1714" stroke="#38bdf8" stroke-opacity="0.36" stroke-width="0.9"/>

      <!-- Floating Holo Tag: 200 OK -->
      <g transform="translate(-194 -68)">
        <animateTransform attributeName="transform" type="translate" values="-194 -68;-194 -76;-194 -68" dur="3.6s" repeatCount="indefinite"/>
        <rect width="78" height="28" rx="8" fill="#06120e" fill-opacity="0.92" stroke="#00ff88" stroke-opacity="0.65"/>
        <circle cx="13" cy="14" r="3" fill="#00ff88"/>
        <text x="23" y="18" class="mono" font-size="10" font-weight="600" fill="#a7f3d0">200 OK</text>
      </g>

      <!-- Floating Holo Tag: < /> -->
      <g transform="translate(108 18)">
        <animateTransform attributeName="transform" type="translate" values="108 18;108 10;108 18" dur="4.1s" repeatCount="indefinite"/>
        <rect width="66" height="28" rx="8" fill="#0a1220" fill-opacity="0.92" stroke="#fbbf24" stroke-opacity="0.7"/>
        <text x="33" y="18" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="#fcd34d">&lt; /&gt;</text>
      </g>
    </g>

    <!-- Left Developer Copy -->
    <g transform="translate(64 88)">
      <rect width="276" height="28" rx="6" fill="#061611" stroke="#00ff88" stroke-opacity="0.45"/>
      <circle cx="16" cy="14" r="4" fill="#00ff88">
        <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/>
      </circle>
      <text x="29" y="18" class="mono" font-size="11" fill="#6ee7b7" letter-spacing="1.1">STATUS: READY // FULL-STACK</text>
    </g>

    <text x="64" y="182" class="mono" font-size="56" font-weight="700" fill="url(#titleGrad)" letter-spacing="-1.5">&gt; Syed Ali_</text>
    <text x="66" y="216" class="mono" font-size="14.5" fill="#94a3b8"><tspan fill="#f59e0b">const</tspan> <tspan fill="#38bdf8">handle</tspan> = <tspan fill="#00ff88">&quot;@syedali527&quot;</tspan>; <tspan fill="#475569">// Software Developer</tspan></text>

    <!-- Cycling CLI Output -->
    <g transform="translate(66 254)">
      <text x="0" y="0" class="mono" font-size="16.5" fill="#00ff88">$</text>
      <g transform="translate(18 0)">
        <text class="mono role r1" font-size="16.5" fill="#e2e8f0">build --stack=full --ui=3d-webgl</text>
        <text class="mono role r2" font-size="16.5" fill="#e2e8f0">deploy --apps=modern --apis=clean</text>
        <text class="mono role r3" font-size="16.5" fill="#e2e8f0">ship --solutions=innovative --live</text>
      </g>
      <rect x="366" y="-13.5" width="9" height="17" rx="1.5" fill="#00ff88" class="blink"/>
    </g>

    <!-- CTA Command Pill -->
    <g transform="translate(64 296)">
      <rect width="406" height="40" rx="8" fill="#00ff88" fill-opacity="0.1" stroke="#00ff88" stroke-opacity="0.6"/>
      <text x="203" y="24.5" text-anchor="middle" class="mono" font-size="12.5" font-weight="600" fill="#6ee7b7">$ open https://syedali527.github.io</text>
    </g>

    <!-- Bottom Terminal Bar -->
    <rect y="358" width="1200" height="32" fill="#09100e" fill-opacity="0.92"/>
    <line x1="0" y1="358" x2="1200" y2="358" stroke="#00ff88" stroke-opacity="0.2" stroke-width="1"/>
    <text x="24" y="378" class="mono" font-size="10.5" fill="#6ee7b7">● MODE: DEVELOPER</text>
    <text x="200" y="378" class="mono" font-size="10.5" fill="#64748b">UTF-8  •  THREE.JS WEBGL  •  TYPESCRIPT  •  NODE.JS  •  PYTHON</text>
    <text x="1174" y="378" text-anchor="end" class="mono" font-size="10.5" fill="#fbbf24">Ln 1, Col 1  |  READY</text>

    <!-- Faint CRT scanline texture -->
    <rect width="1200" height="390" fill="url(#scanlines)" pointer-events="none"/>
  </g>

  <rect x="1.5" y="1.5" width="1197" height="387" rx="18" fill="none" stroke="url(#borderGrad)" stroke-width="1.5"/>
</svg>
"""
    (OUT_DIR / "hero-3d.svg").write_text(svg, encoding="utf-8")


def generate_tech_orbit_svg() -> None:
    ring1 = [
        ("React", "#38bdf8", 0.0),
        ("TypeScript", "#00ff88", 0.25),
        ("Next.js", "#e2e8f0", 0.50),
        ("Three.js", "#fbbf24", 0.75),
    ]
    ring2 = [
        ("Node.js", "#00ff88", 0.08),
        ("Python", "#fbbf24", 0.33),
        ("PostgreSQL", "#38bdf8", 0.58),
        ("Docker", "#34d399", 0.83),
    ]

    def orbit_nodes(items: list[tuple[str, str, float]], rx: float, ry: float, dur: float) -> str:
        out = []
        path = f"M {-rx:.0f},0 A {rx:.0f},{ry:.0f} 0 1,1 {rx:.0f},0 A {rx:.0f},{ry:.0f} 0 1,1 {-rx:.0f},0"
        for label, color, frac in items:
            begin = -frac * dur
            bw = max(84, len(label) * 8.6 + 30)
            out.append(
                f'<g>'
                f'<animateMotion dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path}"/>'
                f'<rect x="{-bw/2:.1f}" y="-14" width="{bw:.1f}" height="28" rx="6" '
                f'fill="#07100d" fill-opacity="0.95" stroke="{color}" stroke-opacity="0.72" stroke-width="1.2"/>'
                f'<rect x="{-bw/2 + 8:.1f}" y="-3" width="6" height="6" rx="1" fill="{color}"/>'
                f'<text x="5" y="4" text-anchor="middle" class="mono" font-size="11.2" font-weight="600" fill="#ecfdf5">{label}</text>'
                f'</g>'
            )
        return "\n      ".join(out)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 280" width="1200" height="280" role="img" aria-label="Developer Stack Circuit Visualizer">
  <defs>
    <linearGradient id="obg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#050908"/>
      <stop offset="100%" stop-color="#071014"/>
    </linearGradient>
    <radialGradient id="chipGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#00ff88" stop-opacity="0.26"/>
      <stop offset="60%" stop-color="#38bdf8" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#050908" stop-opacity="0"/>
    </radialGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace; }}
    </style>
  </defs>
  <rect width="1200" height="280" rx="16" fill="url(#obg)" stroke="#00ff88" stroke-opacity="0.34" stroke-width="1.4"/>
  <circle cx="600" cy="148" r="150" fill="url(#chipGlow)"/>

  <!-- Subtle PCB header -->
  <text x="32" y="34" class="mono" font-size="11.5" fill="#00ff88" letter-spacing="1.4">02_STACK.JSON // CIRCUIT BUS</text>
  <text x="1168" y="34" text-anchor="end" class="mono" font-size="10.5" fill="#64748b">BUS: ACTIVE • 8 MODULES LOADED</text>

  <g transform="translate(600 148)">
    <!-- PCB corner traces -->
    <path d="M -520 -55 H -380 L -340 -15 M 520 -55 H 380 L 340 -15 M -520 55 H -380 L -340 15 M 520 55 H 380 L 340 15"
          fill="none" stroke="#00ff88" stroke-opacity="0.14" stroke-width="1.2"/>
    <ellipse rx="290" ry="70" fill="none" stroke="#00ff88" stroke-opacity="0.3" stroke-width="1.1" stroke-dasharray="6 6"/>
    <ellipse rx="465" ry="104" fill="none" stroke="#38bdf8" stroke-opacity="0.26" stroke-width="1.1" stroke-dasharray="5 9"/>

    <!-- Central CPU Chip -->
    <g>
      <rect x="-52" y="-36" width="104" height="72" rx="10" fill="#0a1612" stroke="#00ff88" stroke-width="1.8"/>
      <rect x="-42" y="-26" width="84" height="52" rx="6" fill="none" stroke="#fbbf24" stroke-opacity="0.52" stroke-dasharray="6 4"/>
      <text y="-3" text-anchor="middle" class="mono" font-size="11.5" font-weight="700" fill="#f0fdf4">DEV_CORE</text>
      <text y="13" text-anchor="middle" class="mono" font-size="9" fill="#00ff88">FULL-STACK</text>
      <!-- CPU pins -->
      <path d="M -32 -36 v -8 M -10 -36 v -8 M 10 -36 v -8 M 32 -36 v -8 M -32 36 v 8 M -10 36 v 8 M 10 36 v 8 M 32 36 v 8"
            stroke="#00ff88" stroke-opacity="0.6" stroke-width="2"/>
    </g>

    {orbit_nodes(ring1, 290, 70, 18.0)}
    {orbit_nodes(ring2, 465, 104, 26.0)}
  </g>
</svg>
"""
    (OUT_DIR / "tech-orbit.svg").write_text(svg, encoding="utf-8")


def generate_status_banner_svg() -> None:
    def iso_node(x: float, y: float, s: float, top: str, left: str, right: str, delay: float) -> str:
        dx = s * 0.866
        dy = s * 0.5
        return (
            f'<g transform="translate({x:.1f} {y:.1f})">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="{x:.1f} {y:.1f};{x:.1f} {y-6:.1f};{x:.1f} {y:.1f}" '
            f'dur="3.4s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'<polygon points="0,{-s:.1f} {dx:.1f},{-dy:.1f} 0,0 {-dx:.1f},{-dy:.1f}" fill="{top}"/>'
            f'<polygon points="{-dx:.1f},{-dy:.1f} 0,0 0,{s:.1f} {-dx:.1f},{dy:.1f}" fill="{left}"/>'
            f'<polygon points="0,0 {dx:.1f},{-dy:.1f} {dx:.1f},{dy:.1f} 0,{s:.1f}" fill="{right}"/>'
            f'</g>'
        )

    nodes = (
        iso_node(70, 62, 18, "#6ee7b7", "#059669", "#064e3b", 0.0)
        + iso_node(116, 68, 12, "#fde68a", "#d97706", "#78350f", 0.8)
        + iso_node(1130, 62, 18, "#7dd3fc", "#0284c7", "#0c4a6e", 0.4)
        + iso_node(1084, 68, 12, "#6ee7b7", "#059669", "#064e3b", 1.2)
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 118" width="1200" height="118" role="img" aria-label="Launch 3D Developer Workstation Portfolio">
  <defs>
    <linearGradient id="sbg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#060c0a"/>
      <stop offset="50%" stop-color="#091511"/>
      <stop offset="100%" stop-color="#071018"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace; }}
    </style>
  </defs>
  <rect width="1200" height="118" rx="14" fill="url(#sbg)" stroke="#00ff88" stroke-opacity="0.48" stroke-width="1.4"/>
  {nodes}
  <text x="600" y="48" text-anchor="middle" class="mono" font-size="22" font-weight="700" fill="#f0fdf4">
    $ launch <tspan fill="#00ff88">3D Developer Workstation</tspan>
  </text>
  <text x="600" y="80" text-anchor="middle" class="mono" font-size="12.5" fill="#94a3b8" letter-spacing="0.6">
    3D LAPTOP + LIVE CODE SCREEN  •  INTERACTIVE CLI  •  SERVER CLUSTER  -&gt;  syedali527.github.io
  </text>
</svg>
"""
    (OUT_DIR / "status-banner.svg").write_text(svg, encoding="utf-8")


def generate_footer_wave_svg() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 112" width="1200" height="112" role="img" aria-label="Developer signal oscilloscope footer">
  <defs>
    <linearGradient id="wbg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#050908"/>
      <stop offset="50%" stop-color="#081310"/>
      <stop offset="100%" stop-color="#060c12"/>
    </linearGradient>
    <linearGradient id="sig" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#00ff88" stop-opacity="0.2"/>
      <stop offset="40%" stop-color="#00ff88" stop-opacity="0.85"/>
      <stop offset="65%" stop-color="#38bdf8" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#fbbf24" stop-opacity="0.3"/>
    </linearGradient>
    <style>
      .mono { font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace; }
    </style>
  </defs>
  <rect width="1200" height="112" rx="14" fill="url(#wbg)" stroke="#00ff88" stroke-opacity="0.24"/>
  <path fill="none" stroke="#00ff88" stroke-opacity="0.22" stroke-width="1.5">
    <animate attributeName="d" dur="8s" repeatCount="indefinite"
      values="M0,48 Q150,18 300,48 T600,48 T900,48 T1200,48;
              M0,48 Q150,78 300,48 T600,48 T900,48 T1200,48;
              M0,48 Q150,18 300,48 T600,48 T900,48 T1200,48"/>
  </path>
  <path fill="none" stroke="url(#sig)" stroke-width="2.2">
    <animate attributeName="d" dur="5.5s" repeatCount="indefinite"
      values="M0,56 C200,16 380,92 600,52 C820,12 1000,88 1200,52;
              M0,52 C200,88 380,14 600,58 C820,92 1000,18 1200,56;
              M0,56 C200,16 380,92 600,52 C820,12 1000,88 1200,52"/>
  </path>
  <text x="600" y="96" text-anchor="middle" class="mono" font-size="11.5" fill="#6ee7b7" letter-spacing="1.4">$ echo &quot;BUILT BY SYED ALI // GITHUB.COM/SYEDALI527&quot;</text>
</svg>
"""
    (OUT_DIR / "footer-wave.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    generate_hero_svg()
    generate_tech_orbit_svg()
    generate_status_banner_svg()
    generate_footer_wave_svg()
    print(f"Generated developer-mode SVGs in {OUT_DIR}")


if __name__ == "__main__":
    main()
