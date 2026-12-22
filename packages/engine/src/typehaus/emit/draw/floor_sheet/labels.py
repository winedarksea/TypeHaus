"""Marks, alarms and names, placed in the order they can least move."""

from __future__ import annotations

import logging
import math
from types import SimpleNamespace

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, NAME, NOTE, TAG, Canvas, pill, polygons
from typehaus.emit.draw.floor_sheet.names import surface_name
from typehaus.emit.draw.floor_sheet.outdoor import floor_level, leader
from typehaus.emit.draw.floor_sheet.walls import cut_walls, cuts_through, opening_box, wall_shape
from typehaus.emit.draw.foundation_views import view_at
from typehaus.emit.draw.lineweights import LIGHT, REFERENCE
from typehaus.emit.draw.plan_alarms import _placed_alarms
from typehaus.emit.draw.plan_attic_access import emit_attic_accesses
from typehaus.emit.draw.plan_labels import (
    LOW_HEAD_NOTE_SF,
    MIN_NOTED_CEILING_SF,
    SF_PER_M2,
    _ceiling_planes,
    _short_label,
    room_name,
)
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.plan_voids import _deck_openings, emit_floor_opening_rings
from typehaus.emit.draw.scene import Polyline, SceneBuilder
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.emit.draw.view_index import view_index
from typehaus.model.enums import FloorOpeningPurpose
from typehaus.quantities import M_PER_IN
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all
from typehaus.resolve.room_floor import room_finished_floor_elevation

SYMBOL = "A-ANNO-SYMB"
PILL_H_IN = 0.20
_OFF_IN = 0.06         #: a mark stands this far off its wall
_LEADER_FROM_IN = 0.30
_CROWDED = 4.5         #: a room name dearer than this stands outside, on a leader
#: alarm kind -> the letter in its circle, and its words for the key
ALARMS = {"smoke": ("S", "Smoke alarm"), "co": ("C", "Carbon monoxide alarm"),
          "combo": ("SC", "Smoke and carbon monoxide alarm"), "heat": ("H", "Heat alarm"),
          "leak": ("L", "Water leak sensor"), "freeze": ("F", "Low temperature sensor")}
_ALARM_R_IN = 0.115

_LOG = logging.getLogger(__name__)


def emit_voids(c: Canvas, model: ResolvedModel, storey: str, poche: Polygon) -> tuple[list, bool]:
    """Holes in this floor, a chase crossed corner to corner, and hatches over it.

    Returns the stair-hole edges the stair symbol wants for nosings, and whether a chase shows.
    """
    b = SceneBuilder(name="voids")
    segments = emit_floor_opening_rings(b, model, storey)
    rooms = [Polygon([to_in(p) for p in r.clear_face]).buffer(0.1) for r in model.rooms
             if r.storey == storey and len(r.clear_face) >= 3]
    covers = [poche, *(Polygon([to_in(p) for p in o.footprint]).buffer(0)
                       for o in model.canvas_objects
                       if o.storey == storey and o.domain == "plumbing" and len(o.footprint) >= 3)]
    chases = []
    for deck, opening in _deck_openings(model, storey):
        shape = Polygon([to_in(p.xy_m) for p in opening.outline]).buffer(0)
        inside = any(r.intersects(shape.centroid) for r in rooms)
        inside = inside or getattr(deck, "kind", None) is None  # a framed floor, not a pour
        if (opening.purpose is not FloorOpeningPurpose.STAIR and opening.lid is None and inside
                and not any(f.intersection(shape).area > 0.3 * shape.area for f in covers)):
            chases.append(shape)
    for node in b.build().nodes:
        if not isinstance(node, Polyline):
            continue
        ring = Polygon(node.points).buffer(0)
        if any(ring.intersection(s).area > 0.8 * s.area for s in chases):
            x0, y0, x1, y1 = ring.bounds
            c.line(node.points, "A-FLOR-PLAN", LIGHT, closed=True, soft=2.0)
            c.line([(x0, y0), (x1, y1)], "A-FLOR-PLAN", REFERENCE, soft=2.0)
            c.line([(x0, y1), (x1, y0)], "A-FLOR-PLAN", REFERENCE, soft=2.0)
    return segments, bool(chases)


