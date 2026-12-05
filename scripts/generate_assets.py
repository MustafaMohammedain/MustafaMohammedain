"""Generate light and dark GitHub-native SVG assets for MustafaMohammedain's profile README.

Usage:
    python scripts/generate_assets.py

Produces:
- ``assets/stack-{light,dark}.svg``: compact 2x8 icon-tile grid (skillicons-style)
  with recognizable vector logos for Geomatics, GIS, Photogrammetry & LiDAR tools.
- ``assets/cards/<slug>-{light,dark}.svg``: crisp 400x140 transparent-fill cards
  with rx=12 corners and tight typography inspired by modern minimalist GitHub cards.
"""

from html import escape
import os
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")
CARDS_DIR = os.path.join(ASSETS_DIR, "cards")

FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, Ubuntu, Helvetica, Arial, sans-serif"

THEMES = {
    "light": {
        "tile_bg": "#f6f8fa",
        "border": "#e1e4e8",
        "tile_border": "#d8dee4",
        "title": "#0d9488",
        "desc": "#416368",
        "muted": "#57606a",
        "label": "#334155",
        "accent": "#0d9488",
        "icon_muted": "#64748b",
    },
    "dark": {
        "tile_bg": "#161b22",
        "border": "#30363d",
        "tile_border": "#30363d",
        "title": "#2dd4bf",
        "desc": "#94a3b8",
        "muted": "#8b949e",
        "label": "#cbd5e1",
        "accent": "#14b8a6",
        "icon_muted": "#94a3b8",
    },
}


# ---------------------------------------------------------------------------
# Compact 32x32 Vector Logos for the Core Stack (2 rows x 8 = 16 tools)
# ---------------------------------------------------------------------------

def _logo_python(_t):
    return (
        '<g transform="translate(0,0)">'
        '<path d="M15.8 3C11.2 3 11.5 5 11.5 5v3.2h5.9v1H9.2S6 8.8 6 13.5c0 4.6 2.8 4.4 2.8 4.4h1.7v-2.1s-.1-2.8 2.8-2.8h4.8s2.7 0 2.7-2.6V5.7S21.2 3 15.8 3Zm-2.6 1.6a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2Z" fill="#3776AB"/>'
        '<path d="M16.2 29c4.6 0 4.3-2 4.3-2v-3.2h-5.9v-1h8.2S26 23.2 26 18.5c0-4.6-2.8-4.4-2.8-4.4h-1.7v2.1s.1 2.8-2.8 2.8h-4.8s-2.7 0-2.7 2.6v4.7S10.8 29 16.2 29Zm2.6-1.6a1.1 1.1 0 1 1 0-2.2 1.1 1.1 0 0 1 0 2.2Z" fill="#FFD43B"/>'
        "</g>"
    )


def _logo_qgis(_t):
    return (
        "<g>"
        '<path d="M16 4.5a11.5 11.5 0 1 0 7.1 20.5l-3.2-3.2a6.9 6.9 0 1 1 2.2-2.2l3.2 3.2A11.5 11.5 0 0 0 16 4.5Z" fill="#589632"/>'
        '<path d="M16.5 16.5 L28 28 L23 28 L14.5 19.5 Z" fill="#93B023"/>'
        '<path d="M14.5 14.5 L21 21 L18 24 L14.5 14.5 Z" fill="#EE7913"/>'
        "</g>"
    )


def _logo_postgis(_t):
    return (
        "<g>"
        '<circle cx="16" cy="15.5" r="10.5" fill="none" stroke="#336791" stroke-width="2.2"/>'
        '<ellipse cx="16" cy="15.5" rx="5.2" ry="10.5" fill="none" stroke="#336791" stroke-width="1.6"/>'
        '<path d="M6.2 12.2 H25.8 M6.2 18.8 H25.8" stroke="#336791" stroke-width="1.6"/>'
        '<path d="M21 20.5 C25 21 27 24 25.5 27.5 C24.3 25 22.8 24.5 21 24.5" fill="none" stroke="#0D9488" stroke-width="2.4" stroke-linecap="round"/>'
        "</g>"
    )


def _logo_arcgis(_t):
    return (
        "<g>"
        '<circle cx="16" cy="16" r="11" fill="#0079C1"/>'
        '<path d="M6.5 12.5 Q16 8 25.5 12.5 Q18 18 6.5 12.5 Z" fill="#38BDF8" opacity="0.85"/>'
        '<path d="M7 19.5 Q16 14 25 19.5 Q16 25 7 19.5 Z" fill="#0284C7"/>'
        '<path d="M16 5 L23 16 L16 27 L9 16 Z" fill="none" stroke="#ffffff" stroke-width="1.5" opacity="0.9"/>'
        "</g>"
    )


