#!/usr/bin/env python3
"""Generate Swiss-editorial light/dark SVG assets for Vikas Sharma's GitHub profile."""

import math
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

OUT_DIR = "/working_dir/c_5248fd1915d724c1/artifacts/file_generation/ttl=63d/output/github-profile"
ASSETS_DIR = os.path.join(OUT_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

FONT_SERIF_REG = "/usr/share/fonts/truetype/remy-style-packs/PlayfairDisplay-Regular.ttf"
FONT_SERIF_ITA = "/usr/share/fonts/truetype/remy-style-packs/PlayfairDisplay-Italic.ttf"
FONT_MONO_REG = "/usr/share/fonts/truetype/remy-style-packs/RobotoMono-Regular.ttf"
FONT_MONO_BOLD = "/usr/share/fonts/truetype/remy-style-packs/RobotoMono-Bold.ttf"

FONTS = {
    "serif": TTFont(FONT_SERIF_REG),
    "italic": TTFont(FONT_SERIF_ITA),
    "mono": TTFont(FONT_MONO_REG),
    "mono_bold": TTFont(FONT_MONO_BOLD),
}

THEMES = {
    "light": {
        "fg": "#1f2328",
        "muted": "#656d76",
        "faint": "#d8dee4",
        "empty": "#ebeef1",
        "accent": "#e8492a",
        "dot_dim": "#c5ccd4",
        "dot_mid": "#8b949e",
    },
    "dark": {
        "fg": "#e6edf3",
        "muted": "#8b949e",
        "faint": "#30363d",
        "empty": "#21262d",
        "accent": "#ff5c35",
        "dot_dim": "#38414a",
        "dot_mid": "#6e7681",
    },
}

EASE = "cubic-bezier(.16,1,.3,1)"
BASE_STYLE = f"""
  @keyframes fadeUp {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to {{ opacity: 1; transform: translateY(0); }}
  }}
  @keyframes fadeIn {{
    from {{ opacity: 0; }}
    to {{ opacity: 1; }}
  }}
  @keyframes pulse {{
    0%, 100% {{ opacity: 1; }}
    50% {{ opacity: 0.35; }}
  }}
  .a1 {{ animation: fadeUp 0.7s {EASE} 0.05s both; }}
  .a2 {{ animation: fadeUp 0.75s {EASE} 0.14s both; }}
  .a3 {{ animation: fadeUp 0.75s {EASE} 0.24s both; }}
  .a4 {{ animation: fadeUp 0.75s {EASE} 0.34s both; }}
  .a5 {{ animation: fadeIn 0.9s {EASE} 0.2s both; }}
  .pulse {{ animation: pulse 2.6s ease-in-out infinite; }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; opacity: 1 !important; transform: none !important; }}
  }}
"""


def measure_text(text: str, font_key: str, size: float, tracking: float = 0.0) -> float:
    font = FONTS[font_key]
    upm = font["head"].unitsPerEm
    cmap = font.getBestCmap()
    hmtx = font["hmtx"].metrics
    scale = size / upm
    width = 0.0
    for i, ch in enumerate(text):
        gname = cmap.get(ord(ch))
        if gname is None:
            gname = cmap.get(ord(" "))
        adv = hmtx[gname][0] if gname in hmtx else upm * 0.5
        width += adv * scale
        if i < len(text) - 1:
            width += tracking
    return width


def text_to_path(
    text: str,
    x: float,
    y: float,
    font_key: str,
    size: float,
    fill: str,
    align: str = "left",
    tracking: float = 0.0,
    cls: str = "",
) -> str:
    font = FONTS[font_key]
    upm = font["head"].unitsPerEm
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    hmtx = font["hmtx"].metrics
    scale = size / upm

    total_w = measure_text(text, font_key, size, tracking)
    if align == "right":
        cursor_x = x - total_w
    elif align == "center":
        cursor_x = x - total_w / 2.0
    else:
        cursor_x = x

    paths = []
    for i, ch in enumerate(text):
        gname = cmap.get(ord(ch))
        if gname is None:
            gname = cmap.get(ord(" "))
        adv = hmtx[gname][0] if gname in hmtx else upm * 0.5
        if gname in glyph_set and ch != " ":
            pen = SVGPathPen(glyph_set)
            glyph_set[gname].draw(pen)
            d = pen.getCommands()
            if d:
                paths.append(
                    f'<path d="{d}" transform="translate({cursor_x:.2f},{y:.2f}) scale({scale:.5f},{-scale:.5f})"/>'
                )
        cursor_x += adv * scale + (tracking if i < len(text) - 1 else 0.0)

    cls_attr = f' class="{cls}"' if cls else ""
    return f'<g fill="{fill}"{cls_attr}>' + "".join(paths) + "</g>"


def generate_globe(cx: float, cy: float, r: float, theme: dict) -> str:
    """Orthographic dotted sphere centered near India (23.18 N, 79.99 E)."""
    dots = []
    # Tilt globe slightly so India sits cleanly on the front-right hemisphere
    lon0 = math.radians(65.0)
    lat0 = math.radians(18.0)

    # Fibonacci sphere points for crisp editorial dot-matrix look
    n_pts = 340
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(n_pts):
        z_raw = 1.0 - (2.0 * i + 1.0) / n_pts
        radius_xy = math.sqrt(max(0.0, 1.0 - z_raw * z_raw))
        theta = golden_angle * i
        x0 = radius_xy * math.cos(theta)
        y0 = radius_xy * math.sin(theta)
        z0 = z_raw

        # Convert to lat/lon then rotate
        # Actually direct 3D rotation around Y and X
        cos_a, sin_a = math.cos(0.45), math.sin(0.45)
        x1 = x0 * cos_a + z0 * sin_a
        z1 = -x0 * sin_a + z0 * cos_a
        y1 = y0

        if z1 > -0.15:  # front hemisphere + slight limb
            px = cx + x1 * r
            py = cy - y1 * r
            depth = (z1 + 0.15) / 1.15
            rad = 0.85 + 1.15 * depth
            fill = theme["dot_mid"] if depth > 0.55 else theme["dot_dim"]
            opacity = 0.25 + 0.7 * depth
            dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rad:.2f}" fill="{fill}" opacity="{opacity:.2f}"/>')

    # Subtle outer ring
    ring = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 4:.1f}" fill="none" stroke="{theme["faint"]}" stroke-width="1"/>'

    # Location beacon for Jabalpur (23.18 N, 79.99 E)
    lat_j = math.radians(23.18)
    lon_j = math.radians(79.99)
    dlon = lon_j - lon0
    jx = math.cos(lat_j) * math.sin(dlon)
    jy = math.cos(lat0) * math.sin(lat_j) - math.sin(lat0) * math.cos(lat_j) * math.cos(dlon)
    bx = cx + jx * r
    by = cy - jy * r

    beacon = (
        f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="9" fill="{theme["accent"]}" opacity="0.18" class="pulse"/>'
        f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4" fill="{theme["accent"]}"/>'
    )
    return f'<g class="a5">{ring}{"".join(dots)}{beacon}</g>'


