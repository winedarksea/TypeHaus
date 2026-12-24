"""A slatted wood chaise on wheels: raised back on a steel strut, one tufted cushion.

The head is at +y. Joints are in inches in IKEA NÄMMARÖ's 26 3/8 x 76 x 30 3/4 envelope
(seat 45 1/4 long, back 29 7/8, cushioned seat 14 5/8); the frame joinery and the wheel
size are read off its photos. Every vertex is scaled to the declared box.
"""

from __future__ import annotations

import math

from typehaus.model.placeable_symbols._families import Geometry
from typehaus.model.placeable_symbols._frame import DETAIL_WEIGHT, Part, line, rect
from typehaus.model.placeable_symbols._mesh import mesh_part, outward
from typehaus.model.placeable_symbols._plant_primitives import slender_segment

WIDTH_IN, DEPTH_IN, HEIGHT_IN = 26.375, 76.0, 30.75

FOOT_Y, HEAD_Y = -DEPTH_IN / 2, 36.5  # frame ends; the wheels finish the length
HALF_FRAME, RAIL_T = 12.5, 1.1
RAIL_Z0, RAIL_Z1 = 8.0, 11.25
DECK_Z = 11.875
BORDER_W = 1.9  # flat edge boards the slats sit between
HINGE_Y = FOOT_Y + 45.25
BACK_LENGTH, BACK_T = 29.875, DECK_Z - RAIL_Z1  # flat, the back would lie on the rails
SEAT_SLATS, BACK_SLATS = 17, 11

CUSHION_HALF, CUSHION_T = 11.8125, 2.75
CUSHION_FOOT_Y, CUSHION_BACK = FOOT_Y + 0.5, 29.5
BEND_RADIUS, END_T = 3.0, 1.5  # cushion fold at the hinge; thickness of its rounded ends
EDGE_ROUND, TUFT_DEPTH, TUFT_PITCH = 1.8, 1.2, 6.2
CUSHION_ACROSS, CUSHION_ALONG = 28, 90

WHEEL_R, WHEEL_Y, LEG_W = 2.75, DEPTH_IN / 2 - 2.75, 2.4
# The back's rake: the cushion's rounded top, the highest point, reaches the declared height.
CROWN_S, CROWN_N = CUSHION_BACK - 0.6, 2.45
RAKE = (math.asin((HEIGHT_IN - 0.02 - DECK_Z) / math.hypot(CROWN_S, CROWN_N))
        - math.atan(CROWN_N / CROWN_S))

Vertex = tuple[float, float, float]


class _Scaled:
    """Turns nominal inches into the declared box."""

    def __init__(self, width: float, depth: float, height: float) -> None:
        self.k = (width / WIDTH_IN, depth / DEPTH_IN, height / HEIGHT_IN)

    def at(self, x: float, y: float, z: float) -> Vertex:
        return (x * self.k[0], y * self.k[1], z * self.k[2])

    def prism_x(self, x0: float, x1: float, ring: list[tuple[float, float]],
                color: str) -> Part:
        """A convex ``(y, z)`` ring extruded from ``x0`` to ``x1``."""
        n = len(ring)
        positions = [self.at(x, y, z) for x in (x0, x1) for y, z in ring]
        triangles = []
        for i in range(n):
            j = (i + 1) % n
            triangles += [(i, j, n + j), (i, n + j, n + i)]
        for i in range(1, n - 1):
            triangles += [(0, i + 1, i), (n, n + i, n + i + 1)]
        return mesh_part(positions, outward(positions, triangles), color)

    def block(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
              color: str = "wood") -> Part:
        return self.prism_x(x0, x1, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], color)

    def rod(self, start: Vertex, end: Vertex, radius: float) -> Part:
        return slender_segment(self.at(*start), self.at(*end), radius * min(self.k), "metal")


def _back(s: float, n: float) -> tuple[float, float]:
    """``(y, z)`` at ``s`` up the raked back and ``n`` off its front face."""
    c, sn = math.cos(RAKE), math.sin(RAKE)
    return (HINGE_Y + s * c - n * sn, DECK_Z + s * sn + n * c)


def _back_board(box: _Scaled, x0: float, x1: float, s0: float, s1: float) -> Part:
    return box.prism_x(x0, x1, [_back(s0, -BACK_T), _back(s1, -BACK_T), _back(s1, 0),
                                _back(s0, 0)], "wood")


def _slats(start: float, end: float, count: int):
    """``count`` slats and the gaps around them, filling ``start``..``end``."""
    gap = (end - start) * 0.25 / (count + 1)
    width = (end - start - gap * (count + 1)) / count
    for index in range(count):
        low = start + gap + index * (width + gap)
        yield low, low + width