def emit_overhead_hatches(c: Canvas, model: ResolvedModel, storey: str) -> None:
    b = SceneBuilder(name="hatches")
    emit_attic_accesses(b, model, storey, scale=c.scale)
    for node in b.build().nodes:
        if not isinstance(node, Polyline) or not c.holds(node.points[0]):
            continue
        c.line(node.points, "A-OVHD-PLAN", LIGHT, closed=node.closed, linetype="DASHED", soft=2.0)
    for record in model.attic_accesses:
        shape = Polygon([to_in(p) for p in record.ring])
        if record.storey == storey and c.holds((shape.centroid.x, shape.centroid.y)):
            _beside(c, shape, ("ATTIC HATCH", "ABOVE"))


def emit_open_wells(c: Canvas, model: ResolvedModel, storey: str) -> None:
    """A stairwell hole no stair of this floor is drawn in says what it is."""
    stairs = [Polygon([to_in(p) for p in s.outline]).buffer(0) for s in model.stairs
              if storey in (s.storey, s.to_storey) and len(s.outline) >= 3]
    for _deck, opening in _deck_openings(model, storey):
        shape = Polygon([to_in(p.xy_m) for p in opening.outline]).buffer(0)
        if (opening.purpose is FloorOpeningPurpose.STAIR
                and c.holds((shape.centroid.x, shape.centroid.y))
                and not any(s.intersection(shape).area > 0.2 * shape.area for s in stairs)):
            size = _stack_size(c, [("OPEN TO", NOTE), ("BELOW", NOTE)])
            found = c.best(size, _grid(c, shape, *size))
            if found is not None and found[1] < HARD:
                _stack(c, found[0], [("OPEN TO", NOTE), ("BELOW", NOTE)])


def emit_ladders(c: Canvas, model: ResolvedModel, storey: str) -> None:
    """A fixed ladder outdoors is the way out of an area below grade."""
    ladders = {t.tag for t in model.plan.library.furniture_types if t.ladder is not None}
    for item in model.canvas_objects:
        if item.storey == storey and item.type_ref in ladders and len(item.footprint) >= 3:
            shape = Polygon([to_in(p) for p in item.footprint])
            if c.holds((shape.centroid.x, shape.centroid.y)):
                _beside(c, shape, ("LADDER",) if item.room else ("ESCAPE", "LADDER"))


def emit_garage_below(c: Canvas, model: ResolvedModel, storey: str, hull: Polygon) -> None:
    """A garage's stem walls enclose no room on the storey under it: say what they are."""
    own = [Polygon([to_in(p) for p in r.clear_face]).buffer(0) for r in model.rooms
           if r.storey == storey and len(r.clear_face) >= 3]
    for room in model.rooms:
        if room.storey == storey or str(room.occupancy) != "garage" or len(room.clear_face) < 3:
            continue
        shape = Polygon([to_in(p) for p in room.clear_face]).buffer(0)
        at = shape.centroid
        if hull.contains(at) and not any(r.contains(at) for r in own):
            where = view_index(model).cite(view_at(model, at.y * M_PER_IN))
            _stack(c, (at.x, at.y), [("GARAGE FOUNDATION", NAME),
                                     *([(f"SEE {where}", NOTE)] if where else [])])


