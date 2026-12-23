"""S-101's floor openings: a mark on each, and a table that sizes it and sets it out from the
nearest bearing line."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from shapely.geometry import Polygon

from typehaus.emit.draw._shared import wall_face_bounds
from typehaus.emit.draw.elevation import display_facing
from typehaus.emit.draw.framing_labels import opening_use
from typehaus.emit.draw.framing_levels import FramedLevel
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.structural_dimensions import bearing_stations
from typehaus.resolve.model import ResolvedModel, ResolvedWall

_ORDINALS = ("2nd", "3rd", *(f"{n}th" for n in range(4, 40)))
_ON_LINE_M = 1.6e-3


def floor_openings(model: ResolvedModel, levels: Sequence[FramedLevel]) -> list:
    tags = dict.fromkeys(tag for level in levels for tag in level.system.openings)
    found = [model.plan.by_tag(tag) for tag in tags]
    return [o for o in found if o is not None and len(o.outline) >= 3]


def openings_in_order(model: ResolvedModel, levels: Sequence[FramedLevel]) -> list:
    """The storey's openings, across the plan from its top left."""
    def place(opening) -> tuple[float, float]:
        x0, _y0, _x1, y1 = _bounds(opening)
        return (-round(y1, 1), x0)

    return sorted(floor_openings(model, levels), key=place)


def opening_marks(model: ResolvedModel, levels: Sequence[FramedLevel]) -> dict[str, str]:
    """``FO1`` by tag, numbered through the whole set."""
    from typehaus.emit.draw.framing_marks import framing_marks

    house = framing_marks(model)
    return {opening.tag: house[opening.tag] for opening in openings_in_order(model, levels)}


def opening_schedule(model: ResolvedModel, levels: Sequence[FramedLevel],
                     below: Sequence[ResolvedWall], framing: Mapping[str, str]) -> ScheduleTable:
    marks = opening_marks(model, levels)
    lines = bearing_stations(model, dict.fromkeys(
        wall.tag for level in levels for wall in level.declared_bearing_walls))
    west, east, south, north = (display_facing(model, side) for side in
                                ("west", "east", "south", "north"))
    faces = wall_face_bounds(list(below))
    across = _datums(lines[0], faces and faces[:2], west, east)
    along = _datums(lines[1], faces and faces[2:], south, north)
    rows = []
    for opening in openings_in_order(model, levels):
        x0, y0, x1, y1 = _bounds(opening)
        rows.append((marks[opening.tag], opening_use(model, opening).capitalize(),
                     f"{feet_inches(x1 - x0)} × {feet_inches(y1 - y0)}",
                     _from(across, x0, x1, west, east), _from(along, y0, y1, south, north),
                     framing.get(opening.tag) or "—"))
    axes = [f"{high[0]}-{low[0]}".upper() for low, high in ((west, east), (south, north))]
    return ScheduleTable(
        title="FLOOR OPENINGS",
        columns=("MARK", "USE", f"SIZE, {axes[0]} × {axes[1]}",
                 *(f"{axis} FROM {'BEARING LINE' if found else 'WALL FACE'}"
                   for axis, found in zip(axes, lines, strict=True)), "FRAMED WITH"),
        rows=tuple(rows),
        notes=("Measured to the opening's nearer edge, from the center of a bearing line or the "
               "outside of the sheathing or concrete.",)
        if rows else ())


def _bounds(opening) -> tuple[float, float, float, float]:
    return Polygon([point.xy_m for point in opening.outline]).bounds


def _datums(stations: Sequence[float], faces: Sequence[float] | None, low: str,
            high: str) -> list[tuple[float, str]]:
    """What an opening is measured from on one axis: the bearing lines, else the outside faces."""
    lines = sorted({round(s, 3): s for s in stations}.values())
    if not lines:
        return [(faces[0], low), (faces[1], high)] if faces else []
    if len(lines) == 1:
        return [(lines[0], "the line")]
    middle = (["center"] if len(lines) == 3 else
              [f"{_ORDINALS[i]} from {low}" for i in range(len(lines) - 2)])
    return list(zip(lines, (low, *middle, high), strict=True))


def _from(datums: Sequence[tuple[float, str]], lo: float, hi: float, low: str, high: str) -> str:
    """``3'-1 7/8" E of west``, off whichever line is nearest an edge."""
    if not datums:
        return "—"
    gap, _edge, at, name, edge = min(
        (abs(edge - at), k, at, name, edge) for at, name in datums for k, edge in
        enumerate((lo, hi)))
    if gap < _ON_LINE_M:
        return f"0'-0\" from {name}"
    return f"{feet_inches(gap)} {(high if edge > at else low)[0].upper()} of {name}"
