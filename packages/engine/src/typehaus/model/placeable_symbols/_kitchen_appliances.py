"""Plain kitchen appliances: slim hood, top-freezer refrigerator, front-control range, dishwasher.

Each is drawn at a nominal size in inches and scaled to the type's W x D x H, everything
(handles and knobs included) inside the declared box. Generic class proportions, no maker's
drawing. ``x`` runs from the centre, ``y`` from the front face back, ``z`` up from the base.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.model.fixture_class import FixtureClass
from typehaus.model.placeable_symbols._families import Builder, Geometry
from typehaus.model.placeable_symbols._frame import (
    DETAIL_WEIGHT,
    OUTLINE_WEIGHT,
    Part,
    Stroke,
    box,
    circle,
    line,
    prism,
    rect,
)
from typehaus.model.placeable_symbols._mesh import mesh_part, outward
from typehaus.model.placeable_symbols._sektion_fronts import round_bar
from typehaus.model.placeable_symbols.registry import register_symbols

STEEL, BLACK, DARK = "appliance-steel", "metal-black", "luminaire-housing"
Span = tuple[float, float]


@dataclass(frozen=True)
class _Scale:
    """Nominal inches to the type's metres: positions by axis, radii by the smallest one."""

    nominal: tuple[float, float, float]
    size: tuple[float, float, float]

    def at(self, x: float, y: float, z: float) -> tuple[float, float, float]:
        (nw, nd, nh), (w, d, h) = self.nominal, self.size
        return x * w / nw, (y / nd - 0.5) * d, z * h / nh

    def radius(self, r: float, axes: int = 3) -> float:
        return r * min(s / n for s, n in list(zip(self.size, self.nominal, strict=True))[:axes])

    def block(self, x: Span, y: Span, z: Span, color: str) -> Part:
        (x0, y0, z0), (x1, y1, z1) = self.at(x[0], y[0], z[0]), self.at(x[1], y[1], z[1])
        return box((x0 + x1) / 2, (y0 + y1) / 2, z0, z1, x1 - x0, y1 - y0, color)

    def bar(self, start: tuple, end: tuple, r: float, color: str) -> Part:
        return round_bar(self.at(*start), self.at(*end), self.radius(r), color)

    def disc(self, x: float, y: float, r: float, z: Span, color: str, segments: int) -> Part:
        cx, cy, z0 = self.at(x, y, z[0])
        ring = circle(cx, cy, self.radius(r, 2), segments=segments)["points"]
        return prism(ring, z0, self.at(x, y, z[1])[2], color)

    # Plan strokes never read the height.
    def outline(self, x: Span, y: Span, *, fill: str | None = None,
                weight: float = DETAIL_WEIGHT) -> Stroke:
        (x0, y0, _), (x1, y1, _) = self.at(x[0], y[0], 0), self.at(x[1], y[1], 0)
        return rect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, fill=fill, weight=weight)

    def ring(self, x: float, y: float, r: float) -> Stroke:
        cx, cy, _ = self.at(x, y, 0)
        return circle(cx, cy, self.radius(r, 2), weight=DETAIL_WEIGHT)

    def seam(self, start: Span, end: Span) -> Stroke:
        return line(self.at(*start, 0)[:2], self.at(*end, 0)[:2])


def _bar_handle(s: _Scale, start: Span, end: Span, face_y: float, r: float = 0.4) -> list[Part]:
    """Round stock between two ``(x, z)`` ends, on two posts standing off ``face_y``."""
    parts = [s.bar((start[0], r, start[1]), (end[0], r, end[1]), r, STEEL)]
    for t in (0.08, 0.92):
        x, z = (a + (b - a) * t for a, b in zip(start, end, strict=True))
        parts.append(s.block((x - 0.3, x + 0.3), (r, face_y), (z - 0.3, z + 0.3), STEEL))
    return parts


HOOD_NOMINAL_IN = (30.0, 19.875, 5.0)