def _beside(c: Canvas, shape: Polygon, lines: tuple[str, ...]) -> None:
    size = _stack_size(c, [(t, NOTE) for t in lines])
    x0, y0, x1, y1 = shape.bounds
    mx, my, gap = (x0 + x1) / 2, (y0 + y1) / 2, 0.05 * c.per
    spots = [((x0 - gap - size[0] / 2, my), 0.0), ((x1 + gap + size[0] / 2, my), 0.1),
             ((mx, y0 - gap - size[1] / 2), 0.2), ((mx, y1 + gap + size[1] / 2), 0.3)]
    found = c.best(size, spots)
    if found is None or found[1] >= HARD:
        _LOG.warning("no clear paper for %s", " ".join(lines))
    else:
        _stack(c, found[0], [(t, NOTE) for t in lines])


def emit_alarms(c: Canvas, model: ResolvedModel, storey: str) -> set[str]:
    """Each head as its letter in a circle, where it mounts; returns the kinds drawn."""
    drawn = set()
    for alarm, at in _placed_alarms(model, storey, c.scale):
        x, y = to_in(at)
        if not c.holds((x, y)):
            continue
        drawn.add(alarm.kind.value)
        size = 2.1 * _ALARM_R_IN * c.per  # heads side by side on the ceiling print side by side
        spots = [((x + i * size, y + j * size), abs(i) + abs(j) + 0.0)
                 for i in (0, 1, -1) for j in (0, 1, -1)]
        found = c.best((size, size), spots)
        alarm_glyph(c, found[0] if found else (x, y), ALARMS[alarm.kind.value][0])
    return drawn


def alarm_glyph(c: Canvas, at, letter: str) -> None:
    ring = [(p.x, p.y) for p in (Point(at).buffer(_ALARM_R_IN * c.per, quad_segs=8)
                                 .exterior.interpolate(i / 32, normalized=True)
                                 for i in range(32))]
    c.mask(Polygon(ring).bounds)
    c.line(ring, SYMBOL, LIGHT, closed=True, fixed=True)
    c.text(at, letter, NOTE, layer=SYMBOL, hard=False)


def emit_opening_marks(c: Canvas, model: ResolvedModel, storey: str, escapes: set[str],
                       poche: Polygon) -> list:
    """An outside opening's mark in the strip outside the wall, a room door's beside its leaf."""
    marks, walls = opening_type_marks(model), {w.tag: w for w in cut_walls(model, storey)}
    shown, middle = [], poche.envelope.centroid
    for opening in sorted(model.openings, key=lambda o: o.width_m):
        wall = walls.get(opening.host_wall)
        at = opening_center(wall, opening) if wall is not None else None
        if at is None or not cuts_through(opening) or opening.tag not in marks:
            continue
        x, y = to_in(at)
        if not c.holds((x, y)):
            continue
        shown.append(opening)
        _o, (tx, ty), (nx, ny), _run = wall_frame(wall)
        across = [(px - x) * nx + (py - y) * ny for part in polygons(wall_shape(wall))
                  for px, py in part.exterior.coords]
        out = _outside(model, storey, wall, (x, y), (nx, ny), across)
        if not out and any(layer.function == "cladding" for layer in wall.layers):
            # Open to below on its room side: outside is away from the building's middle.
            out = 1 if (x - middle.x) * nx + (y - middle.y) * ny > 0 else -1
        text = marks[opening.tag]
        w, h = max(c.size(text, TAG)[0] + 0.12 * c.per, 0.28 * c.per), PILL_H_IN * c.per
        half = abs(nx) * w / 2 + abs(ny) * h / 2
        reach = opening.width_m / M_PER_IN / 2 + 0.3 * c.per
        spots = []
        for side in (out,) if out else (1, -1):
            face = max(across) if side > 0 else -min(across)
            for step in range(0, 9 if not out else 2):
                off = face + (_OFF_IN + 0.09 * step) * c.per + half
                for slide in range(-6, 7):
                    s = slide / 6.0 * reach
                    own = 1.1 * step + 1.2 * abs(s) / c.per
                    spots.append(((x + nx * off * side + tx * s, y + ny * off * side + ty * s),
                                  own))
        found = c.best((w, h), spots)
        assert found is not None
        _mark(c, found[0], (w, h), text, opening.is_door, (x, y), poche)
        if opening.tag in escapes:
            _escape(c, found[0], (w, h), (tx, ty), (nx * (out or 1), ny * (out or 1)))
    return shown


