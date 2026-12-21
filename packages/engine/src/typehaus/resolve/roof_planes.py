"""A roof's sloped planes as plan polygons with a plane equation (decision #160).

A gable is two planes split at the ridge, a shed one. ``resolve/roof_intersection.py`` cuts a
dormer's opening out of its host's planes (``holes``) and clips the dormer's planes behind
their valleys (``clipped``); every reader that draws or measures a cut roof reads these
instead of the footprint. An uncut roof's planes are exactly its footprint halves.

``equation`` is the DECK plane, ``z = a*x + b*y + c`` (the same plane as
``roof_geometry.roof_plane_z``, unclamped).
"""

from __future__ import annotations

from dataclasses import dataclass

Ring = list[tuple[float, float]]
Equation = tuple[float, float, float]
Point3 = tuple[float, float, float]


@dataclass(frozen=True)
class RoofPlane:
    key: str  # "lo" | "hi" (either side of the ridge) | "shed", "-<n>" per extra piece
    outline: tuple[tuple[float, float], ...]
    equation: Equation
    holes: tuple[tuple[tuple[float, float], ...], ...] = ()
    clipped: bool = False  # the outline is not the footprint's half
    # The deck's own holes where they differ from the roofing's: an overframed dormer keeps
    # the deck under it but for its vent cut. None: the deck takes ``holes``.
    deck_holes: tuple[tuple[tuple[float, float], ...], ...] | None = None
    # The ridge vent's slot (``resolve/roof_shingle_ridge.py``): plan rings cut from every layer
    # above the structure. Not a hole: the roof's area, and so the sheets and bundles bought,
    # stay whole (a slot is cut from full sheets).
    slot: tuple[tuple[tuple[float, float], ...], ...] = ()

    def z_at(self, x: float, y: float) -> float:
        a, b, c = self.equation
        return a * x + b * y + c


@dataclass(frozen=True)
class RoofJunction:
    """A derived roof line on the HOST plane: a valley, a sidewall or a headwall.

    ``wall`` names the wall a sidewall/headwall line runs along; ``dormer`` the Dormer, or
    None where a lower roof dies into a taller wall (``wall_abutment``). There ``eave_end``
    says whether the low end is the roof's eave with wall beyond it (R903.2.1's kickout).
    """

    kind: str  # "valley" | "sidewall" | "headwall"
    p0: Point3
    p1: Point3
    dormer: str | None
    wall: str | None = None
    eave_end: bool = False

    @property
    def length_m(self) -> float:
        return sum((u - v) ** 2 for u, v in zip(self.p0, self.p1, strict=True)) ** 0.5

    @property
    def plan_length_m(self) -> float:
        return ((self.p0[0] - self.p1[0]) ** 2 + (self.p0[1] - self.p1[1]) ** 2) ** 0.5


def base_planes(roof) -> tuple[RoofPlane, ...]:
    """The footprint's planes: two halves split at the ridge, or one for a shed."""
    xs = [p[0] for p in roof.footprint]
    ys = [p[1] for p in roof.footprint]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    along_x = roof.ridge_direction == "x"
    lo, hi = (miny, maxy) if along_x else (minx, maxx)
    rise = roof.ridge_z_m - roof.eave_z_m
    span = hi - lo
    if span <= 1e-9:
        return ()

    def rect(s0: float, s1: float):
        if along_x:
            return ((minx, s0), (maxx, s0), (maxx, s1), (minx, s1))
        return ((s0, miny), (s1, miny), (s1, maxy), (s0, maxy))

    def equation(k: float, origin: float) -> Equation:
        # z = eave + k * (s - origin), s the slope coordinate
        c = roof.eave_z_m - k * origin
        return (0.0, k, c) if along_x else (k, 0.0, c)

    if roof.form == "shed":
        return (RoofPlane("shed", rect(lo, hi), equation(rise / span, lo)),)
    mid = (lo + hi) / 2.0
    k = rise / (span / 2.0)
    return (RoofPlane("lo", rect(lo, mid), equation(k, lo)),
            RoofPlane("hi", rect(mid, hi), equation(-k, hi)))


def is_cut(roof) -> bool:
    """True when a junction or a ridge slot changed the roof's planes (a hole, clip or slot)."""
    return any(plane.holes or plane.clipped or plane.slot for plane in getattr(roof, "planes", ()))


def deck_planes(planes) -> tuple[RoofPlane, ...]:
    """The planes as the deck sees them: each plane's ``deck_holes`` in place of its holes."""
    from dataclasses import replace

    return tuple(p if p.deck_holes is None else replace(p, holes=p.deck_holes, deck_holes=None)
                 for p in planes)


def layer_area_m2(roof, function) -> float:
    """A roof layer's sloped area: the deck's own where an overframed dormer kept it."""
    value = getattr(function, "value", function)
    deck = getattr(roof, "deck_area_m2", None)
    return deck if value == "sheathing" and deck is not None else roof.surface_area_m2


def on_planes(roof, point: tuple[float, float]) -> bool:
    """Over the roof's surface: True for an uncut roof, else inside a plane and no hole."""
    if not is_cut(roof):
        return True
    from shapely.geometry import Point, Polygon

    probe = Point(point)
    return any(Polygon(p.outline, [list(h) for h in p.holes]).buffer(1e-6).contains(probe)
               for p in roof.planes)


