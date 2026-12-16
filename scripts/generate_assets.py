"""Generate light and dark GitHub-native SVG assets for MustafaMohammedain's profile README.

Usage:
    python scripts/generate_assets.py

Produces:
- ``assets/stack-{light,dark}.svg``: full-width 2x8 unboxed official logo grid
  (830px wide) embedding crisp official SVGs & transparent PNGs from ``assets/logos/``.
- ``assets/cta-linkedin.svg`` & ``assets/cta-qgis-{light,dark}.svg``:
  dominant LinkedIn primary button + compact understated QGIS Plugins button.
- ``assets/cards/<slug>-{light,dark}.svg``: crisp 400x154 transparent-fill cards
  featuring each project's real ``icon.svg`` (8 projects).
- ``assets/spacer.svg``: transparent spacer for clean card gutters.
"""

import base64
from html import escape
import os
import re
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")
LOGOS_DIR = os.path.join(ASSETS_DIR, "logos")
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

# 2 balanced rows x 8 official logos — full names, unboxed directly on canvas
# Each entry: (display_label, file_for_light, file_for_dark_or_None)
STACK_ROWS = [
    [
        ("Pix4D", "pix4d.svg", None),
        ("Metashape", "metashape.svg", None),
        ("ArcGIS Pro", "arcgis-pro.svg", None),
        ("QGIS", "qgis.svg", None),
        ("RealityScan", "realityscan-light.png", "realityscan-dark.png"),
        ("CloudCompare", "cloudcompare.png", None),
        ("TerraSolid", "terrasolid.png", None),
        ("Leica Infinity", "leica-infinity.png", None),
    ],
    [
        ("Python", "python.svg", None),
        ("PostgreSQL", "postgresql.svg", None),
        ("GeoServer", "geoserver.png", None),
        ("FME", "fme.png", None),
        ("RIEGL", "riegl.png", None),
        ("POSPac", "pospac.png", None),
        ("Git", "git.svg", None),
        ("GitHub Actions", "githubactions.svg", None),
    ],
]