def emit_passage_widths(c: Canvas, model: ResolvedModel, storey: str) -> None:
    """An opening with no door in it has no schedule mark: its clear width, beside it."""
    marks, walls = opening_type_marks(model), {w.tag: w for w in cut_walls(model, storey)}
    for opening in model.openings:
        wall = walls.get(opening.host_wall)
        if wall is None or opening.tag in marks or not cuts_through(opening):
            continue
        hole = opening_box(wall, wall_shape(wall), opening)
        if hole is not None and c.holds(hole.centroid.coords[0]):
            _beside(c, hole, (f"{feet_inches_8th(opening.width_m / M_PER_IN)} WIDE", "OPENING"))


def _mark(c: Canvas, at, size, text: str, door: bool, target, poche: Polygon) -> None:
    ring = pill(at, *size, door)
    c.mask(Polygon(ring).bounds)
    c.line(ring, SYMBOL, LIGHT, closed=True, fixed=True, anywhere=True)
    c.text(at, text, TAG, layer=SYMBOL, hard=False)
    lead = LineString([at, target]).difference(Polygon(ring))
    if not lead.is_empty and lead.difference(poche).length > _LEADER_FROM_IN * c.per * 1.6:
        c.line(list(lead.coords), SYMBOL, REFERENCE, soft=1.0)


def _escape(c: Canvas, at, size, along, out) -> None:
    w, h = c.size("ESCAPE", NOTE)
    w += 0.12 * c.per
    spots = [((at[0] + along[0] * s * ((size[0] + w) / 2) + out[0] * o * (size[1] + h) / 2,
               at[1] + along[1] * s * ((size[1] + h) / 2 if abs(along[1]) > 0.5 else 0)
               + out[1] * o * (size[1] + h) / 2), abs(o))
             for s, o in ((1, 0), (-1, 0), (0, 1))]
    found = c.best((w, h), spots)
    if found is not None:
        c.text(found[0], "ESCAPE", NOTE)


def _outside(model, storey, wall, at, normal, across) -> int:
    """+1 or -1 for the side of ``wall`` with no room on it, 0 between two rooms or none."""
    rooms = [Polygon([to_in(p) for p in r.clear_face]).buffer(0) for r in model.rooms
             if r.storey == storey and len(r.clear_face) >= 3]
    probe = [any(r.contains(Point(at[0] + normal[0] * d, at[1] + normal[1] * d)) for r in rooms)
             for d in (max(across) + 4.0, min(across) - 4.0)]
    if probe[0] == probe[1]:
        return 0
    return -1 if probe[0] else 1


def escape_openings(model: ResolvedModel) -> set[str]:
    """The windows the R310 check counts as a sleeping room's way out, that open, and the
    outside doors on a floor with a fixed ladder out."""
    from typehaus.checks.code.mn_residential.egress import egress_window_rooms

    fixed = {t.tag for t in model.plan.library.window_types
             if str(getattr(t.operation, "value", t.operation)).lower() == "fixed"}
    found = egress_window_rooms(SimpleNamespace(plan=model.plan, model=model))  # type: ignore[arg-type]
    ladders = {t.tag for t in model.plan.library.furniture_types if t.ladder is not None}
    sunken = {o.storey for o in model.canvas_objects if o.type_ref in ladders and not o.room}
    outside = {w.tag for w in model.walls if w.storey in sunken
               and any(layer.function == "cladding" for layer in w.layers)}
    return {o.tag for o in model.openings
            if (o.tag in found and o.type_ref not in fixed)
            or (o.is_door and o.host_wall in outside)}


#: Appliances whose symbol alone does not say what they are.
_APPLIANCES = {"refrigerator": "REF", "washer": "W", "dryer": "D",
               "washer-dryer-stacked": "W/D", "dishwasher": "DW"}


