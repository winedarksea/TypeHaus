"""Cut walls as one clean figure: solid black outline, screened fill, a dark core that carries.

A wall wholly under the cut plane is an outline; one wholly over it is not on the plan, and a
foundation wall under this floor is on the foundation plan.
"""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.emit.draw._shared import is_masonry_host, to_in
from typehaus.emit.draw.door_symbols import DOOR_OVERHEAD, door_symbol_geometry
from typehaus.emit.draw.floor_sheet.canvas import HARD, Canvas, polygons
from typehaus.emit.draw.floorplan import _emit_door_symbol
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.plan_dimensions import bearing_wall_tags
from typehaus.emit.draw.scene import SceneBuilder
from typehaus.emit.draw.stair_symbol import PLAN_CUT_HEIGHT_M
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.resolve.overlay import union_all
from typehaus.resolve.roof_intersection import deck_walls

WALL_FILL = "#dedede"
BEARING_FILL = "#a3a3a3"
CONCRETE_FILL = "#bdbdbd"
DOOR = "A-DOOR-PLAN"
GLASS = "A-GLAZ-PLAN"
_WALL = "A-WALL"
_JOIN_IN = 0.06   #: abutting skins meet within this
_PROUD_IN = 8.0   #: a foundation wall standing this little past the wall it carries is not drawn


def floor_z(model: ResolvedModel, storey: str) -> float:
    record = model.plan.storey(storey)
    return record.elevation.meters if record is not None else 0.0


def storey_walls(model: ResolvedModel, storey: str) -> list[ResolvedWall]:
    on_deck = deck_walls(model.plan)
    return [w for w in model.walls if w.storey == storey and w.tag not in on_deck]


def cut_walls(model: ResolvedModel, storey: str) -> list[ResolvedWall]:
    """The walls the plan's cut plane passes through."""
    at = floor_z(model, storey) + PLAN_CUT_HEIGHT_M
    return [w for w in storey_walls(model, storey)
            if w.z0_m < at - M_PER_IN and w.z1_m > at - 2 * M_PER_IN]


def wall_shape(wall: ResolvedWall) -> Polygon:
    rings = [Polygon([to_in(p) for p in layer.polygon]) for layer in wall.layers
             if len(layer.polygon) >= 3 and not layer.coating]
    return union_all([r.buffer(0) for r in rings if r.area > 1e-6])


def opening_box(wall: ResolvedWall, shape, opening) -> Polygon | None:
    """The opening through the whole thickness of ``shape``, model inches."""
    at = opening_center(wall, opening)
    if at is None:
        return None
    _o, (tx, ty), (nx, ny), _length = wall_frame(wall)
    cx, cy = to_in(at)
    across = [(x - cx) * nx + (y - cy) * ny
              for part in polygons(shape) for x, y in part.exterior.coords]
    if not across:
        return None
    half, lo, hi = opening.width_m / M_PER_IN / 2.0, min(across) - 0.1, max(across) + 0.1
    return Polygon([(cx + tx * u + nx * v, cy + ty * u + ny * v)
                    for u, v in ((-half, lo), (half, lo), (half, hi), (-half, hi))])


def cuts_through(opening) -> bool:
    return opening.kind in ("door", "window") or (opening.is_passage and not opening.is_blind)


def emit_walls(c: Canvas, model: ResolvedModel, storey: str) -> Polygon:
    """Draw them, their windows and doors; returns the cut poché as one shape."""
    cut, bearing = {w.tag for w in cut_walls(model, storey)}, bearing_wall_tags(model)
    shapes = {w.tag: wall_shape(w) for w in storey_walls(model, storey)}
    solid = {tag: shape for tag, shape in shapes.items() if tag in cut}
    openings = [o for o in model.openings if o.host_wall in solid and cuts_through(o)]
    holes: dict[str, list] = {}
    for opening in openings:
        wall = model.wall(opening.host_wall)
        hole = opening_box(wall, solid[wall.tag], opening)
        if hole is not None:
            holes.setdefault(wall.tag, []).append(hole)
    covered = _under_floor(solid.values())
    pieces = []
    for wall in storey_walls(model, storey):
        if wall.tag not in cut:
            if wall.z1_m <= floor_z(model, storey) + PLAN_CUT_HEIGHT_M:
                shape = shapes[wall.tag]
                if wall.z1_m <= floor_z(model, storey) + 2 * M_PER_IN:
                    shape = shape.difference(covered)
                _outline(c, shape, LIGHT, "A-WALL-PLAN")
            continue
        gone = union_all(holes[wall.tag]) if wall.tag in holes else None
        body = solid[wall.tag] if gone is None else solid[wall.tag].difference(gone)
        pieces.append(body)
        c.fill(body, WALL_FILL)
        masonry = is_masonry_host(wall)
        if masonry or wall.tag in bearing:
            for layer in wall.layers:
                if layer.function != "structure" or layer.is_cavity or len(layer.polygon) < 3:
                    continue
                core = Polygon([to_in(p) for p in layer.polygon]).buffer(0)
                core = core if gone is None else core.difference(gone)
                c.fill(core, CONCRETE_FILL if masonry else BEARING_FILL,
                       "concrete" if masonry else "SOLID")
    if not pieces:
        return Polygon()
    poche = union_all([p.buffer(_JOIN_IN, join_style=2) for p in pieces]).buffer(
        -_JOIN_IN, join_style=2)
    _outline(c, poche, CUT, _WALL)
    for part in polygons(poche if c.clip is None else poche.intersection(c.clip)):
        c.keep_clear(part, HARD)
    for opening in openings:
        wall = model.wall(opening.host_wall)
        _emit_opening(c, model, wall, solid[wall.tag], opening)
    return poche


