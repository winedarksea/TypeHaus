"""The A-4xx enlarged plan: a room group cut out at its own walls, set out, and keyed.

The plan is the floor sheet's own ink (``floor_sheet``) at a larger scale; every fixture and
accessory takes a number, and the table under or beside the plan gives its size, its height, its
rough-in and the blocking behind it, all read off the resolved model.
"""

from __future__ import annotations

import math
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.floor_sheet import features, labels
from typehaus.emit.draw.floor_sheet.canvas import HARD, NAME, NOTE, TAG, Canvas
from typehaus.emit.draw.floor_sheet.outdoor import size_inside
from typehaus.emit.draw.floor_sheet.room_names import emit_room_names
from typehaus.emit.draw.floor_sheet.walls import (
    _emit_door,
    cut_walls,
    cuts_through,
    emit_walls,
    opening_box,
    wall_shape,
)
from typehaus.emit.draw.lineweights import LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.plan_enlarged_items import Item, group_items
from typehaus.emit.draw.plan_setout import setout_nodes
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.sheet_frame import view_scale
from typehaus.emit.draw.sheet_geometry import keep_out, viewport_box
from typehaus.emit.draw.sheet_style import wrap_text
from typehaus.model.placeable_symbols import place_local
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all

_SCALES = ((1.0, "1\" = 1'-0\""), (0.75, "3/4\" = 1'-0\""), (0.5, "1/2\" = 1'-0\""))
_WALL_IN = 16.0          #: a wall beside a room is drawn whole up to this thick
_RING_IN = 0.115
_NICK_IN = 12.0
_LANE_IN = 0.40
DIMS, SYMBOL, CLEAR = "A-ANNO-DIMS", "A-ANNO-SYMB", "A-ANNO-CLEAR"
_HEADS = (("NO.", 0.45), ("ITEM", 3.3), ("SIZE", 2.0), ("ABOVE FLOOR", 1.6),
          ("ROUGH-IN", 2.5), ("BLOCKING", 2.3))


#: Room group -> its table and notes, where a sheet lays them out itself.
_APART: ContextVar[dict[tuple[str, ...], list[ScheduleBlock]] | None] = ContextVar(
    "_APART", default=None)


@contextmanager
def tables_apart() -> Iterator[dict[tuple[str, ...], list[ScheduleBlock]]]:
    """Plans built at a held scale leave their table off the drawing and in this dict."""
    apart: dict[tuple[str, ...], list[ScheduleBlock]] = {}
    token = _APART.set(apart)
    try:
        yield apart
    finally:
        _APART.reset(token)


@dataclass
class _Plan:
    canvas: Canvas
    region: Polygon
    items: list[Item]
    notes: list[str] = field(default_factory=list)


def enlarged_scene(model: ResolvedModel, group, paper: tuple[float, float]) -> Scene:
    held = view_scale()
    _x, _y, vw, vh = viewport_box(paper)
    stamp = keep_out(paper)
    widest = (vw - (stamp[2] - stamp[0] if stamp else 0.0) - 0.4) / 2.0  # two side by side
    drawn = None
    rung = held or _SCALES[0]
    for rung in (held,) if held is not None else _SCALES:
        drawn = _drawn(model, group, rung[0])
        x0, y0, x1, y1 = _bounds(drawn)
        if (x1 - x0) / drawn.per <= widest and (y1 - y0) / drawn.per <= vh - 1.0:
            break
    assert drawn is not None
    x0, y0, x1, y1 = _bounds(drawn)
    pad = 0.05 * drawn.per
    size = ((x1 - x0 + 2 * pad) / drawn.per, (y1 - y0 + 2 * pad) / drawn.per)
    frame = Frame(paper=paper, viewport=(0.0, 0.0, *size), scale=rung[0],
                  scale_label=rung[1],
                  center=((x0 + x1) / 2, (y0 + y1) / 2))
    return Scene(name=f"enlarged-{group.level}", nodes=tuple(drawn.finished()), frame=frame)


