"""VEVOR PA200 electric hoist (corded control) on a tube hung from an I-joist's web.

Inches, authored about the HOOK STATION: x = 0 and y = 0 on the joist's centreline, +x down
the ceiling slope, the tube and drum along y with the motor at -y, z up from the stowed stop
switch's foot. The declared box is everything in the room, up to the clamps (``ENVELOPE_IN``);
straps, blocks and bolts run on into the ceiling as ``INSTALLATION_ROLE`` parts.

Sources: [spec] the maker's specification picture and table (vevor.com, SKU
YKGSS440-110VNJ3CV1, read 2026-12-21); [photo] scaled off the square-on product picture on the
same page at 13.4" = 705 px, about +/-1/4"; [TJ] Weyerhaeuser TJ-4000 (July 2025) p.6;
[design] ours, to be graded in the house's hook note.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache

from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import DETAIL_WEIGHT, Part, circle, line, rect
from typehaus.model.placeable_symbols._mesh import mesh_part, outward
from typehaus.model.placeable_symbols.registry import register_symbol
from typehaus.triangulation import planar_ring_triangles

SYMBOL = "electric-hoist"
INSTALLATION_ROLE = "electric-hoist:installation"

BODY_LENGTH, BODY_WIDTH, BODY_HEIGHT = 13.4, 5.3, 7.9  # [spec] frame top to switch box
CLAMP_OPENING = (2.0, 1.8)      # [spec] width x height inside the bracket
CABLE_RADIUS = 3 / 25.4 / 2     # [spec] 3 mm rope
CLAMP_SPACING = 8.2             # [photo]
CLAMP_BAND, CLAMP_STEEL = 1.2, 0.12  # [photo]
DRUM_END = 1.2                  # [photo] hook station to the drum end of the frame
AXIS_DROP = 2.7                 # [photo] frame top to the drum and motor axis
CABLE_X = 1.25                  # [photo] the rope leaves the wound drum's near side
HOOK_DROP = 14.27               # [photo] frame top to the raised hook's underside
STOWED_DROP = 16.6              # [photo] frame top to the stop switch, its 6.6' cord coiled


@dataclass(frozen=True)
class HoistMount:
    """The carrying joist, the ceiling under it and the steel between them (inches)."""

    slope: float = 6 / 12            # [design] a 6:12 roof; 26.6 deg
    joist_depth: float = 11.875      # [TJ] 11 7/8" TJI 230
    flange_width: float = 2.3125     # [TJ]
    flange_thickness: float = 1.375  # [TJ] 1 1/4-1 3/8"
    web_thickness: float = 0.375     # [TJ]
    ceiling_thickness: float = 0.625  # [design] 5/8" gypsum on the flange
    clamp_gap: float = 1.5           # [design] ceiling to the clamps, plumb at the joist
    tube_side: float = 1.75          # [design] 1 3/4" square tube in the 2 x 1.8" clamp
    tube_wall: float = 0.125         # [design]
    tube_ends: tuple[float, float] = (-9.2, 2.0)  # [design] 1 past the far clamp, 0.4 past strap
    strap: tuple[float, float] = (4.0, 0.25)      # [design] flat bar, width x thickness
    strap_above_bolts: float = 1.5   # [design]
    bolt_diameter: float = 0.5       # [design]
    bolt_spacing: float = 2.0        # [design] along the joist: 4 diameters
    block_length: float = 12.0       # [design]
    block_thickness: float = 1.125   # [design] 3/4 + 3/8" plywood; stands past the flange
    block_clearance: float = 0.125   # [design] block depth less than the clear web

    @property
    def strap_face(self) -> float:
        """Joist centreline to the strap's inner face; must clear the flange's edge."""
        return self.web_thickness / 2 + self.block_thickness

    @property
    def cosine(self) -> float:
        return 1 / math.hypot(1, self.slope)


MOUNT = HoistMount()
CLAMP_TOP = STOWED_DROP + CLAMP_OPENING[1] + CLAMP_STEEL
TUBE_TOP = CLAMP_TOP - CLAMP_STEEL
FRAME_TOP = TUBE_TOP - CLAMP_OPENING[1]
MOTOR_END = DRUM_END - BODY_LENGTH
# The room-side envelope (x, y, z): frame width; motor end to tube end; switch to clamp top.
ENVELOPE_IN = (BODY_WIDTH, MOUNT.tube_ends[1] - MOTOR_END, CLAMP_TOP)
_CENTRE_Y = (MOUNT.tube_ends[1] + MOTOR_END) / 2
# Placement facts: footprint centre to the joist centreline / hook, and finished ceiling
# (plumb over the joist) to the body's base. A sloped ceiling has no plane to ``drop`` from, so
# author ``Mount.elevation`` = that ceiling's height above the finished floor - CEILING_DROP_IN.
JOIST_OFFSET_IN = (0.0, -_CENTRE_Y)
HOOK_OFFSET_IN = (CABLE_X, -_CENTRE_Y)
CEILING_DROP_IN = CLAMP_TOP + MOUNT.clamp_gap
HOOK_BELOW_CEILING_IN = CEILING_DROP_IN - (FRAME_TOP - HOOK_DROP)

Point3 = tuple[float, float, float]
Raw = tuple[list[Point3], list[tuple[int, int, int]], str, bool]  # last: installation part


def _loft(rings: Sequence[Sequence[Point3]], color: str, *, installed: bool = False,
          loop: bool = False) -> Raw:
    """Skin equal rings in order, capped at both ends (or joined into a loop)."""
    count, points = len(rings[0]), [p for ring in rings for p in ring]
    triangles = []
    for index in range(len(rings) if loop else len(rings) - 1):
        low, high = index * count, ((index + 1) % len(rings)) * count
        for i in range(count):
            j = (i + 1) % count
            triangles += [(low + i, low + j, high + j), (low + i, high + j, high + i)]
    if not loop:
        cap, last = planar_ring_triangles(rings[0]), len(points) - count
        triangles += [(a, c, b) for a, b, c in cap]
        triangles += [(a + last, b + last, c + last) for a, b, c in cap]
    return points, outward(points, triangles), color, installed


def _extrude(ring: Sequence[tuple[float, float]], axis: str, low: float, high: float,
             color: str, *, installed: bool = False) -> Raw:
    """A flat ring swept along x or y: ``ring`` is (y, z) for x, (x, z) for y."""
    def at(t: float) -> list[Point3]:
        return [(t, u, v) if axis == "x" else (u, t, v) for u, v in ring]
    return _loft([at(low), at(high)], color, installed=installed)


def _box(x: tuple[float, float], y: tuple[float, float], z: tuple[float, float],
         color: str) -> Raw:
    return _extrude([(y[0], z[0]), (y[1], z[0]), (y[1], z[1]), (y[0], z[1])], "x", *x, color)


def _round(axis: str, at: Point3, stations: Sequence[tuple[float, float]], color: str, *,
           sides: int = 20, installed: bool = False) -> Raw:
    """A turned body: (offset along ``axis``, radius) stations from the point ``at``."""
    rings = []
    for offset, radius in stations:
        ring = []
        for i in range(sides):
            u, v = (radius * f(math.tau * (i + 0.5) / sides) for f in (math.cos, math.sin))
            dx, dy, dz = {"x": (offset, u, v), "y": (u, offset, v), "z": (u, v, offset)}[axis]
            ring.append((at[0] + dx, at[1] + dy, at[2] + dz))
        rings.append(ring)
    return _loft(rings, color, installed=installed)


def _sweep(path: Sequence[Point3], radii: float | Sequence[float], color: str, *,
           sides: int = 6, loop: bool = False) -> Raw:
    """Round stock along a polyline whose frame is carried from station to station."""
    count = len(path)
    radii = [radii] * count if isinstance(radii, float) else radii
    side: list[float] | None = None
    rings = []
    for i, point in enumerate(path):
        before = path[i - 1] if i or loop else path[0]
        after = path[(i + 1) % count] if i + 1 < count or loop else path[-1]
        t = [b - a for a, b in zip(before, after, strict=True)]
        size = math.hypot(*t)
        t = [v / size for v in t]
        if side is None:
            side = [1.0, 0.0, 0.0] if abs(t[0]) < 0.9 else [0.0, 1.0, 0.0]
        along = sum(a * b for a, b in zip(side, t, strict=True))
        side = [a - along * b for a, b in zip(side, t, strict=True)]
        size = math.hypot(*side)
        side = [v / size for v in side]
        other = [t[1] * side[2] - t[2] * side[1], t[2] * side[0] - t[0] * side[2],
                 t[0] * side[1] - t[1] * side[0]]
        rings.append([tuple(point[k] + radii[i] * (math.cos(a) * side[k] + math.sin(a) * other[k])
                            for k in range(3))
                      for a in (math.tau * n / sides for n in range(sides))])
    return _loft(rings, color, loop=loop)


def _mounting(m: HoistMount) -> list[Raw]:
    """Web blocks, two bolts on the mid-depth line, two plumb straps and the level tube.

    Each strap hangs outside the flange's edge and is slotted over the tube, flush with its
    underside: the hoist's frame sits tight below, so nothing may project there."""
    cos, sin = m.cosine, m.slope * m.cosine
    ceiling = CLAMP_TOP + m.clamp_gap
    mid = ceiling + (m.ceiling_thickness + m.joist_depth / 2) / cos
    face, half = m.strap_face, m.strap[0] / 2
    depth = m.joist_depth - 2 * m.flange_thickness - m.block_clearance
    block = [(s * m.block_length / 2 * cos + t * depth / 2 * sin,
              mid - s * m.block_length / 2 * sin + t * depth / 2 * cos)
             for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bolt = m.bolt_spacing / 2
    top = mid + bolt * sin + m.strap_above_bolts
    foot, slot = TUBE_TOP - m.tube_side, m.tube_side / 2
    strap = [(-half, foot), (-slot, foot), (-slot, TUBE_TOP), (slot, TUBE_TOP), (slot, foot),
             (half, foot), (half, top), (-half, top)]
    out: list[Raw] = []
    for sign in (-1, 1):
        web, outer = sign * m.web_thickness / 2, sign * (face + m.strap[1])
        out += [_extrude(block, "y", web, sign * face, "wood", installed=True),
                _extrude(strap, "y", sign * face, outer, "metal", installed=True)]
    for sign in (-1, 1):
        at = (sign * bolt * cos, 0.0, mid - sign * bolt * sin)
        r, reach, head = m.bolt_diameter / 2, face + m.strap[1], m.bolt_diameter * 0.6
        out.append(_round("y", at, [(-reach, r), (reach, r)], "chrome", sides=10,
                          installed=True))
        out += [_round("y", at, [(e * reach, 1.7 * r), (e * (reach + head), 1.7 * r)], "chrome",
                       sides=6, installed=True) for e in (-1, 1)]

    def square(half_side: float, y: float) -> list[Point3]:
        z = TUBE_TOP - slot
        return [(x * half_side, y, z + v * half_side) for x, v in
                ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    (a, b), bore = m.tube_ends, slot - m.tube_wall
    out.append(_loft([square(slot, a), square(slot, b), square(bore, b), square(bore, a)],
                     "metal", loop=True))
    return out


def _clamp(y: float) -> list[Raw]:
    """One bracket: a bent band over the tube, its feet bolted to the frame's top plate."""
    w, h, t, z = CLAMP_OPENING[0] / 2, CLAMP_OPENING[1], CLAMP_STEEL, FRAME_TOP
    foot = 2.1
    ring = [(-foot, z), (-w, z), (-w, z + h - 0.5), (-w + 0.5, z + h), (w - 0.5, z + h),
            (w, z + h - 0.5), (w, z), (foot, z), (foot, z + t), (w + t, z + t),
            (w + t, z + h - 0.45), (w - 0.45, z + h + t), (-w + 0.45, z + h + t),
            (-w - t, z + h - 0.45), (-w - t, z + t), (-foot, z + t)]
    return [_extrude(ring, "y", y - CLAMP_BAND / 2, y + CLAMP_BAND / 2, "metal"),
            *(_round("z", (s * 1.65, y, z + t), [(0, 0.24), (0.2, 0.24)], "chrome", sides=6)
              for s in (-1, 1))]


def _body() -> list[Raw]:
    """Pressed frame, motor, gear case, drum with its wound rope, and the switch box."""
    y0, y1, top, half = MOTOR_END, DRUM_END, FRAME_TOP, BODY_WIDTH / 2
    axis = (0.0, y0, top - AXIS_DROP)
    cheek = [(y0, top), (y0, top - 0.9), (y0 + 2, top - 1.8), (y0 + 5, top - 2.85),
             (y1 - 0.12, top - 2.9), (y1 - 0.12, top)]
    cap = [(half, top), *((half * math.cos(a), top - AXIS_DROP - half * 0.94 * math.sin(a))
                          for a in (math.pi * n / 14 for n in range(15))), (-half, top)]
    fins = 28
    ribs = [[(r * math.cos(a), y0 + y, axis[2] + r * math.sin(a))
             for n in range(2 * fins) for a in (math.pi * n / fins,)
             for r in (1.95 if n % 2 else 1.72,)] for y in (2.2, 7.4)]
    box_z = top - BODY_HEIGHT
    return [
        _box((-half + 0.1, half - 0.1), (y0, y1 - 0.12), (top - 0.1, top), "hoist-red"),
        _extrude(cheek, "x", -half, -half + 0.1, "hoist-red"),
        _extrude(cheek, "x", half - 0.1, half, "hoist-red"),
        _extrude(cap, "y", y1 - 0.12, y1, "hoist-red"),
        _round("y", axis, [(BODY_LENGTH - 0.3, 2.3), (BODY_LENGTH - 0.12, 2.3)], "hoist-red"),
        _round("y", axis, [(9.5, 2.35), (9.65, 2.35)], "hoist-red"),
        _round("y", axis, [(9.65, 1.25), (BODY_LENGTH - 0.3, 1.25)], "metal", sides=16),
        _round("y", axis, [(7.4, 2.35), (9.0, 2.35), (9.5, 1.6)], "metal"),
        _loft(ribs, "metal"),
        _round("y", axis, [(0.05, 1.95), (0.35, 2.2), (2.3, 2.3), (2.4, 2.0)], "driver-black",
               sides=24),
        _round("y", axis, [(0.0, 1.55), (0.05, 1.55)], "screen"),  # fan grille
        _box((-1.3, 1.3), (y0 + 3.4, y0 + 6.6), (box_z + 2.5, top - 4.2), "driver-black"),
        _extrude([(y0 + 3.1, box_z + 2.5), (y0 + 3.1, box_z + 0.6), (y0 + 3.5, box_z),
                  (y0 + 6.5, box_z), (y0 + 6.9, box_z + 0.6), (y0 + 6.9, box_z + 2.5)],
                 "x", -2.3, 2.3, "driver-black"),
    ]


def _rigging() -> list[Raw]:
    """One rope off the drum: limit lever, red stop disc against it, spring, raised hook."""
    x, top = CABLE_X, FRAME_TOP
    lever = [(x - 0.6, -3.2, top - 5.0), (x - 0.6, 0.85, top - 6.1), (x - 0.4, 1.05, top - 6.15),
             (x + 0.4, 1.05, top - 6.15), (x + 0.6, 0.85, top - 6.1), (x + 0.6, -3.2, top - 5.0)]
    turns, steps = 6, 9
    spring = [(x + 0.26 * math.cos(a), 0.26 * math.sin(a), top - 6.85 - 2.4 * n / (turns * steps))
              for n in range(turns * steps + 1) for a in (math.tau * n / steps,)]
    eye = [(x, 0.33 * math.cos(a), top - 11.35 + 0.42 * math.sin(a))
           for a in (math.tau * n / 12 for n in range(12))]
    hook = [(0.0, 11.7, .15), (-.2, 12.15, .19), (-.45, 12.65, .22), (-.58, 13.2, .24),
            (-.42, 13.72, .25), (0.0, 14.02, .25), (.38, 13.75, .2), (.52, 13.3, .14),
            (.55, 12.95, .06)]
    return [
        _sweep([(x, 0.0, top - AXIS_DROP), (x, 0.0, top - 10.95)], CABLE_RADIUS, "metal"),
        _sweep(lever, 0.1, "chrome"),
        _round("z", (x, 0.0, top - 6.7), [(0, 1.4), (0.42, 1.4)], "hoist-red", sides=24),
        _sweep(spring, 0.035, "chrome", sides=4),
        _round("z", (x, 0.0, top - 10.1), [(0, 0.13), (0.75, 0.13)], "metal", sides=10),
        _sweep(eye, 0.12, "metal", loop=True),
        _sweep([(x, y, top - z) for y, z, _ in hook], [r for _, _, r in hook], "metal", sides=10),
        _box((x - 0.07, x + 0.07), (-0.3, 0.42), (top - 12.75, top - 12.62), "metal"),  # latch
    ]


def _control() -> list[Raw]:
    """The stop switch and both cords, coiled and tied beside the switch box as supplied."""
    x, y, top = 0.95, MOTOR_END + 2.4, FRAME_TOP
    out = []
    for dx, width, lift in ((-0.28, 0.75, 0.0), (0.0, 0.95, 0.25), (0.28, 0.65, 0.5)):
        out.append(_sweep([(x + dx, y + width * math.cos(a) + 0.35 * math.sin(a),
                            top - 7.9 + lift + 2.2 * math.sin(a))
                           for a in (math.tau * n / 16 for n in range(16))],
                          0.13, "driver-black", loop=True))
    low = top - STOWED_DROP
    near = x + 0.55
    return [
        *out,
        _sweep([(x, y + 0.6, top - 5.7), (x, MOTOR_END + 3.2, top - 5.8)], 0.17, "driver-black"),
        _sweep([(x, y - 0.3, top - 9.8), (x, y, low + 6.3), (x, y, low + 5.6)], 0.15,
               "driver-black"),
        _box((x - 0.6, x + 0.6), (y - 0.7, y + 0.7), (low + 3.0, low + 5.7), "hoist-yellow"),
        _round("z", (x, y, low), [(0, 0.58), (3.0, 0.65)], "hoist-yellow", sides=16),
        _round("x", (near, y, low + 4.85), [(0, 0.45), (0.2, 0.45), (0.2, 0.62), (0.42, 0.55)],
               "hoist-red", sides=16),
        _box((near, near + 0.15), (y - 0.45, y + 0.45), (low + 3.1, low + 4.1), "driver-black"),
        # The 120 V plug on its tail, tied to the coil until it is used.
        _sweep([(x, y - 0.8, top - 7.4), (x, y - 1.3, top - 8.0)], 0.13, "driver-black"),
        _round("z", (x, y - 1.45, top - 9.0), [(0, 0.42), (0.5, 0.45), (1.0, 0.2)],
               "driver-black", sides=10),
        *(_box((x + s * 0.24 - 0.03, x + s * 0.24 + 0.03), (y - 1.57, y - 1.33),
               (top - 9.6, top - 9.0), "chrome") for s in (-1, 1)),
    ]


@lru_cache(maxsize=4)
def hoist_solids(mount: HoistMount = MOUNT) -> tuple[Raw, ...]:
    """Every solid in inches about the hook station; ``mount`` re-cuts the steel and blocks."""
    if mount.strap_face <= mount.flange_width / 2:
        raise ValueError("hoist straps must hang outside the joist flange: thicken the blocks")
    return tuple([*_mounting(mount), *_clamp(0.0), *_clamp(-CLAMP_SPACING), *_body(),
                  *_rigging(), *_control()])


@register_symbol(SYMBOL, ifc_parts=True)
def electric_hoist(width: float, depth: float, height: float) -> Geometry:
    """Plan: frame, tube, clamps and hook. Model: the assembly, scaled from ``ENVELOPE_IN``."""
    sx, sy, sz = (size / nominal for size, nominal in
                  zip((width, depth, height), ENVELOPE_IN, strict=True))

    def y(value: float) -> float:
        return (value - _CENTRE_Y) * sy

    def plan(xs: tuple[float, float], ys: tuple[float, float], **style) -> dict:
        return rect(sum(xs) / 2 * sx, y(sum(ys) / 2), (xs[1] - xs[0]) * sx,
                    (ys[1] - ys[0]) * sy, **style)

    half, slot = BODY_WIDTH / 2, MOUNT.tube_side / 2
    hook = (CABLE_X * sx, y(0.0))
    r = min(0.7 * sx, 0.7 * sy)
    strokes = (
        plan((-half, half), (MOTOR_END, DRUM_END)),
        plan((-slot, slot), MOUNT.tube_ends, weight=DETAIL_WEIGHT),
        *(plan((-1.6, 1.6), (at - CLAMP_BAND / 2, at + CLAMP_BAND / 2), weight=DETAIL_WEIGHT)
          for at in (0.0, -CLAMP_SPACING)),
        circle(*hook, r, fill="hoist-red"),
        line((hook[0] - r, hook[1]), (hook[0] + r, hook[1])),
        line((hook[0], hook[1] - r), (hook[0], hook[1] + r)),
    )
    parts: list[Part] = []
    for points, triangles, color, installed in hoist_solids():
        part = mesh_part([(px * sx, y(py), pz * sz) for px, py, pz in points], triangles, color)
        parts.append({**part, "role": INSTALLATION_ROLE} if installed else part)
    return strokes, tuple(parts)

