"""Opaque lidded BRUTE and floor leak probe; shared by canvas, GLB and IFC.

Outside tank dimensions are published; small fittings are service envelopes,
not fabrication templates. Water levels belong in the section, not the exterior.
"""

import math

from shapely.geometry import Point
from shapely.geometry import box as polygon_box

from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import box, circle, line, prism, rect
from typehaus.model.placeable_symbols._mesh import mesh_part, scale_part
from typehaus.model.placeable_symbols._plant_primitives import slender_segment
from typehaus.model.placeable_symbols.registry import register_symbol
from typehaus.quantities import M_PER_IN

ROUND_SEGMENTS = 32
# The drawing's nominal inches; a type's own width, depth and height scale it. Taper and
# wall are illustrative.
BODY_DIAMETER_IN = 15.63
RIM_HEIGHT_IN = 17.13
BOTTOM_RADIUS_SHARE = 0.82
WALL_THICKNESS_IN = 0.12
TANK_IN = (18.0, 18.0, 18.25)


def _role(part, role):
    return {**part, "role": role}


def _shell():
    radius = BODY_DIAMETER_IN / 2
    wall = WALL_THICKNESS_IN
    # Closed bottom and hollow sides, joined at the top rim. No coincident surfaces.
    profile = (
        (0, 0),
        (radius * BOTTOM_RADIUS_SHARE, 0),
        (radius, RIM_HEIGHT_IN),
        (radius - wall, RIM_HEIGHT_IN),
        (radius * BOTTOM_RADIUS_SHARE - wall, wall),
        (0, wall),
    )
    positions, triangles = [], []
    # A fan on each end avoids zero-area triangles at a zero-radius ring.
    for r, z in profile[1:-1]:
        positions.extend(
            (
                r * math.cos(math.tau * i / ROUND_SEGMENTS) * M_PER_IN,
                r * math.sin(math.tau * i / ROUND_SEGMENTS) * M_PER_IN,
                z * M_PER_IN,
            )
            for i in range(ROUND_SEGMENTS)
        )
    for course in range(3):
        for i in range(ROUND_SEGMENTS):
            j = (i + 1) % ROUND_SEGMENTS
            a, b = course * ROUND_SEGMENTS + i, course * ROUND_SEGMENTS + j
            c, d = a + ROUND_SEGMENTS, b + ROUND_SEGMENTS
            triangles.extend(((a, b, c), (b, d, c)))
    positions.extend(((0, 0, 0), (0, 0, wall * M_PER_IN)))
    for i in range(ROUND_SEGMENTS):
        j = (i + 1) % ROUND_SEGMENTS
        triangles.extend(
            (
                (4 * ROUND_SEGMENTS, j, i),
                (4 * ROUND_SEGMENTS + 1, 3 * ROUND_SEGMENTS + i, 3 * ROUND_SEGMENTS + j),
            )
        )
    return mesh_part(positions, triangles, "nordvalla-gray")


def _tube(points, role, color="metal-black", radius=0.125):
    return [
        _role(
            slender_segment(
                tuple(v * M_PER_IN for v in start),
                tuple(v * M_PER_IN for v in end),
                radius * M_PER_IN,
                color,
            ),
            role,
        )
        for start, end in zip(points, points[1:], strict=False)
    ]


def _scaled(parts, width, depth, height, nominal):
    scale = (
        width / (nominal[0] * M_PER_IN),
        depth / (nominal[1] * M_PER_IN),
        height / (nominal[2] * M_PER_IN),
    )
    return tuple(scale_part(part, scale) for part in parts)


def _box(x, y, z0, z1, width, depth, color, role):
    return _role(
        box(
            x * M_PER_IN,
            y * M_PER_IN,
            z0 * M_PER_IN,
            z1 * M_PER_IN,
            width * M_PER_IN,
            depth * M_PER_IN,
            color,
        ),
        role,
    )


@register_symbol("plant-reservoir", ifc_parts=True)
def plant_reservoir(width: float, depth: float, height: float) -> Geometry:
    parts = [_role(_shell(), "reservoir:shell")]
    # Split handles leave actual openings rather than solid blocks on the vessel.
    for sign in (-1, 1):
        for y in (-1.0, 1.0):
            parts.append(
                _box(sign * 8.0, y, 15.6, 16.1, 2, 0.4, "nordvalla-gray", "reservoir:handle")
            )
        parts.append(
            _box(sign * 8.75, 0, 15.6, 16.1, 0.5, 2.4, "nordvalla-gray", "reservoir:handle")
        )
    # Only top-entry suction needs lid notches; filling is attended with the lid removed.
    radius = BODY_DIAMETER_IN / 2 * M_PER_IN
    # Use a circular disc, preserving the suction notches as real mesh openings.
    lid_outline = Point(0, 0).buffer(radius, quad_segs=ROUND_SEGMENTS // 4)
    for x in (-3, 3):
        lid_outline = lid_outline.difference(
            polygon_box(
                (x - 0.25) * M_PER_IN, -9 * M_PER_IN, (x + 0.25) * M_PER_IN, -3.75 * M_PER_IN
            )
        )
    lid_ring = tuple(lid_outline.exterior.coords[:-1])
    parts.append(
        _role(
            prism(
                lid_ring,
                RIM_HEIGHT_IN * M_PER_IN,
                (RIM_HEIGHT_IN + 0.3) * M_PER_IN,
                "nordvalla-gray",
            ),
            "reservoir:lid",
        )
    )
    parts.append(_box(-5.4, 1, 1.2, 2.5, 1, 1, "appliance-white", "reservoir:low-water"))
    for x in (-3, 3):
        parts += _tube(((x, -4, 1.8), (x, -4, 18), (x, -8.5, 18)), "reservoir:suction")
    strokes = (
        circle(
            0,
            0,
            min(width, depth) * BODY_DIAMETER_IN / TANK_IN[0] / 2,
            fill="nordvalla-gray",
        ),
        rect(0, 0, width, depth),
        line((0, 0), (0, depth / 3)),
    )
    return strokes, _scaled(parts, width, depth, height, TANK_IN)


@register_symbol("plant-leak-sensors", ifc_parts=True)
def plant_leak_sensors(width: float, depth: float, height: float) -> Geometry:
    # One packaged WaterWatcher probe; the controller is represented on the rack.
    parts = [_box(0, 0, 0, 1.3, 3, 3, "electrical-plate", "irrigation:leak-sensor")]
    return (rect(0, 0, width, depth),), _scaled(parts, width, depth, height, (3, 3, 1.3))