def _bounds(c: Canvas):
    found = c.bounds()
    assert found is not None
    return found


def _drawn(house: ResolvedModel, group, scale: float) -> Canvas:
    model, rooms = model_at_level(house, group.level), frozenset(group.rooms)
    faces = {r.tag: Polygon([to_in(p) for p in r.clear_face]).buffer(0) for r in model.rooms
             if r.tag in rooms and len(r.clear_face) >= 3}
    walls = [w for w in cut_walls(model, group.level)
             if any(wall_shape(w).distance(f) < 1.0 for f in faces.values())]
    shapes = [wall_shape(w).intersection(f.buffer(_WALL_IN, join_style=2))
              for w in walls for f in faces.values() if wall_shape(w).distance(f) < 1.0]
    region = union_all([*faces.values(), *shapes]).buffer(0.3, join_style=2)
    c = Canvas(scale, region.bounds, region)
    c.name = f"enlarged {group.level} plan"
    poche = emit_walls(c, model, group.level)
    _doors_past(c, model, group.level, walls, region)
    items = group_items(model, group.level, faces)
    _clear_zones(c, model, rooms)
    features.emit_columns(c, model, group.level)
    features.emit_placeables(c, model, group.level, {}, rooms=rooms)
    _items(c, items)
    labels.emit_opening_marks(c, model, group.level, set(), poche)
    emit_room_names(c, model, group.level, {}, only=rooms)
    _setouts(c, model, group.rooms)
    for face in faces.values():
        _room_size(c, face)
    _numbers(c, items)
    apart = _APART.get()
    if apart is not None and view_scale() is not None:
        apart[tuple(group.rooms)] = _blocks(model, items, group.rooms)
    else:
        _table(c, model, items, rooms)
    return c


def _doors_past(c: Canvas, model, storey: str, walls, region) -> None:
    """The leaf of a door that swings out of the group, drawn whole."""
    held = c.clip
    for wall in walls:
        for opening in model.openings:
            if opening.host_wall != wall.tag or not opening.is_door or not cuts_through(opening):
                continue
            hole = opening_box(wall, wall_shape(wall), opening)
            if hole is None or not region.intersects(hole.centroid):
                continue
            reach = opening.width_m / M_PER_IN + 3.0
            c.clip = hole.buffer(reach, join_style=2).difference(region)
            _emit_door(c, model, wall, opening)
    c.clip = held


def _clear_zones(c: Canvas, model, rooms) -> None:
    """The floor a code or a maker keeps clear, dashed."""
    faces = {r.tag: Polygon([to_in(p) for p in r.clear_face]).buffer(0) for r in model.rooms
             if r.tag in rooms}
    for obj, zone in _required_zones(model, rooms):
        ring = Polygon([to_in(p) for p in place_local(
            [p.xy_m for p in zone.footprint.points], obj.position, obj.rotation_degrees)])
        shape = ring.buffer(0).intersection(faces[obj.room])
        for part in getattr(shape, "geoms", (shape,)):
            if isinstance(part, Polygon) and not part.is_empty:
                c.line(list(part.exterior.coords), CLEAR, REFERENCE, linetype="DASHED", soft=0.5)


def _required_zones(model, rooms) -> list:
    library = model.plan.library
    types = {t.tag: t for t in (*library.fixture_types, *library.equipment_types)}
    return [(o, zone) for o in model.canvas_objects if o.room in rooms
            for zone in getattr(types.get(o.type_ref or ""), "clearances", ()) or ()
            if zone.policy.value == "required" and zone.footprint is not None]


def _items(c: Canvas, items: list[Item]) -> None:
    """What the floor plan leaves out as too thin: bars, mirrors, panels, equipment."""
    for item in items:
        for shape in item.shapes:
            if item.drawn:
                c.line(list(shape.exterior.coords), "A-FIXT-PLAN",
                       PROFILE if item.panel else LIGHT, soft=2.0)