def _embed_logo(filename, prefix, x, y, size):
    """Embed an official SVG or transparent PNG from assets/logos/ cleanly at (x, y)."""
    path = os.path.join(LOGOS_DIR, filename)
    if filename.lower().endswith(".png"):
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        return (
            f'  <image x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" '
            f'preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{b64}"/>'
        )

    # Inline SVG cleanly with collision-proof prefixed IDs
    with open(path, encoding="utf-8") as f:
        raw = f.read()

    raw = re.sub(r"<\?xml[^>]*\?>", "", raw)
    raw = re.sub(r"<!DOCTYPE[^>]*>", "", raw, flags=re.S)
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    raw = re.sub(r"<metadata[^>]*>.*?</metadata>", "", raw, flags=re.S)
    raw = re.sub(r"<sodipodi:namedview[^>]*/>", "", raw, flags=re.S)
    raw = re.sub(r"<sodipodi:namedview[^>]*>.*?</sodipodi:namedview>", "", raw, flags=re.S)

    m = re.search(r"<svg\b([^>]*)>(.*)</svg>", raw, flags=re.S)
    if not m:
        raise ValueError(f"Could not parse SVG root in {path}")
    attrs_str, inner = m.group(1), m.group(2)

    # Extract viewBox (or fall back to width/height)
    vb_m = re.search(r'viewBox\s*=\s*["\']([^"\']+)["\']', attrs_str)
    if vb_m:
        vb = vb_m.group(1).strip()
    else:
        wm = re.search(r'width\s*=\s*["\']([0-9.]+)', attrs_str)
        hm = re.search(r'height\s*=\s*["\']([0-9.]+)', attrs_str)
        w_val = wm.group(1) if wm else "64"
        h_val = hm.group(1) if hm else "64"
        vb = f"0 0 {w_val} {h_val}"

    # Strip editor-only attributes (inkscape:*, sodipodi:*)
    inner = re.sub(r'\s+(?:inkscape|sodipodi):[a-zA-Z0-9_-]+\s*=\s*"[^"]*"', "", inner)
    inner = re.sub(r"\s+(?:inkscape|sodipodi):[a-zA-Z0-9_-]+\s*=\s*'[^']*'", "", inner)

    # Namespace all IDs and references inside this SVG
    ids = set(re.findall(r'\bid\s*=\s*["\']([^"\']+)["\']', inner))
    for old_id in sorted(ids, key=len, reverse=True):
        new_id = f"{prefix}_{old_id}"
        inner = re.sub(rf'\bid\s*=\s*(["\']){re.escape(old_id)}\1', rf'id=\1{new_id}\1', inner)
        inner = re.sub(rf'url\(#{re.escape(old_id)}\)', f"url(#{new_id})", inner)
        inner = re.sub(
            rf'((?:xlink:)?href\s*=\s*["\'])#{re.escape(old_id)}(["\'])',
            rf"\g<1>#{new_id}\g<2>",
            inner,
        )
        # Also handle CSS class/style references if any
        inner = inner.replace(f"url('#{old_id}')", f"url('#{new_id}')")
        inner = inner.replace(f'url("#{old_id}")', f'url("#{new_id}")')

    # Namespace CSS classes inside <style> blocks so classes don't collide across SVGs
    if "<style" in inner:
        cls_names = set(re.findall(r"\.([a-zA-Z_][a-zA-Z0-9_-]*)\s*[{,:]", inner))
        for cls in sorted(cls_names, key=len, reverse=True):
            ncls = f"{prefix}_{cls}"
            inner = re.sub(rf"\.{re.escape(cls)}(?=[\s{{,:])", f".{ncls}", inner)
            inner = re.sub(
                rf'(class\s*=\s*["\'][^"\']*\b){re.escape(cls)}(\b[^"\']*["\'])',
                rf"\g<1>{ncls}\g<2>",
                inner,
            )

    return (
        f'  <svg x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" '
        f'viewBox="{vb}" preserveAspectRatio="xMidYMid meet">{inner}</svg>'
    )


# ---------------------------------------------------------------------------
# Actual Project Icons (all 8 copied verbatim from Mustafa's real icon.svg files)
# ---------------------------------------------------------------------------

