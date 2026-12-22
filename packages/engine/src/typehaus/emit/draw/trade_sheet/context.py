"""The building under a trade plan: walls, doors, stairs and fixtures, all screened."""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet import features
from typehaus.emit.draw.floor_sheet.canvas import NAME, NOTE, TAG, Canvas
from typehaus.emit.draw.floor_sheet.labels import _grid, _largest, _stack, _stack_size
from typehaus.emit.draw.floor_sheet.walls import emit_walls
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.plan_labels import room_name
from typehaus.resolve.model import ResolvedModel

SCREEN = "S-WALL-CNTX"       #: the gray of work that only locates other work
WALL_TINT = "#ececec"
_WALL_COST, _LINE_COST = 1.5, 0.3   #: what a label pays to cover an inch of the building
_LOOSE = frozenset({features.FURNITURE, features.OVERHEAD})


def emit_context(c: Canvas, model: ResolvedModel, storey: str) -> Polygon:
    """The storey's building in gray; returns its cut walls as one shape."""
    under = Canvas(c.scale, c.window)
    poche = emit_walls(under, model, storey)
    features.emit_columns(under, model, storey)
    decks = features.emit_decks(under, model, storey)
    features.emit_guards(under, model, storey)
    features.emit_placeables(under, model, storey, decks)
    features.emit_wells(under, model, storey)
    features.emit_stair_plan(under, model, storey, [])
    c.fill(poche, WALL_TINT)
    for ink in under.ink:
        if ink.layer in _LOOSE:
            continue
        wall = ink.layer == "A-WALL"
        c.line(list(ink.line.coords), SCREEN, LIGHT if wall else REFERENCE,
               linetype=ink.linetype, soft=_WALL_COST if wall else _LINE_COST, anywhere=True)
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