def _setouts(c: Canvas, model, rooms) -> None:
    for node in setout_nodes(model, rooms):
        (ax, ay), (bx, by) = node.p0, node.p1
        across = abs(bx - ax) >= abs(by - ay)
        turn = 0.0 if across else 90.0
        w, h = c.size(node.text, TAG)
        w, h = (w, h) if across else (h, w)
        spots = [(((ax + bx) / 2 + slide, ay + off + side * 0.105 * c.per) if across
                  else (ax + off - side * 0.105 * c.per, (ay + by) / 2 + slide),
                  0.35 * abs(step) + (0.0 if side > 0 else 0.3) + 0.25 * abs(off), off)
                 for side in (1.0, -1.0) for step in range(-6, 7)
                 for slide in (step * 0.09 * c.per,)
                 for off in (0.0, *(s * v for v in (1.5, 3.0, 4.5, 6.0, 8.0) for s in (1, -1)))]
        best = None
        for at, own, off in spots:
            run = (min(ax, bx), ay + off - 0.2, max(ax, bx), ay + off + 0.2) if across else (
                ax + off - 0.2, min(ay, by), ax + off + 0.2, max(ay, by))
            cost = own + c.cost((at[0] - w / 2, at[1] - h / 2, at[0] + w / 2, at[1] + h / 2)) \
                + 0.5 * c.cost(run)
            if best is None or cost < best[0]:
                best = (cost, at, off)
        assert best is not None
        moved = best[2]
        if moved:  # witness lines back to the points it measures
            for x, y in ((ax, ay), (bx, by)):
                c.line([(x, y), (x, y + moved) if across else (x + moved, y)], DIMS, REFERENCE)
            (ax, ay), (bx, by) = ((ax, ay + moved), (bx, by + moved)) if across else (
                (ax + moved, ay), (bx + moved, by))
        c.line([(ax, ay), (bx, by)], DIMS, LIGHT, fixed=True, soft=25.0)
        k = 0.045 * c.per
        for x, y in ((ax, ay), (bx, by)):
            c.line([(x - k, y - k), (x + k, y + k)], DIMS, LIGHT * 1.4, fixed=True)
        c.text(best[1], node.text, TAG, rotation=turn, layer=DIMS)


def _room_size(c: Canvas, face: Polygon) -> None:
    # Whole walls only: where unlike walls meet, the face has a nick in its corner.
    ring = list(face.exterior.coords)
    edges = [(a, b) for a, b in zip(ring, ring[1:], strict=False) if math.dist(a, b) > _NICK_IN]
    xs = [a[0] for a, b in edges if abs(a[0] - b[0]) < 0.1]
    ys = [a[1] for a, b in edges if abs(a[1] - b[1]) < 0.1]
    if len(xs) < 2 or len(ys) < 2:
        return
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    if face.area < 0.85 * (x1 - x0) * (y1 - y0):
        return
    size_inside(c, True, (x0, x1), (y0, y1))
    size_inside(c, False, (y0, y1), (x0, x1))


def _numbers(c: Canvas, items: list[Item]) -> None:
    """Each item's number in a circle at it, a line back where it had to stand off."""
    size = 2.1 * _RING_IN * c.per
    for item in items:
        for shape in item.shapes:
            at = shape.representative_point()
            found = None
            for reach in (6, 16):
                spots = [((at.x + i * 0.13 * c.per, at.y + j * 0.13 * c.per),
                          0.9 * (i * i + j * j) ** 0.5)
                         for i in range(-reach, reach + 1) for j in range(-reach, reach + 1)]
                found = c.best((size, size), [s for s in spots if c.holds(s[0])])
                if found is not None and found[1] < HARD:
                    break
            if found is None:
                c.lose(f"item {item.number}", shape.bounds)
                continue
            ring = Point(found[0]).buffer(_RING_IN * c.per, quad_segs=8)
            lead = LineString([(at.x, at.y), found[0]]).difference(ring)
            if not lead.is_empty and not shape.intersects(Point(found[0])):
                c.line(list(lead.coords), SYMBOL, REFERENCE, fixed=True)
            c.mask(ring.bounds)
            c.line(list(ring.exterior.coords), SYMBOL, LIGHT, fixed=True)
            c.text(found[0], str(item.number), NOTE, layer=SYMBOL, hard=False)