def _card_icon_divide_polygon(_t):
    return (
        '<g transform="translate(20, 16) scale(0.625)">'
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
    return (
        '<g transform="translate(20, 16) scale(0.625)">'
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
    return (
        '<g transform="translate(20, 16) scale(0.625)">'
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


def _card_icon_raster_optimizer(_t):
    return (
        '<g transform="translate(20, 16) scale(0.625)">'
        '<path d="M8 21 V11 Q8 8 11 8 H21" fill="none" stroke="#b6c0cb" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M56 8 L47.5 16.5 M47.5 9.5 V16.5 H54.5 M8 56 L16.5 47.5 M16.5 54.5 V47.5 H9.5" fill="none" stroke="#fa1228" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<g fill="none" stroke="#b6c0cb" stroke-width="4.3" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M15.5 30 L30.5 37.5 L45.5 30"/>'
        '<path d="M18.5 39 L30.5 45 L42.5 39"/>'
        '</g>'
        '<g fill="#fa1228" stroke="#fa1228" stroke-width="0.7" stroke-linejoin="round">'
        '<polygon points="30.5,14.35 36.7,17.45 30.5,20.55 24.3,17.45"/>'
        '<polygon points="39.6,18.9 45.8,22 39.6,25.1 33.4,22"/>'
        '<polygon points="21.4,18.9 27.6,22 21.4,25.1 15.2,22"/>'
        '<polygon points="30.5,23.45 36.7,26.55 30.5,29.65 24.3,26.55"/>'
        '</g>'
        '<g fill="none" stroke="#fa1228" stroke-width="3.9" stroke-linecap="round">'
        '<path d="M41.5 56 A15.5 15.5 0 0 1 56 41.5"/>'
        '<path d="M48.9 56 A8.2 8.2 0 0 1 56 48.9"/>'
        '</g>'
        '</g>'
    )


def _card_icon_flight_planner(_t):
    return (
        '<g transform="translate(20, 16) scale(0.625)">'
        '<path d="M31 10 H15 Q10.5 10 9.8 14.4 L6.8 49.4 Q6.4 54 11 54.5 L47.5 55.5 Q52 55.6 52.6 51.2 L54 37.5" fill="none" stroke="#b6c0cb" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M17.5 45.5 H31 A6.5 6.5 0 0 0 31 32.5 H22 A6.5 6.5 0 0 1 22 19.5 H27.5" fill="none" stroke="#fa1228" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="17.5" cy="45.5" r="3.9" fill="#fa1228"/>'
        '<path d="M61 19.5 C61 17.6 58 16.8 53 16.8 L44.5 6.2 H40.5 L44.7 16.8 H38.5 L35.4 12.7 H32.8 L35 19.5 L32.8 26.3 H35.4 L38.5 22.2 H44.7 L40.5 32.8 H44.5 L53 22.2 C58 22.2 61 21.4 61 19.5 Z" fill="#fa1228" stroke="#fa1228" stroke-width="1" stroke-linejoin="round"/>'
        "</g>"
    )


def _card_icon_sort(_t):
    return (
        '<g transform="translate(20, 16) scale(0.625)">'
        '<g fill="none" stroke="#fa1228" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M16 47 L21 16 L48 25 V52"/>'
        '<path d="M42 46.5 L48 53 L54 46.5"/>'
        "</g>"
        '<circle cx="16" cy="47" r="10.4" fill="#fa1228"/>'
        '<path d="M13.6 44.3 L16.2 41.8 V52.2 M13.4 52.2 H19.0" fill="none" stroke="#ffffff" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="21" cy="16" r="10.4" fill="#b6c0cb"/>'
        '<path d="M17.8 13.7 C17.8 11.0 24.2 11.0 24.2 13.9 C24.2 16.0 21.4 17.6 17.7 21.0 H24.5" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="48" cy="25" r="10.4" fill="#b6c0cb"/>'
        '<path d="M44.9 21.8 C45.2 19.6 51.0 19.6 51.0 22.3 C51.0 24.1 49.0 24.9 47.2 24.9 C49.4 24.9 51.3 25.9 51.3 28.0 C51.3 30.8 45.1 30.9 44.7 28.5" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        "</g>"
    )


def _card_icon_basemap(_t):
    return (
        '<g transform="translate(22, 18) scale(0.36)">'
        '<path fill="#EDE1CB" fill-rule="evenodd" d="M20 0H80C91.046 0 100 8.954 100 20V80C100 91.046 91.046 100 80 100H20C8.954 100 0 91.046 0 80V20C0 8.954 8.954 0 20 0Z"/>'
        '<path fill="#6AC0E8" fill-rule="evenodd" d="M100 23.283L100 20C100 8.954 91.046 0 80 0L73.44 0Q77.38 14.89 100 23.283Z"/>'
        '<path fill="#FFFFFF" fill-rule="evenodd" d="M100 27.71L100 31.313L75.129 25.233L75.748 37.915L72.252 38.085L71.583 24.366L56.584 20.7L57.416 17.3L71.405 20.72L70.394 0L73.898 0L74.951 21.587L100 27.71Z"/>'
        '<path fill="#E69E08" fill-rule="evenodd" d="M100 37.045L100 43.018Q92.317 45.281 85.364 44.743Q80.208 44.343 72.105 41.586Q64.762 39.087 61.002 39.165Q54.885 39.291 47.628 44.34L44.372 39.66Q53.044 33.628 60.884 33.466Q65.648 33.368 73.941 36.19Q81.364 38.715 85.804 39.06Q92.419 39.572 100 37.045Z"/>'
        '<path fill="#4A6327" fill-rule="evenodd" d="M64.069 0L47 55L0 63.46L0 20C0 8.954 8.954 0 20 0L64.069 0L64.069 0Z"/>'
        '<path fill="#C79450" fill-rule="evenodd" d="M28.125 0L30 5L0.454 15.744C2.404 6.743 10.414 0 20 0L28.125 0Z"/>'
        '<path fill="#879436" fill-rule="evenodd" d="M0 20L35 6L39 21L6 26L0 20Z"/>'
        '<path fill="#ECB766" fill-rule="evenodd" d="M52.5 0L37 4L39 20L58 14L65.778 0L52.5 0Z"/>'
        '<path fill="#9BA820" fill-rule="evenodd" d="M60 15L39 22L42 34L50 36L60 15Z"/>'
        '<path fill="#638326" fill-rule="evenodd" d="M0 30L0 64L44 62L49 44L0 30Z"/>'
        '<path fill="#E6AC5F" fill-rule="evenodd" d="M0 58L0 34.467L13 31L26 45L0 58Z"/>'
        '<path fill="#334F23" fill-rule="evenodd" d="M0 30.615L0 20C0 19.147 0.053 18.307 0.157 17.482Q6.485 16.465 12.238 18.339Q17.766 20.141 26.424 26.971Q32.974 32.138 36.739 33.96Q42.724 36.856 49.772 36.604L50.228 49.396Q40.007 49.761 31.164 45.482Q26.142 43.052 18.496 37.02Q11.63 31.604 8.273 30.51Q4.619 29.319 0 30.615Z"/>'
        '<path fill="#C1BB73" fill-rule="evenodd" d="M0 28.751L0 20C0 19.777 0.004 19.556 0.011 19.335Q6.156 18.251 11.681 20.051Q16.903 21.753 25.309 28.384Q32.013 33.673 35.955 35.58Q42.342 38.671 49.836 38.403L50.164 47.597Q40.389 47.946 31.948 43.862Q27.103 41.517 19.611 35.607Q12.493 29.992 8.83 28.798Q4.855 27.503 0 28.751Z"/>'
        '<path fill="#006F7B" fill-rule="evenodd" d="M0 27.823L0 20.252Q6.02 19.153 11.402 20.907Q16.471 22.559 24.752 29.091Q31.533 34.44 35.563 36.39Q42.151 39.578 49.868 39.302L50.132 46.698Q40.58 47.039 32.34 43.052Q27.583 40.75 20.168 34.901Q12.924 29.186 9.109 27.943Q4.976 26.596 0 27.823Z"/>'
        '<path fill="#EFE3D2" fill-rule="evenodd" d="M35.5 100L20 100C8.954 100 0 91.046 0 80L0 61.776Q20.044 54 47 54L35.5 100Z"/>'
        '<path fill="#9B8064" fill-rule="evenodd" d="M0 73.818L0 69.962Q15.525 59.835 26.655 63.74Q39.759 68.338 36.583 88.232L35.014 100L31.786 100L33.417 87.768L33.42 87.747Q36.184 70.475 25.595 66.76Q15.349 63.165 0 73.818ZM0.256 83.209C0.088 82.164 0 81.092 0 80L0 79.253Q11.657 69.873 20.552 72.333Q32.183 75.55 27.562 96.347L27.552 96.394L26.521 100L23.193 100L24.448 95.607Q28.389 77.821 19.698 75.417Q11.745 73.217 0.256 83.209ZM4.216 92.285C3.554 91.435 2.958 90.529 2.438 89.577Q3.788 88.367 5.213 87.353Q10.023 83.929 13.722 84.153Q18.385 84.436 19.131 89.746Q19.674 93.61 17.759 99.876C16.678 99.755 15.624 99.549 14.602 99.263Q16.424 93.475 15.962 90.191Q15.58 87.471 13.528 87.347Q10.958 87.191 7.069 89.96Q5.602 91.004 4.216 92.285Z"/>'
        '<path fill="#27445D" fill-rule="evenodd" d="M100 45.382L100 80C100 91.046 91.046 100 80 100L35.458 100L46 54Q74.85 50.153 100 45.382Z"/>'
        '<path fill="#9BACBA" fill-rule="evenodd" d="M49.09 100L43.324 100Q53.223 75.693 78.499 65.487L73.513 51.914L78.487 50.086L83.475 63.663Q91.111 61.135 100 59.755L100 65.122Q92.114 66.406 85.31 68.658L94.526 93.748C93.244 95.102 91.775 96.277 90.16 97.231L80.337 70.492Q58.297 79.504 49.09 100Z"/>'
        '<path fill="#C1CCD7" fill-rule="evenodd" d="M77.208 100L71.562 100Q65.861 76.519 42.13 68.609L43.87 63.391Q71.189 72.497 77.208 100Z"/>'
        '<path fill="#FFF7EA" fill-rule="evenodd" d="M0 65.682L0 59.197Q10.638 54.101 21.895 52.293Q29.861 51.014 43.787 51.088Q45.943 51.1 47 51.1Q56.633 51.1 84.143 45.763Q93.787 43.892 100 42.766L100 48.661Q94.074 49.745 85.247 51.457Q57.191 56.9 47 56.9Q45.927 56.9 43.755 56.888Q30.308 56.816 22.815 58.019Q11.064 59.907 0 65.682Z"/>'
        '<path fill="#FFF7EA" fill-rule="evenodd" d="M33.688 100Q36.813 75.832 43.592 52.685Q50.474 29.185 63.087 0L69.41 0Q56.21 30.237 49.158 54.315Q42.611 76.669 39.537 100L33.688 100Z"/>'
        "</g>"
    )


def _card_icon_centerline(_t):
    return (
        '<g transform="translate(20, 16) scale(0.625)" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        '<g stroke="#b6c0cb" stroke-width="4.6">'
        '<path d="M8 39 H18 A4 4 0 0 0 22 35 V29 A20 20 0 0 1 42 9 H56 M8 55 H18 A20 20 0 0 0 38 35 V29 A4 4 0 0 1 42 25 H56"/>'
        "</g>"
        '<g stroke="#fa1228" stroke-width="5.2">'
        '<path d="M8 47 H18 A12 12 0 0 0 30 35 V29 A12 12 0 0 1 42 17 H56"/>'
        "</g>"
        "</g>"
    )


CARDS = [
    {
        "slug": "raster-optimizer",
        "title": "raster_optimizer",
        "lines": [
            "Create Cloud Optimized GeoTIFFs (COGs) & compress",
            "rasters with up to 90% storage savings.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["QGIS 3 & 4", "Desktop", "MIT"],
        "icon": _card_icon_raster_optimizer,
    },
    {
        "slug": "aerial-survey-flight-planner",
        "title": "aerial-survey-flight-planner",
        "lines": [
            "Split UAV survey AOIs into compact flight blocks",
            "with GCPs, QC, D-RTK bases & DJI WPML / KML.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["QGIS 3 & 4", "Desktop", "MIT"],
        "icon": _card_icon_flight_planner,
    },
    {
        "slug": "sort",
        "title": "SORT",
        "lines": [
            "Sort, number & sequence vector features by 21",
            "spatial, attribute, curve & raster criteria.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["QGIS 3 & 4", "Desktop", "GPL-2.0"],
        "icon": _card_icon_sort,
    },
    {
        "slug": "basemap",
        "title": "BASEMAP",
        "lines": [
            "One-click visual basemap gallery for QGIS —",
            "Esri, Sentinel-2, OSM, vector tiles & Hillshade.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["QGIS 3 & 4", "GPL-2.0"],
        "icon": _card_icon_basemap,
    },
    {
        "slug": "centerline",
        "title": "centerline",
        "lines": [
            "Extract connected centerline networks from",
            "polygons with generalization & junction repair.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["QGIS 3 & 4", "GPL-3.0"],
        "icon": _card_icon_centerline,
    },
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
        "slug": "dms-dd-converter",
        "title": "dms-dd-converter",
        "lines": [
            "Exact DMS, DDM & Decimal Degrees conversion in a",
            "QGIS dock panel, Processing tools & desktop app.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["QGIS 3 & 4", "Desktop", "MIT"],
        "icon": _card_icon_dms_converter,
    },
    {
        "slug": "raster-shifter",
        "title": "raster-shifter",
        "lines": [
            "Shift rasters horizontally (X/Y, lossless COG/TIF)",
            "and apply constant vertical (Z) offsets to DEMs.",
        ],
        "lang": "Python",
        "lang_color": "#3572A5",
        "meta": ["QGIS 3 & 4", "GPL-2.0"],
        "icon": _card_icon_raster_shifter,
    },
]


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
    logo_size = 50
    cell_w = 94
    cell_h = 76
    gap_x = 10
    gap_y = 18
    pad = 4
    w = pad * 2 + cols * cell_w + (cols - 1) * gap_x  # 830px — matches full GitHub column
    h = pad * 2 + rows * cell_h + (rows - 1) * gap_y

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img" '
        f'aria-label="Core Geomatics and Geospatial Stack">',
    ]
    idx = 0
    for r_idx, row in enumerate(STACK_ROWS):
        y = pad + r_idx * (cell_h + gap_y)
        for c_idx, (label, light_fn, dark_fn) in enumerate(row):
            idx += 1
            fn = dark_fn if (theme_name == "dark" and dark_fn) else light_fn
            cx = pad + c_idx * (cell_w + gap_x)
            lx = cx + (cell_w - logo_size) / 2.0
            parts.append(_embed_logo(fn, f"ic{idx}", lx, y, logo_size))
            parts.append(
                f'  <text x="{cx + cell_w / 2:.1f}" y="{y + logo_size + 19}" text-anchor="middle" '
                f'fill="{t["label"]}" font-family="{FONT}" font-size="11.5" font-weight="500">{escape(label)}</text>'
            )
    parts.append("</svg>\n")
    return "\n".join(parts)


def render_card_svg(card, theme_name):
    t = THEMES[theme_name]
    w, h = 400, 154

    lines_svg = [
        f'  <text x="22" y="{78 + idx * 19}" fill="{t["desc"]}" font-family="{FONT}" font-size="13" font-weight="400">{escape(line)}</text>'
        for idx, line in enumerate(card["lines"])
    ]

    footer = [
        f'  <circle cx="27" cy="129" r="5.2" fill="{card["lang_color"]}"/>',
        f'  <text x="39" y="133" fill="{t["muted"]}" font-family="{FONT}" font-size="12" font-weight="500">{escape(card["lang"])}</text>',
    ]
    mx = 98
    for tag in card["meta"]:
        pw = max(56, int(len(tag) * 6.6) + 16)
        footer.append(
            f'  <rect x="{mx}" y="118.5" width="{pw}" height="20" rx="10" fill="{t["tile_bg"]}" stroke="{t["tile_border"]}" stroke-width="1"/>'
        )
        footer.append(
            f'  <text x="{mx + pw / 2:.1f}" y="132.5" text-anchor="middle" fill="{t["muted"]}" font-family="{FONT}" font-size="11" font-weight="500">{escape(tag)}</text>'
        )
        mx += pw + 8

    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img" aria-label="{escape(card["title"])}">',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" stroke="{t["border"]}" stroke-width="1" fill="none"/>',
        f'  {card["icon"](t)}',
        f'  <text x="70" y="42" fill="{t["title"]}" font-family="{FONT}" font-size="17" font-weight="600">{escape(card["title"])}</text>',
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