def _under_floor(shapes) -> Polygon:
    """Everything the cut walls and the floor inside them hide."""
    plan = union_all([s.buffer(_JOIN_IN, join_style=2) for s in shapes])
    return union_all([Polygon(p.exterior) for p in polygons(plan)]).buffer(
        _PROUD_IN, join_style=2) if not plan.is_empty else Polygon()


def _outline(c: Canvas, shape, weight: float, layer: str) -> None:
    for part in polygons(shape):
        for ring in (part.exterior, *part.interiors):
            c.line(list(ring.coords), layer, weight, fixed=weight >= CUT)


def _emit_opening(c: Canvas, model: ResolvedModel, wall: ResolvedWall, shape, opening) -> None:
    hole = opening_box(wall, shape, opening)
    if hole is None:
        return
    a, b, d, e = list(hole.exterior.coords)[:4]
    if opening.is_door:
        _emit_door(c, model, wall, opening)
        if _outdoors(model, wall):  # the threshold
            c.line([a, b], DOOR, LIGHT)
            c.line([e, d], DOOR, LIGHT)
        return
    if opening.is_passage:
        c.line([a, b], DOOR, REFERENCE, linetype="DASHED")
        c.line([e, d], DOOR, REFERENCE, linetype="DASHED")
        return
    c.line([a, b], GLASS, REFERENCE)
    c.line([e, d], GLASS, REFERENCE)
    mid = [_between(a, e, 0.5 + s * 1.6 / max(_run(a, e), 3.2)) for s in (-1, 1)]
    far = [_between(b, d, 0.5 + s * 1.6 / max(_run(b, d), 3.2)) for s in (-1, 1)]
    c.line([mid[0], far[0], far[1], mid[1]], GLASS, PROFILE, closed=True)
    c.line([_between(a, e, 0.5), _between(b, d, 0.5)], GLASS, REFERENCE)
    for index in range(1, max(1, opening.lites)):
        t = index / opening.lites
        c.line([_between(mid[0], far[0], t), _between(mid[1], far[1], t)], GLASS, LIGHT)


def _emit_door(c: Canvas, model: ResolvedModel, wall: ResolvedWall, opening) -> None:
    from typehaus.emit.draw.floorplan import _angle

    (sx, sy), (ex, ey) = wall.axis
    length = wall_frame(wall)[3] or 1.0
    b = SceneBuilder(name="door")
    _emit_door_symbol(b, model, opening, opening_center(wall, opening) or (sx, sy),
                      (ex - sx, ey - sy), length, _angle(sx, sy, ex, ey),
                      wall.thickness_m / M_PER_IN)
    symbol = b.build().nodes[0]
    drawn = door_symbol_geometry(symbol)
    # An overhead door's tracks are over the head: screened, and no reason to move a label far.
    over = symbol.name == DOOR_OVERHEAD
    for stroke in drawn.strokes:
        c.line(stroke.points, "A-OVHD-PLAN" if over and stroke.dashed else DOOR,
               LIGHT if stroke.dashed else PROFILE,
               linetype="DASHED" if stroke.dashed else "CONTINUOUS", soft=0.5 if over else 3.0)
    for arc in drawn.arcs:
        c.line(_arc(arc), DOOR, LIGHT, soft=2.0)


def _arc(arc) -> list[tuple[float, float]]:
    import math

    span = (arc.end_angle_deg - arc.start_angle_deg) % 360.0 or 360.0
    steps = max(6, int(span / 5.0))
    return [(arc.center[0] + arc.radius * math.cos(math.radians(arc.start_angle_deg + span * i
                                                                / steps)),
             arc.center[1] + arc.radius * math.sin(math.radians(arc.start_angle_deg + span * i
                                                                / steps)))
            for i in range(steps + 1)]


def _outdoors(model: ResolvedModel, wall: ResolvedWall) -> bool:
    return any(layer.function == "cladding" for layer in wall.layers)


def _run(a, b) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def _between(a, b, t: float) -> tuple[float, float]:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


__all__ = ["cut_walls", "emit_walls", "floor_z", "opening_box", "storey_walls", "wall_shape",
           "cuts_through"]