def under_cabinet_hood(width: float, depth: float, height: float) -> Geometry:
    """A slim hood seen from below in plan: sloped front, two baffle filters, two lamps."""
    s = _Scale(HOOD_NOMINAL_IN, (width, depth, height))
    skin, back, slope_y, rim = 0.12, HOOD_NOMINAL_IN[1], 6.0, 0.6
    strokes = [s.outline((-15, 15), (0, back), fill=STEEL, weight=OUTLINE_WEIGHT)]
    # The canopy: a five-sided profile swept across the width, open rim below it.
    profile = ((skin, rim), (skin, 1.75), (slope_y, 5), (back, 5), (back, rim))
    vertices = [s.at(x, y, z) for x in (-15, 15) for y, z in profile]
    triangles = [t for i in (1, 2, 3) for t in ((0, i, i + 1), (5, 5 + i + 1, 5 + i))]
    for i in range(5):
        j = (i + 1) % 5
        triangles += [(i, i + 5, j + 5), (i, j + 5, j)]
    parts = [mesh_part(vertices, outward(vertices, triangles), STEEL),
             s.block((-15, 15), (skin, 0.75), (0, rim), STEEL),
             s.block((-15, 15), (back - 0.6, back), (0, rim), STEEL)]
    for side in (-1, 1):
        edge = sorted((side * 15, side * 14.4))
        parts.append(s.block((edge[0], edge[1]), (0.75, back - 0.6), (0, rim), STEEL))
        x0, x1 = sorted((side * 0.4, side * 13.2))
        strokes += [s.outline((x0, x1), (5.6, 18.2)), s.ring(side * 10, 3.2, 1.2)]
        parts += [s.block((x0, x1), (5.6, 18.2), (0.35, rim), "metal"),
                  s.disc(side * 10, 3.2, 1.2, (0.3, rim), "lamp", 16)]
        for slot in range(6):
            y = 7.0 + slot * 1.96
            parts.append(s.block((x0 + 0.7, x1 - 0.7), (y - 0.3, y + 0.3), (0.25, 0.35), BLACK))
    for index in range(4):  # light, and three fan speeds
        x = 8.6 + index * 1.3
        parts.append(s.block((x - 0.4, x + 0.4), (0, skin), (0.8, 1.35), "screen"))
    return tuple(strokes), tuple(parts)


REFRIGERATOR_NOMINAL_IN = (33.0, 33.0, 67.0)


def top_freezer_refrigerator(*, hinge: str = "right") -> Builder:
    """One freezer door over one fresh-food door, both hung on ``hinge``.

    The side is seen from the front, as ``Appliance.door_hinge``: ``"right"`` is ``+x``.
    """
    hung = 1 if hinge == "right" else -1

    def build(width: float, depth: float, height: float) -> Geometry:
        s = _Scale(REFRIGERATOR_NOMINAL_IN, (width, depth, height))
        face, door, back = 1.9, 4.5, REFRIGERATOR_NOMINAL_IN[1]
        handle_x, hinge_x = -hung * 14.6, hung * 14.7
        strokes = [s.outline((-16.5, 16.5), (0, back), fill=STEEL, weight=OUTLINE_WEIGHT),
                   s.seam((-16.5, door), (16.5, door)),
                   s.outline((handle_x - 0.5, handle_x + 0.5), (0, face)),
                   s.ring(hinge_x, 3.2, 0.8)]
        parts = [s.block((-16.5, 16.5), (door + 0.4, back), (0.6, 66.3), "metal"),
                 # The gasket line behind the doors, and the base grille under them.
                 s.block((-16.1, 16.1), (door, door + 0.4), (3.4, 66), BLACK),
                 s.block((-16, 16), (3.4, door + 0.4), (0.6, 2.9), DARK),
                 s.block((-16.4, 16.4), (face, door), (3.2, 46.6), STEEL),
                 s.block((-16.4, 16.4), (face, door), (47.1, 66.2), STEEL),
                 s.block((hinge_x - 1.5, hinge_x + 1.5), (2.3, 7), (66.3, 67), DARK)]
        parts += [s.block((x - 1, x + 1), (y - 1, y + 1), (0, 0.6), BLACK)
                  for x in (-14.5, 14.5) for y in (6.5, 31)]
        parts += _bar_handle(s, (handle_x, 25), (handle_x, 44.6), face, 0.5)
        parts += _bar_handle(s, (handle_x, 49.1), (handle_x, 61), face, 0.5)
        return tuple(strokes), tuple(parts)

    return build


