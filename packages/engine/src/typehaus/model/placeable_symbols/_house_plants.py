"""Floor house plants: a generic leafy plant, snake plant and ponytail palm."""

from __future__ import annotations

import math

from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import (
    DETAIL_WEIGHT,
    Part,
    circle,
    line,
    polygon,
    prism,
)
from typehaus.model.placeable_symbols._mesh import mesh_part, outward
from typehaus.model.placeable_symbols._plant_primitives import (
    ROUND_SEGMENTS,
    Point3D,
    slender_segment,
    tapered_pot,
)

GOLDEN_ANGLE = math.pi * (3 - math.sqrt(5))
BLADE_STATIONS = 7

# The generic potted plant: a dome of broad leaves, upright in the middle, arching outside.
LEAFY_LEAVES = 26
LEAFY_POT_RADIUS_SHARE = 0.55
LEAFY_POT_HEIGHT_SHARE = 0.30
LEAFY_HALF_WIDTH_PROFILE = (0.12, 0.74, 1.0, 0.84, 0.50)  # then a pointed tip
LEAFY_HALF_WIDTH_SHARE = 0.19

# Snake plant (Dracaena trifasciata): upright twisted swords. Tip height as a share of the
# total, outward lean of the tip as a share of the canopy radius.
SNAKE_LEAVES = (
    (1.00, 0.12), (0.93, 0.34), (0.88, 0.22), (0.83, 0.52), (0.79, 0.40), (0.73, 0.64),
    (0.69, 0.30), (0.62, 0.70), (0.56, 0.48), (0.48, 0.62), (0.42, 0.36),
)
SNAKE_HALF_WIDTH_PROFILE = (0.45, 0.82, 1.0, 0.95, 0.76, 0.48)  # then a pointed tip
SNAKE_HALF_WIDTH_SHARE = 0.20
SNAKE_FOLD_SHARE = 0.34
SNAKE_MARGIN_SHARE = 0.22
SNAKE_POT_RADIUS_SHARE = 0.66
SNAKE_POT_HEIGHT_SHARE = 0.23

# Ponytail palm (Beaucarnea recurvata): swollen trunk base, a fountain of drooping straps.
PONYTAIL_STRANDS = 46
PONYTAIL_POT_RADIUS_SHARE = 0.60
PONYTAIL_POT_HEIGHT_SHARE = 0.21
PONYTAIL_CROWN_HEIGHT_SHARE = 0.74
PONYTAIL_STRAND_HALF_WIDTH_SHARE = 0.032
# (radius share of the canopy, height share of the whole) above the soil.
PONYTAIL_TRUNK_PROFILE = (
    (0.30, 0.20), (0.40, 0.24), (0.41, 0.28), (0.33, 0.33), (0.19, 0.38),
    (0.12, 0.46), (0.10, 0.60), (0.11, 0.74),
)


def _blade(spine: list[Point3D], sides: list[Point3D], ridges: list[Point3D]):
    """A closed triangular-section blade along ``spine`` (its last point is the tip).

    ``sides`` is the half-width vector and ``ridges`` the midrib offset at each station.
    """
    positions: list[Point3D] = []
    for centre, side, ridge in zip(spine[:-1], sides, ridges, strict=True):
        positions.append(tuple(c - s for c, s in zip(centre, side, strict=True)))
        positions.append(tuple(c + r for c, r in zip(centre, ridge, strict=True)))
        positions.append(tuple(c + s for c, s in zip(centre, side, strict=True)))
    positions.append(spine[-1])
    tip = len(positions) - 1
    triangles = [(0, 2, 1)]
    for station in range(len(sides) - 1):
        base = 3 * station
        for edge in range(3):
            a, b = base + edge, base + (edge + 1) % 3
            triangles.extend(((a, b, b + 3), (a, b + 3, a + 3)))
    base = 3 * (len(sides) - 1)
    triangles.extend((base + edge, base + (edge + 1) % 3, tip) for edge in range(3))
    return positions, outward(positions, triangles)


def _merged(blades, color: str) -> Part:
    """Many closed blades as one part, so a plant costs a few draw calls, not dozens."""
    positions: list[Point3D] = []
    triangles: list[tuple[int, int, int]] = []
    for points, faces in blades:
        offset = len(positions)
        positions.extend(points)
        triangles.extend((a + offset, b + offset, c + offset) for a, b, c in faces)
    return mesh_part(positions, triangles, color)


def _potted(radius: float, rim: float, color: str) -> list[Part]:
    return [tapered_pot(radius, 0, rim, color),
            prism(circle(0, 0, radius * 0.86)["points"], rim * 0.94, rim, "potting-soil")]