def _logo_geoserver(_t):
    return (
        "<g>"
        '<circle cx="16" cy="16" r="10.5" fill="#0284C7" opacity="0.16" stroke="#0284C7" stroke-width="2"/>'
        '<path d="M7.5 13 L16 8.5 L24.5 13 L16 17.5 Z" fill="#0D9488"/>'
        '<path d="M7.5 17.5 L16 22 L24.5 17.5" fill="none" stroke="#0284C7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M7.5 21.5 L16 26 L24.5 21.5" fill="none" stroke="#0284C7" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" opacity="0.65"/>'
        "</g>"
    )


def _logo_fme(_t):
    return (
        "<g>"
        '<rect x="5" y="5" width="22" height="22" rx="5" fill="#F59E0B" opacity="0.18" stroke="#F59E0B" stroke-width="2"/>'
        '<path d="M10 11 H22 M10 16 H18 M10 21 H22" stroke="#D97706" stroke-width="2.4" stroke-linecap="round"/>'
        '<circle cx="21.5" cy="16" r="2.2" fill="#0D9488"/>'
        "</g>"
    )


def _logo_git(_t):
    return (
        "<g>"
        '<rect x="6.5" y="6.5" width="19" height="19" rx="3.2" transform="rotate(45 16 16)" fill="#F05032"/>'
        '<path d="M12.5 11.5 L19.5 18.5 M16 15 V21.5" stroke="#ffffff" stroke-width="2.1" stroke-linecap="round"/>'
        '<circle cx="16" cy="14.5" r="2" fill="#ffffff"/>'
        '<circle cx="19.5" cy="18.5" r="2" fill="#ffffff"/>'
        '<circle cx="16" cy="21.5" r="2" fill="#ffffff"/>'
        "</g>"
    )


def _logo_actions(_t):
    return (
        "<g>"
        '<circle cx="16" cy="16" r="10.5" fill="#2088FF" opacity="0.16" stroke="#2088FF" stroke-width="2"/>'
        '<polygon points="13.5,11 22,16 13.5,21" fill="#2088FF"/>'
        "</g>"
    )


def _logo_pix4d(_t):
    return (
        "<g>"
        '<rect x="5.5" y="5.5" width="9" height="9" rx="2" fill="#0D9488"/>'
        '<rect x="17.5" y="5.5" width="9" height="9" rx="2" fill="#14B8A6"/>'
        '<rect x="5.5" y="17.5" width="9" height="9" rx="2" fill="#0F766E"/>'
        '<rect x="17.5" y="17.5" width="9" height="9" rx="2" fill="none" stroke="#0D9488" stroke-width="2" stroke-dasharray="2.5 2"/>'
        "</g>"
    )


def _logo_metashape(_t):
    return (
        "<g>"
        '<polygon points="16,4.5 26.5,10.5 26.5,21.5 16,27.5 5.5,21.5 5.5,10.5" fill="#2563EB" opacity="0.15" stroke="#2563EB" stroke-width="1.9" stroke-linejoin="round"/>'
        '<path d="M16 4.5 V27.5 M5.5 10.5 L26.5 21.5 M26.5 10.5 L5.5 21.5" stroke="#2563EB" stroke-width="1.4" opacity="0.85"/>'
        '<circle cx="16" cy="16" r="2.6" fill="#0D9488"/>'
        "</g>"
    )


def _logo_realityscan(_t):
    return (
        "<g>"
        '<polygon points="16,5 26.5,24.5 5.5,24.5" fill="none" stroke="#0D9488" stroke-width="2.1" stroke-linejoin="round"/>'
        '<polygon points="16,11.5 21.5,22 10.5,22" fill="#0D9488" opacity="0.28"/>'
        '<circle cx="16" cy="5" r="2" fill="#14B8A6"/>'
        '<circle cx="26.5" cy="24.5" r="2" fill="#14B8A6"/>'
        '<circle cx="5.5" cy="24.5" r="2" fill="#14B8A6"/>'
        "</g>"
    )


def _logo_riegl(_t):
    return (
        "<g>"
        '<path d="M16 6 L6.5 24 M16 6 L11.5 25.5 M16 6 L16 26 M16 6 L20.5 25.5 M16 6 L25.5 24" stroke="#E11D48" stroke-width="1.6" stroke-linecap="round" opacity="0.85"/>'
        '<circle cx="16" cy="6.5" r="2.8" fill="#E11D48"/>'
        '<path d="M6 25 Q16 21 26 25" fill="none" stroke="#0D9488" stroke-width="2.2" stroke-linecap="round"/>'
        "</g>"
    )