def build_hero(theme_name: str) -> str:
    t = THEMES[theme_name]
    W, H = 1000, 396
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f"<style>{BASE_STYLE}</style>",
    ]

    # Top metadata bar
    parts.append(text_to_path("AI SYSTEMS ENGINEER  /  JEC JABALPUR", 0, 22, "mono", 11.5, t["muted"], tracking=1.3, cls="a1"))
    right_txt = "SHIPPING DETERMINISTIC AI SYSTEMS"
    right_w = measure_text(right_txt, "mono", 11.5, tracking=1.2)
    parts.append(f'<circle cx="{W - right_w - 14:.1f}" cy="18" r="3.8" fill="{t["accent"]}" class="pulse"/>')
    parts.append(text_to_path(right_txt, W, 22, "mono", 11.5, t["muted"], align="right", tracking=1.2, cls="a1"))

    # Hairline divider
    parts.append(f'<line x1="0" y1="42" x2="{W}" y2="42" stroke="{t["faint"]}" stroke-width="1"/>')

    # Main editorial name: "Vikas" regular + "Sharma" italic
    name_y = 148
    vikas_w = measure_text("Vikas", "serif", 88, tracking=-1.2)
    parts.append(text_to_path("Vikas", 0, name_y, "serif", 88, t["fg"], tracking=-1.2, cls="a2"))
    parts.append(text_to_path("Sharma", vikas_w + 22, name_y, "italic", 88, t["fg"], tracking=-1.0, cls="a2"))

    # Editorial subtitle
    parts.append(text_to_path("I build deterministic AI systems that ship.", 2, 200, "italic", 27, t["muted"], tracking=0.2, cls="a3"))

    # Secondary focus strip
    parts.append(text_to_path("AGENTIC GUARDRAILS  ·  SERVERLESS AWS  ·  QUANT PIPELINES", 2, 244, "mono", 11.5, t["muted"], tracking=1.1, cls="a3"))

    # Right globe + coordinates
    globe_cx, globe_cy, globe_r = 880, 152, 74
    parts.append(generate_globe(globe_cx, globe_cy, globe_r, t))
    parts.append(text_to_path("23.18° N  79.99° E  INDIA", globe_cx, 250, "mono", 10.2, t["muted"], align="center", tracking=1.0, cls="a5"))

    # Bottom hairline divider above stat strip
    parts.append(f'<line x1="0" y1="286" x2="{W}" y2="286" stroke="{t["faint"]}" stroke-width="1"/>')

    # 4-column stat bar
    stats = [
        ("30+", "PUBLIC REPOSITORIES"),
        ("10+", "SHIPPED HACKATHON BUILDS"),
        ("53/53", "TESTS · KOHRARELAY AWS"),
        ("EE · JEC", "B.TECH ELECTRICAL ENG"),
    ]
    col_w = W / 4.0
    for idx, (val, lbl) in enumerate(stats):
        x0 = idx * col_w
        if idx > 0:
            parts.append(f'<line x1="{x0:.1f}" y1="304" x2="{x0:.1f}" y2="372" stroke="{t["faint"]}" stroke-width="1"/>')
        pad = 0 if idx == 0 else 22
        parts.append(text_to_path(val, x0 + pad, 340, "serif", 32, t["fg"], tracking=-0.4, cls="a4"))
        parts.append(text_to_path(lbl, x0 + pad, 366, "mono", 10.2, t["muted"], tracking=1.0, cls="a4"))

    parts.append(f'<line x1="0" y1="392" x2="{W}" y2="392" stroke="{t["faint"]}" stroke-width="1"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def build_section_header(num: str, title: str, right_label: str, theme_name: str) -> str:
    t = THEMES[theme_name]
    W, H = 1000, 52
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f"<style>{BASE_STYLE}</style>",
    ]
    num_str = f"({num})"
    num_w = measure_text(num_str, "mono_bold", 12, tracking=1.0)
    parts.append(text_to_path(num_str, 0, 26, "mono_bold", 12, t["accent"], tracking=1.0, cls="a1"))
    parts.append(text_to_path(title, num_w + 14, 26, "mono_bold", 12, t["fg"], tracking=2.0, cls="a1"))
    parts.append(text_to_path(right_label, W, 26, "mono", 11, t["muted"], align="right", tracking=1.3, cls="a1"))
    parts.append(f'<line x1="0" y1="42" x2="{W}" y2="42" stroke="{t["faint"]}" stroke-width="1"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def build_record(theme_name: str) -> str:
    t = THEMES[theme_name]
    rows = [
        ("01", "KohraRelay", "Serverless AWS winter-fog train rescue (12 services, 53/53 tests)", "DEC 2026"),
        ("02", "PolicyGuard-4B", "Bilingual policy & injection guardrail (GitHub · Kaggle · HF)", "DEC 2026"),
        ("03", "CampusHire Relay", "Dual-process auditable agent workflow on Switch AI", "NOV 2026"),
        ("04", "KiranaVaani", "Noise-robust Hinglish grocery voice assistant", "NOV 2026"),
        ("05", "Airlock & BeyondFlow", "Deterministic CI/CD & treasury guardrails for AI agents", "OCT 2026"),
        ("06", "B.Tech Electrical Engineering", "Jabalpur Engineering College · NCC Cadet", "PRESENT"),
    ]
    W = 1000
    row_h = 54
    top_h = 52
    H = top_h + len(rows) * row_h + 6

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f"<style>{BASE_STYLE}</style>",
    ]

    # Header
    num_w = measure_text("(01)", "mono_bold", 12, tracking=1.0)
    parts.append(text_to_path("(01)", 0, 26, "mono_bold", 12, t["accent"], tracking=1.0, cls="a1"))
    parts.append(text_to_path("RECORD", num_w + 14, 26, "mono_bold", 12, t["fg"], tracking=2.0, cls="a1"))
    parts.append(text_to_path("SELECTED MILESTONES", W, 26, "mono", 11, t["muted"], align="right", tracking=1.3, cls="a1"))
    parts.append(f'<line x1="0" y1="42" x2="{W}" y2="42" stroke="{t["faint"]}" stroke-width="1"/>')

    for i, (idx, title, desc, date) in enumerate(rows):
        y_base = top_h + i * row_h + 33
        y_line = top_h + (i + 1) * row_h
        cls = f"a{min(4, 2 + i // 2)}"
        parts.append(text_to_path(idx, 0, y_base - 1, "mono", 11.5, t["muted"], tracking=0.8, cls=cls))
        parts.append(text_to_path(title, 44, y_base, "serif", 20, t["fg"], tracking=-0.1, cls=cls))
        parts.append(text_to_path(desc, 326, y_base, "italic", 16.5, t["muted"], tracking=0.1, cls=cls))
        parts.append(text_to_path(date, W, y_base - 1, "mono", 11, t["muted"], align="right", tracking=1.0, cls=cls))
        parts.append(f'<line x1="0" y1="{y_line}" x2="{W}" y2="{y_line}" stroke="{t["faint"]}" stroke-width="1"/>')

    parts.append("</svg>")
    return "\n".join(parts)