def emit_appliance_names(c: Canvas, model: ResolvedModel, storey: str) -> None:
    words = {t.tag: "FRZ" if "freezer" in t.name.lower() and "refrig" not in t.name.lower()
             else _APPLIANCES.get(t.plan_symbol or "") for t in model.plan.library.appliance_types}
    for item in model.canvas_objects:
        word = words.get(item.type_ref or "")
        if word is None or item.storey != storey or len(item.footprint) < 3:
            continue
        shape = Polygon([to_in(p) for p in item.footprint]).buffer(0)
        size = c.size(word, NOTE)
        found = c.best(size, _grid(c, shape, *size)) if c.holds(shape.centroid.coords[0]) else None
        if found is not None and found[1] < HARD:
            c.text(found[0], word, NOTE)


def emit_surface_names(c: Canvas, model: ResolvedModel, storey: str, decks: dict) -> None:
    named: list[tuple[str, Polygon]] = []
    for tag, shape in sorted(decks.items(), key=lambda kv: -kv[1].area):
        if not c.holds((shape.centroid.x, shape.centroid.y)):
            continue
        name = surface_name(model, tag, shape, storey)
        if any(name == other and shape.distance(near) < 2.0 for other, near in named):
            continue  # one stoop, poured in steps
        named.append((name, shape))
        if c.window is not None:
            shape = shape.intersection(box(*c.window))
        words = name.split()
        level = floor_level(model, tag) if name == "SUNKEN COURT" else ""
        tail = [level] if level else []
        for lines in ([name, *tail], [*words, *tail], words[-1:]):
            size = (max(c.size(t, NOTE)[0] for t in lines), c.size("X", NOTE)[1] * len(lines))
            found = c.best(size, _grid(c, shape, *size))
            if found is not None and found[1] < HARD:
                _stack(c, found[0], [(t, NOTE) for t in lines])
                break


def emit_room_names(c: Canvas, model: ResolvedModel, storey: str,
                    enlarged: dict[str, str], only: frozenset[str] | None = None) -> None:
    """Name, area, ceiling height and enlarged plan, clear of the furniture where there is room."""
    rooms = sorted((r for r in model.rooms if r.storey == storey and len(r.clear_face) >= 3
                    and (only is None or r.tag in only)),
                   key=lambda r: r.area_m2)
    inside = union_all([Polygon([to_in(p) for p in r.clear_face]).buffer(0) for r in rooms])
    for room in rooms:
        shape = Polygon([to_in(p) for p in room.clear_face]).buffer(0)
        shape = _largest(shape if c.window is None else shape.intersection(box(*c.window)))
        if shape is None or shape.area < 100.0:
            continue
        found = None
        for lost, lines in _room_lines(model, room, enlarged):
            size = _stack_size(c, lines)
            spot = c.best(size, _grid(c, shape, *size))
            if spot is not None and (found is None or spot[1] + lost < found[0]):
                found = (spot[1] + lost, spot[0], lines)
        full = next(iter(_room_lines(model, room, enlarged)))[1]
        if (found is None or found[0] >= _CROWDED) and leader(
                c, _clear_point(c, shape), full, limit=HARD / 2,
                within=inside):
            continue
        if found is None:  # wider than its room: centred, over its walls
            at = shape.representative_point()
            found = (0.0, (at.x, at.y), [(room_name(model, room.tag), NOTE)])
        _stack(c, found[1], found[2])


def _clear_point(c: Canvas, shape: Polygon) -> tuple[float, float]:
    """Where a leader lands in ``shape``: off its marks and fixtures."""
    size = (0.06 * c.per, 0.06 * c.per)
    found = c.best(size, _grid(c, shape, *size))
    at = shape.representative_point()
    return found[0] if found is not None else (at.x, at.y)


