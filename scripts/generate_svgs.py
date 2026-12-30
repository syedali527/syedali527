"""Generate custom 3D-styled animated SVGs for the syedali527 GitHub profile README.

Zero external dependencies — uses pure Python stdlib so it works both locally
and inside GitHub Actions.
"""

from __future__ import annotations

import math
import os
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _rot_xyz(
    pt: tuple[float, float, float], ax: float, ay: float, az: float
) -> tuple[float, float, float]:
    x, y, z = pt
    # Rotate X
    cx, sx = math.cos(ax), math.sin(ax)
    y, z = y * cx - z * sx, y * sx + z * cx
    # Rotate Y
    cy, sy = math.cos(ay), math.sin(ay)
    x, z = x * cy + z * sy, -x * sy + z * cy
    # Rotate Z
    cz, sz = math.cos(az), math.sin(az)
    x, y = x * cz - y * sz, x * sz + y * cz
    return x, y, z


def _project(
    pt: tuple[float, float, float], cx: float, cy: float, scale: float, dist: float = 4.2
) -> tuple[float, float, float]:
    x, y, z = pt
    factor = dist / (dist - z)
    return cx + x * scale * factor, cy + y * scale * factor, z


def _icosahedron() -> tuple[list[tuple[float, float, float]], list[tuple[int, int]]]:
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw = [
        (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
        (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
        (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1),
    ]
    verts = []
    for x, y, z in raw:
        n = math.sqrt(x * x + y * y + z * z)
        verts.append((x / n, y / n, z / n))
    edges: list[tuple[int, int]] = []
    for i in range(len(verts)):
        for j in range(i + 1, len(verts)):
            d = math.dist(verts[i], verts[j])
            if d < 1.15:
                edges.append((i, j))
    return verts, edges


def _octahedron() -> tuple[list[tuple[float, float, float]], list[tuple[int, int]]]:
    verts = [
        (1.0, 0.0, 0.0), (-1.0, 0.0, 0.0),
        (0.0, 1.0, 0.0), (0.0, -1.0, 0.0),
        (0.0, 0.0, 1.0), (0.0, 0.0, -1.0),
    ]
    edges = []
    for i in range(len(verts)):
        for j in range(i + 1, len(verts)):
            if math.dist(verts[i], verts[j]) < 1.5:
                edges.append((i, j))
    return verts, edges


def _build_3d_poly_smil(
    verts: list[tuple[float, float, float]],
    edges: list[tuple[int, int]],
    cx: float,
    cy: float,
    scale: float,
    frames: int,
    dur: str,
    stroke: str,
    stroke_width: float,
    base_opacity: float,
    tilt_x: float = 0.42,
    node_color: str | None = None,
    node_r: float = 3.0,
    phase_offset: float = 0.0,
    dir_sign: float = 1.0,
) -> str:
    """Emit SMIL-animated SVG lines/nodes performing true perspective 3D rotation."""
    parts: list[str] = []
    key_times = ";".join(f"{k / frames:.4f}" for k in range(frames + 1))

    # Precompute projected frames
    proj_frames: list[list[tuple[float, float, float]]] = []
    for k in range(frames + 1):
        t = k / frames
        ay = phase_offset + dir_sign * t * 2.0 * math.pi
        ax = tilt_x + 0.18 * math.sin(t * 2.0 * math.pi)
        az = 0.22 * math.cos(t * 2.0 * math.pi)
        proj = [_project(_rot_xyz(v, ax, ay, az), cx, cy, scale) for v in verts]
        proj_frames.append(proj)

    for i, j in edges:
        x1_vals = ";".join(f"{pf[i][0]:.1f}" for pf in proj_frames)
        y1_vals = ";".join(f"{pf[i][1]:.1f}" for pf in proj_frames)
        x2_vals = ";".join(f"{pf[j][0]:.1f}" for pf in proj_frames)
        y2_vals = ";".join(f"{pf[j][1]:.1f}" for pf in proj_frames)
        op_vals = ";".join(
            f"{max(0.14, min(1.0, base_opacity + 0.38 * ((pf[i][2] + pf[j][2]) * 0.5))):.2f}"
            for pf in proj_frames
        )
        parts.append(
            f'<line x1="{proj_frames[0][i][0]:.1f}" y1="{proj_frames[0][i][1]:.1f}" '
            f'x2="{proj_frames[0][j][0]:.1f}" y2="{proj_frames[0][j][1]:.1f}" '
            f'stroke="{stroke}" stroke-width="{stroke_width}" stroke-linecap="round" opacity="{base_opacity:.2f}">'
            f'<animate attributeName="x1" values="{x1_vals}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y1" values="{y1_vals}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" values="{x2_vals}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{y2_vals}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{op_vals}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'
            f"</line>"
        )

    if node_color:
        for i in range(len(verts)):
            cx_vals = ";".join(f"{pf[i][0]:.1f}" for pf in proj_frames)
            cy_vals = ";".join(f"{pf[i][1]:.1f}" for pf in proj_frames)
            r_vals = ";".join(f"{max(1.3, node_r + 1.1 * pf[i][2]):.2f}" for pf in proj_frames)
            op_vals = ";".join(f"{max(0.25, min(1.0, 0.65 + 0.35 * pf[i][2])):.2f}" for pf in proj_frames)
            parts.append(
                f'<circle cx="{proj_frames[0][i][0]:.1f}" cy="{proj_frames[0][i][1]:.1f}" '
                f'r="{node_r:.2f}" fill="{node_color}">'
                f'<animate attributeName="cx" values="{cx_vals}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'
                f'<animate attributeName="cy" values="{cy_vals}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'
                f'<animate attributeName="r" values="{r_vals}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="{op_vals}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'
                f"</circle>"
            )
    return "\n    ".join(parts)


def generate_hero_svg() -> None:
    ico_v, ico_e = _icosahedron()
    oct_v, oct_e = _octahedron()

    ico_svg = _build_3d_poly_smil(
        ico_v, ico_e, cx=975, cy=178, scale=96, frames=36, dur="16s",
        stroke="url(#cyanViolet)", stroke_width=1.6, base_opacity=0.62,
        tilt_x=0.38, node_color="#67e8f9", node_r=2.8, dir_sign=1.0,
    )
    oct_svg = _build_3d_poly_smil(
        oct_v, oct_e, cx=975, cy=178, scale=48, frames=36, dur="11s",
        stroke="#a78bfa", stroke_width=1.4, base_opacity=0.72,
        tilt_x=-0.55, node_color="#e9d5ff", node_r=2.3, phase_offset=0.8, dir_sign=-1.0,
    )

    # Perspective floor grid
    grid_lines: list[str] = []
    horizon_y = 248
    vp_x = 600
    for i in range(-12, 13):
        bx = vp_x + i * 115
        grid_lines.append(
            f'<line x1="{vp_x}" y1="{horizon_y}" x2="{bx}" y2="390" '
            f'stroke="url(#gridFade)" stroke-width="1"/>'
        )
    # Animated horizontal depth lines rolling toward viewer
    h_lines: list[str] = []
    for k in range(8):
        delay = -k * 0.75
        h_lines.append(
            f'<line x1="0" y1="{horizon_y}" x2="1200" y2="{horizon_y}" stroke="#22d3ee" stroke-width="1" opacity="0">'
            f'<animate attributeName="y1" values="248;256;270;294;332;388" keyTimes="0;0.2;0.4;0.6;0.8;1" dur="6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="248;256;270;294;332;388" keyTimes="0;0.2;0.4;0.6;0.8;1" dur="6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.14;0.28;0.42;0.34;0" keyTimes="0;0.2;0.45;0.75;0.92;1" dur="6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f"</line>"
        )

    # Ambient stars
    stars = [
        (78, 52, 1.5, 0.7, 3.2), (165, 118, 1.1, 0.4, 4.4), (242, 42, 1.8, 0.8, 5.1),
        (360, 74, 1.2, 0.5, 3.8), (470, 38, 1.6, 0.6, 4.9), (562, 102, 1.0, 0.4, 3.6),
        (658, 56, 1.7, 0.75, 4.2), (735, 128, 1.2, 0.45, 5.5), (812, 46, 1.5, 0.7, 3.9),
        (884, 88, 1.1, 0.4, 4.7), (1095, 52, 1.8, 0.75, 3.5), (1142, 134, 1.3, 0.5, 4.6),
        (1062, 224, 1.2, 0.45, 5.0), (772, 212, 1.4, 0.55, 4.1), (420, 215, 1.0, 0.35, 5.2),
        (120, 206, 1.3, 0.5, 4.3), (310, 178, 1.0, 0.35, 3.7), (692, 184, 1.1, 0.4, 4.8),
    ]
    star_svg = "\n    ".join(
        f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="#e0f2fe" opacity="{op}">'
        f'<animate attributeName="opacity" values="{op*0.3:.2f};{op:.2f};{op*0.3:.2f}" dur="{sd}s" repeatCount="indefinite"/>'
        f"</circle>"
        for sx, sy, sr, op, sd in stars
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 380" width="1200" height="380" role="img" aria-labelledby="heroTitle heroDesc">
  <title id="heroTitle">Syed Ali — Full-Stack Software Developer</title>
  <desc id="heroDesc">Animated 3D wireframe icosahedron hero banner over a cyber obsidian perspective grid for syedali527.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#05070e"/>
      <stop offset="52%" stop-color="#090f20"/>
      <stop offset="100%" stop-color="#0c0820"/>
    </linearGradient>
    <radialGradient id="nebulaCyan" cx="24%" cy="38%" r="48%">
      <stop offset="0%" stop-color="#06b6d4" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#06b6d4" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="nebulaViolet" cx="81%" cy="46%" r="38%">
      <stop offset="0%" stop-color="#8b5cf6" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="#22d3ee" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="cyanViolet" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#22d3ee"/>
      <stop offset="50%" stop-color="#60a5fa"/>
      <stop offset="100%" stop-color="#a78bfa"/>
    </linearGradient>
    <linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="48%" stop-color="#a5f3fc"/>
      <stop offset="100%" stop-color="#c4b5fd"/>
    </linearGradient>
    <linearGradient id="gridFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.02"/>
      <stop offset="55%" stop-color="#22d3ee" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0.38"/>
    </linearGradient>
    <linearGradient id="frameBorder" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.65"/>
      <stop offset="50%" stop-color="#6366f1" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0.65"/>
    </linearGradient>
    <linearGradient id="horizonGlow" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0"/>
      <stop offset="30%" stop-color="#22d3ee" stop-opacity="0.5"/>
      <stop offset="50%" stop-color="#a78bfa" stop-opacity="0.7"/>
      <stop offset="70%" stop-color="#22d3ee" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#22d3ee" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="cardClip">
      <rect x="2" y="2" width="1196" height="376" rx="22"/>
    </clipPath>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .display {{ font-family: 'Space Grotesk', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif; }}
      .role {{ opacity: 0; font-weight: 600; letter-spacing: 0.4px; }}
      .r1 {{ animation: cycle1 12s infinite; opacity: 1; }}
      .r2 {{ animation: cycle2 12s infinite; }}
      .r3 {{ animation: cycle3 12s infinite; }}
      @keyframes cycle1 {{
        0%, 29% {{ opacity: 1; transform: translateY(0); }}
        33%, 95% {{ opacity: 0; transform: translateY(-6px); }}
        98%, 100% {{ opacity: 1; transform: translateY(0); }}
      }}
      @keyframes cycle2 {{
        0%, 33% {{ opacity: 0; transform: translateY(6px); }}
        39%, 62% {{ opacity: 1; transform: translateY(0); }}
        66%, 100% {{ opacity: 0; transform: translateY(-6px); }}
      }}
      @keyframes cycle3 {{
        0%, 66% {{ opacity: 0; transform: translateY(6px); }}
        72%, 95% {{ opacity: 1; transform: translateY(0); }}
        99%, 100% {{ opacity: 0; transform: translateY(-6px); }}
      }}
      .blink {{ animation: blink 1.1s steps(1) infinite; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    </style>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect width="1200" height="380" fill="url(#bg)"/>
    <rect width="1200" height="380" fill="url(#nebulaCyan)"/>
    <rect width="1200" height="380" fill="url(#nebulaViolet)"/>

    <!-- Ambient stars -->
    {star_svg}

    <!-- Perspective 3D Horizon Grid -->
    <g opacity="0.82">
      {"".join(grid_lines)}
      {"".join(h_lines)}
      <line x1="0" y1="248" x2="1200" y2="248" stroke="url(#horizonGlow)" stroke-width="1.5"/>
    </g>

    <!-- Orbital tilted ellipses behind 3D polyhedron -->
    <g transform="translate(975 178)">
      <ellipse rx="146" ry="38" fill="none" stroke="#22d3ee" stroke-opacity="0.28" stroke-width="1.2" stroke-dasharray="8 8" transform="rotate(-18)">
        <animate attributeName="stroke-dashoffset" from="0" to="160" dur="12s" repeatCount="indefinite"/>
      </ellipse>
      <ellipse rx="134" ry="44" fill="none" stroke="#8b5cf6" stroke-opacity="0.32" stroke-width="1.2" stroke-dasharray="6 10" transform="rotate(24)">
        <animate attributeName="stroke-dashoffset" from="160" to="0" dur="15s" repeatCount="indefinite"/>
      </ellipse>
      <!-- Ambient glowing core -->
      <circle r="34" fill="#22d3ee" opacity="0.14" filter="url(#glow)">
        <animate attributeName="r" values="28;38;28" dur="4.5s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.12;0.24;0.12" dur="4.5s" repeatCount="indefinite"/>
      </circle>
      <!-- Orbiting satellite dot -->
      <g transform="rotate(-18)">
        <circle r="4" fill="#22d3ee" filter="url(#glow)">
          <animateMotion dur="9s" repeatCount="indefinite" path="M -146,0 A 146,38 0 1,1 146,0 A 146,38 0 1,1 -146,0"/>
        </circle>
      </g>
      <g transform="rotate(24)">
        <circle r="3.5" fill="#c4b5fd" filter="url(#glow)">
          <animateMotion dur="11s" repeatCount="indefinite" path="M 134,0 A 134,44 0 1,0 -134,0 A 134,44 0 1,0 134,0"/>
        </circle>
      </g>
    </g>

    <!-- True Perspective-Projected 3D Nested Wireframe Sculpture -->
    <g filter="url(#glow)">
      {oct_svg}
      {ico_svg}
    </g>

    <!-- HUD Corners -->
    <g stroke="#22d3ee" stroke-opacity="0.48" stroke-width="1.6" fill="none">
      <path d="M 28 46 L 28 28 L 46 28"/>
      <path d="M 1154 28 L 1172 28 L 1172 46"/>
      <path d="M 28 334 L 28 352 L 46 352"/>
      <path d="M 1154 352 L 1172 352 L 1172 334"/>
    </g>

    <!-- Status Pill -->
    <g transform="translate(68 62)">
      <rect width="290" height="32" rx="16" fill="#0f172a" fill-opacity="0.72" stroke="#22d3ee" stroke-opacity="0.34"/>
      <circle cx="19" cy="16" r="4.5" fill="#34d399">
        <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
      </circle>
      <text x="35" y="20.5" class="mono" font-size="11.5" fill="#a5f3fc" letter-spacing="1.2">AVAILABLE FOR COLLABORATION</text>
    </g>

    <!-- Main Heading -->
    <text x="68" y="168" class="display" font-size="72" font-weight="700" fill="url(#titleGrad)" letter-spacing="-1.6">Syed Ali</text>

    <!-- Monospace Handle + Tag -->
    <text x="70" y="204" class="mono" font-size="16" fill="#94a3b8" letter-spacing="0.8">@syedali527 <tspan fill="#334155"> // </tspan> <tspan fill="#38bdf8">Software Developer</tspan></text>

    <!-- Animated Role Line -->
    <g transform="translate(70 250)">
      <text x="0" y="0" class="mono" font-size="20" fill="#22d3ee">&gt;</text>
      <g transform="translate(22 0)">
        <text class="display role r1" font-size="22" fill="#e2e8f0">Full-Stack Web Applications &amp; APIs</text>
        <text class="display role r2" font-size="22" fill="#e2e8f0">Interactive 3D &amp; Modern UI Engineering</text>
        <text class="display role r3" font-size="22" fill="#e2e8f0">Innovative &amp; Scalable Digital Solutions</text>
      </g>
      <rect x="462" y="-17" width="9" height="21" rx="2" fill="#22d3ee" class="blink"/>
    </g>

    <!-- CTA Pill Indicator -->
    <g transform="translate(68 292)">
      <rect width="388" height="40" rx="10" fill="#22d3ee" fill-opacity="0.12" stroke="#22d3ee" stroke-opacity="0.58"/>
      <text x="194" y="25" text-anchor="middle" class="mono" font-size="12.5" font-weight="600" fill="#67e8f9" letter-spacing="0.6">LIVE 3D PORTFOLIO  -&gt;  syedali527.github.io</text>
    </g>

    <!-- Right-bottom subtle coordinates -->
    <text x="1132" y="340" text-anchor="end" class="mono" font-size="10.5" fill="#64748b" letter-spacing="1.4">RENDER: 3D-WIREFRAME // FPS: ∞ // SYS: ONLINE</text>
  </g>

  <!-- Crisp Outer Border -->
  <rect x="1.5" y="1.5" width="1197" height="377" rx="22" fill="none" stroke="url(#frameBorder)" stroke-width="1.5"/>
</svg>
"""
    (OUT_DIR / "hero-3d.svg").write_text(svg, encoding="utf-8")


def generate_tech_orbit_svg() -> None:
    nodes_ring1 = [
        ("React", "#38bdf8", 0.0),
        ("TypeScript", "#60a5fa", 0.25),
        ("Next.js", "#e2e8f0", 0.50),
        ("Three.js", "#22d3ee", 0.75),
    ]
    nodes_ring2 = [
        ("Node.js", "#34d399", 0.08),
        ("Python", "#fbbf24", 0.33),
        ("PostgreSQL", "#818cf8", 0.58),
        ("Docker", "#38bdf8", 0.83),
    ]

    def orbit_badges(items: list[tuple[str, str, float]], rx: float, ry: float, dur: float) -> str:
        out: list[str] = []
        path = f"M {-rx:.0f},0 A {rx:.0f},{ry:.0f} 0 1,1 {rx:.0f},0 A {rx:.0f},{ry:.0f} 0 1,1 {-rx:.0f},0"
        for label, color, frac in items:
            begin = -frac * dur
            bw = max(76, len(label) * 9 + 26)
            out.append(
                f'<g>'
                f'<animateMotion dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path}"/>'
                f'<rect x="{-bw/2:.1f}" y="-14" width="{bw:.1f}" height="28" rx="14" '
                f'fill="#0b1224" fill-opacity="0.92" stroke="{color}" stroke-opacity="0.72" stroke-width="1.2"/>'
                f'<circle cx="{-bw/2 + 13:.1f}" cy="0" r="3.2" fill="{color}"/>'
                f'<text x="5" y="4" text-anchor="middle" class="mono" font-size="11.5" font-weight="600" fill="#f1f5f9">{label}</text>'
                f'</g>'
            )
        return "\n      ".join(out)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 280" width="1200" height="280" role="img" aria-labelledby="orbitTitle orbitDesc">
  <title id="orbitTitle">3D Full-Stack Technology Orbit</title>
  <desc id="orbitDesc">Animated orbital diagram showcasing frontend, backend, data, and 3D web engineering tools.</desc>
  <defs>
    <linearGradient id="obg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#060a14"/>
      <stop offset="50%" stop-color="#0a1022"/>
      <stop offset="100%" stop-color="#0b081b"/>
    </linearGradient>
    <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="#8b5cf6" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#060a14" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="borderGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#6366f1" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0.45"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, Menlo, Consolas, monospace; }}
      .display {{ font-family: 'Space Grotesk', 'Segoe UI', -apple-system, sans-serif; }}
    </style>
  </defs>

  <rect width="1200" height="280" rx="20" fill="url(#obg)" stroke="url(#borderGrad)" stroke-width="1.4"/>
  <circle cx="600" cy="142" r="145" fill="url(#coreGlow)"/>

  <!-- Header label -->
  <text x="36" y="38" class="mono" font-size="11.5" fill="#22d3ee" letter-spacing="2">02 // CORE ARCHITECTURE</text>
  <text x="1164" y="38" text-anchor="end" class="mono" font-size="11" fill="#64748b" letter-spacing="1.4">ORBITAL STACK VISUALIZER</text>

  <g transform="translate(600 148)">
    <!-- Back orbital tracks -->
    <ellipse rx="290" ry="70" fill="none" stroke="#22d3ee" stroke-opacity="0.28" stroke-width="1.2" stroke-dasharray="6 6"/>
    <ellipse rx="465" ry="104" fill="none" stroke="#8b5cf6" stroke-opacity="0.26" stroke-width="1.2" stroke-dasharray="5 9"/>
    <ellipse rx="155" ry="38" fill="none" stroke="#38bdf8" stroke-opacity="0.18" stroke-width="1"/>

    <!-- Central 3D Core -->
    <circle r="52" fill="#0d172e" stroke="#22d3ee" stroke-opacity="0.72" stroke-width="1.8">
      <animate attributeName="r" values="50;54;50" dur="4s" repeatCount="indefinite"/>
    </circle>
    <circle r="41" fill="none" stroke="#8b5cf6" stroke-opacity="0.6" stroke-width="1.2" stroke-dasharray="10 6">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="14s" repeatCount="indefinite"/>
    </circle>
    <text y="-2" text-anchor="middle" class="display" font-size="11.2" font-weight="700" fill="#f8fafc" letter-spacing="0.5">FULL-STACK</text>
    <text y="13" text-anchor="middle" class="mono" font-size="8.6" fill="#67e8f9" letter-spacing="1.2">ENGINEER</text>

    <!-- Orbiting badges -->
    {orbit_badges(nodes_ring1, 290, 70, 18.0)}
    {orbit_badges(nodes_ring2, 465, 104, 26.0)}
  </g>
</svg>
"""
    (OUT_DIR / "tech-orbit.svg").write_text(svg, encoding="utf-8")


def generate_status_banner_svg() -> None:
    def iso_cube(x: float, y: float, size: float, top: str, left: str, right: str, delay: float) -> str:
        dx = size * 0.866
        dy = size * 0.5
        return (
            f'<g transform="translate({x:.1f} {y:.1f})">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="{x:.1f} {y:.1f};{x:.1f} {y-6:.1f};{x:.1f} {y:.1f}" '
            f'dur="3.6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'<polygon points="0,{-size:.1f} {dx:.1f},{-dy:.1f} 0,0 {-dx:.1f},{-dy:.1f}" fill="{top}"/>'
            f'<polygon points="{-dx:.1f},{-dy:.1f} 0,0 0,{size:.1f} {-dx:.1f},{dy:.1f}" fill="{left}"/>'
            f'<polygon points="0,0 {dx:.1f},{-dy:.1f} {dx:.1f},{dy:.1f} 0,{size:.1f}" fill="{right}"/>'
            f'</g>'
        )

    cubes = (
        iso_cube(74, 62, 18, "#67e8f9", "#0891b2", "#164e63", 0.0)
        + iso_cube(118, 68, 13, "#c4b5fd", "#7c3aed", "#3b0764", 0.7)
        + iso_cube(1126, 62, 18, "#c4b5fd", "#7c3aed", "#3b0764", 0.4)
        + iso_cube(1082, 68, 13, "#67e8f9", "#0891b2", "#164e63", 1.1)
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 118" width="1200" height="118" role="img" aria-label="Interactive 3D Portfolio Showcase Banner">
  <defs>
    <linearGradient id="sbg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#07101f"/>
      <stop offset="50%" stop-color="#0d1530"/>
      <stop offset="100%" stop-color="#110b26"/>
    </linearGradient>
    <linearGradient id="sborder" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="#8b5cf6" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="#22d3ee" stop-opacity="0.7"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace; }}
      .display {{ font-family: 'Space Grotesk', 'Segoe UI', -apple-system, sans-serif; }}
    </style>
  </defs>
  <rect width="1200" height="118" rx="18" fill="url(#sbg)" stroke="url(#sborder)" stroke-width="1.4"/>
  {cubes}
  <text x="600" y="48" text-anchor="middle" class="display" font-size="24" font-weight="700" fill="#f8fafc" letter-spacing="-0.3">
    Launch Full Interactive <tspan fill="#22d3ee">3D WebGL Portfolio</tspan>
  </text>
  <text x="600" y="79" text-anchor="middle" class="mono" font-size="13" fill="#94a3b8" letter-spacing="0.9">
    THREE.JS SCENE  •  SCROLL-DRIVEN CAMERA  •  3D TILT CARDS  •  CLICK TO EXPLORE -&gt; syedali527.github.io
  </text>
</svg>
"""
    (OUT_DIR / "status-banner.svg").write_text(svg, encoding="utf-8")


def generate_footer_wave_svg() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 120" width="1200" height="120" role="img" aria-label="Animated cyber horizon footer">
  <defs>
    <linearGradient id="w1" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="#6366f1" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0.55"/>
    </linearGradient>
    <linearGradient id="w2" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0ea5e9" stop-opacity="0.28"/>
      <stop offset="50%" stop-color="#8b5cf6" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#22d3ee" stop-opacity="0.28"/>
    </linearGradient>
    <style>
      .mono { font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace; }
    </style>
  </defs>
  <path fill="url(#w2)">
    <animate attributeName="d" dur="9s" repeatCount="indefinite"
      values="M0,62 C220,24 380,104 600,62 C820,20 980,98 1200,56 L1200,120 L0,120 Z;
              M0,50 C200,96 420,18 620,66 C820,106 1020,28 1200,64 L1200,120 L0,120 Z;
              M0,62 C220,24 380,104 600,62 C820,20 980,98 1200,56 L1200,120 L0,120 Z"/>
  </path>
  <path fill="url(#w1)">
    <animate attributeName="d" dur="6.5s" repeatCount="indefinite"
      values="M0,78 C240,42 420,108 640,74 C860,40 1020,104 1200,72 L1200,120 L0,120 Z;
              M0,72 C240,106 420,38 640,80 C860,108 1020,42 1200,78 L1200,120 L0,120 Z;
              M0,78 C240,42 420,108 640,74 C860,40 1020,104 1200,72 L1200,120 L0,120 Z"/>
  </path>
  <text x="600" y="106" text-anchor="middle" class="mono" font-size="11.5" fill="#e2e8f0" letter-spacing="1.8">BUILT BY SYED ALI  //  GITHUB.COM/SYEDALI527</text>
</svg>
"""
    (OUT_DIR / "footer-wave.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    generate_hero_svg()
    generate_tech_orbit_svg()
    generate_status_banner_svg()
    generate_footer_wave_svg()
    print(f"Generated profile SVGs in {OUT_DIR}")


if __name__ == "__main__":
    main()