def snake_plant(width: float, depth: float, height: float) -> Geometry:
    """A rosette of stiff, twisted, edge-banded leaves standing out of a low pot."""
    radius = min(width, depth) / 2
    pot_radius, rim = radius * SNAKE_POT_RADIUS_SHARE, height * SNAKE_POT_HEIGHT_SHARE
    strokes = [circle(0, 0, pot_radius, fill="porcelain")]
    bodies, margins = [], []
    for index, (tip_share, lean) in enumerate(SNAKE_LEAVES):
        angle = index * GOLDEN_ANGLE
        out = (math.cos(angle), math.sin(angle))
        start = pot_radius * (0.14 + 0.055 * (index % 11))
        reach = max(start, lean * radius * 1.18)
        half = radius * SNAKE_HALF_WIDTH_SHARE * (0.75 + 0.25 * tip_share)
        yaw = 0.5 * math.sin(index * 2.3)
        spine, sides, ridges = [], [], []
        for station in range(BLADE_STATIONS):
            t = station / (BLADE_STATIONS - 1)
            r = start + (reach - start) * t ** 1.5
            z = rim * 0.94 + (height * tip_share - rim * 0.94) * t
            spine.append((out[0] * r, out[1] * r, z))
            if station == BLADE_STATIONS - 1:
                break
            turn = angle + math.pi / 2 + yaw + 0.9 * t * (-1) ** index
            w = half * SNAKE_HALF_WIDTH_PROFILE[station]
            sides.append((math.cos(turn) * w, math.sin(turn) * w, 0.0))
            fold = w * SNAKE_FOLD_SHARE
            ridges.append((math.sin(turn) * fold, -math.cos(turn) * fold, 0.0))
        bodies.append(_blade(spine, sides, ridges))
        for sign in (-1, 1):
            band = [tuple(c + sign * s * (1 + SNAKE_MARGIN_SHARE / 2) for c, s in
                          zip(point, side, strict=True))
                    for point, side in zip(spine[:-1], sides, strict=True)]
            margins.append(_blade(
                [*band, spine[-1]],
                [tuple(s * SNAKE_MARGIN_SHARE / 2 for s in side) for side in sides],
                [tuple(v * 0.3 for v in ridge) for ridge in ridges]))
        # In plan: a narrow lens from the root to the leaning tip.
        end = max(reach, start + half * 2)
        middle, across = (start + end) / 2, (-out[1] * half * 0.6, out[0] * half * 0.6)
        strokes.append(polygon((
            (out[0] * start, out[1] * start),
            (out[0] * middle + across[0], out[1] * middle + across[1]),
            (out[0] * end, out[1] * end),
            (out[0] * middle - across[0], out[1] * middle - across[1])),
            fill="foliage-dark", weight=DETAIL_WEIGHT))
    parts = _potted(pot_radius, rim, "porcelain")
    parts.extend((_merged(bodies, "foliage-dark"), _merged(margins, "foliage-margin")))
    return tuple(strokes), tuple(parts)


def _lathe(profile: list[tuple[float, float]], color: str) -> Part:
    """A closed solid of revolution through ``(radius, z)`` rings, capped flat."""
    positions = [(r * math.cos(2 * math.pi * s / ROUND_SEGMENTS),
                  r * math.sin(2 * math.pi * s / ROUND_SEGMENTS), z)
                 for r, z in profile for s in range(ROUND_SEGMENTS)]
    positions += [(0.0, 0.0, profile[0][1]), (0.0, 0.0, profile[-1][1])]
    bottom, top = len(positions) - 2, len(positions) - 1
    last = (len(profile) - 1) * ROUND_SEGMENTS
    triangles = []
    for s in range(ROUND_SEGMENTS):
        t = (s + 1) % ROUND_SEGMENTS
        for course in range(len(profile) - 1):
            a, b = course * ROUND_SEGMENTS + s, course * ROUND_SEGMENTS + t
            triangles.extend(((a, b, b + ROUND_SEGMENTS),
                              (a, b + ROUND_SEGMENTS, a + ROUND_SEGMENTS)))
        triangles.extend(((bottom, t, s), (top, last + s, last + t)))
    return mesh_part(positions, outward(positions, triangles), color)


def ponytail_palm(width: float, depth: float, height: float) -> Geometry:
    """A bulbous trunk under a crown of narrow leaves that rise, arch and hang."""
    radius = min(width, depth) / 2
    pot_radius, rim = radius * PONYTAIL_POT_RADIUS_SHARE, height * PONYTAIL_POT_HEIGHT_SHARE
    crown = height * PONYTAIL_CROWN_HEIGHT_SHARE
    half = radius * PONYTAIL_STRAND_HALF_WIDTH_SHARE
    strokes = [circle(0, 0, pot_radius, fill="terracotta")]
    spines = []
    for index in range(PONYTAIL_STRANDS):
        angle = index * GOLDEN_ANGLE
        # Upright inner leaves to long hanging outer ones.
        age = index / (PONYTAIL_STRANDS - 1)
        reach = (radius - half) * (0.55 + 0.45 * math.sin(index * 1.7) ** 2)
        lift = height * (0.46 - 0.26 * age)
        tip_z = height * (0.90 - 0.50 * age - 0.08 * math.sin(index * 3.1) ** 2)
        spine = []
        for station in range(BLADE_STATIONS):
            t = station / (BLADE_STATIONS - 1)
            r = reach * (2 * t * (1 - t) * 0.55 + t * t)
            z = (1 - t) ** 2 * crown + 2 * t * (1 - t) * (crown + lift) + t * t * tip_z
            spine.append((math.cos(angle) * r, math.sin(angle) * r, z))
        spines.append((angle, spine))
        strokes.append(line((0, 0), spine[-1][:2], weight=DETAIL_WEIGHT))
    # Stretch the arches so the highest leaf meets the catalog height exactly.
    rise = ((height - crown - half * 0.6)
            / (max(p[2] for _, spine in spines for p in spine) - crown))
    blades = []
    for angle, spine in spines:
        spine = [(x, y, crown + (z - crown) * rise if z > crown else z) for x, y, z in spine]
        widths = [half * (1 - 0.55 * s / (BLADE_STATIONS - 1)) for s in range(BLADE_STATIONS - 1)]
        sides = [(-math.sin(angle) * w, math.cos(angle) * w, 0.0) for w in widths]
        blades.append(_blade(spine, sides, [(0.0, 0.0, w * 0.6) for w in widths]))
    parts = _potted(pot_radius, rim, "terracotta")
    parts.append(_lathe([(radius * r, rim * 0.94 if i == 0 else height * z)
                         for i, (r, z) in enumerate(PONYTAIL_TRUNK_PROFILE)], "wood-dark"))
    parts.append(slender_segment((0, 0, crown - height * 0.02), (0, 0, crown + height * 0.02),
                                 radius * 0.13, "foliage"))
    parts.append(_merged(blades, "foliage"))
    return tuple(strokes), tuple(parts)