RANGE_NOMINAL_IN = (30.0, 30.0, 36.0)
_BURNERS = ((-7.4, 10.2, 4.4), (7.4, 10.2, 3.4), (-7.4, 22.6, 3.4), (7.4, 22.6, 4.4))
_KNOB_X = (-11.6, -8.0, 0.0, 8.0, 11.6)


def front_control_range(width: float, depth: float, height: float) -> Geometry:
    """A glass-top range: knobs on the front panel, windowed oven door, drawer below."""
    s = _Scale(RANGE_NOMINAL_IN, (width, depth, height))
    face, door, back = 2.2, 3.7, RANGE_NOMINAL_IN[1]
    strokes = [s.outline((-15, 15), (0, back), fill=STEEL, weight=OUTLINE_WEIGHT),
               s.outline((-15, 15), (face, back)),
               s.outline((-12.5, 12.5), (0, 0.8)),
               *(s.ring(*burner) for burner in _BURNERS)]
    parts = [s.block((-15, 15), (door, back), (3, 35.3), DARK),
             s.block((-14.4, 14.4), (door + 2, back - 1), (0, 3), BLACK),
             s.block((-14.9, 14.9), (face, door), (3.2, 9.4), STEEL),
             s.block((-14.9, 14.9), (face, door), (9.7, 29.8), STEEL),
             s.block((-10.5, 10.5), (face - 0.08, face), (13, 24.4), "screen"),
             s.block((-15, 15), (face, door), (30.1, 35.3), STEEL),
             s.block((-15, 15), (face, back), (35.3, 35.92), BLACK)]
    parts += _bar_handle(s, (-12.5, 27.4), (12.5, 27.4), face)
    parts += [s.disc(x, y, r, (35.92, 36), DARK, 20) for x, y, r in _BURNERS]
    for x in _KNOB_X:
        parts += [s.bar((x, face, 32.7), (x, 0.9, 32.7), 0.95, BLACK),
                  s.block((x - 0.1, x + 0.1), (0.82, 0.9), (32.8, 33.5), "appliance-white")]
    return tuple(strokes), tuple(parts)


DISHWASHER_NOMINAL_IN = (24.0, 24.0, 34.0)


def bar_handle_dishwasher(width: float, depth: float, height: float) -> Geometry:
    """A door over a recessed kick, a dark control strip along its head, a bar handle."""
    s = _Scale(DISHWASHER_NOMINAL_IN, (width, depth, height))
    face, door, back = 1.7, 3.2, DISHWASHER_NOMINAL_IN[1]
    strokes = [s.outline((-12, 12), (0, back), fill=STEEL, weight=OUTLINE_WEIGHT),
               s.seam((-12, door), (12, door)),
               s.outline((-9.5, 9.5), (0, 0.8))]
    parts = [s.block((-11.8, 11.8), (door, back), (4, 34), DARK),
             s.block((-11.8, 11.8), (door + 2, back), (0, 4), BLACK),
             s.block((-11.9, 11.9), (face, door), (4.2, 30.8), STEEL),
             s.block((-11.9, 11.9), (face, door), (30.9, 33.8), BLACK),
             s.block((-1.6, 1.6), (face - 0.06, face), (31.7, 33), "device-accent")]
    parts += [s.block((x - 0.35, x + 0.35), (face - 0.06, face), (32.1, 32.6), STEEL)
              for x in (-9.5, -7.7, -5.9, 5.9, 7.7, 9.5)]
    parts += _bar_handle(s, (-9.5, 28.2), (9.5, 28.2), face)
    return tuple(strokes), tuple(parts)


register_symbols({"under-cabinet-hood": under_cabinet_hood}, fixture_class=FixtureClass.RANGE_HOOD)
register_symbols({"top-freezer-refrigerator": top_freezer_refrigerator(hinge="right")},
                 fixture_class=FixtureClass.REFRIGERATOR)
register_symbols({"front-control-range": front_control_range}, fixture_class=FixtureClass.RANGE)
register_symbols({"dishwasher-bar-handle": bar_handle_dishwasher},
                 fixture_class=FixtureClass.DISHWASHER)