def _frame(box: _Scaled) -> list[Part]:
    inner = HALF_FRAME - BORDER_W
    parts = [box.block(-inner, inner, FOOT_Y, FOOT_Y + 2.0, RAIL_Z1, DECK_Z)]
    parts += [box.block(-inner, inner, low, high, RAIL_Z1, DECK_Z)
              for low, high in _slats(FOOT_Y + 2.0, HINGE_Y, SEAT_SLATS)]
    parts += [_back_board(box, -inner, inner, low, high)
              for low, high in _slats(1.6, BACK_LENGTH - 2.0, BACK_SLATS)]
    parts += [_back_board(box, -inner, inner, 0, 1.6),
              _back_board(box, -inner, inner, BACK_LENGTH - 2.0, BACK_LENGTH)]
    for sign in (-1, 1):
        rail = sorted((sign * (HALF_FRAME - RAIL_T), sign * HALF_FRAME))
        border = sorted((sign * inner, sign * HALF_FRAME))
        parts += [box.block(*rail, FOOT_Y, HEAD_Y, RAIL_Z0, RAIL_Z1),
                  box.block(*border, FOOT_Y, HINGE_Y, RAIL_Z1, DECK_Z),
                  _back_board(box, *border, 0, BACK_LENGTH)]
    for end_y in (FOOT_Y, HEAD_Y - LEG_W):
        for sign in (-1, 1):
            leg = sorted((sign * (HALF_FRAME - 1.5), sign * HALF_FRAME))
            parts += [box.block(*leg, end_y, end_y + LEG_W, 0.3, RAIL_Z0),
                      box.block(*leg, end_y, end_y + LEG_W, 0.0, 0.3, "metal-black")]
        # The leg rail between each pair, and the deck's end rail above it.
        parts += [box.block(-HALF_FRAME + 1.5, HALF_FRAME - 1.5, end_y + 0.6, end_y + 1.8,
                            3.0, 4.6),
                  box.block(-HALF_FRAME + RAIL_T, HALF_FRAME - RAIL_T, end_y + 0.6,
                            end_y + 1.8, RAIL_Z0, RAIL_Z1)]
    return parts


def _strut(box: _Scaled) -> list[Part]:
    """The steel prop: two legs from the back's underside down to a rack on each rail."""
    face = HALF_FRAME - RAIL_T
    x = face - 0.3
    top_y, top_z = _back(17.0, -BACK_T - 0.2)
    foot_y, foot_z = HINGE_Y + 21.0, 10.0
    parts = [box.rod((-x, top_y, top_z), (x, top_y, top_z), 0.25),
             box.rod((-face, foot_y, foot_z), (face, foot_y, foot_z), 0.25)]
    for sign in (-1, 1):
        parts += [box.rod((sign * x, top_y, top_z), (sign * x, foot_y, foot_z), 0.25),
                  box.block(*sorted((sign * face, sign * (face - 0.15))), HINGE_Y + 14.0,
                            HINGE_Y + 25.0, 9.0, 11.0, "metal"),
                  # The hinge plate the raked back turns on.
                  box.block(*sorted((sign * face, sign * (face - 0.15))), HINGE_Y - 1.0,
                            HINGE_Y + 1.0, 10.4, 11.7, "metal")]
    return parts


def _wheel(box: _Scaled, sign: int, radius: float, x0: float, x1: float, color: str) -> Part:
    sides = 20
    # A half-step turn would lift the tyre off the floor: start at the bottom.
    ring = [(WHEEL_Y + radius * math.sin(2 * math.pi * i / sides),
             WHEEL_R - radius * math.cos(2 * math.pi * i / sides)) for i in range(sides)]
    return box.prism_x(*sorted((sign * x0, sign * x1)), ring, color)


def _cushion_path(s: float) -> tuple[float, float, float]:
    """``(y, z, angle)`` of the cushion's underside ``s`` inches from its foot end."""
    tangent = BEND_RADIUS * math.tan(RAKE / 2)
    bend_start = HINGE_Y - CUSHION_FOOT_Y - tangent
    arc = BEND_RADIUS * RAKE
    if s <= bend_start:
        return CUSHION_FOOT_Y + s, DECK_Z, 0.0
    if s <= bend_start + arc:
        angle = (s - bend_start) / BEND_RADIUS
        return (CUSHION_FOOT_Y + bend_start + BEND_RADIUS * math.sin(angle),
                DECK_Z + BEND_RADIUS * (1 - math.cos(angle)), angle)
    y, z = _back(tangent + s - bend_start - arc, 0)
    return y, z, RAKE


def _cushion_length() -> float:
    tangent = BEND_RADIUS * math.tan(RAKE / 2)
    return (HINGE_Y - CUSHION_FOOT_Y - tangent) + BEND_RADIUS * RAKE + CUSHION_BACK - tangent


