"""Generate light and dark GitHub-native SVG assets for MustafaMohammedain's profile README.

Usage:
    python scripts/generate_assets.py

Produces:
- ``assets/stack-{light,dark}.svg``: full-width 2x8 unboxed official logo grid
  (830px wide, 38px icons) embedding crisp official SVGs & transparent PNGs from ``assets/logos/``.
- ``assets/cta-linkedin.svg`` & ``assets/cta-qgis-{light,dark}.svg``:
  dominant LinkedIn primary button + compact understated QGIS Plugins button.
- ``assets/cards/<slug>-{light,dark}.svg``: crisp 288x146 transparent-fill cards
  with 58px left-aligned hero logos, platform pills, and QGIS download counts
  designed for a 3-column layout (11 projects).
- ``assets/spacer.svg``: transparent spacer for clean card gutters.
- Automatically updates the ``<!-- TOOLS_GRID:START -->`` .. ``<!-- TOOLS_GRID:END -->``
  block and live asset revision paths in ``README.md``.
"""

import argparse
import base64
import hashlib
from html import escape
from html.parser import HTMLParser
import json
import os
import re
import shutil
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")
LOGOS_DIR = os.path.join(ASSETS_DIR, "logos")
CARDS_DIR = os.path.join(ASSETS_DIR, "cards")
LIVE_DIR = os.path.join(ASSETS_DIR, "live")
CARD_ICONS_DIR = os.path.join(ASSETS_DIR, "card-icons")
METRICS_PATH = os.path.join(ASSETS_DIR, "metrics.json")
README_PATH = os.path.join(ROOT, "README.md")
QGIS_AUTHOR_URL = "https://plugins.qgis.org/plugins/author/Mustafa%20Mohammedain/"
QGIS_XML_URL = "https://plugins.qgis.org/plugins/plugins.xml?qgis=3.40"
GITHUB_OWNER = "MustafaMohammedain"
CARDS_PER_ROW = 3

FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, Ubuntu, Helvetica, Arial, sans-serif"

THEMES = {
    "light": {
        "tile_bg": "#f6f8fa",
        "border": "#d8dee4",
        "tile_border": "#d8dee4",
        "title": "#1f2328",
        "desc": "#4b5563",
        "muted": "#57606a",
        "label": "#24292f",
        "accent": "#dc143c",
        "btn_bg": "#ffffff",
        "btn_border": "#d0d7de",
        "btn_text": "#24292f",
    },
    "dark": {
        "tile_bg": "#161b22",
        "border": "#30363d",
        "tile_border": "#30363d",
        "title": "#e6edf3",
        "desc": "#94a3b8",
        "muted": "#8b949e",
        "label": "#c9d1d9",
        "accent": "#f43f5e",
        "btn_bg": "#161b22",
        "btn_border": "#30363d",
        "btn_text": "#c9d1d9",
    },
}

# 2 domain-grouped rows x 8 official logos — full names, unboxed directly on canvas
# Each group: (header_label, [(display_label, file_for_light, file_for_dark_or_None), ...])
STACK_GROUPS = [
    (
        "PHOTOGRAMMETRY  \u00b7  LIDAR  \u00b7  SURVEY",
        [
            ("Pix4D", "pix4d.svg", None),
            ("Metashape", "metashape.svg", None),
            ("RealityScan", "realityscan-light.png", "realityscan-dark.png"),
            ("CloudCompare", "cloudcompare.png", None),
            ("TerraSolid", "terrasolid.png", None),
            ("RIEGL", "riegl.png", None),
            ("POSPac", "pospac.png", None),
            ("Leica Infinity", "leica-infinity.png", None),
        ],
    ),
    (
        "GIS  \u00b7  SPATIAL DB  \u00b7  AUTOMATION",
        [
            ("QGIS", "qgis.svg", None),
            ("ArcGIS Pro", "arcgis-pro.svg", None),
            ("Python", "python.svg", None),
            ("PostgreSQL", "postgresql.svg", None),
            ("GeoServer", "geoserver.png", None),
            ("FME", "fme.png", None),
            ("Git", "git.svg", None),
            ("GitHub Actions", "githubactions.svg", None),
        ],
    ),
]


def _embed_svg_markup(raw, prefix, x, y, size):
    """Inline an SVG string cleanly at (x, y) with collision-proof prefixed IDs."""
    raw = re.sub(r"<\?xml[^>]*\?>", "", raw)
    raw = re.sub(r"<!DOCTYPE[^>]*>", "", raw, flags=re.S)
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    raw = re.sub(r"<metadata[^>]*>.*?</metadata>", "", raw, flags=re.S)
    raw = re.sub(r"<title[^>]*>.*?</title>", "", raw, flags=re.S)
    raw = re.sub(r"<sodipodi:namedview[^>]*/>", "", raw, flags=re.S)
    raw = re.sub(r"<sodipodi:namedview[^>]*>.*?</sodipodi:namedview>", "", raw, flags=re.S)

    m = re.search(r"<svg\b([^>]*)>(.*)</svg>", raw, flags=re.S)
    if not m:
        raise ValueError("Could not parse SVG root")
    attrs_str, inner = m.group(1), m.group(2)

    vb_m = re.search(r'viewBox\s*=\s*["\']([^"\']+)["\']', attrs_str)
    if vb_m:
        vb = vb_m.group(1).strip()
    else:
        wm = re.search(r'width\s*=\s*["\']([0-9.]+)', attrs_str)
        hm = re.search(r'height\s*=\s*["\']([0-9.]+)', attrs_str)
        w_val = wm.group(1) if wm else "64"
        h_val = hm.group(1) if hm else "64"
        vb = f"0 0 {w_val} {h_val}"

    forwarded = []
    for attr in ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"):
        am = re.search(rf'\b{attr}\s*=\s*["\']([^"\']+)["\']', attrs_str)
        if am:
            forwarded.append(f'{attr}="{am.group(1)}"')
    forwarded_attrs = (" " + " ".join(forwarded)) if forwarded else ""

    inner = re.sub(r'\s+(?:inkscape|sodipodi):[a-zA-Z0-9_-]+\s*=\s*"[^"]*"', "", inner)
    inner = re.sub(r"\s+(?:inkscape|sodipodi):[a-zA-Z0-9_-]+\s*=\s*'[^']*'", "", inner)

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
        inner = inner.replace(f"url('#{old_id}')", f"url('#{new_id}')")
        inner = inner.replace(f'url("#{old_id}")', f'url("#{new_id}")')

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
        f'viewBox="{vb}" preserveAspectRatio="xMidYMid meet"{forwarded_attrs}>{inner}</svg>'
    )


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

    with open(path, encoding="utf-8") as f:
        raw = f.read()
    return _embed_svg_markup(raw, prefix, x, y, size)


