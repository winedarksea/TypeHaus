"""Type:Haus mark: a five-bastion star fort in plan, a house at its centre.

Every shape is a filled, mitred offset polygon (no strokes), so the mark is exact at any
size and reduces to one colour. Proportions are measured off the concept sketch, in units
of the curtain pentagon's circumradius R. The logo adds the wordmark (brand_wordmark.py).
Why this design, and the palette: docs/brand/README.md.

    .venv/bin/python scripts/brand_mark.py

writes the README logo (docs/brand/), the site favicon (landing/) and the app icons
(ui/public/icons/). The PNG apple-touch icons are rasterised from the written SVGs with
headless Chromium; `--png` does that when Chromium is at CHROMIUM.
"""

from __future__ import annotations

import math
import subprocess
import sys
import tempfile
from pathlib import Path

from brand_wordmark import wordmark
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
CHROMIUM = "/Applications/Chromium.app/Contents/MacOS/Chromium"

R_SALIENT = 1.44  # bastion point, x R
GORGE = 0.34  # curtain point, fraction of the edge from the pentagon vertex
FLANK = 0.155  # flank length
FLANK_TILT = math.radians(17)  # off the curtain's normal, toward its bastion
CAP = 0.355  # wordmark cap height, x R
WORD_GAP = 0.36  # fort bottom to cap line
HOUSE_Y = 0.09  # house centre, above the curtain pentagon's centre

INK, INK_DARK = "#1a1e26", "#e8ebf0"
RED, RED_DARK = "#d9472f", "#ef5a40"
PAPER = "#f4f1ea"

# (fort bands, house (width, wall, roof), house bands): bands are (outer, inner) offsets.
VARIANTS = {
    "full": (
        [(0, 0.055), (0.09, 0.135), (0.2, 0.225)],
        (0.70, 0.54, 0.32),
        [(0, 0.055), (0.105, 0.13)],
    ),
    "mid": ([(0, 0.08), (0.125, 0.19)], (0.72, 0.56, 0.32), [(0, 0.08), (0.145, 0.18)]),
    "small": ([(0, 0.16)], (0.70, 0.54, 0.32), None),  # tab favicon: one wall, solid house
}


def fort() -> Polygon:
    angles = [math.radians(90 + 72 * i) for i in range(5)]
    verts = [(math.cos(a), math.sin(a)) for a in angles]
    pts = []
    for i, v in enumerate(verts):
        for a, b, leading in ((verts[i - 1], v, True), (v, verts[(i + 1) % 5], False)):
            ux, uy = b[0] - a[0], b[1] - a[1]
            length = math.hypot(ux, uy)
            ux, uy = ux / length, uy / length
            t = GORGE * length
            c = (b[0] - ux * t, b[1] - uy * t) if leading else (a[0] + ux * t, a[1] + uy * t)
            # outward normal of a CCW ring, tilted toward the bastion (+u if it leads)
            sign = 1 if leading else -1
            fx = uy * math.cos(FLANK_TILT) + sign * ux * math.sin(FLANK_TILT)
            fy = -ux * math.cos(FLANK_TILT) + sign * uy * math.sin(FLANK_TILT)
            shoulder = (c[0] + fx * FLANK, c[1] + fy * FLANK)
            pts += [c, shoulder, (v[0] * R_SALIENT, v[1] * R_SALIENT)] if leading else [shoulder, c]
    return Polygon(pts)


def house(width: float, wall: float, roof: float) -> Polygon:
    y0 = HOUSE_Y - (wall + roof) / 2
    w = width / 2
    return Polygon([(-w, y0), (w, y0), (w, y0 + wall), (0, y0 + wall + roof), (-w, y0 + wall)])


def bands(poly: Polygon, spec):
    def inset(d):
        return poly.buffer(-d, join_style="mitre", mitre_limit=10) if d else poly

    return unary_union([inset(a).difference(inset(b)) for a, b in spec])


def path_d(geom, tf) -> str:
    out = []
    for g in getattr(geom, "geoms", [geom]):
        for ring in (g.exterior, *g.interiors):
            xy = (tf(x, y) for x, y in list(ring.coords)[:-1])
            out.append("M" + " ".join(f"{x:.2f} {y:.2f}" for x, y in xy) + "Z")
    return "".join(out)