def plan_shape(roof):
    """The roof's surface in plan: its planes less their holes (the footprint if planeless)."""
    from shapely.geometry import Polygon

    from typehaus.resolve.overlay import union_all

    if not getattr(roof, "planes", ()):
        return Polygon(roof.footprint)
    return union_all([Polygon(p.outline, [list(h) for h in p.holes]) for p in roof.planes])


def own_plan_fraction(model, roof) -> float:
    """The share of a dormer's plan not over its host's surface (1.0 for any other roof)."""
    from typehaus.resolve.overlay import difference

    host = next((r for r in model.roofs if r.tag == roof.host_roof), None) \
        if getattr(roof, "host_roof", None) else None
    shape = plan_shape(roof)
    if host is None or shape.area <= 0.0:
        return 1.0
    return difference(shape, plan_shape(host)).area / shape.area


def plane_at(roof, point: tuple[float, float]) -> RoofPlane | None:
    """The (uncut) plane whose outline holds ``point``; holes are ignored."""
    from shapely.geometry import Point, Polygon

    probe = Point(point)
    for plane in roof.planes:
        if Polygon(plane.outline).buffer(1e-6).contains(probe):
            return plane
    return None


def clip_halfplane(ring, f) -> list[tuple[float, float]]:
    """Sutherland-Hodgman: the part of convex ``ring`` where linear ``f(x, y) >= 0``."""
    out: list[tuple[float, float]] = []
    points = list(ring)
    for index, current in enumerate(points):
        previous = points[index - 1]
        fc, fp = f(*current), f(*previous)
        if fc >= 0.0:
            if fp < 0.0:
                out.append(_crossing(previous, current, fp, fc))
            out.append(current)
        elif fp >= 0.0:
            out.append(_crossing(previous, current, fp, fc))
    deduped: list[tuple[float, float]] = []
    for point in out:
        if not deduped or abs(point[0] - deduped[-1][0]) + abs(point[1] - deduped[-1][1]) > 1e-9:
            deduped.append(point)
    while len(deduped) > 1 and abs(deduped[0][0] - deduped[-1][0]) + abs(
            deduped[0][1] - deduped[-1][1]) <= 1e-9:
        deduped.pop()
    return deduped


def _crossing(p, q, fp: float, fq: float) -> tuple[float, float]:
    t = fp / (fp - fq)
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def strip_pieces(planes, rect=None) -> list[list[list[tuple[float, float, float]]]]:
    """Plan triangles over the planes (holes cut out), z off each plane's equation, per piece.

    Each plane (clipped to ``rect`` = (minx, maxx, miny, maxy) when given) is cut on a grid
    through every vertex coordinate of every plane, so each piece is a convex quad (fanned
    into triangles), two planes share their vertices on the ridge (the offsetter mitres
    there), and a piece behind a dormer wall stays apart from the eave in front of it (the
    elevation sorts pieces by depth).
    """
    from shapely.geometry import Polygon, box

    from typehaus.resolve.overlay import difference, intersection

    shapes = []
    for plane in planes:
        shape = Polygon(plane.outline, [list(h) for h in plane.holes])
        for ring in plane.slot:
            shape = difference(shape, Polygon(ring))
        if rect is not None:
            shape = intersection(shape, box(rect[0], rect[2], rect[1], rect[3]))
        shapes.append((plane, shape))
    xs = sorted({round(x, 6) for _, shape in shapes for x, _ in _coords(shape)})
    ys = sorted({round(y, 6) for _, shape in shapes for _, y in _coords(shape)})
    # Only a strip over a hole is also cut along y: a strip with none is already convex, and
    # kept whole it still covers what stands behind it at the gables.
    holes = [Polygon(h).bounds for plane in planes for h in plane.holes]
    pieces: list[list[list[tuple[float, float, float]]]] = []
    for plane, shape in shapes:
        if shape.is_empty:
            continue
        for x0, x1 in zip(xs, xs[1:], strict=False):
            if x1 - x0 < 1e-7:
                continue
            over = any(b[0] < x1 - 1e-7 and b[2] > x0 + 1e-7 for b in holes)
            for y0, y1 in (zip(ys, ys[1:], strict=False) if over else [(-1e6, 1e6)]):
                if y1 - y0 < 1e-7:
                    continue
                piece = intersection(shape, box(x0, y0, x1, y1))
                for poly in getattr(piece, "geoms", [piece]):
                    if poly.geom_type != "Polygon" or poly.area < 1e-10:
                        continue
                    if plane.slot:  # a slot corner leaves a collinear vertex (zero-area triangle)
                        poly = poly.simplify(1e-9)
                    ring = list(poly.exterior.coords)[:-1]
                    if not poly.exterior.is_ccw:
                        ring.reverse()
                    v = [(x, y, plane.z_at(x, y)) for x, y in ring]
                    pieces.append([[v[0], v[i], v[i + 1]] for i in range(1, len(v) - 1)])
    return pieces


def strip_triangles(planes, rect=None) -> list[list[tuple[float, float, float]]]:
    """Every piece's triangles, flattened (see :func:`strip_pieces`)."""
    return [tri for piece in strip_pieces(planes, rect) for tri in piece]


def _coords(shape) -> list[tuple[float, float]]:
    if shape.is_empty:
        return []
    out: list[tuple[float, float]] = []
    for poly in getattr(shape, "geoms", [shape]):
        if poly.geom_type != "Polygon":
            continue
        out.extend(poly.exterior.coords)
        for ring in poly.interiors:
            out.extend(ring.coords)
    return out
