"""Generate light and dark GitHub-native SVG assets for MustafaMohammedain's profile README.

Usage:
    python scripts/generate_assets.py

Edit ``STACK_ROWS`` or ``CARDS`` below and re-run whenever you add a new
repository or update your tool stack.
"""

from html import escape
import os
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")
CARDS_DIR = os.path.join(ASSETS_DIR, "cards")

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

THEMES = {
    "light": {
        "bg": "#ffffff",
        "tile_bg": "#f6f8fa",
        "border": "#d0d7de",
        "title": "#0f766e",
        "text": "#1f2328",
        "muted": "#656d76",
        "pill_bg": "#f6f8fa",
        "pill_text": "#57606a",
        "accent": "#0d9488",
        "icon_frame": "#64748b",
    },
    "dark": {
        "bg": "#0d1117",
        "tile_bg": "#161b22",
        "border": "#30363d",
        "title": "#2dd4bf",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "pill_bg": "#161b22",
        "pill_text": "#8b949e",
        "accent": "#14b8a6",
        "icon_frame": "#94a3b8",
    },
}

# 3 balanced rows x 5 tools = 15 authentic tools from CV (label, dot color)
STACK_ROWS = [
    [
        ("Python", "#3776AB"),
        ("QGIS", "#589632"),
        ("PostGIS", "#336791"),
        ("ArcGIS Pro", "#0079C1"),
        ("GeoServer", "#2B90D9"),
    ],
    [
        ("Pix4D", "#0D9488"),
        ("Metashape", "#0D9488"),
        ("RealityScan", "#0D9488"),
        ("RIEGL LiDAR", "#0D9488"),
        ("TerraSolid", "#0D9488"),
    ],
    [
        ("CloudCompare", "#0284C7"),
        ("Leica Infinity", "#0284C7"),
        ("POSPac", "#0284C7"),
        ("FME", "#F59E0B"),
        ("Git & Actions", "#F05032"),
    ],
]


def _icon_divide_polygon(t):
    return (
        '<g transform="translate(20, 18) scale(0.36)">'
        f'<g fill="none" stroke="{t["icon_frame"]}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M9 24.5 L14.5 11.5 Q15.5 9.5 18 9.2 L25 8.5"/>'
        '<path d="M39.5 7.2 L47.5 6.5 Q49.8 6.4 50.8 8.6 L56 22.5"/>'
        '<path d="M55.5 39.5 L49.5 53.2 Q48.5 55.2 46.2 55.4 L39 55.8"/>'
        '<path d="M25 56.5 L16.8 57 Q14.5 57.1 13.5 54.8 L8.5 41"/>'
        "</g>"
        '<line x1="32" y1="6.5" x2="32" y2="57.5" stroke="#fa1228" stroke-width="5" stroke-linecap="round"/>'
        '<line x1="6.5" y1="32" x2="57.5" y2="31.5" stroke="#fa1228" stroke-width="5" stroke-linecap="round"/>'
        "</g>"
    )


def _icon_raster_shifter(t):
    return (
        f'<g transform="translate(20, 19)" fill="none" stroke="{t["accent"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="2" y="2" width="11" height="11" rx="1.8" opacity="0.45"/>'
        '<rect x="8" y="8" width="11" height="11" rx="1.8"/>'
        '<path d="M5 16 L8 16 M6.5 14.5 L8 16 L6.5 17.5" stroke-width="1.5"/>'
        "</g>"
    )


def _icon_dms_converter(t):
    return (
        f'<g transform="translate(20, 19)" fill="none" stroke="{t["accent"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="10.5" cy="10.5" r="8.5"/>'
        '<path d="M10.5 2 V19 M2 10.5 H19"/>'
        '<circle cx="10.5" cy="10.5" r="2.8" fill="none"/>'
        "</g>"
    )


