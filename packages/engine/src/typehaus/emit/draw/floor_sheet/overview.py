"""One sheet's plan small enough for one site page, solved again at that scale: walls, openings by
mark, rooms by name and the overall sizes. It is for finding the page to build from; what a crew
builds by is on those pages.
"""

from __future__ import annotations

from collections.abc import Sequence

from shapely.geometry import LineString

from typehaus.emit.draw._shared import is_masonry_host
from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.floor_sheet import features, labels
from typehaus.emit.draw.floor_sheet.canvas import HARD, Canvas, Pt
from typehaus.emit.draw.floor_sheet.dims import emit_dimensions
from typehaus.emit.draw.floor_sheet.equipment import emit_equipment
from typehaus.emit.draw.floor_sheet.part import (
    LARGEST,
    StoreyView,
    emit_part_line,
    part_window,
)
from typehaus.emit.draw.floor_sheet.room_names import emit_room_names
from typehaus.emit.draw.floor_sheet.walls import cut_walls, emit_walls
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.resolve.model import ResolvedModel

_LINE_AIR_IN = 0.04      #: kept round a zone's edge
_LEAST_PAST_IN = 0.45    #: the overall string's own depth, on two sides
_LEFT_OFF = 0.25         #: with more of the marks than this left off, none is drawn

Rung = tuple[float, str]


def overview_canvas(house: ResolvedModel, storey: str, view: StoreyView,
                    edges: Sequence[tuple[Pt, Pt]], room: tuple[float, float],
                    ) -> tuple[Rung, Canvas, bool] | None:
    """The largest scale ``view`` fits ``room`` (paper inches) at, what it draws there, and
    whether that is all of it: too crowded for its marks, it is the walls and the room names.
    Lettering stays off ``edges``, the zones', model inches."""
    model = model_at_level(house, storey)
    for rung in (r for r in ARCH_SCALES if r[0] <= LARGEST):
        for whole in (True, False):
            c = Canvas(rung[0], part_window(model, storey, rung[0], view)[1])
            marks = _draw(c, house, model, storey, view, edges, whole, room)
            if marks is None or not _fits(c, room):
                break
            left_off = sum(found.kind == "note" for found in c.issues)
            if not whole or left_off <= _LEFT_OFF * marks:
                return rung, c, whole
    return None


def _fits(c: Canvas, room: tuple[float, float], past: float = 0.0) -> bool:
    x0, y0, x1, y1 = c.bounds() or (0.0, 0.0, 0.0, 0.0)
    return (x1 - x0) / c.per + past <= room[0] and (y1 - y0) / c.per + past <= room[1]


def _draw(c: Canvas, house: ResolvedModel, model: ResolvedModel, storey: str, view: StoreyView,
          edges: Sequence[tuple[Pt, Pt]], whole: bool, room: tuple[float, float]) -> int | None:
    """How many openings it shows; ``None``, and unfinished, once it is past ``room``."""
    c.name = f"{view.id}, whole"
    poche = emit_walls(c, model, storey)
    decks = features.emit_decks(c, model, storey)
    if not _fits(c, room, _LEAST_PAST_IN):
        return None
    for edge in edges:
        c.keep_clear(LineString(edge).buffer(_LINE_AIR_IN * c.per), HARD)
    features.emit_columns(c, model, storey)
    features.emit_guards(c, model, storey)
    if whole:
        features.emit_placeables(c, model, storey, decks)
        emit_equipment(c, model, storey)
    rings, _chases = labels.emit_voids(c, model, storey, poche)
    features.emit_stair_plan(c, model, storey, rings, spare=True)
    emit_room_names(c, model, storey, {}, small=True, building=poche, bare=True)
    shown = labels.emit_opening_marks(c, model, storey, set(), poche, spare=True) if whole else ()
    emit_room_names(c, model, storey, {}, small=False, building=poche, bare=True)
    if not view.half and any(is_masonry_host(model.plan, w) for w in cut_walls(model, storey)):
        labels.emit_garage_below(c, model, storey, poche.convex_hull, cite=False)
    if whole:
        labels.emit_surface_names(c, model, storey, decks, spare=True)
    y = part_window(model, storey, c.scale, view)[0]
    past = None if y is None else ("N" if view.half == "S" else "S", y)
    frame = emit_dimensions(c, model, storey, "SW", past=past, only="overall")
    if y is not None and frame is not None:
        emit_part_line(c, house, model, storey, view, frame, y)
    return len(shown)