def with_words(ink_g):
    word = wordmark()
    _, _, w, _ = word.bounds
    top = ink_g.bounds[1] - WORD_GAP
    word = affinity.scale(word, CAP, CAP, origin=(0, 0))
    return unary_union([ink_g, affinity.translate(word, -w * CAP / 2, top - CAP)])


def svg(
    variant,
    *,
    size=512,
    radius=None,
    ink=INK,
    red=RED,
    mono=False,
    bg=None,
    media=False,
    words=False,
):
    """`radius` fits the mark's farthest point to that many px from the fort's centre
    (maskable safe zone); otherwise its bounding box fills the canvas. `words` adds the
    wordmark below and sizes the canvas's height to the lockup, `size` wide."""
    fort_spec, house_dims, house_spec = VARIANTS[variant]
    ink_g = bands(fort(), fort_spec)
    if words:
        ink_g = with_words(ink_g)
    h = house(*house_dims)
    red_g = bands(h, house_spec) if house_spec else h
    width = height = size
    if radius is None:
        minx, miny, maxx, maxy = ink_g.bounds
        s, cx, cy = size / max(maxx - minx, maxy - miny), (minx + maxx) / 2, (miny + maxy) / 2
        if words:
            s = size / (maxx - minx)
            height = round((maxy - miny) * s)
    else:
        s, cx, cy = radius / R_SALIENT, 0.0, 0.0

    def tf(x, y):
        return width / 2 + (x - cx) * s, height / 2 - (y - cy) * s

    if media:  # follows the browser's light/dark scheme (tab favicons)
        style = f"<style>.i{{fill:{ink}}}.h{{fill:{red}}}@media (prefers-color-scheme:dark)"
        style += f"{{.i{{fill:{INK_DARK}}}.h{{fill:{RED_DARK}}}}}</style>"
        ink_a, red_a = ' class="i"', ' class="h"'
    else:
        style, ink_a, red_a = "", f' fill="{ink}"', f' fill="{ink if mono else red}"'
    bg_el = f'<rect width="{width}" height="{height}" fill="{bg}"/>' if bg else ""
    paths = f'<path{ink_a} d="{path_d(ink_g, tf)}"/><path{red_a} d="{path_d(red_g, tf)}"/>'
    return f"{_open(width, height)}{style}{bg_el}{paths}</svg>\n"


def _open(width: int, height: int | None = None) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height or width}"'
        ' role="img" aria-label="Type:Haus">'
    )


OUTPUTS = {
    "docs/brand/logo-light.svg": lambda: svg("full", words=True),
    "docs/brand/logo-dark.svg": lambda: svg("full", ink=INK_DARK, red=RED_DARK, words=True),
    "docs/brand/logo-mono.svg": lambda: svg("full", mono=True, words=True),
    "docs/brand/mark.svg": lambda: svg("full"),
    "landing/favicon.svg": lambda: svg("small", size=64, media=True),
    "ui/public/icons/favicon.svg": lambda: svg("small", size=64, media=True),
    "ui/public/icons/icon.svg": lambda: _tile(rx=96),
    "ui/public/icons/icon-maskable.svg": lambda: svg("mid", radius=0.38 * 512, bg=PAPER),
}


def _tile(rx: int) -> str:
    # The mid mark at 76% of a paper tile.
    inner = svg("mid", size=390).split(">", 1)[1].rsplit("</svg>", 1)[0]
    return (
        f'{_open(512)}<rect width="512" height="512" rx="{rx}" fill="{PAPER}"/>'
        f'<g transform="translate(61 61)">{inner}</g></svg>\n'
    )


def png(svg_text: str, dest: Path, px: int) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp, "p.html")
        sized = svg_text.replace("<svg ", f"<svg width={px} height={px} ", 1)
        page.write_text(f'<html><body style="margin:0">{sized}')
        flags = [
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
        ]
        shot = [f"--window-size={px},{px}", f"--screenshot={dest}", page.as_uri()]
        subprocess.run([CHROMIUM, *flags, *shot], check=True, capture_output=True)


if __name__ == "__main__":
    for rel, make in OUTPUTS.items():
        dest = ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(make())
    if "--png" in sys.argv:  # iOS ignores SVG touch icons; it rounds the square tile itself
        for rel in ("landing/apple-touch-icon.png", "ui/public/icons/apple-touch-icon.png"):
            png(_tile(rx=0), ROOT / rel, 180)
    print("wrote", ", ".join(OUTPUTS))