def build_footer(theme_name: str) -> str:
    t = THEMES[theme_name]
    W, H = 1000, 68
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f"<style>{BASE_STYLE}</style>",
        f'<line x1="0" y1="10" x2="{W}" y2="10" stroke="{t["faint"]}" stroke-width="1"/>',
        text_to_path(
            "Deterministic boundaries. Systems that ship. Built in India.",
            W / 2.0,
            46,
            "italic",
            17,
            t["muted"],
            align="center",
            tracking=0.2,
            cls="a1",
        ),
        "</svg>",
    ]
    return "\n".join(parts)


def main():
    generators = {
        "hero": build_hero,
        "record": build_record,
        "signal": lambda th: build_section_header("02", "SIGNAL", "CONTRIBUTION ACTIVITY · GITHUB ACTIONS", th),
        "snake": lambda th: build_section_header("03", "GRAPH FLOW", "CONTRIBUTION SNAKE · LIVE", th),
        "work": lambda th: build_section_header("04", "WORK", "SELECTED SYSTEMS", th),
        "links": lambda th: build_section_header("05", "ELSEWHERE", "LINKS & RESUME", th),
        "footer": build_footer,
    }

    for name, fn in generators.items():
        for theme in ("light", "dark"):
            svg_text = fn(theme)
            out_path = os.path.join(ASSETS_DIR, f"{name}-{theme}.svg")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(svg_text)
            print(f"Wrote {out_path} ({len(svg_text):,} bytes)")


if __name__ == "__main__":
    main()
