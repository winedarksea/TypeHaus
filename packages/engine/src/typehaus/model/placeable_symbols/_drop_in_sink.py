"""Drop-in single-bowl kitchen sink: rim on the counter, rear deck, pull-down gooseneck.

Plan dimensions follow the Kraus KHT300-33 sheet and scale with the footprint; the faucet
is an illustrative Leland-class pull-down (14 7/8" over the deck). Heights are absolute:
the counter plane is always ``BOWL_DEPTH_IN`` above the base, whatever the type's height,
so the mount is ``counter top - 10"`` and the faucet takes the height left over the deck.
"""

from __future__ import annotations

import math

from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import (
    DETAIL_WEIGHT,
    Part,
    box,
    circle,
    line,
    prism,
    rect,
)
from typehaus.model.placeable_symbols._mesh import Point3D, mesh_part, outward

INCH_M = 0.0254
WIDTH_IN, DEPTH_IN = 33.0, 22.0
BOWL_WIDTH_IN, BOWL_LENGTH_IN = 31.0, 18.0
#: Bowl underside to counter plane.
BOWL_DEPTH_IN = 10.0
RIM_THICKNESS_IN = 0.125
WALL_IN = 0.125
FRONT_RIM_IN = 1.0
DRAIN_FROM_BOWL_REAR_IN = 4.5
DRAIN_DIAMETER_IN = 3.5
FAUCET_FROM_REAR_IN = 1.5
CAP_FROM_CENTRE_IN = 13.0
FAUCET_HEIGHT_IN = 14.875
FAUCET_REACH_IN = 9.1875
OUTLET_IN = 7.875
#: The type height that draws the faucet at its own size.
OVERALL_HEIGHT_IN = BOWL_DEPTH_IN + RIM_THICKNESS_IN + FAUCET_HEIGHT_IN

_SIDES = 8
_ARC_STEPS = 6
_NECK_IN = 0.5

Station = tuple[Point3D, Point3D, float]  # centre, unit tangent, radius


def _sweep(stations: list[Station], normal: Point3D, color: str) -> Part:
    """A closed round bar through ``stations``, whose path lies square to ``normal``."""
    positions: list[Point3D] = []
    for (cx, cy, cz), (tx, ty, tz), radius in stations:
        nx, ny, nz = normal
        side = (ty * nz - tz * ny, tz * nx - tx * nz, tx * ny - ty * nx)
        for step in range(_SIDES):
            angle = math.tau * step / _SIDES
            a, b = radius * math.cos(angle), radius * math.sin(angle)
            positions.append((cx + a * nx + b * side[0], cy + a * ny + b * side[1],
                              cz + a * nz + b * side[2]))
    triangles: list[tuple[int, int, int]] = []
    for ring in range(len(stations) - 1):
        for step in range(_SIDES):
            i, j = ring * _SIDES + step, ring * _SIDES + (step + 1) % _SIDES
            triangles.extend(((i, j, j + _SIDES), (i, j + _SIDES, i + _SIDES)))
    last = (len(stations) - 1) * _SIDES
    for step in range(1, _SIDES - 1):
        triangles.extend(((0, step + 1, step), (last, last + step, last + step + 1)))
    return mesh_part(positions, outward(positions, triangles), color)