def _logo_terrasolid(_t):
    return (
        "<g>"
        '<path d="M5 23 L12 11 L17.5 18 L22 13 L27 23 Z" fill="#0D9488" opacity="0.22" stroke="#0D9488" stroke-width="2" stroke-linejoin="round"/>'
        '<circle cx="12" cy="11" r="2" fill="#0D9488"/>'
        '<circle cx="22" cy="13" r="2" fill="#0D9488"/>'
        '<circle cx="17.5" cy="18" r="1.8" fill="#14B8A6"/>'
        "</g>"
    )


def _logo_cloudcompare(_t):
    return (
        "<g>"
        '<circle cx="12.5" cy="16" r="7.5" fill="#0284C7" opacity="0.2" stroke="#0284C7" stroke-width="2" stroke-dasharray="3 2.2"/>'
        '<circle cx="19.5" cy="16" r="7.5" fill="#0D9488" opacity="0.2" stroke="#0D9488" stroke-width="2" stroke-dasharray="3 2.2"/>'
        '<circle cx="16" cy="16" r="2.1" fill="#0D9488"/>'
        "</g>"
    )


def _logo_leica(_t):
    return (
        "<g>"
        '<circle cx="16" cy="16" r="10" fill="none" stroke="#DC2626" stroke-width="2"/>'
        '<path d="M16 4.5 V10 M16 22 V27.5 M4.5 16 H10 M22 16 H27.5" stroke="#DC2626" stroke-width="2" stroke-linecap="round"/>'
        '<circle cx="16" cy="16" r="2.8" fill="#DC2626"/>'
        "</g>"
    )


def _logo_pospac(_t):
    return (
        "<g>"
        '<path d="M5.5 23 C10 23 11 9 17 13 C21 15.5 22 9.5 26.5 8" fill="none" stroke="#0D9488" stroke-width="2.4" stroke-linecap="round"/>'
        '<circle cx="6.5" cy="22.8" r="2.2" fill="#0284C7"/>'
        '<circle cx="17" cy="13" r="2.2" fill="#0D9488"/>'
        '<circle cx="26" cy="8.2" r="2.4" fill="#14B8A6"/>'
        "</g>"
    )


# 2 crisp rows x 8 tools = 16 tools (no PyQGIS)
STACK_ROWS = [
    [
        ("Python", _logo_python),
        ("QGIS", _logo_qgis),
        ("PostGIS", _logo_postgis),
        ("ArcGIS Pro", _logo_arcgis),
        ("GeoServer", _logo_geoserver),
        ("FME", _logo_fme),
        ("Git", _logo_git),
        ("Actions", _logo_actions),
    ],
    [
        ("Pix4D", _logo_pix4d),
        ("Metashape", _logo_metashape),
        ("RealityScan", _logo_realityscan),
        ("RIEGL", _logo_riegl),
        ("TerraSolid", _logo_terrasolid),
        ("CloudComp.", _logo_cloudcompare),
        ("Leica GNSS", _logo_leica),
        ("POSPac", _logo_pospac),
    ],
]


# ---------------------------------------------------------------------------
# Repo Card Icons (18x18) & Card Definitions (400x140 Yarroudh-grade)
# ---------------------------------------------------------------------------

def _card_icon_divide_polygon(t):
    return (
        '<g transform="translate(22, 19) scale(0.32)">'
        f'<g fill="none" stroke="{t["icon_muted"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M9 24.5 L14.5 11.5 Q15.5 9.5 18 9.2 L25 8.5"/>'
        '<path d="M39.5 7.2 L47.5 6.5 Q49.8 6.4 50.8 8.6 L56 22.5"/>'
        '<path d="M55.5 39.5 L49.5 53.2 Q48.5 55.2 46.2 55.4 L39 55.8"/>'
        '<path d="M25 56.5 L16.8 57 Q14.5 57.1 13.5 54.8 L8.5 41"/>'
        "</g>"
        '<line x1="32" y1="6.5" x2="32" y2="57.5" stroke="#fa1228" stroke-width="5.5" stroke-linecap="round"/>'
        '<line x1="6.5" y1="32" x2="57.5" y2="31.5" stroke="#fa1228" stroke-width="5.5" stroke-linecap="round"/>'
        "</g>"
    )


def _card_icon_raster_shifter(t):
    return (
        f'<g transform="translate(22, 20)" fill="none" stroke="{t["accent"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="1.5" y="1.5" width="10.5" height="10.5" rx="1.8" opacity="0.45"/>'
        '<rect x="7" y="7" width="10.5" height="10.5" rx="1.8"/>'
        "</g>"
    )


