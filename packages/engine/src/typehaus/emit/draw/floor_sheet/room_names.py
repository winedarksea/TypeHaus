"""Room names, each inside its own room; what a small room has no paper for goes to a table."""

from __future__ import annotations

from dataclasses import dataclass

from shapely.geometry import LineString, Polygon, box

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, NAME, NOTE, Canvas, Pt
from typehaus.emit.draw.floor_sheet.ceiling_lines import HEADS_IN, headroom_area
from typehaus.emit.draw.floor_sheet.equipment import BODY
from typehaus.emit.draw.floor_sheet.labels import _grid, _largest, _stack, _stack_size
from typehaus.emit.draw.floor_sheet.names import place_words
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.plan_labels import (
    LOW_HEAD_NOTE_SF,
    MIN_NOTED_CEILING_SF,
    _ceiling_planes,
    _short_label,
    room_name,
)
from typehaus.model.enums import Occupancy
from typehaus.quantities import SF_PER_M2
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import polygons
from typehaus.resolve.room_floor import room_finished_floor_elevation

_SMALL_IN2 = 3.2       #: a room under this much paper is named before the marks in it
_LEAST_IN2 = 100.0
_REACH_IN = (0.2, 0.55)   #: how far off the building a leader's words may stand
#: Finished and used like a room, but a closet to the code: R304 and R305 do not reach it.
NOT_HABITABLE = frozenset({Occupancy.STUDY_CLOSET.value})
_LANDINGS = 16         #: how many places its dot is tried
_DOT_IN = 0.025


@dataclass(frozen=True)
class RoomFacts:
    name: str
    area: str
    ceiling: tuple[str, ...]
    see: str


def emit_room_names(c: Canvas, model: ResolvedModel, storey: str, enlarged: dict[str, str],
                    only: frozenset[str] | None = None, *, small: bool | None = None,
                    building: Polygon | None = None, bare: bool = False) -> list[RoomFacts]:
    """Name, area, ceiling height and enlarged plan, or ``bare`` the name alone; returns the
    rooms that lost any of it.

    ``small`` takes only the small rooms, or only the rest. A name with no place in its room
    stands outside ``building``, never in another room.
    """
    cut = []
    for room in sorted(model.rooms, key=lambda r: r.area_m2):
        if room.storey != storey or len(room.clear_face) < 3 or (only and room.tag not in only):
            continue
        whole = Polygon([to_in(p) for p in room.clear_face]).buffer(0)
        shape = _largest(whole if c.window is None else whole.intersection(box(*c.window)))
        if shape is None or shape.area < _LEAST_IN2 or (
                small is not None and small != (whole.area < _SMALL_IN2 * c.per ** 2)):
            continue
        facts = RoomFacts(room_name(model, room.tag), "", (), "") if bare \
            else _facts(model, room, enlarged)
        short = _short_label(model, room.tag)
        found = None
        for lost, lines, all_told in _forms(facts, short):
            size = _stack_size(c, lines)
            spot = c.best(size, _grid(c, shape, *size))
            if spot is not None and spot[1] < HARD and (
                    found is None or spot[1] + lost < found[0]):
                found = (spot[1] + lost, spot[0], lines, all_told)
        if found is not None:
            _stack(c, found[1], found[2])
        elif not (building is not None and _outside(c, shape, facts.name, building)):
            c.lose(facts.name, shape.bounds, kind="overlap")   # lettered all the same, below
            at = shape.representative_point()
            _stack(c, (at.x, at.y), [(word, NOTE) for word in facts.name.split()])
        if found is None or not found[3]:
            cut.append(facts)
    return cut