CARDS = [
    {
        "slug": "divide-polygon",
        "title": "divide-polygon",
        "badge": "QGIS 3 & 4",
        "lines": [
            "Equal-area 2D compact blocks & 1D parallel strips in QGIS.",
            "Auto-angle, concave bend zones, holes & true ground areas.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "tags": ["Zero Dependencies", "GPL-3.0"],
        "icon": _icon_divide_polygon,
    },
    {
        "slug": "raster-shifter",
        "title": "raster-shifter",
        "badge": "QGIS Plugin",
        "lines": [
            "Shift rasters horizontally (X/Y) and apply constant vertical",
            "offsets (Z) to single-band DEMs and elevation surfaces.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "tags": ["DEM / Raster", "GPL-2.0"],
        "icon": _icon_raster_shifter,
    },
    {
        "slug": "dms-dd-converter",
        "title": "dms-dd-converter",
        "badge": "Desktop App",
        "lines": [
            "Offline Windows app for exact DMS, DDM & Decimal Degrees",
            "conversion with map preview and CSV / KML / GeoJSON export.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "tags": ["Geodesy", "MIT"],
        "icon": _icon_dms_converter,
    },
]


def render_stack_svg(theme_name):
    t = THEMES[theme_name]
    cols = max(len(r) for r in STACK_ROWS)
    rows = len(STACK_ROWS)
    pad_x, pad_y = 2, 2
    gap_x, gap_y = 10, 10
    tile_w, tile_h = 158, 36
    w = pad_x * 2 + cols * tile_w + (cols - 1) * gap_x
    h = pad_y * 2 + rows * tile_h + (rows - 1) * gap_y

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Core Geomatics and Geospatial Stack">',
    ]
    for r_idx, row in enumerate(STACK_ROWS):
        y = pad_y + r_idx * (tile_h + gap_y)
        for c_idx, (label, dot) in enumerate(row):
            x = pad_x + c_idx * (tile_w + gap_x)
            parts.append(
                f'  <rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="8" '
                f'fill="{t["tile_bg"]}" stroke="{t["border"]}" stroke-width="1"/>'
            )
            parts.append(
                f'  <circle cx="{x + 16}" cy="{y + tile_h / 2:.1f}" r="4.2" fill="{dot}"/>'
            )
            parts.append(
                f'  <text x="{x + 28}" y="{y + 22.5}" fill="{t["text"]}" '
                f'font-family="{FONT}" font-size="13" font-weight="500">{escape(label)}</text>'
            )
    parts.append("</svg>\n")
    return "\n".join(parts)


def render_card_svg(card, theme_name):
    t = THEMES[theme_name]
    w, h = 420, 146
    badge = card["badge"]
    badge_w = max(72, len(badge) * 7 + 20)
    badge_x = w - 18 - badge_w

    meta_items = []
    mx = 20
    # Language dot + name
    meta_items.append(f'  <circle cx="{mx + 5}" cy="121" r="5" fill="{card["lang_color"]}"/>')
    meta_items.append(
        f'  <text x="{mx + 15}" y="125" fill="{t["muted"]}" font-family="{FONT}" font-size="12">{escape(card["lang"])}</text>'
    )
    mx += 22 + len(card["lang"]) * 7 + 16
    for tag in card["tags"]:
        meta_items.append(
            f'  <text x="{mx}" y="125" fill="{t["muted"]}" font-family="{FONT}" font-size="12">·  {escape(tag)}</text>'
        )
        mx += len(tag) * 7 + 26

    lines_svg = []
    for idx, line in enumerate(card["lines"]):
        ly = 68 + idx * 19
        lines_svg.append(
            f'  <text x="20" y="{ly}" fill="{t["muted"]}" font-family="{FONT}" font-size="13">{escape(line)}</text>'
        )

    svg = "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(card["title"])}">',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>',
        f'  {card["icon"](t)}',
        f'  <text x="50" y="35" fill="{t["title"]}" font-family="{FONT}" font-size="16" font-weight="600">{escape(card["title"])}</text>',
        f'  <rect x="{badge_x}" y="18" width="{badge_w}" height="22" rx="11" fill="{t["pill_bg"]}" stroke="{t["border"]}" stroke-width="1"/>',
        f'  <text x="{badge_x + badge_w / 2:.1f}" y="33" text-anchor="middle" fill="{t["pill_text"]}" font-family="{FONT}" font-size="11.5" font-weight="500">{escape(badge)}</text>',
        *lines_svg,
        *meta_items,
        "</svg>\n",
    ])
    return svg


def main():
    os.makedirs(CARDS_DIR, exist_ok=True)
    written = []
    for theme in ("light", "dark"):
        stack_path = os.path.join(ASSETS_DIR, f"stack-{theme}.svg")
        svg = render_stack_svg(theme)
        ET.fromstring(svg)
        with open(stack_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        written.append(stack_path)

        for card in CARDS:
            card_path = os.path.join(CARDS_DIR, f"{card['slug']}-{theme}.svg")
            c_svg = render_card_svg(card, theme)
            ET.fromstring(c_svg)
            with open(card_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(c_svg)
            written.append(card_path)

    print(f"Generated and validated {len(written)} SVG asset(s).")


if __name__ == "__main__":
    main()