def _fetch_text(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "MustafaMohammedain-Profile-Sync/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


class _QgisTableParser(HTMLParser):
    """Parse (cell_text, hrefs) rows from the QGIS author plugins table."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self._in_tr = False
        self._in_td = False
        self._cur_row = []
        self._cur_cell = []
        self._cur_hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._in_tr = True
            self._cur_row = []
        elif tag == "td" and self._in_tr:
            self._in_td = True
            self._cur_cell = []
            self._cur_hrefs = []
        elif tag == "a" and self._in_td:
            for k, v in attrs:
                if k == "href" and v:
                    self._cur_hrefs.append(v)

    def handle_endtag(self, tag):
        if tag == "td" and self._in_td:
            self._in_td = False
            text = " ".join("".join(self._cur_cell).split())
            self._cur_row.append((text, list(self._cur_hrefs)))
        elif tag == "tr" and self._in_tr:
            self._in_tr = False
            if self._cur_row:
                self.rows.append(self._cur_row)

    def handle_data(self, data):
        if self._in_td:
            self._cur_cell.append(data)


def load_metrics():
    if os.path.isfile(METRICS_PATH):
        with open(METRICS_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {"total_qgis_downloads": 0, "qgis_downloads": {}}


def sync_card_icons():
    os.makedirs(CARD_ICONS_DIR, exist_ok=True)
    for card in CARDS:
        url = f"https://raw.githubusercontent.com/{GITHUB_OWNER}/{card['repo']}/main/{card['icon_path']}"
        dest = os.path.join(CARD_ICONS_DIR, f"{card['slug']}.svg")
        try:
            raw = _fetch_text(url)
            ET.fromstring(raw)
            with open(dest, "w", encoding="utf-8", newline="\n") as f:
                f.write(raw.rstrip() + "\n")
            print(f"Synced icon: {card['slug']} <- {card['repo']}/{card['icon_path']}")
        except (urllib.error.URLError, ET.ParseError, OSError) as exc:
            print(f"Warning: could not sync icon for {card['slug']} ({exc})")


def _parse_qgis_author_pages(pkg_to_slug, name_to_slug):
    """Scrape all pages of the QGIS author plugins table."""
    found = {}
    seen_rows = set()
    for page in range(1, 11):
        url = QGIS_AUTHOR_URL if page == 1 else f"{QGIS_AUTHOR_URL}?page={page}"
        try:
            html = _fetch_text(url)
        except urllib.error.HTTPError as exc:
            if exc.code == 404 and page > 1:
                break
            raise
        parser = _QgisTableParser()
        parser.feed(html)
        new_rows = 0
        for row in parser.rows:
            row_key = tuple(text for text, _ in row)
            if row_key in seen_rows:
                continue
            seen_rows.add(row_key)
            new_rows += 1
            for idx, (cell_text, hrefs) in enumerate(row[:-1]):
                slug = None
                for href in hrefs:
                    m = re.search(r"/plugins/([^/]+)/", href)
                    if m:
                        slug = pkg_to_slug.get(m.group(1).lower())
                        if slug:
                            break
                if not slug:
                    slug = name_to_slug.get(cell_text.strip().lower())
                if slug:
                    next_text = row[idx + 1][0]
                    if re.fullmatch(r"[\d,\s]+", next_text):
                        digits = re.sub(r"[^\d]", "", next_text)
                        if digits:
                            found[slug] = int(digits)
                    break
        if new_rows == 0:
            break
    return found


def _parse_qgis_xml_fallback(pkg_to_slug, name_to_slug):
    """Fallback to plugins.xml if the author HTML page is incomplete or unavailable."""
    found = {}
    xml_text = _fetch_text(QGIS_XML_URL, timeout=30)
    root = ET.fromstring(xml_text)
    for plugin in root.findall("pyqgis_plugin"):
        author = (plugin.findtext("author_name") or "").strip().lower()
        if author != "mustafa mohammedain":
            continue
        name = (plugin.attrib.get("name") or "").strip().lower()
        file_name = (plugin.findtext("file_name") or "").strip().lower()
        pkg_guess = file_name.split(".", 1)[0] if file_name else ""
        slug = pkg_to_slug.get(pkg_guess) or name_to_slug.get(name)
        dl_text = (plugin.findtext("downloads") or "").strip()
        digits = re.sub(r"[^\d]", "", dl_text)
        if slug and digits:
            found[slug] = int(digits)
    return found


def sync_qgis_downloads(existing_metrics):
    downloads = dict(existing_metrics.get("qgis_downloads", {}))
    pkg_to_slug = {c["qgis_pkg"].lower(): c["slug"] for c in CARDS if c.get("qgis_pkg")}
    name_to_slug = {c["qgis_name"].lower(): c["slug"] for c in CARDS if c.get("qgis_name")}

    scraped = {}
    try:
        scraped.update(_parse_qgis_author_pages(pkg_to_slug, name_to_slug))
    except (urllib.error.URLError, OSError) as exc:
        print(f"Warning: author page sync failed ({exc})")

    qgis_card_count = sum(1 for c in CARDS if c.get("qgis_pkg") or c.get("qgis_name"))
    if len(scraped) < qgis_card_count:
        try:
            xml_counts = _parse_qgis_xml_fallback(pkg_to_slug, name_to_slug)
            for slug, count in xml_counts.items():
                scraped.setdefault(slug, count)
        except (urllib.error.URLError, ET.ParseError, OSError) as exc:
            print(f"Warning: plugins.xml fallback failed ({exc})")

    if not scraped:
        raise RuntimeError("Failed to fetch QGIS download stats for any plugin.")

    downloads.update(scraped)
    print(f"Synced QGIS downloads for {len(scraped)} plugin(s).")

    total = sum(downloads.values())
    metrics = {
        "total_qgis_downloads": total,
        "qgis_downloads": {c["slug"]: downloads[c["slug"]] for c in CARDS if c["slug"] in downloads},
    }
    with open(METRICS_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(metrics, indent=2) + "\n")
    return metrics


def render_tools_grid_html(rev, cols=CARDS_PER_ROW):
    """Render the Tools & Plugins card grid HTML in rows of `cols` cards."""
    rows = []
    for i in range(0, len(CARDS), cols):
        chunk = CARDS[i : i + cols]
        cells = []
        for card in chunk:
            repo_url = f"https://github.com/{GITHUB_OWNER}/{card['repo']}"
            dark_src = f"./assets/live/{rev}/cards/{card['slug']}-dark.svg"
            light_src = f"./assets/live/{rev}/cards/{card['slug']}-light.svg"
            cells.append(
                f'<a href="{repo_url}">'
                f'<picture>'
                f'<source media="(prefers-color-scheme: dark)" srcset="{dark_src}" />'
                f'<source media="(prefers-color-scheme: light)" srcset="{light_src}" />'
                f'<img alt="{escape(card["repo"])}" src="{light_src}" width="32%" />'
                f'</picture>'
                f'</a>'
            )
        spacer = '<img src="./assets/spacer.svg" width="10" height="1" alt="" />'
        rows.append(f'<p align="left">{spacer.join(cells)}</p>')
    return "\n\n".join(rows)


def update_readme_asset_paths(rev):
    """Point README.md dynamic SVGs to assets/live/<rev>/ and sync the card grid."""
    with open(README_PATH, encoding="utf-8") as f:
        text = f.read()

    updated = text
    grid_pattern = r"<!-- TOOLS_GRID:START -->.*?<!-- TOOLS_GRID:END -->"
    if re.search(grid_pattern, updated, flags=re.S):
        grid_html = render_tools_grid_html(rev)
        updated = re.sub(
            grid_pattern,
            f"<!-- TOOLS_GRID:START -->\n{grid_html}\n<!-- TOOLS_GRID:END -->",
            updated,
            flags=re.S,
        )

    updated = re.sub(
        r"\./assets/(?:live/[0-9a-f]+/)?(cta-qgis-(?:light|dark)\.svg)(?:\?v=\d+)?",
        rf"./assets/live/{rev}/\1",
        updated,
    )
    updated = re.sub(
        r"\./assets/(?:live/[0-9a-f]+/)?(cards/[a-z0-9-]+-(?:light|dark)\.svg)(?:\?v=\d+)?",
        rf"./assets/live/{rev}/\1",
        updated,
    )
    updated = re.sub(
        r"\./assets/(?:live/[0-9a-f]+/)?(stack-(?:light|dark)\.svg)(?:\?v=\d+)?",
        rf"./assets/live/{rev}/\1",
        updated,
    )

    if updated != text:
        with open(README_PATH, "w", encoding="utf-8", newline="\n") as f:
            f.write(updated)
        print(f"Updated README.md live asset revision to {rev}.")


# ---------------------------------------------------------------------------
# Actual Project Icons (all 8 copied verbatim from Mustafa's real icon.svg files)
# ---------------------------------------------------------------------------

def _card_icon_divide_polygon(_t):
    return (
        '<g transform="translate(14, 21) scale(0.90625)">'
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
        '<g transform="translate(14, 21) scale(0.90625)">'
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
        '<g transform="translate(14, 21) scale(0.90625)">'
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
        '<g transform="translate(14, 21) scale(0.90625)">'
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
        '<g transform="translate(14, 21) scale(0.90625)">'
        '<path d="M29.5 9.5 H14.5 Q10 9.5 9.3 14 L6.5 49.5 Q6.1 54 10.6 54.5 L46.5 55.5 Q50.8 55.6 51.8 52" fill="none" stroke="#b6c0cb" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M16 44.5 H26 A6.5 6.5 0 0 0 26 31.5 H20.5 A6.5 6.5 0 0 1 20.5 18.5 H28.5" fill="none" stroke="#fa1228" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="16" cy="44.5" r="3.8" fill="#fa1228"/>'
        '<polygon points="48,20.5 58.5,40.5 51,46.8 36.5,42" fill="#fa1228" fill-opacity="0.16"/>'
        '<path d="M48 20.5 L36.5 42 M48 20.5 L51 46.8 M48 20.5 L58.5 40.5" fill="none" stroke="#b6c0cb" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<polygon points="44,35.8 58.5,40.5 51,46.8 36.5,42" fill="#fa1228" fill-opacity="0.28" stroke="#fa1228" stroke-width="3" stroke-linejoin="round"/>'
        '<path d="M61 15.5 C61 13.8 58.2 13.2 53.8 13.2 L46.5 4.5 H42.8 L46.4 13.2 H40.5 L37.8 9.8 H35.4 L37.3 15.5 L35.4 21.2 H37.8 L40.5 17.8 H46.4 L42.8 26.5 H46.5 L53.8 17.8 C58.2 17.8 61 17.2 61 15.5 Z" fill="#fa1228" stroke="#fa1228" stroke-width="0.8" stroke-linejoin="round"/>'
        "</g>"
    )


def _card_icon_sort(_t):
    return (
        '<g transform="translate(14, 21) scale(0.90625)">'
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
        '<svg x="17" y="24" width="52" height="52" viewBox="0 0 100 100">'
        "<defs>"
        '<clipPath id="bm_sq"><rect x="0" y="0" width="100" height="100" rx="20" ry="20"/></clipPath>'
        '<clipPath id="bm_q_tl"><path d="M 0 0 L 64 0 C 56 32, 51.5 48, 50.5 51 C 34 53, 17 55, 0 58 Z"/></clipPath>'
        '<clipPath id="bm_q_tr"><path d="M 64 0 L 100 0 L 100 44 C 84 46.5, 67 49, 50.5 51 C 51.5 48, 56 32, 64 0 Z"/></clipPath>'
        '<clipPath id="bm_q_bl"><path d="M 0 58 C 17 55, 34 53, 50.5 51 C 47 64, 43 82, 39 100 L 0 100 Z"/></clipPath>'
        '<clipPath id="bm_q_br"><path d="M 50.5 51 C 67 49, 84 46.5, 100 44 L 100 100 L 39 100 C 43 82, 47 64, 50.5 51 Z"/></clipPath>'
        "</defs>"
        '<g clip-path="url(#bm_sq)">'
        '<g clip-path="url(#bm_q_tl)">'
        '<rect x="0" y="0" width="66" height="60" fill="#C5945A"/>'
        '<polygon points="34,0 64,0 56,22 28,28" fill="#E7B45F"/>'
        '<polygon points="22,18 42,14 48,32 28,36" fill="#7D9E28"/>'
        '<polygon points="38,24 56,20 52,40 34,42" fill="#5E8A22"/>'
        '<polygon points="0,34 26,38 22,56 0,58" fill="#E7B45F"/>'
        '<polygon points="18,46 38,44 36,55 16,58" fill="#5E8A22"/>'
        '<path d="M -2 29 C 14 27, 23 34, 30 41 C 37 47, 45 48, 56 46" fill="none" stroke="#0E7B90" stroke-width="9" stroke-linecap="round"/>'
        '<circle cx="14" cy="20" r="5" fill="#467320"/>'
        '<circle cx="22" cy="18" r="4.5" fill="#6C9828"/>'
        '<circle cx="42" cy="36" r="5" fill="#467320"/>'
        '<circle cx="12" cy="40" r="4.5" fill="#467320"/>'
        '<circle cx="26" cy="49" r="4.5" fill="#6C9828"/>'
        "</g>"
        '<g clip-path="url(#bm_q_tr)">'
        '<rect x="48" y="0" width="52" height="54" fill="#EFE6D6"/>'
        '<path d="M 71 0 C 76 16, 86 24, 100 28 L 100 0 Z" fill="#4CAEE8"/>'
        '<path d="M 47 47 C 60 45, 68 35, 73 24 C 78 16, 84 14, 92 14" fill="none" stroke="#4CAEE8" stroke-width="8" stroke-linecap="round"/>'
        '<path d="M 68 0 L 74 48" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round"/>'
        '<path d="M 55 23 L 100 33" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round"/>'
        '<path d="M 51 42 C 60 36, 70 39, 75 51" fill="none" stroke="#DA8D08" stroke-width="7.5" stroke-linecap="round"/>'
        "</g>"
        '<g clip-path="url(#bm_q_bl)">'
        '<rect x="0" y="48" width="54" height="52" fill="#EFE4D1"/>'
        '<path d="M -2 71 C 14 60, 31 61, 37 74 C 41 83, 39 92, 36 102" fill="none" stroke="#8C6A4A" stroke-width="4.2" stroke-linecap="round"/>'
        '<path d="M -2 82 C 11 72, 24 74, 28 84 C 31 91, 29 97, 26 102" fill="none" stroke="#8C6A4A" stroke-width="4.2" stroke-linecap="round"/>'
        '<path d="M 4 94 C 11 86, 19 88, 20 96 C 21 99, 20 101, 19 102" fill="none" stroke="#8C6A4A" stroke-width="4.2" stroke-linecap="round"/>'
        "</g>"
        '<g clip-path="url(#bm_q_br)">'
        '<rect x="38" y="42" width="62" height="58" fill="#183952"/>'
        '<path d="M 74 47 C 79 62, 85 80, 91 102" fill="none" stroke="#A4B8CA" stroke-width="7.5" stroke-linecap="round"/>'
        '<path d="M 45 102 C 53 76, 70 64, 102 58" fill="none" stroke="#96AEBF" stroke-width="6.5" stroke-linecap="round"/>'
        '<path d="M 43 65 C 62 70, 71 83, 75 102" fill="none" stroke="#96AEBF" stroke-width="6.5" stroke-linecap="round"/>'
        "</g>"
        '<path d="M 64 0 C 56 32, 47 64, 39 100" fill="none" stroke="#F6F1E7" stroke-width="6.5" stroke-linecap="butt"/>'
        '<path d="M 0 58 C 34 52, 68 49, 100 44" fill="none" stroke="#F6F1E7" stroke-width="6.5" stroke-linecap="butt"/>'
        '<rect x="0.8" y="0.8" width="98.4" height="98.4" rx="19.2" ry="19.2" fill="none" stroke="#162838" stroke-opacity="0.22" stroke-width="1.6"/>'
        "</g>"
        "</svg>"
    )


def _card_icon_centerline(_t):
    return (
        '<g transform="translate(14, 21) scale(0.90625)" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M25 25 L39 39" stroke="#b6c0cb" stroke-width="2.4" stroke-opacity="0.65"/>'
        '<g stroke="#b6c0cb" stroke-width="3.8">'
        '<path d="M9 41 L41 9 M23 55 L55 23"/>'
        "</g>"
        '<circle cx="25" cy="25" r="3.4" fill="#b6c0cb"/>'
        '<circle cx="39" cy="39" r="3.4" fill="#b6c0cb"/>'
        '<path d="M11 53 L53 11" stroke="#fa1228" stroke-width="5.2"/>'
        '<circle cx="32" cy="32" r="4.4" fill="#fa1228"/>'
        "</g>"
    )


def _card_icon_cad2gis(_t):
    return (
        '<g transform="translate(14, 21) scale(0.90625)">'
        '<g fill="none" stroke="#b6c0cb" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M9 32 V9 H32" stroke-width="4.4"/>'
        '<path d="M9 20.5 H20.5 V9" stroke-width="3.2"/>'
        '<path d="M10 40 V52 Q10 55 13 55 H22" stroke-width="4.4"/>'
        '</g>'
        '<g fill="#b6c0cb">'
        '<rect x="5.9" y="5.9" width="6.2" height="6.2" rx="1.2"/>'
        '<rect x="28.9" y="5.9" width="6.2" height="6.2" rx="1.2"/>'
        '<rect x="5.9" y="28.9" width="6.2" height="6.2" rx="1.2"/>'
        '<rect x="17.4" y="17.4" width="6.2" height="6.2" rx="1.2"/>'
        '</g>'
        '<path d="M40 12 H46.5 Q52 12 52 17.5 V23.5 M47.5 19.5 L52 24.5 L56.5 19.5" fill="none" stroke="#fa1228" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<polygon points="30,49 38,31 54.5,37 50,54.5" fill="#fa1228" fill-opacity="0.2" stroke="#fa1228" stroke-width="4.2" stroke-linejoin="round"/>'
        '<g fill="#fa1228">'
        '<circle cx="30" cy="49" r="4"/>'
        '<circle cx="38" cy="31" r="4"/>'
        '<circle cx="54.5" cy="37" r="4"/>'
        '<circle cx="50" cy="54.5" r="4"/>'
        '</g>'
        '</g>'
    )


def _card_icon_pointcloud_view(_t):
    return (
        '<g transform="translate(14, 21) scale(0.90625)">'
        '<g fill="none" stroke="#b6c0cb" stroke-width="2.0" stroke-opacity="0.24" stroke-linecap="round">'
        '<line x1="32" y1="32" x2="32.00" y2="6.20"/>'
        '<line x1="32" y1="32" x2="9.66" y2="44.90"/>'
        '<line x1="32" y1="32" x2="54.34" y2="44.90"/>'
        '</g>'
        '<g fill="none" stroke="#b6c0cb" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M25.52 9.94 L32.00 6.20 L38.48 9.94"/>'
        '<path d="M47.86 15.36 L54.34 19.10 L54.34 26.58"/>'
        '<path d="M54.34 37.42 L54.34 44.90 L47.86 48.64"/>'
        '<path d="M38.48 54.06 L32.00 57.80 L25.52 54.06"/>'
        '<path d="M16.14 48.64 L9.66 44.90 L9.66 37.42"/>'
        '<path d="M9.66 26.58 L9.66 19.10 L16.14 15.36"/>'
        '</g>'
        '<polygon points="32.00,19.80 42.57,25.90 32.00,32.00 21.43,25.90" fill="#fa1228" fill-opacity="0.30"/>'
        '<polygon points="21.43,25.90 32.00,32.00 32.00,44.20 21.43,38.10" fill="#fa1228" fill-opacity="0.18"/>'
        '<polygon points="42.57,25.90 42.57,38.10 32.00,44.20 32.00,32.00" fill="#fa1228" fill-opacity="0.09"/>'
        '<polygon points="32.00,19.80 42.57,25.90 42.57,38.10 32.00,44.20 21.43,38.10 21.43,25.90" fill="none" stroke="#fa1228" stroke-width="2.0" stroke-opacity="0.45" stroke-linejoin="round"/>'
        '<path d="M21.43 25.90 L32 32 L42.57 25.90 M32 32 L32.00 44.20" fill="none" stroke="#fa1228" stroke-width="2.3" stroke-opacity="0.58" stroke-linecap="round" stroke-linejoin="round"/>'
        '<g fill="#fa1228">'
        '<circle cx="32.00" cy="19.80" r="2.95" fill-opacity="0.68"/>'
        '<circle cx="42.57" cy="25.90" r="3.15" fill-opacity="0.86"/>'
        '<circle cx="21.43" cy="25.90" r="3.15" fill-opacity="0.86"/>'
        '<circle cx="42.57" cy="38.10" r="3.05" fill-opacity="0.80"/>'
        '<circle cx="21.43" cy="38.10" r="3.05" fill-opacity="0.80"/>'
        '<circle cx="32.00" cy="44.20" r="3.3"/>'
        '<circle cx="32.00" cy="32.00" r="3.85"/>'
        '</g>'
        '</g>'
    )


def _card_icon_copc_converter(_t):
    return (
        '<g transform="translate(14, 21) scale(0.90625)">'
        '<g fill="#b6c0cb">'
        '<circle cx="11.5" cy="17.5" r="3.2"/>'
        '<circle cx="20.5" cy="14" r="2.5" fill-opacity="0.58"/>'
        '<circle cx="8" cy="28.5" r="2.6" fill-opacity="0.65"/>'
        '<circle cx="17" cy="27" r="3.5"/>'
        '<circle cx="11.5" cy="39.5" r="3.3" fill-opacity="0.86"/>'
        '<circle cx="21" cy="38" r="2.5" fill-opacity="0.58"/>'
        '<circle cx="8.5" cy="49.5" r="2.4" fill-opacity="0.52"/>'
        '<circle cx="18" cy="49" r="3.1"/>'
        '</g>'
        '<path d="M24 32 H29.5 M26.7 28.4 L30.3 32 L26.7 35.6" fill="none" stroke="#fa1228" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<polygon points="44.5,17 56.5,24 56.5,38 44.5,45 32.5,38 32.5,24" fill="#fa1228" fill-opacity="0.16" stroke="#fa1228" stroke-width="3.6" stroke-linejoin="round"/>'
        '<path d="M32.5 24 L44.5 31 L56.5 24 M44.5 31 V45" fill="none" stroke="#fa1228" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/>'
        '<polygon points="44.5,24 50.5,27.5 50.5,34.5 44.5,38 38.5,34.5 38.5,27.5" fill="#fa1228"/>'
        '<circle cx="44.5" cy="31" r="2.1" fill="#ffffff"/>'
        '</g>'
    )


CARDS = [
    {
        "slug": "pointcloud-view",
        "repo": "PointCloud-View",
        "icon_path": "assets/icon.svg",
        "icon_box": (14, 21, 58),
        "title": "PointCloud View",
        "lines": [
            "Native Rust viewer for COPC,",
            "Potree, LAS/LAZ, E57 & PLY.",
        ],
        "platforms": ["Desktop"],
        "icon": _card_icon_pointcloud_view,
    },
    {
        "slug": "raster-optimizer",
        "repo": "Raster_Optimizer",
        "icon_path": "rasteropt/web/icon.svg",
        "qgis_pkg": "raster_optimizer",
        "qgis_name": "Raster Optimizer",
        "icon_box": (14, 21, 58),
        "title": "Raster Optimizer",
        "lines": [
            "Create COGs & compress rasters",
            "with up to 90% storage savings.",
        ],
        "platforms": ["Desktop", "QGIS", "RustGIS"],
        "icon": _card_icon_raster_optimizer,
    },
    {
        "slug": "copc-converter",
        "repo": "COPC-Converter",
        "icon_path": "icon.svg",
        "icon_box": (14, 21, 58),
        "title": "COPC Converter",
        "lines": [
            "Batch LAS/LAZ to COPC with AOI",
            "clipping & out-of-core builds.",
        ],
        "platforms": ["Desktop"],
        "icon": _card_icon_copc_converter,
    },
    {
        "slug": "cad2gis",
        "repo": "CAD2GIS",
        "icon_path": "cad2gis/icon.svg",
        "qgis_pkg": "cad2gis",
        "qgis_name": "CAD2GIS",
        "icon_box": (14, 21, 58),
        "title": "CAD2GIS",
        "lines": [
            "DWG & DXF to styled GIS layers",
            "with unit checks & text data.",
        ],
        "platforms": ["QGIS"],
        "icon": _card_icon_cad2gis,
    },
    {
        "slug": "aerial-survey-flight-planner",
        "repo": "Aerial-Survey-Flight-Planner",
        "icon_path": "qgis_plugin/aerial_survey_flight_planner/icon.svg",
        "qgis_pkg": "aerial_survey_flight_planner",
        "qgis_name": "Aerial Survey Flight Planner",
        "icon_box": (14, 21, 58),
        "title": "Aerial Survey Flight Planner",
        "title_lines": ["Aerial Survey", "Flight Planner"],
        "lines": [
            "Split UAV AOIs into flight blocks",
            "with GCP/QC, D-RTK & WPML.",
        ],
        "platforms": ["Desktop", "QGIS", "RustGIS"],
        "icon": _card_icon_flight_planner,
    },
    {
        "slug": "sort",
        "repo": "SORT",
        "icon_path": "assets/icon.svg",
        "qgis_pkg": "sort_toolkit",
        "qgis_name": "SORT",
        "icon_box": (14, 21, 58),
        "title": "SORT",
        "lines": [
            "Sort & sequence vector features",
            "by 21 spatial & curve criteria.",
        ],
        "platforms": ["Desktop", "QGIS"],
        "icon": _card_icon_sort,
    },
    {
        "slug": "divide-polygon",
        "repo": "Divide-Polygon",
        "icon_path": "qgis_plugin/divide_polygon/icon.svg",
        "qgis_pkg": "divide_polygon",
        "qgis_name": "Divide Polygon",
        "icon_box": (14, 21, 58),
        "title": "Divide Polygon",
        "lines": [
            "Equal-area 2D blocks & 1D strips",
            "for QGIS 3 & 4 in any CRS.",
        ],
        "platforms": ["QGIS"],
        "icon": _card_icon_divide_polygon,
    },
    {
        "slug": "centerline",
        "repo": "Centerline",
        "icon_path": "qgis_plugin/centerline_extractor/icon.svg",
        "qgis_pkg": "centerline_extractor",
        "qgis_name": "Centerline",
        "icon_box": (14, 21, 58),
        "title": "Centerline",
        "lines": [
            "Extract connected centerlines",
            "from polygons + junction repair.",
        ],
        "platforms": ["QGIS"],
        "icon": _card_icon_centerline,
    },
    {
        "slug": "raster-shifter",
        "repo": "Raster-Shifter",
        "icon_path": "qgis_plugin/raster_shifter/icon.svg",
        "qgis_pkg": "raster_shifter",
        "qgis_name": "Raster Shifter",
        "icon_box": (14, 21, 58),
        "title": "Raster Shifter",
        "lines": [
            "Shift rasters in X/Y (lossless)",
            "& apply Z offsets to DEMs.",
        ],
        "platforms": ["Desktop", "QGIS"],
        "icon": _card_icon_raster_shifter,
    },
    {
        "slug": "dms-dd-converter",
        "repo": "DMS-DD-Converter",
        "icon_path": "qgis_plugin/dms_dd_converter/icon.svg",
        "qgis_pkg": "dms_dd_converter",
        "qgis_name": "DMS-DD Converter",
        "icon_box": (14, 21, 58),
        "title": "DMS-DD Converter",
        "lines": [
            "Exact DMS, DDM & DD converter",
            "for QGIS dock, Processing & app.",
        ],
        "platforms": ["Desktop", "QGIS"],
        "icon": _card_icon_dms_converter,
    },
    {
        "slug": "basemap",
        "repo": "BASEMAP",
        "icon_path": "basemap/icons/basemap.svg",
        "qgis_pkg": "basemap",
        "qgis_name": "BASEMAP",
        "icon_box": (17, 24, 52),
        "title": "BASEMAP",
        "lines": [
            "One-click gallery of 37 basemaps",
            "— Esri, Sentinel-2, OSM & DEM.",
        ],
        "platforms": ["QGIS"],
        "icon": _card_icon_basemap,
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


def render_qgis_cta(theme_name, total_downloads=0):
    t = THEMES[theme_name]
    h = 30
    if total_downloads > 0:
        dl_text = f"{total_downloads:,}"
        aria_label = f"QGIS Plugins · {dl_text} downloads"
        dl_w = sum(3.5 if ch == "," else 7.0 for ch in dl_text)
        div_x = 113.5
        icon_x = 121
        count_x = 135
        w = int(round(count_x + dl_w + 12))
        extra = [
            f'  <line x1="{div_x}" y1="6.5" x2="{div_x}" y2="23.5" stroke="{t["btn_border"]}" stroke-width="1"/>',
            f'  <g transform="translate({icon_x}, 9.5)" fill="none" stroke="{t["muted"]}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">',
            '    <path d="M5 1v6.5M2.5 5.2 5 7.8 7.5 5.2M1.5 10h7"/>',
            "  </g>",
            f'  <text x="{count_x}" y="19.2" fill="{t["btn_text"]}" font-family="{FONT}" font-size="12" font-weight="500">{escape(dl_text)}</text>',
        ]
    else:
        aria_label = "QGIS Plugins"
        w = 114
        extra = []
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(aria_label)}">',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t["btn_bg"]}" stroke="{t["btn_border"]}" stroke-width="1"/>',
        '  <g transform="translate(10, 6.5) scale(0.52)">',
        '    <path d="M15.6 4.2a11.4 11.4 0 1 0 7.2 20.2l-3.3-3.3a6.7 6.7 0 1 1 2.1-2.1l3.3 3.3A11.4 11.4 0 0 0 15.6 4.2Z" fill="#589632"/>',
        '    <polygon points="15.2,15.2 28.2,28.2 23.2,28.2 15.2,20.2" fill="#93B023"/>',
        '    <polygon points="14.2,14.2 21.8,21.8 18.4,25.2 14.2,17.8" fill="#EE7913"/>',
        "  </g>",
        f'  <text x="32" y="19.2" fill="{t["btn_text"]}" font-family="{FONT}" font-size="12" font-weight="500">QGIS Plugins</text>',
        *extra,
        "</svg>\n",
    ])


def render_stack_svg(theme_name):
    t = THEMES[theme_name]
    cols = max(len(items) for _, items in STACK_GROUPS)
    logo_size = 38
    cell_w = 94
    gap_x = 10
    pad = 4
    w = pad * 2 + cols * cell_w + (cols - 1) * gap_x  # 830px — matches full GitHub column
    band_h = 90  # header + divider + 38px logo + label
    band_gap = 20
    pad_top = 6
    pad_bottom = 8
    h = pad_top + len(STACK_GROUPS) * band_h + (len(STACK_GROUPS) - 1) * band_gap + pad_bottom

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img" '
        f'aria-label="Core Geomatics and Geospatial Stack">',
    ]
    idx = 0
    for g_idx, (group_label, row) in enumerate(STACK_GROUPS):
        by = pad_top + g_idx * (band_h + band_gap)
        parts.append(
            f'  <text x="{pad}" y="{by + 11}" fill="{t["muted"]}" font-family="{FONT}" '
            f'font-size="11" font-weight="600" letter-spacing="0.9">{escape(group_label)}</text>'
        )
        parts.append(
            f'  <line x1="{pad}" y1="{by + 19}" x2="{w - pad}" y2="{by + 19}" '
            f'stroke="{t["border"]}" stroke-width="1"/>'
        )
        ly = by + 29
        for c_idx, (label, light_fn, dark_fn) in enumerate(row):
            idx += 1
            fn = dark_fn if (theme_name == "dark" and dark_fn) else light_fn
            cx = pad + c_idx * (cell_w + gap_x)
            lx = cx + (cell_w - logo_size) / 2.0
            parts.append(_embed_logo(fn, f"ic{idx}", lx, ly, logo_size))
            parts.append(
                f'  <text x="{cx + cell_w / 2:.1f}" y="{ly + logo_size + 17}" text-anchor="middle" '
                f'fill="{t["label"]}" font-family="{FONT}" font-size="11" font-weight="500">{escape(label)}</text>'
            )
    parts.append("</svg>\n")
    return "\n".join(parts)


def render_card_svg(card, theme_name, downloads=None):
    t = THEMES[theme_name]
    w, h = 288, 146

    synced_icon = os.path.join(CARD_ICONS_DIR, f"{card['slug']}.svg")
    if os.path.isfile(synced_icon):
        with open(synced_icon, encoding="utf-8") as f:
            icon_markup = _embed_svg_markup(
                f.read(),
                f"ci_{card['slug'].replace('-', '_')}",
                *card["icon_box"],
            ).strip()
    else:
        icon_markup = card["icon"](t)

    title_lines = card.get("title_lines") or [card["title"]]
    if len(title_lines) == 2:
        title_svg = [
            f'  <text x="84" y="29" fill="{t["title"]}" font-family="{FONT}" font-size="15" font-weight="600">{escape(title_lines[0])}</text>',
            f'  <text x="84" y="48" fill="{t["title"]}" font-family="{FONT}" font-size="15" font-weight="600">{escape(title_lines[1])}</text>',
        ]
        desc_y0 = 68
    else:
        title_svg = [
            f'  <text x="84" y="38" fill="{t["title"]}" font-family="{FONT}" font-size="15" font-weight="600">{escape(title_lines[0])}</text>',
        ]
        desc_y0 = 58

    lines_svg = [
        f'  <text x="84" y="{desc_y0 + idx * 17}" fill="{t["desc"]}" font-family="{FONT}" font-size="12" font-weight="400">{escape(line)}</text>'
        for idx, line in enumerate(card["lines"])
    ]

    pills = []
    mx = 14
    for tag in card["platforms"]:
        pw = max(40, int(len(tag) * 6.2) + 15)
        pills.append(
            f'  <rect x="{mx}" y="111" width="{pw}" height="20" rx="10" fill="{t["tile_bg"]}" stroke="{t["tile_border"]}" stroke-width="1"/>'
        )
        pills.append(
            f'  <text x="{mx + pw / 2:.1f}" y="124.5" text-anchor="middle" fill="{t["muted"]}" font-family="{FONT}" font-size="11" font-weight="500">{escape(tag)}</text>'
        )
        mx += pw + 6

    dl_footer = []
    if isinstance(downloads, int) and downloads > 0:
        dl_text = f"{downloads:,}" if downloads < 10000 else f"{downloads / 1000:.1f}k"
        text_w = sum(3.5 if ch == "," else 6.5 for ch in dl_text)
        icon_x = int(round(274 - text_w - 14))
        dl_footer = [
            f'  <g transform="translate({icon_x}, 116)" fill="none" stroke="{t["muted"]}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M5 1v6.5M2.5 5.2 5 7.8 7.5 5.2M1.5 10h7"/></g>',
            f'  <text x="274" y="125" text-anchor="end" fill="{t["muted"]}" font-family="{FONT}" font-size="11.5" font-weight="500">{escape(dl_text)}</text>',
        ]

    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img" aria-label="{escape(card["title"])}">',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" stroke="{t["border"]}" stroke-width="1" fill="none"/>',
        f'  {icon_markup}',
        *title_svg,
        *lines_svg,
        f'  <line x1="14" y1="100" x2="274" y2="100" stroke="{t["border"]}" stroke-opacity="0.55" stroke-width="1"/>',
        *pills,
        *dl_footer,
        "</svg>\n",
    ])


def main():
    parser = argparse.ArgumentParser(description="Generate GitHub profile SVG assets.")
    parser.add_argument("--sync", action="store_true", help="Sync card icons and QGIS downloads before generating.")
    parser.add_argument("--bump-readme", action="store_true", help="Deprecated no-op; README paths are synced automatically.")
    args = parser.parse_args()

    if args.bump_readme:
        print("--bump-readme is deprecated; README paths are updated automatically via content hash.")
        return

    metrics = load_metrics()
    if args.sync:
        sync_card_icons()
        metrics = sync_qgis_downloads(metrics)

    total_downloads = int(metrics.get("total_qgis_downloads", 0) or 0)
    per_plugin = metrics.get("qgis_downloads", {})
    written = []

    def _write(path, content):
        ET.fromstring(content)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        written.append(path)

    _write(os.path.join(ASSETS_DIR, "cta-linkedin.svg"), render_linkedin_cta())
    _write(
        os.path.join(ASSETS_DIR, "spacer.svg"),
        '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="1" viewBox="0 0 12 1"/>\n',
    )

    live_svgs = {}
    for theme in ("light", "dark"):
        stack_rel = f"stack-{theme}.svg"
        stack_svg = render_stack_svg(theme)
        ET.fromstring(stack_svg)
        live_svgs[stack_rel] = stack_svg
        cta_rel = f"cta-qgis-{theme}.svg"
        cta_svg = render_qgis_cta(theme, total_downloads)
        ET.fromstring(cta_svg)
        live_svgs[cta_rel] = cta_svg
        for card in CARDS:
            card_rel = f"cards/{card['slug']}-{theme}.svg"
            card_svg = render_card_svg(card, theme, per_plugin.get(card["slug"]))
            ET.fromstring(card_svg)
            live_svgs[card_rel] = card_svg

    digest = hashlib.sha256()
    for rel in sorted(live_svgs):
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(live_svgs[rel].encode("utf-8"))
        digest.update(b"\0")
    rev = digest.hexdigest()[:8]

    # Clean up legacy unversioned paths and stale live revisions
    for legacy in (
        os.path.join(ASSETS_DIR, "cta-qgis-light.svg"),
        os.path.join(ASSETS_DIR, "cta-qgis-dark.svg"),
        os.path.join(ASSETS_DIR, "stack-light.svg"),
        os.path.join(ASSETS_DIR, "stack-dark.svg"),
    ):
        if os.path.isfile(legacy):
            os.remove(legacy)
    if os.path.isdir(CARDS_DIR):
        shutil.rmtree(CARDS_DIR)
    if os.path.isdir(LIVE_DIR):
        for entry in os.listdir(LIVE_DIR):
            entry_path = os.path.join(LIVE_DIR, entry)
            if entry != rev and os.path.isdir(entry_path):
                shutil.rmtree(entry_path)

    rev_dir = os.path.join(LIVE_DIR, rev)
    for rel, content in live_svgs.items():
        _write(os.path.join(rev_dir, rel), content)

    update_readme_asset_paths(rev)
    print(f"Generated and validated {len(written)} SVG asset(s) (live rev: {rev}).")


if __name__ == "__main__":
    main()
