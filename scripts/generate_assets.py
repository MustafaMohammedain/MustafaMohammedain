"""Generate light and dark GitHub-native SVG assets for MustafaMohammedain's profile README.

Usage:
    python scripts/generate_assets.py

Produces:
- ``assets/stack-{light,dark}.svg``: full-width 2x8 icon-tile grid (830px wide)
  with brand-faithful vector logos and full, unabbreviated tool names.
- ``assets/cta-linkedin.svg`` & ``assets/cta-qgis-{light,dark}.svg``:
  primary LinkedIn button + compact understated secondary QGIS Plugins button.
- ``assets/cards/<slug>-{light,dark}.svg``: crisp 400x140 transparent-fill cards
  featuring each project's real vector icon.
- ``assets/spacer.svg``: 1x1 transparent spacer for clean card gutters.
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
        "label": "#24292f",
        "accent": "#0d9488",
        "btn_bg": "#ffffff",
        "btn_border": "#d0d7de",
        "btn_text": "#24292f",
    },
    "dark": {
        "tile_bg": "#161b22",
        "border": "#30363d",
        "tile_border": "#30363d",
        "title": "#2dd4bf",
        "desc": "#94a3b8",
        "muted": "#8b949e",
        "label": "#c9d1d9",
        "accent": "#14b8a6",
        "btn_bg": "#161b22",
        "btn_border": "#30363d",
        "btn_text": "#c9d1d9",
    },
}


# ---------------------------------------------------------------------------
# Brand-faithful 32x32 Vector Logos for the Core Stack (2 rows x 8 = 16 tools)
# ---------------------------------------------------------------------------

def _logo_python(_t):
    return (
        "<g>"
        '<path d="M15.8 3C11.2 3 11.5 5 11.5 5v3.2h5.9v1H9.2S6 8.8 6 13.5c0 4.6 2.8 4.4 2.8 4.4h1.7v-2.1s-.1-2.8 2.8-2.8h4.8s2.7 0 2.7-2.6V5.7S21.2 3 15.8 3Zm-2.6 1.6a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2Z" fill="#3776AB"/>'
        '<path d="M16.2 29c4.6 0 4.3-2 4.3-2v-3.2h-5.9v-1h8.2S26 23.2 26 18.5c0-4.6-2.8-4.4-2.8-4.4h-1.7v2.1s.1 2.8-2.8 2.8h-4.8s-2.7 0-2.7 2.6v4.7S10.8 29 16.2 29Zm2.6-1.6a1.1 1.1 0 1 1 0-2.2 1.1 1.1 0 0 1 0 2.2Z" fill="#FFD43B"/>'
        "</g>"
    )


def _logo_qgis(_t):
    return (
        "<g>"
        '<path d="M15.6 4.2a11.4 11.4 0 1 0 7.2 20.2l-3.3-3.3a6.7 6.7 0 1 1 2.1-2.1l3.3 3.3A11.4 11.4 0 0 0 15.6 4.2Z" fill="#589632"/>'
        '<polygon points="15.2,15.2 28.2,28.2 23.2,28.2 15.2,20.2" fill="#93B023"/>'
        '<polygon points="14.2,14.2 21.8,21.8 18.4,25.2 14.2,17.8" fill="#EE7913"/>'
        "</g>"
    )


def _logo_postgis(_t):
    # Iconic PostgreSQL / PostGIS blue elephant head
    return (
        "<g>"
        '<path d="M21.8 6.5c-2-.7-4.1-.3-5.8.6-1.7-.9-3.9-1.3-5.9-.5-2.8 1.1-4.1 4.6-3.2 8.2.8 3.2 2.4 5.5 4.4 5.6.8 0 1.4-.4 1.7-1 .2 2.4.7 4.4 1.8 5.8.7.9 2.1 1.3 3.1.8.8-.4 1.2-1.4 1.2-2.6 0-.7-.1-1.3-.3-1.8 1.2.4 2.5.4 3.5-.1 2.1-1 3.4-4 3.3-7.6-.1-3.6-1.4-6.5-3.8-7.4Z" fill="#336791"/>'
        '<path d="M11.6 10.2c-1.8.8-2.6 3.2-2.1 5.6.4 1.8 1.5 2.7 2.4 2.4.8-.3 1.1-1.5 1-3.1-.1-1.7-.4-3.7-1.3-4.9Z" fill="#ffffff" opacity="0.24"/>'
        '<path d="M20.6 10.2c1.7.8 2.4 3.1 2 5.4-.3 1.7-1.3 2.5-2.1 2.2-.7-.3-1-1.4-.9-3 .1-1.7.3-3.5 1-4.6Z" fill="#ffffff" opacity="0.24"/>'
        '<circle cx="14.2" cy="12.2" r="1.15" fill="#ffffff"/>'
        '<circle cx="18.1" cy="12.2" r="1.15" fill="#ffffff"/>'
        '<path d="M16.1 15.2v6.6c0 1.5.7 2.4 1.8 2.2.8-.2 1.2-.9 1.1-1.8" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round"/>'
        '<path d="M13.2 17.8c-.3 1.2-.2 2.3.4 2.9M19.1 17.8c.3 1.2.2 2.3-.4 2.9" fill="none" stroke="#e2e8f0" stroke-width="1.3" stroke-linecap="round"/>'
        "</g>"
    )


def _logo_arcgis(_t):
    # Official ArcGIS Pro stacked isometric multi-color map layers icon
    return (
        "<g>"
        '<polygon points="16,18.2 27.2,23.2 16,28.2 4.8,23.2" fill="#005E95"/>'
        '<polygon points="16,13.6 27.2,18.6 16,23.6 4.8,18.6" fill="#007AC2"/>'
        '<polygon points="16,9.0 27.2,14.0 16,19.0 4.8,14.0" fill="#E11D48" opacity="0.92"/>'
        '<polygon points="16,4.2 27.2,9.2 16,14.2 4.8,9.2" fill="#F59E0B"/>'
        '<polygon points="16,4.2 27.2,9.2 16,14.2 16,4.2" fill="#FBBF24" opacity="0.65"/>'
        '<path d="M16 4.2 L27.2 9.2 L16 14.2 L4.8 9.2 Z" fill="none" stroke="#ffffff" stroke-width="0.9" opacity="0.7"/>'
        "</g>"
    )


def _logo_geoserver(_t):
    # Official GeoServer circular globe with green/blue geographic arcs
    return (
        "<g>"
        '<circle cx="16" cy="16" r="11" fill="#0092C8"/>'
        '<path d="M7.5 11.5 Q16 7.5 24.5 11.5 Q22 18.5 16 20 Q10 18.5 7.5 11.5 Z" fill="#78BE20"/>'
        '<path d="M11 21.5 Q16 18 21.5 21.5 Q18.5 26 16 26.5 Q13 26 11 21.5 Z" fill="#8CC63F" opacity="0.9"/>'
        '<ellipse cx="16" cy="16" rx="5.3" ry="11" fill="none" stroke="#ffffff" stroke-width="1.3" opacity="0.85"/>'
        '<path d="M5.4 16 H26.6 M7.2 11.2 H24.8 M7.2 20.8 H24.8" fill="none" stroke="#ffffff" stroke-width="1.2" opacity="0.8"/>'
        '<circle cx="16" cy="16" r="11" fill="none" stroke="#00739E" stroke-width="1.2"/>'
        "</g>"
    )


def _logo_fme(_t):
    # Safe Software FME colorful connected-dots integration mark
    return (
        "<g>"
        '<path d="M9.5 10.5 L21.5 10.5 L15.5 21.5 Z" fill="none" stroke="#94a3b8" stroke-width="1.6" opacity="0.7"/>'
        '<path d="M9.5 10.5 L22.5 21.5 M21.5 10.5 L9.5 21.5" stroke="#94a3b8" stroke-width="1.5" opacity="0.6"/>'
        '<circle cx="9.5" cy="10.5" r="4.2" fill="#0095DA"/>'
        '<circle cx="22.5" cy="10.5" r="4.2" fill="#8CC63F"/>'
        '<circle cx="9.5" cy="21.5" r="4.2" fill="#F58220"/>'
        '<circle cx="22.5" cy="21.5" r="4.2" fill="#FBB03B"/>'
        '<circle cx="16" cy="16" r="2.6" fill="#00529B"/>'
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
        '<circle cx="23.5" cy="8.5" r="2.1" fill="#2088FF"/>'
        "</g>"
    )


def _logo_pix4d(_t):
    # Official Pix4D hexagonal triangulation / Mobius loop in #084564 + #2AD463 + #00E676
    return (
        "<g>"
        '<polygon points="16,3.5 26.8,9.8 26.8,22.2 16,28.5 5.2,22.2 5.2,9.8" fill="#084564"/>'
        '<polygon points="16,6.8 24,11.5 16,16.2" fill="#2AD463"/>'
        '<polygon points="24,11.5 24,20.5 16,16.2" fill="#00E676"/>'
        '<polygon points="16,16.2 24,20.5 16,25.2" fill="#18A858"/>'
        '<polygon points="16,16.2 16,25.2 8,20.5" fill="#0E6B94"/>'
        '<polygon points="8,11.5 16,16.2 8,20.5" fill="#1789B5"/>'
        '<polygon points="16,6.8 16,16.2 8,11.5" fill="#2AD463" opacity="0.72"/>'
        '<polygon points="16,12.2 19.6,14.2 19.6,18.2 16,20.2 12.4,18.2 12.4,14.2" fill="#084564"/>'
        "</g>"
    )


def _logo_metashape(_t):
    # Official Agisoft Metashape multi-faceted low-poly 3D mesh sphere (#30D365 + #4E96DA)
    return (
        "<g>"
        '<polygon points="16,4.2 25.8,9.8 16,13.4" fill="#30D365"/>'
        '<polygon points="16,4.2 6.2,9.8 16,13.4" fill="#84E158"/>'
        '<polygon points="25.8,9.8 25.8,21.6 16,13.4" fill="#4E96DA"/>'
        '<polygon points="6.2,9.8 6.2,21.6 16,13.4" fill="#22B573"/>'
        '<polygon points="16,13.4 25.8,21.6 16,27.8" fill="#1D64B8"/>'
        '<polygon points="16,13.4 6.2,21.6 16,27.8" fill="#2D82C9"/>'
        '<path d="M16 4.2 L25.8 9.8 L25.8 21.6 L16 27.8 L6.2 21.6 L6.2 9.8 Z M16 4.2 V27.8 M6.2 9.8 L16 13.4 L25.8 9.8 M6.2 21.6 L16 13.4 L25.8 21.6" fill="none" stroke="#ffffff" stroke-width="0.9" opacity="0.75"/>'
        "</g>"
    )


def _logo_realityscan(_t):
    # Official RealityScan (Epic/Capturing Reality) dark-indigo badge + glowing cyan faceted 3D scan node
    return (
        "<g>"
        '<rect x="4" y="4" width="24" height="24" rx="6" fill="#0F172A"/>'
        '<polygon points="16,7.2 23.8,11.6 23.8,20.4 16,24.8 8.2,20.4 8.2,11.6" fill="none" stroke="#00D4FF" stroke-width="1.8" stroke-linejoin="round"/>'
        '<path d="M16 7.2 V16 L23.8 20.4 M16 16 L8.2 20.4" stroke="#38BDF8" stroke-width="1.5" opacity="0.85"/>'
        '<circle cx="16" cy="7.2" r="1.7" fill="#00F0FF"/>'
        '<circle cx="23.8" cy="20.4" r="1.7" fill="#00F0FF"/>'
        '<circle cx="8.2" cy="20.4" r="1.7" fill="#00F0FF"/>'
        '<circle cx="16" cy="16" r="2.1" fill="#ffffff"/>'
        "</g>"
    )


def _logo_riegl(_t):
    # Official RIEGL crimson emblem (#C8102E) with bold R + laser scan sweep
    return (
        "<g>"
        '<rect x="4" y="4" width="24" height="24" rx="6" fill="#C8102E"/>'
        '<path d="M10.5 22.5 V9.5 H17.2 C19.8 9.5 21.2 10.9 21.2 13.2 C21.2 15.1 20.1 16.4 18.2 16.8 L21.8 22.5 H18.5 L15.4 17.2 H13.3 V22.5 Z M13.3 14.8 H16.8 C18 14.8 18.6 14.2 18.6 13.2 C18.6 12.2 18 11.7 16.8 11.7 H13.3 Z" fill="#ffffff"/>'
        '<path d="M7.5 24.8 Q16 22.2 24.5 24.8" fill="none" stroke="#FCA5A5" stroke-width="1.4" stroke-linecap="round"/>'
        "</g>"
    )


def _logo_terrasolid(_t):
    # Official Terrasolid 3D terrain mesh & green/blue topographic block
    return (
        "<g>"
        '<polygon points="16,5 27,10.5 16,16 5,10.5" fill="#16A34A"/>'
        '<polygon points="5,10.5 16,16 16,27 5,21.5" fill="#0284C7"/>'
        '<polygon points="27,10.5 16,16 16,27 27,21.5" fill="#0369A1"/>'
        '<path d="M10.5 7.8 L21.5 13.2 M21.5 7.8 L10.5 13.2" stroke="#BBF7D0" stroke-width="1.2"/>'
        '<path d="M8.5 16.5 L12.5 18.5 L16 16 M16 21.5 L21.5 18.8 L27 16" fill="none" stroke="#BAE6FD" stroke-width="1.1" opacity="0.85"/>'
        "</g>"
    )


def _logo_cloudcompare(_t):
    # Official CloudCompare 3D bounding cube with elevation-colored point cloud dots
    return (
        "<g>"
        '<polygon points="16,4.5 26.5,10.2 26.5,21.8 16,27.5 5.5,21.8 5.5,10.2" fill="none" stroke="#64748B" stroke-width="1.5" stroke-linejoin="round"/>'
        '<path d="M16 4.5 V16 L26.5 21.8 M16 16 L5.5 21.8" stroke="#94A3B8" stroke-width="1" stroke-dasharray="2 2"/>'
        '<circle cx="16" cy="9.2" r="2.1" fill="#EF4444"/>'
        '<circle cx="12.5" cy="11.5" r="2" fill="#F59E0B"/>'
        '<circle cx="19.8" cy="12" r="2" fill="#FACC15"/>'
        '<circle cx="15.8" cy="14.6" r="2.1" fill="#22C55E"/>'
        '<circle cx="10.2" cy="15.8" r="1.9" fill="#14B8A6"/>'
        '<circle cx="21.5" cy="16.4" r="1.9" fill="#06B6D4"/>'
        '<circle cx="13.5" cy="19.4" r="2" fill="#0284C7"/>'
        '<circle cx="18.6" cy="20.2" r="2" fill="#2563EB"/>'
        '<circle cx="16" cy="23.2" r="1.8" fill="#1D4ED8"/>'
        "</g>"
    )


def _logo_leica(_t):
    # Official Leica Geosystems red medallion (#E2001A) with white italic script mark
    return (
        "<g>"
        '<circle cx="16" cy="16" r="11.5" fill="#E2001A"/>'
        '<text x="16" y="19.6" text-anchor="middle" fill="#ffffff" font-family="Georgia, \'Times New Roman\', serif" font-style="italic" font-weight="700" font-size="10.2">Leica</text>'
        '<path d="M8.5 21.8 Q16 23.6 23.5 21.2" fill="none" stroke="#ffffff" stroke-width="1.2" stroke-linecap="round" opacity="0.9"/>'
        "</g>"
    )


def _logo_pospac(_t):
    # Official Trimble / Applanix POSPac blue delta globe + inertial trajectory arc
    return (
        "<g>"
        '<polygon points="16,4.5 27,25 5,25" fill="#005F9E" stroke="#005F9E" stroke-width="1.2" stroke-linejoin="round"/>'
        '<path d="M9.2 21.2 Q16 14 22.8 18.8" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M11.8 16.2 Q16 11 20.5 14" fill="none" stroke="#38BDF8" stroke-width="1.7" stroke-linecap="round"/>'
        '<circle cx="16" cy="10.5" r="1.8" fill="#ffffff"/>'
        "</g>"
    )


# 2 crisp rows x 8 tools = 16 tools — all spelled out in full (no PyQGIS)
STACK_ROWS = [
    [
        ("Python", _logo_python),
        ("QGIS", _logo_qgis),
        ("PostGIS", _logo_postgis),
        ("ArcGIS Pro", _logo_arcgis),
        ("GeoServer", _logo_geoserver),
        ("FME", _logo_fme),
        ("Git", _logo_git),
        ("GitHub Actions", _logo_actions),
    ],
    [
        ("Pix4D", _logo_pix4d),
        ("Metashape", _logo_metashape),
        ("RealityScan", _logo_realityscan),
        ("RIEGL", _logo_riegl),
        ("TerraSolid", _logo_terrasolid),
        ("CloudCompare", _logo_cloudcompare),
        ("Leica Infinity", _logo_leica),
        ("POSPac", _logo_pospac),
    ],
]


# ---------------------------------------------------------------------------
# Actual Project Icons (all 3 copied verbatim from Mustafa's real icon.svg files!)
# ---------------------------------------------------------------------------

def _card_icon_divide_polygon(_t):
    # Verbatim from Divide Polygon/qgis_plugin/divide_polygon/icon.svg (64x64)
    return (
        '<g transform="translate(22, 18) scale(0.36)">'
        '<g fill="none" stroke="#b6c0cb" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M9 24.5 L14.5 11.5 Q15.5 9.5 18 9.2 L25 8.5"/>'
        '<path d="M39.5 7.2 L47.5 6.5 Q49.8 6.4 50.8 8.6 L56 22.5"/>'
        '<path d="M55.5 39.5 L49.5 53.2 Q48.5 55.2 46.2 55.4 L39 55.8"/>'
        '<path d="M25 56.5 L16.8 57 Q14.5 57.1 13.5 54.8 L8.5 41"/>'
        "</g>"
        '<line x1="32" y1="6.5" x2="32" y2="57.5" stroke="#fa1228" stroke-width="4.8" stroke-linecap="round"/>'
        '<line x1="6.5" y1="32" x2="57.5" y2="31.5" stroke="#fa1228" stroke-width="4.8" stroke-linecap="round"/>'
        "</g>"
    )


def _card_icon_raster_shifter(_t):
    # Verbatim from Raster Shifter/qgis_plugin/raster_shifter/icon.svg (64x64)
    return (
        '<g transform="translate(22, 18) scale(0.36)">'
        '<g fill="none" stroke="#b6c0cb" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M5.5 34 V26.5 Q5.5 23.5 8.5 23.5 H16"/>'
        '<path d="M5.5 49 V55.5 Q5.5 58.5 8.5 58.5 H16"/>'
        '<path d="M31 58.5 H37.5 Q40.5 58.5 40.5 55.5 V49"/>'
        "</g>"
        '<g fill="#fa1228">'
        '<rect x="24" y="4" width="16.5" height="16.5" rx="3.8"/>'
        '<rect x="43.5" y="4" width="16.5" height="16.5" rx="3.8"/>'
        '<rect x="24" y="23.5" width="16.5" height="16.5" rx="3.8"/>'
        '<rect x="43.5" y="23.5" width="16.5" height="16.5" rx="3.8"/>'
        "</g>"
        '<path d="M10.5 53.5 L20.8 43.2" fill="none" stroke="#fa1228" stroke-width="4.8" stroke-linecap="round"/>'
        '<path d="M12.5 42.6 L21.6 42.4 L21.4 51.5" fill="none" stroke="#fa1228" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>'
        "</g>"
    )


def _card_icon_dms_converter(_t):
    # Verbatim from DMS-DD Converter/icon.svg (64x64)
    return (
        '<g transform="translate(22, 18) scale(0.36)">'
        '<rect x="3" y="4" width="38" height="24" rx="6.5" fill="#b6c0cb"/>'
        '<circle cx="12.5" cy="16.5" r="4.3" fill="none" stroke="#ffffff" stroke-width="3"/>'
        '<path d="M23.5 11 L21.8 18.2" fill="none" stroke="#ffffff" stroke-width="2.9" stroke-linecap="round"/>'
        '<path d="M31 11 L29.3 18.2 M36.2 11 L34.5 18.2" fill="none" stroke="#ffffff" stroke-width="2.9" stroke-linecap="round"/>'
        '<rect x="29" y="34" width="32" height="26" rx="6.5" fill="#fa1228"/>'
        '<circle cx="39.5" cy="51.5" r="3" fill="#ffffff"/>'
        '<circle cx="49.5" cy="45" r="4.8" fill="none" stroke="#ffffff" stroke-width="3.2"/>'
        '<path d="M45.5 12 H50 Q55 12 55 17 V27" fill="none" stroke="#fa1228" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M50 22.5 L55 28 L60 22.5" fill="none" stroke="#fa1228" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M23 51 H14 Q9 51 9 46 V35.5" fill="none" stroke="#b6c0cb" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M4 40 L9 34.5 L14 40" fill="none" stroke="#b6c0cb" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>'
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


# ---------------------------------------------------------------------------
# Compact CTA Pills (LinkedIn dominant primary + subtle understated QGIS button)
# ---------------------------------------------------------------------------

def render_linkedin_cta():
    w, h = 166, 30
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Connect on LinkedIn">',
        f'  <rect width="{w}" height="{h}" rx="6" fill="#0A66C2"/>',
        '  <g transform="translate(11, 7) scale(0.67)" fill="#ffffff">',
        '    <path d="M20.45 20.45h-3.55v-5.57c0-1.33-.03-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.36V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.26 2.37 4.26 5.46v6.28ZM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12ZM7.12 20.45H3.56V9h3.56v11.45ZM22.22 0H1.77C.79 0 0 .77 0 1.72v20.56C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.72V1.72C24 .77 23.2 0 22.22 0Z"/>',
        "  </g>",
        f'  <text x="34" y="19.5" fill="#ffffff" font-family="{FONT}" font-size="12.5" font-weight="600">Connect on LinkedIn</text>',
        "</svg>\n",
    ])


def render_qgis_cta(theme_name):
    t = THEMES[theme_name]
    w, h = 114, 30
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="QGIS Plugins">',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t["btn_bg"]}" stroke="{t["btn_border"]}" stroke-width="1"/>',
        '  <g transform="translate(10, 6.5) scale(0.52)">',
        '    <path d="M15.6 4.2a11.4 11.4 0 1 0 7.2 20.2l-3.3-3.3a6.7 6.7 0 1 1 2.1-2.1l3.3 3.3A11.4 11.4 0 0 0 15.6 4.2Z" fill="#589632"/>',
        '    <polygon points="15.2,15.2 28.2,28.2 23.2,28.2 15.2,20.2" fill="#93B023"/>',
        '    <polygon points="14.2,14.2 21.8,21.8 18.4,25.2 14.2,17.8" fill="#EE7913"/>',
        "  </g>",
        f'  <text x="32" y="19.2" fill="{t["btn_text"]}" font-family="{FONT}" font-size="12" font-weight="500">QGIS Plugins</text>',
        "</svg>\n",
    ])


def render_stack_svg(theme_name):
    t = THEMES[theme_name]
    cols = max(len(r) for r in STACK_ROWS)
    rows = len(STACK_ROWS)
    tile = 54
    cell_w = 94
    cell_h = 78
    gap_x = 10
    gap_y = 14
    pad = 4
    w = pad * 2 + cols * cell_w + (cols - 1) * gap_x  # 830px — matches full GitHub column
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
                f'  <text x="{cx + cell_w / 2:.1f}" y="{y + tile + 17}" text-anchor="middle" '
                f'fill="{t["label"]}" font-family="{FONT}" font-size="11.5" font-weight="500">{escape(label)}</text>'
            )
    parts.append("</svg>\n")
    return "\n".join(parts)


def render_card_svg(card, theme_name):
    t = THEMES[theme_name]
    w, h = 400, 140

    lines_svg = [
        f'  <text x="24" y="{67 + idx * 19}" fill="{t["desc"]}" font-family="{FONT}" font-size="13" font-weight="400">{escape(line)}</text>'
        for idx, line in enumerate(card["lines"])
    ]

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
        f'  <text x="54" y="35" fill="{t["title"]}" font-family="{FONT}" font-size="17" font-weight="600">{escape(card["title"])}</text>',
        *lines_svg,
        *footer,
        "</svg>\n",
    ])


def main():
    os.makedirs(CARDS_DIR, exist_ok=True)
    written = []

    def _write(path, content):
        ET.fromstring(content)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        written.append(path)

    _write(os.path.join(ASSETS_DIR, "cta-linkedin.svg"), render_linkedin_cta())
    _write(
        os.path.join(ASSETS_DIR, "spacer.svg"),
        '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="1" viewBox="0 0 12 1"/>\n',
    )

    for theme in ("light", "dark"):
        _write(os.path.join(ASSETS_DIR, f"cta-qgis-{theme}.svg"), render_qgis_cta(theme))
        _write(os.path.join(ASSETS_DIR, f"stack-{theme}.svg"), render_stack_svg(theme))
        for card in CARDS:
            _write(os.path.join(CARDS_DIR, f"{card['slug']}-{theme}.svg"), render_card_svg(card, theme))

    print(f"Generated and validated {len(written)} SVG asset(s).")


if __name__ == "__main__":
    main()