def _room_lines(model: ResolvedModel, room, enlarged: dict[str, str]):
    """``(cost of what it leaves out, lines)``, fullest first; every form keeps the name."""
    name = room_name(model, room.tag)
    area = f"{room.area_m2 * SF_PER_M2:.0f} SF"
    planes = _ceiling_planes(model, room, room_finished_floor_elevation(model, room))
    noted = [p for p in planes if p[1] >= MIN_NOTED_CEILING_SF] or planes[:1]
    heights = [p[0].replace(" FOLLOWS ROOF", " AT ROOF") for p in noted[:2]]
    if len(noted) > 1:
        heights = [f"{h}, {p[1]:.0f} SF" for h, p in zip(heights, noted, strict=False)]
    low = room.head_limited_area_m2
    if low is not None and (room.area_m2 - low) * SF_PER_M2 > LOW_HEAD_NOTE_SF:
        heights.append(f"{low * SF_PER_M2:.0f} SF OVER 5'-0\"")
    where = [f"SEE {enlarged[room.tag]}"] if room.tag in enlarged else []
    words = name.split()
    middle = len(words) // 2 or 1
    broken = [" ".join(words[:middle]), " ".join(words[middle:])] if len(words) > 1 else None
    short = _short_label(model, room.tag)
    names = [[name], *([broken] if broken else []), *([[short]] if short else [])]
    split = [part for h in heights for part in h.split(" ", 1)]
    rest = [(0.0, [area, *heights, *where]), (0.5, [" ".join([area, *heights]), *where]),
            (4.0, [area, *split, *where]), (5.0, [*heights, *where]), (6.0, [*split, *where]),
            (9.0, [*heights]), (12.0, [area]), (15.0, [])]
    for lost, tail in rest:
        for rank, head in enumerate(names):
            yield lost + 0.8 * rank, [*((t, NAME) for t in head), *((t, NOTE) for t in tail)]
    for lost, tail in ((10.0, [area, *split]), (11.0, split)):
        yield lost, [(t, NOTE) for t in ((broken or [name]) + tail)]
    yield 18.0, [(t, NOTE) for t in (broken or [name])]


def _stack_size(c: Canvas, lines) -> tuple[float, float]:
    sizes = [c.size(t, s) for t, s in lines]
    return max(w for w, _h in sizes) + 0.06 * c.per, sum(h for _w, h in sizes)


def _stack(c: Canvas, at, lines) -> None:
    """Lines centred on ``at``, first at the top, one obstacle together."""
    y = at[1] + sum(c.size(t, s)[1] for t, s in lines) / 2.0
    for text, style in lines:
        h = c.size(text, style)[1]
        c.text((at[0], y - h / 2.0), text, style,
               layer="A-AREA-IDEN" if style is NAME else "A-ANNO-TEXT")
        y -= h


def _largest(shape) -> Polygon | None:
    return max(polygons(shape), key=lambda p: p.area, default=None)


def _grid(c: Canvas, shape: Polygon, w: float, h: float):
    """Centres that keep a ``w`` x ``h`` block inside ``shape``, dearer off its middle."""
    if shape.is_empty:
        return
    x0, y0, x1, y1 = shape.bounds
    if x1 - x0 < w or y1 - y0 < h:
        return
    middle = shape.representative_point() if not shape.contains(shape.centroid) \
        else shape.centroid
    nx, ny = (max(1, min(28, math.ceil((hi - lo - d) / (0.09 * c.per))))
              for lo, hi, d in ((x0, x1, w), (y0, y1, h)))
    inner = shape.buffer(0.02)
    for i in range(nx + 1):
        for j in range(ny + 1):
            at = (x0 + w / 2 + (x1 - x0 - w) * i / nx, y0 + h / 2 + (y1 - y0 - h) * j / ny)
            if inner.contains(box(at[0] - w / 2, at[1] - h / 2, at[0] + w / 2, at[1] + h / 2)):
                yield at, 0.2 * math.dist(at, (middle.x, middle.y)) / c.per