def _faucet(y: float, deck: float, unit: float) -> list[Part]:
    """Escutcheon, body, gooseneck and wand in one sweep, and the lever on the right."""
    def at(forward: float, up: float) -> Point3D:
        return (0.0, y - forward * unit, deck + up * unit)

    up, down = (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)
    arc = FAUCET_REACH_IN / 2
    spring = FAUCET_HEIGHT_IN - _NECK_IN - arc
    stations: list[Station] = [
        (at(0, 0), up, 1.05 * unit), (at(0, 0.25), up, 1.05 * unit),
        (at(0, 0.25), up, 0.8 * unit), (at(0, 4.0), up, 0.8 * unit),
        (at(0, 4.4), up, _NECK_IN * unit)]
    for step in range(_ARC_STEPS + 1):
        angle = math.pi * step / _ARC_STEPS
        stations.append((at(arc - arc * math.cos(angle), spring + arc * math.sin(angle)),
                         (0.0, -math.sin(angle), math.cos(angle)), _NECK_IN * unit))
    stations += [(at(FAUCET_REACH_IN, spring - 0.3), down, 0.72 * unit),
                 (at(FAUCET_REACH_IN, OUTLET_IN), down, 0.8 * unit)]
    lean = math.radians(35)
    out = (math.cos(lean), 0.0, math.sin(lean))
    root = (0.55 * unit, y, deck + 2.6 * unit)
    lever: list[Station] = [
        (tuple(p + d * reach * unit for p, d in zip(root, out, strict=True)), out, r * unit)
        for reach, r in ((0.0, 0.42), (0.9, 0.42), (4.2, 0.22))]
    return [_sweep(stations, (1.0, 0.0, 0.0), "faucet"),
            _sweep(lever, (0.0, 1.0, 0.0), "faucet")]


def single_bowl_drop_in(width: float, depth: float, height: float) -> Geometry:
    """Counter plane at ``BOWL_DEPTH_IN``, rim on top of it, faucet through the rear deck."""
    sx, sy = width / WIDTH_IN, depth / DEPTH_IN
    # The clamp only serves heights under 18", where no real bowl and faucet fit.
    counter = min(BOWL_DEPTH_IN * INCH_M, height * 0.55)
    sz = counter / BOWL_DEPTH_IN
    deck = counter + RIM_THICKNESS_IN * sz
    bowl_w, bowl_d = BOWL_WIDTH_IN * sx, BOWL_LENGTH_IN * sy
    front = -depth / 2 + FRONT_RIM_IN * sy
    rear = front + bowl_d
    bowl_y = (front + rear) / 2
    drain_y = rear - DRAIN_FROM_BOWL_REAR_IN * sy
    faucet_y = depth / 2 - FAUCET_FROM_REAR_IN * sy
    plan = min(sx, sy)
    drain_r = DRAIN_DIAMETER_IN / 2 * plan
    strokes = (
        rect(0, 0, width, depth),
        rect(0, bowl_y, bowl_w, bowl_d, weight=DETAIL_WEIGHT),
        circle(0, drain_y, drain_r, weight=DETAIL_WEIGHT),
        circle(0, faucet_y, 1.05 * plan, weight=DETAIL_WEIGHT),
        line((0, faucet_y), (0, faucet_y - FAUCET_REACH_IN * plan)),
    )

    steel = "appliance-steel"
    wx, wy, floor = WALL_IN * sx, WALL_IN * sy, WALL_IN * sz
    side_w = (width - bowl_w) / 2
    parts: list[Part] = [
        box(0, bowl_y, 0, floor, bowl_w, bowl_d, steel),
        box(0, (-depth / 2 + front) / 2, counter, deck, width, front + depth / 2, steel),
        box(0, (depth / 2 + rear) / 2, counter, deck, width, depth / 2 - rear, steel),
        box(0, front - wy / 2, 0, counter, bowl_w + 2 * wx, wy, steel),
        box(0, rear + wy / 2, 0, counter, bowl_w + 2 * wx, wy, steel),
    ]
    for sign in (-1, 1):
        parts += [box(sign * (width - side_w) / 2, bowl_y, counter, deck, side_w, bowl_d, steel),
                  box(sign * (bowl_w + wx) / 2, bowl_y, 0, counter, wx, bowl_d, steel)]

    def disc(x: float, y: float, radius: float, z0: float, z1: float, color: str) -> Part:
        return prism(circle(x, y, radius, segments=12)["points"], z0, z1, color)

    parts += [disc(0, drain_y, drain_r, floor, floor * 1.6, "metal"),
              disc(0, drain_y, drain_r * 0.7, floor * 1.6, floor * 2, "metal-black"),
              disc(CAP_FROM_CENTRE_IN * sx, faucet_y, 0.85 * plan, deck, deck + 0.15 * sz, steel)]
    unit = min((height - deck) / FAUCET_HEIGHT_IN, plan)
    return strokes, (*parts, *_faucet(faucet_y, deck, unit))