def _outside(c: Canvas, shape: Polygon, name: str, building: Polygon) -> bool:
    """``name`` just off the building, a line back to a dot in its room."""
    size = _stack_size(c, [(name, NOTE)])
    dot = _DOT_IN * c.per
    x0, y0, x1, y1 = min(polygons(building), key=shape.distance).bounds
    step, best = 0.12 * c.per, None
    for at, own in _landings(c, shape, dot):
        spots = []
        for off in (reach * c.per for reach in _REACH_IN):
            for i in range(-20, 21):
                for x, y in ((at[0] + i * step, y0 - off), (at[0] + i * step, y1 + off),
                             (x0 - off - size[0] / 2, at[1] + i * step),
                             (x1 + off + size[0] / 2, at[1] + i * step)):
                    if c.holds((x, y)):
                        spots.append(((x, y), own + 1.5 * LineString([at, (x, y)]).length / c.per
                                      + 1.5 * c.crosses(at, (x, y), least=BODY)))
        found = c.best(size, spots)
        if found is not None and (best is None or found[1] < best[1]):
            best = found[0], found[1], at
    if best is None or best[1] >= HARD:
        return False
    (x, y), (w, h), at = best[0], size, best[2]
    _stack(c, (x, y), [(name, NOTE)])
    lead = LineString([at, (x, y)]).difference(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    c.line(list(lead.coords), "A-ANNO-TEXT", REFERENCE, fixed=True, soft=60.0)
    c.fill(box(at[0] - dot, at[1] - dot, at[0] + dot, at[1] + dot), "#111111")
    c.keep_clear(box(at[0] - 2 * dot, at[1] - 2 * dot, at[0] + 2 * dot, at[1] + 2 * dot), 6.0)
    return True


def _landings(c: Canvas, shape: Polygon, dot: float) -> list[tuple[Pt, float]]:
    """``(point, cost)`` of the clearer places in ``shape`` for a leader's dot."""
    grid = [(at, own + c.cost((at[0] - dot, at[1] - dot, at[0] + dot, at[1] + dot)))
            for at, own in _grid(c, shape, 2 * dot, 2 * dot)]
    clear = sorted((g for g in grid if g[1] < HARD), key=lambda g: g[1])
    return clear[:: max(1, len(clear) // _LANDINGS)] \
        or [(shape.representative_point().coords[0], 0.0)]


def _facts(model: ResolvedModel, room, enlarged: dict[str, str]) -> RoomFacts:
    planes = _ceiling_planes(model, room, room_finished_floor_elevation(model, room))
    noted = [p for p in planes if p[1] >= MIN_NOTED_CEILING_SF] or planes[:1]
    heights = [p[0].replace(" FOLLOWS ROOF", " AT ROOF") for p in noted[:2]]
    if len(noted) > 1:
        heights = [f"{h}, {p[1]:.0f} SF" for h, p in zip(heights, noted, strict=False)]
    under = headroom_area(model, room, HEADS_IN[0])
    low = under.area if under is not None else room.head_limited_area_m2
    if low is not None and (room.area_m2 - low) * SF_PER_M2 > LOW_HEAD_NOTE_SF:
        much = f"{low * SF_PER_M2:.0f} SF" if low * SF_PER_M2 >= 0.5 else "NONE"
        heights.append(f"{much} OVER 5'-0\"")
    if room.occupancy in NOT_HABITABLE:
        heights.append("NOT HABITABLE")
    return RoomFacts(room_name(model, room.tag), f"{room.area_m2 * SF_PER_M2:.0f} SF",
                     tuple(heights), enlarged.get(room.tag, ""))


def _forms(facts: RoomFacts, short: str | None):
    """``(cost of what it leaves out, lines, whether it says it all)``, fullest first."""
    words = facts.name.split()
    middle = len(words) // 2 or 1
    broken = [" ".join(words[:middle]), " ".join(words[middle:])] if len(words) > 1 else None
    names = [[facts.name], *([broken] if broken else []), *([[short]] if short else [])]
    where = [f"SEE {facts.see}"] if facts.see else []
    heights, split = facts.ceiling, [part for h in facts.ceiling for part in h.split(" ", 1)]
    bare = not heights and not where
    tails = ((0.0, [facts.area, *heights, *where], True),
             (0.5, [" ".join([facts.area, *heights]), *where], True),
             (4.0, [facts.area, *split, *where], True),
             (8.0, [facts.area], bare), (12.0, [], False))
    for lost, tail, whole in tails:
        for rank, head in enumerate(names):
            yield (lost + 0.8 * rank, [*((t, NAME) for t in head),
                                       *((t, NOTE) for t in tail if t)], whole)
    for lost, tail in ((14.0, [facts.area]), (18.0, [])):
        yield (lost, [(t, NOTE) for t in [*(broken or [facts.name]), *tail] if t],
               bare and bool(tail))


def room_rows(cut: list[RoomFacts]) -> tuple[tuple[str, ...], ...]:
    return tuple((place_words(f.name), f.area,
                  "; ".join(h.removeprefix("CLG ") for h in f.ceiling) or "-", f.see or "-")
                 for f in sorted(cut, key=lambda f: f.name))
