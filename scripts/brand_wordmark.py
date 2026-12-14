"""TYPEHAUS wordmark: a monoline geometric sans built from stroked centrelines.

Outlines, not a font, so the logo renders the same everywhere and carries no font licence.
Units: cap height 1, baseline 0.
"""

from __future__ import annotations

import math

from shapely import affinity
from shapely.geometry import LineString, box
from shapely.ops import unary_union

STROKE = 0.15  # x cap height
TRACKING = 0.34  # gap between letter boxes, x cap height
H = STROKE / 2
OVER = 0.2  # strokes overshoot the cap and base lines, then are clipped flat


def _stroke(*paths):
    return unary_union(
        [
            LineString(p).buffer(H, cap_style="flat", join_style="mitre", mitre_limit=8)
            for p in paths
        ]
    )


def _arc(cx, cy, rx, ry, a0, a1, n=48):
    return [
        (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
        for a in (a0 + (a1 - a0) * i / n for i in range(n + 1))
    ]


def _t(w=0.80):
    return _stroke([(0, 1 - H), (w, 1 - H)], [(w / 2, 1 - H), (w / 2, -OVER)])


def _y(w=0.84, crotch=0.44):
    m = w / 2
    return _stroke([(H, 1 + OVER), (m, crotch), (m, -OVER)], [(w - H, 1 + OVER), (m, crotch)])


def _p(w=0.70, waist=0.42):
    r = (1 - H - waist) / 2
    cx = w - H - r
    bowl = [(H, 1 - H), (cx, 1 - H), *_arc(cx, waist + r, r, r, 90, -90), (H, waist)]
    return _stroke([(H, -OVER), (H, 1 + OVER)], bowl)


def _e(w=0.56):
    bars = [[(H, y), (w, y)] for y in (1 - H, H)]
    return _stroke([(H, -OVER), (H, 1 + OVER)], *bars, [(H, 0.5), (w * 0.92, 0.5)])


def _h(w=0.72):
    return _stroke(
        [(H, -OVER), (H, 1 + OVER)], [(w - H, -OVER), (w - H, 1 + OVER)], [(H, 0.5), (w - H, 0.5)]
    )


def _a(w=0.94, bar=0.30):
    m, apex = w / 2, 0.88  # the mitred tip rises past the cap line and is clipped to a small flat
    dx = (m - H) / apex  # run per unit rise of a leg
    legs = [(H - OVER * dx, -OVER), (m, apex), (w - H + OVER * dx, -OVER)]
    x_at = H + bar * dx  # leg centreline at the bar
    return _stroke(legs, [(x_at, bar), (w - x_at, bar)])


def _u(w=0.72):
    r = w / 2 - H
    return _stroke(
        [(H, 1 + OVER), (H, H + r), *_arc(w / 2, H + r, r, r, 180, 360), (w - H, 1 + OVER)]
    )


def _s(w=0.70):
    mid = 0.52  # spine height
    r1y, r2y = (1 - H - mid) / 2, (mid - H) / 2
    r1x, r2x = w / 2 - H - 0.025, w / 2 - H
    top = _arc(w / 2 + 0.0, mid + r1y, r1x, r1y, 28, 270)
    bot = _arc(w / 2, mid - r2y, r2x, r2y, 90, -152)
    return _stroke(top + bot[1:])


GLYPHS = {"T": _t, "Y": _y, "P": _p, "E": _e, "H": _h, "A": _a, "U": _u, "S": _s}
KERN = {"TY": -0.10, "AU": -0.04, "HA": -0.04}  # diagonals leave optical space


def wordmark(text: str = "TYPEHAUS"):
    """Union of the letters, flat at the cap and base lines, left edge at x=0."""
    out, x = [], 0.0
    for i, ch in enumerate(text):
        g = GLYPHS[ch]().intersection(box(-5, 0, 5, 1))
        g = affinity.translate(g, x - g.bounds[0])
        out.append(g)
        x = g.bounds[2] + TRACKING + KERN.get(text[i : i + 2], 0.0)
    return unary_union(out)
