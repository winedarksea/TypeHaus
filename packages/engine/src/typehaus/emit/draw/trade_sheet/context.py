"""The building under a trade plan: walls, doors, stairs and fixtures, all screened."""

from __future__ import annotations

from collections.abc import Sequence

from shapely.geometry import MultiPoint, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet import features
from typehaus.emit.draw.floor_sheet.canvas import NAME, NOTE, TAG, Canvas
from typehaus.emit.draw.floor_sheet.labels import _grid, _largest, _stack, _stack_size
from typehaus.emit.draw.floor_sheet.walls import cut_walls, emit_walls, wall_shape
from typehaus.emit.draw.floor_sheet.wells import emit_well_lines
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.plan_labels import room_name
from typehaus.resolve.model import ResolvedModel, ResolvedWall
from typehaus.resolve.overlay import polygons, union_all

SCREEN = "S-WALL-CNTX"       #: the gray of work that only locates other work
WALL_TINT = "#ececec"
_WALL_COST, _LINE_COST = 1.5, 0.3   #: what a label pays to cover an inch of the building
_LOOSE = frozenset({features.FURNITURE, features.OVERHEAD})


_POCHE = "A-WALL"            #: the cut walls' outline, and the posts'
#: What may stand outdoors: decks, steps, rails, posts, low walls.
_YARD = frozenset({"A-FLOR-PLAN", features.STAIR, "A-WALL-PLAN", _POCHE})
_TOUCH_IN, _CLUSTER_IN, _BESIDE_IN = 3.0, 4.0, 6.0


def house_walls(model: ResolvedModel, storey: str) -> list[ResolvedWall]:
    """The cut walls that stand round a room; all of them where the storey has none."""
    rooms = _rooms(model, storey)
    walls = cut_walls(model, storey)
    if rooms is None:
        return walls
    return [w for w in walls if wall_shape(w).intersects(rooms)]


def _rooms(model: ResolvedModel, storey: str):
    faces = [Polygon([to_in(p) for p in r.clear_face]).buffer(_TOUCH_IN) for r in model.rooms
             if r.storey == storey and len(r.clear_face) >= 3]
    return union_all(faces) if faces else None


def _idle_yard(under: Canvas, model: ResolvedModel, storey: str,
               work: Sequence[tuple[float, float]]):
    """The ground round the house taken up by decks, courts and steps with none of the
    trade's work on them. They locate nothing here, and a plan without them prints larger."""
    rooms = _rooms(model, storey)
    if rooms is None:
        return Polygon()
    house = union_all([rooms, *(wall_shape(w) for w in house_walls(model, storey))])
    near = house.buffer(1.0)
    outside = [ink.line.difference(near) for ink in under.ink if ink.layer in _YARD]
    clusters = union_all([line.buffer(_CLUSTER_IN, cap_style=3, join_style=2)
                          for line in outside if not line.is_empty])
    at = MultiPoint([to_in(p) for p in work]) if work else None
    hulls = [shape.convex_hull for shape in polygons(clusters)]
    return union_all([hull for hull in hulls if at is None
                      or not hull.buffer(_BESIDE_IN).intersects(at)]).difference(house)


def emit_context(c: Canvas, model: ResolvedModel, storey: str,
                 work: Sequence[tuple[float, float]] = ()) -> Polygon:
    """The storey's building in gray; returns its cut walls as one shape. ``work`` is where the
    trade's own things are, metres."""
    under = Canvas(c.scale, c.window)
    poche = emit_walls(under, model, storey)
    outlines = {id(ink) for ink in under.ink if ink.layer == _POCHE}
    features.emit_columns(under, model, storey)
    decks = features.emit_decks(under, model, storey)
    features.emit_guards(under, model, storey)
    features.emit_placeables(under, model, storey, decks)
    emit_well_lines(under, model, storey)
    features.emit_stair_plan(under, model, storey, [])
    idle = _idle_yard(under, model, storey, work)
    poche = poche.difference(idle)
    c.fill(poche, WALL_TINT)
    for part in polygons(poche):
        for ring in (part.exterior, *part.interiors):
            c.line(list(ring.coords), SCREEN, LIGHT, soft=_WALL_COST)
    for ink in under.ink:
        if ink.layer in _LOOSE or id(ink) in outlines:
            continue
        if idle.contains(ink.line):
            continue
        line = ink.line.difference(idle) if ink.layer in _YARD else ink.line
        for piece in getattr(line, "geoms", (line,)):
            if not piece.is_empty:
                c.line(list(piece.coords), SCREEN, REFERENCE, linetype=ink.linetype,
                       soft=_LINE_COST, anywhere=True)
    return poche


def emit_room_names(c: Canvas, model: ResolvedModel, storey: str) -> None:
    """Each room's name, where the trade's own work leaves room for it."""
    rooms = sorted((r for r in model.rooms if r.storey == storey and len(r.clear_face) >= 3),
                   key=lambda r: r.area_m2)
    for room in rooms:
        shape = Polygon([to_in(p) for p in room.clear_face]).buffer(0)
        if c.window is not None:
            from shapely.geometry import box

            shape = shape.intersection(box(*c.window))
        inside = _largest(shape)
        if inside is None or inside.area < 100.0:
            continue
        name = room_name(model, room.tag)
        words = name.split()
        half = len(words) // 2 or 1
        forms = [[name]] + ([[" ".join(words[:half]), " ".join(words[half:])]]
                            if len(words) > 1 else [])
        best = None
        for style, lost in ((NAME, 0.0), (TAG, 3.0), (NOTE, 5.0)):
            for form in forms:
                lines = [(t, style) for t in form]
                size = _stack_size(c, lines)
                spot = c.best(size, _grid(c, inside, *size))
                if spot is not None and (best is None or spot[1] + lost < best[0]):
                    best = (spot[1] + lost, spot[0], lines)
        if best is not None and best[0] < 60.0:
            _stack(c, best[1], best[2])