def _thickness(across: float, s: float, length: float) -> float:
    """Rounded at the edges, dimpled on a diamond lattice where it is buttoned."""
    def rounded(distance: float) -> float:
        t = min(1.0, distance / EDGE_ROUND)
        return math.sqrt(t * (2 - t))

    side = rounded(CUSHION_HALF - abs(across))
    end = rounded(min(s, length - s))
    base = END_T / 2 + (CUSHION_T - END_T / 2) * side
    base = END_T + (base - END_T) * end if base > END_T else base
    dimple = 0.0
    row = round(s / (TUFT_PITCH / 2))
    for r in (row - 1, row, row + 1):
        if not 0 < r * TUFT_PITCH / 2 < length - 2:
            continue
        offset = (r % 2) * TUFT_PITCH / 2
        nearest = round((across - offset) / TUFT_PITCH) * TUFT_PITCH + offset
        if abs(nearest) < CUSHION_HALF - 2:
            d2 = (across - nearest) ** 2 + (s - r * TUFT_PITCH / 2) ** 2
            dimple = max(dimple, math.exp(-d2 / 1.4))
    return base - TUFT_DEPTH * dimple * min(side, end)


def _cushion(box: _Scaled) -> Part:
    length = _cushion_length()
    nu, ns = CUSHION_ACROSS, CUSHION_ALONG
    across = [-CUSHION_HALF * math.cos(math.pi * i / nu) for i in range(nu + 1)]
    along = [length * j / ns for j in range(ns + 1)]
    positions: list[Vertex] = []
    for top in (True, False):
        for s in along:
            y, z, angle = _cushion_path(s)
            for x in across:
                n = _thickness(x, s, length) if top else 0.0
                positions.append(box.at(x, y - n * math.sin(angle), z + n * math.cos(angle)))
    layer = (nu + 1) * (ns + 1)
    triangles = []
    for j in range(ns):
        for i in range(nu):
            a = j * (nu + 1) + i
            b, c, d = a + 1, a + nu + 2, a + nu + 1
            triangles += [(a, b, c), (a, c, d),
                          (layer + a, layer + c, layer + b), (layer + a, layer + d, layer + c)]
    rim = ([i for i in range(nu)] + [j * (nu + 1) + nu for j in range(ns)]
           + [ns * (nu + 1) + i for i in range(nu, 0, -1)]
           + [j * (nu + 1) for j in range(ns, 0, -1)])
    for a, b in zip(rim, rim[1:] + rim[:1], strict=True):
        triangles += [(b, a, layer + a), (b, layer + a, layer + b)]
    part = mesh_part(positions, outward(positions, triangles), "fabric")
    # Weld the shading so the quilting reads soft rather than faceted.
    mesh = part["mesh"]
    sums: dict[Vertex, list[float]] = {}
    for point, normal in zip(mesh["positions"], mesh["normals"], strict=True):
        total = sums.setdefault(point, [0.0, 0.0, 0.0])
        for axis in range(3):
            total[axis] += normal[axis]
    mesh["normals"] = tuple(
        tuple(v / (math.hypot(*sums[point]) or 1.0) for v in sums[point])
        for point in mesh["positions"])
    return part


def chaise_lounge(width: float, depth: float, height: float) -> Geometry:
    """Plan: frame, cushion, fold line and wheels. Model: the whole chaise."""
    box = _Scaled(width, depth, height)
    kx, ky = box.k[0], box.k[1]
    cushion_top = _back(CUSHION_BACK - 0.5, 0)[0]
    strokes = [rect(0, (FOOT_Y + HEAD_Y) / 2 * ky, 2 * HALF_FRAME * kx,
                    (HEAD_Y - FOOT_Y) * ky, fill="wood"),
               rect(0, (CUSHION_FOOT_Y + cushion_top) / 2 * ky, 2 * CUSHION_HALF * kx,
                    (cushion_top - CUSHION_FOOT_Y) * ky, fill="fabric", weight=DETAIL_WEIGHT),
               line((-CUSHION_HALF * kx, HINGE_Y * ky), (CUSHION_HALF * kx, HINGE_Y * ky))]
    strokes += [rect(sign * (WIDTH_IN / 2 - 0.35) * kx, WHEEL_Y * ky, 0.7 * kx,
                     2 * WHEEL_R * ky, fill="metal-black", weight=DETAIL_WEIGHT)
                for sign in (-1, 1)]
    parts = [*_frame(box), *_strut(box), _cushion(box)]
    for sign in (-1, 1):
        parts += [_wheel(box, sign, WHEEL_R, HALF_FRAME, WIDTH_IN / 2 - 0.1, "metal-black"),
                  _wheel(box, sign, 0.9, WIDTH_IN / 2 - 0.1, WIDTH_IN / 2, "metal")]
    return tuple(strokes), tuple(parts)