def potted_plant(width: float, depth: float, height: float) -> Geometry:
    """An unspecified houseplant: broad leaves on their own stalks over a terracotta pot.

    The plan glyph must not be a disc (that reads as a round table): a small filled pot with
    five open, ribbed leaves reaching the canopy radius.
    """
    radius = min(width, depth) / 2
    pot_radius, rim = radius * LEAFY_POT_RADIUS_SHARE, height * LEAFY_POT_HEIGHT_SHARE
    strokes = [circle(0, 0, radius * 0.48, fill="terracotta"),
               circle(0, 0, radius * 0.36, weight=DETAIL_WEIGHT)]
    for index in range(5):
        axis = 2 * math.pi * index / 5 + math.pi / 2  # one blade points to the back
        points = []
        for side, walk in ((-1, range(11)), (1, range(9, 0, -1))):
            for step in walk:
                t = step / 10
                r = radius * (0.48 + 0.52 * t)
                theta = axis + side * math.pi / 10 * math.sin(math.pi * t) * (1 - 0.5 * t)
                points.append((r * math.cos(theta), r * math.sin(theta)))
        strokes.append(polygon(points, weight=DETAIL_WEIGHT))
        strokes.append(line((radius * 0.48 * math.cos(axis), radius * 0.48 * math.sin(axis)),
                            (radius * math.cos(axis), radius * math.sin(axis))))

    leaves = []
    for index in range(LEAFY_LEAVES):
        angle = index * GOLDEN_ANGLE
        out = (math.cos(angle), math.sin(angle))
        age = index / (LEAFY_LEAVES - 1)
        tip = radius * (0.40 + 0.56 * age ** 0.6)
        start = tip * 0.28
        root_z = height * (0.80 - 0.32 * age - 0.07 * math.sin(index * 2.1) ** 2)
        lift = height * (0.20 - 0.04 * age)
        tip_z = root_z + height * (0.20 - 0.30 * age)
        spine = []
        for station in range(len(LEAFY_HALF_WIDTH_PROFILE) + 1):
            t = station / len(LEAFY_HALF_WIDTH_PROFILE)
            r = start + (tip - start) * t
            z = (1 - t) ** 2 * root_z + 2 * t * (1 - t) * (root_z + lift) + t * t * tip_z
            spine.append((out[0] * r, out[1] * r, z))
        leaves.append((index, angle, spine))
    top = max(point[2] for _, _, spine in leaves for point in spine)
    stretch = (height - rim) / (top - rim)
    stalks, blades = [], ([], [])
    for index, angle, spine in leaves:
        spine = [(x, y, rim + (z - rim) * stretch) for x, y, z in spine]
        half = radius * LEAFY_HALF_WIDTH_SHARE * (0.80 + 0.20 * math.sin(index * 1.3) ** 2)
        sides = [(-math.sin(angle) * half * w, math.cos(angle) * half * w, 0.0)
                 for w in LEAFY_HALF_WIDTH_PROFILE]
        # A sunken midrib cups the blade.
        ridges = [(0.0, 0.0, -half * w * 0.24) for w in LEAFY_HALF_WIDTH_PROFILE]
        blades[index % 3 == 0].append(_blade(spine, sides, ridges))
        stem = radius * 0.014
        across = (-math.sin(angle) * stem, math.cos(angle) * stem, 0.0)
        stalks.append(_blade([(0.0, 0.0, rim * 0.94), spine[0]], [across],
                             [(math.cos(angle) * stem, math.sin(angle) * stem, 0.0)]))
    parts = _potted(pot_radius, rim, "terracotta")
    parts.extend((_merged(blades[0], "foliage"), _merged(blades[1], "foliage-dark"),
                  _merged(stalks, "foliage-dark")))
    return tuple(strokes), tuple(parts)