def _blocks(model, items: list[Item], rooms) -> list[ScheduleBlock]:
    """What :func:`_table` letters, as blocks."""
    from typehaus.emit.draw.view_titles import rooms_named

    of = rooms_named(rooms, {r.tag: r.name for r in model.plan.elements_of_kind("Room")
                             if r.name})
    keep = [i for i in range(len(_HEADS)) if i == 0 or any(item.row[i - 1] for item in items)]
    rows = tuple(tuple((str(item.number), *item.row)[i] for i in keep) for item in items)
    table = ScheduleTable(f"Fixtures and accessories: {of}",
                          tuple(_HEADS[i][0].capitalize() for i in keep), rows)
    return [*([table] if items else []),
            NoteBlock("Enlarged plan notes", tuple(_notes(model, frozenset(rooms))))]


def _table(c: Canvas, model, items: list[Item], rooms) -> None:
    """Under the plan, or beside a tall one: the numbers, then what the marks mean."""
    p = c.per
    bounds = _bounds(c)
    drop = [i for i in range(1, len(_HEADS)) if not any(item.row[i - 1] for item in items)]
    heads = [head for i, head in enumerate(_HEADS) if i not in drop]
    wide = sum(w for _t, w in heads)
    beside = (bounds[3] - bounds[1]) / p > 13.0 and (bounds[2] - bounds[0]) / p < 9.0
    x0 = bounds[2] + 0.45 * p if beside else bounds[0]
    y = bounds[3] - 0.12 * p if beside else bounds[1] - 0.45 * p

    def rule(at: float, weight: float) -> None:
        c.line([(x0, at), (x0 + wide * p, at)], "A-ANNO-TABL", weight, fixed=True, anywhere=True)

    pitch = NOTE[2] * 1.3 / 72.0 * p
    if items:
        c.text((x0, y), "FIXTURES AND ACCESSORIES", NAME, align="left")
        y -= 0.27 * p
        x = x0
        for text, w in heads:
            c.text((x, y), text, NOTE, align="left")
            x += w * p
        y -= 0.10 * p
        rule(y, PROFILE)
    for item in items:
        cells = [t for i, t in enumerate((str(item.number), *item.row)) if i not in drop]
        lines = [wrap_text(text, w - 0.12, NOTE[0], NOTE[2]) if text else [""]
                 for text, (_h, w) in zip(cells, heads, strict=True)]
        y -= 0.13 * p
        x = x0
        for cell, (_h, w) in zip(lines, heads, strict=True):
            for row, text in enumerate(cell):
                if text:
                    c.text((x, y - row * pitch), text, NOTE, align="left")
            x += w * p
        y -= (max(len(cell) for cell in lines) - 1) * pitch + 0.10 * p
        rule(y, REFERENCE)
    y -= 0.25 * p
    for text in _notes(model, rooms):
        for line in wrap_text(text, max(wide, 6.0), NOTE[0], NOTE[2]):
            c.text((x0, y), line, NOTE, align="left")
            y -= pitch
        y -= 0.05 * p


def _notes(model, rooms) -> list[str]:
    zones = dict.fromkeys(
        f"{zone.purpose[:1].upper()}{zone.purpose[1:]}" + (
            f": {zone.source.replace('centreline', 'centerline')}"
            if any(ch.isdigit() for ch in zone.source or "") else "")
        for _o, zone in _required_zones(model, rooms))
    out = ["Dimensions run to finished wall faces, and from the center of each drain or basin. "
           "CLR is clear floor. Heights are above the finished floor; blocking heights "
           "are to its lower edge."]
    return out + [f"Dashed outline: {text}." for text in zones]