def _card_icon_dms_converter(t):
    return (
        f'<g transform="translate(22, 20)" fill="none" stroke="{t["accent"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="9.5" cy="9.5" r="8"/>'
        '<path d="M9.5 1.5 V17.5 M1.5 9.5 H17.5"/>'
        '<circle cx="9.5" cy="9.5" r="2.5"/>'
        "</g>"
    )


CARDS = [
    {
        "slug": "divide-polygon",
        "title": "divide-polygon",
        "lines": [
            "Equal-area 2D compact blocks & 1D parallel strips",
            "for QGIS 3 & 4 — auto-angle, zones & any CRS.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["QGIS 3 & 4", "GPL-3.0"],
        "icon": _card_icon_divide_polygon,
    },
    {
        "slug": "raster-shifter",
        "title": "raster-shifter",
        "lines": [
            "QGIS plugin to shift rasters horizontally (X/Y) and",
            "apply constant vertical offsets (Z) to DEMs.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["QGIS Plugin", "GPL-2.0"],
        "icon": _card_icon_raster_shifter,
    },
    {
        "slug": "dms-dd-converter",
        "title": "dms-dd-converter",
        "lines": [
            "Offline desktop app for exact DMS, DDM & Decimal",
            "Degrees conversion with map & CSV/KML/GeoJSON.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["Desktop App", "MIT"],
        "icon": _card_icon_dms_converter,
    },
]


def render_stack_svg(theme_name):
    t = THEMES[theme_name]
    cols = max(len(r) for r in STACK_ROWS)
    rows = len(STACK_ROWS)
    tile = 52
    cell_w = 68
    cell_h = 74
    gap_x = 10
    gap_y = 12
    pad = 4
    w = pad * 2 + cols * cell_w + (cols - 1) * gap_x
    h = pad * 2 + rows * cell_h + (rows - 1) * gap_y

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img" aria-label="Core Geomatics and Geospatial Stack">',
    ]
    for r_idx, row in enumerate(STACK_ROWS):
        y = pad + r_idx * (cell_h + gap_y)
        for c_idx, (label, logo_fn) in enumerate(row):
            cx = pad + c_idx * (cell_w + gap_x)
            tx = cx + (cell_w - tile) // 2
            lx = tx + (tile - 32) // 2
            ly = y + (tile - 32) // 2
            parts.append(
                f'  <rect x="{tx + 0.5}" y="{y + 0.5}" width="{tile - 1}" height="{tile - 1}" rx="12" '
                f'fill="{t["tile_bg"]}" stroke="{t["tile_border"]}" stroke-width="1"/>'
            )
            parts.append(f'  <g transform="translate({lx}, {ly})">{logo_fn(t)}</g>')
            parts.append(
                f'  <text x="{cx + cell_w / 2:.1f}" y="{y + tile + 16}" text-anchor="middle" '
                f'fill="{t["label"]}" font-family="{FONT}" font-size="11" font-weight="500">{escape(label)}</text>'
            )
    parts.append("</svg>\n")
    return "\n".join(parts)


def render_card_svg(card, theme_name):
    t = THEMES[theme_name]
    w, h = 400, 140

    lines_svg = [
        f'  <text x="24" y="{66 + idx * 19}" fill="{t["desc"]}" font-family="{FONT}" font-size="13" font-weight="400">{escape(line)}</text>'
        for idx, line in enumerate(card["lines"])
    ]

    # Tight, crisp bottom metadata row (no floating middots)
    footer = [
        f'  <circle cx="29" cy="117" r="5.2" fill="{card["lang_color"]}"/>',
        f'  <text x="41" y="121" fill="{t["muted"]}" font-family="{FONT}" font-size="12" font-weight="500">{escape(card["lang"])}</text>',
    ]
    mx = 98
    for tag in card["meta"]:
        pw = max(56, int(len(tag) * 6.6) + 16)
        footer.append(
            f'  <rect x="{mx}" y="106.5" width="{pw}" height="20" rx="10" fill="{t["tile_bg"]}" stroke="{t["tile_border"]}" stroke-width="1"/>'
        )
        footer.append(
            f'  <text x="{mx + pw / 2:.1f}" y="120.5" text-anchor="middle" fill="{t["muted"]}" font-family="{FONT}" font-size="11" font-weight="500">{escape(tag)}</text>'
        )
        mx += pw + 8

    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img" aria-label="{escape(card["title"])}">',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" stroke="{t["border"]}" stroke-width="1" fill="none"/>',
        f'  {card["icon"](t)}',
        f'  <text x="50" y="35" fill="{t["title"]}" font-family="{FONT}" font-size="17" font-weight="600">{escape(card["title"])}</text>',
        *lines_svg,
        *footer,
        "</svg>\n",
    ])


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
