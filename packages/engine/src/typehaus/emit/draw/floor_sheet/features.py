"""What stands on the floor: decks, guards, posts, stairs, fixtures, casework, furniture."""

from __future__ import annotations

import math

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring

from typehaus.emit.draw._shared import room_faces, to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, TAG, Canvas
from typehaus.emit.draw.floor_sheet.drain_glyph import at_drain
from typehaus.emit.draw.floor_sheet.walls import DOOR, cut_walls, floor_z, wall_shape
from typehaus.emit.draw.floorplan import railing_outlines, surface_outlines
from typehaus.emit.draw.lineweights import LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.plan_setout import drains
from typehaus.emit.draw.plan_window_wells import wells_on
from typehaus.emit.draw.scene import SceneBuilder
from typehaus.emit.draw.stair_symbol import PLAN_CUT_HEIGHT_M, emit_stairs
from typehaus.emit.draw.stair_travel import split_travel
from typehaus.model.canvas import canvas_object_types
from typehaus.model.placeable_symbols import place_local
from typehaus.model.placeable_symbols._shower_door import DOOR_ROLE
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all

FIXTURE, CASEWORK = "A-FIXT-PLAN", "A-CASE-PLAN"
FURNITURE, OVERHEAD = "A-FURN-PLAN", "A-OVHD-PLAN"
STAIR = "A-STAIR-PLAN"
_MIN_DEPTH_IN = 6.0        #: a shade, a towel bar or a mirror is not floor plan information
_MIN_PANEL_IN = 2.5        #: a floor-standing screen is, from this thickness
_MIN_OVERHEAD_IN = 10.0
_YARD_IN = 144.0           #: paving is drawn this far off the walls


def emit_decks(c: Canvas, model: ResolvedModel, storey: str) -> dict[str, Polygon]:
    """Outdoor floors, pads and landings; returns each drawn outline by tag."""
    stairs = [Polygon([to_in(p) for p in s.outline]).buffer(1.0) for s in model.stairs
              if storey in (s.storey, s.to_storey) and len(s.outline) >= 3]
    rooms = union_all([face.buffer(0) for _room, face in room_faces(model, storey)])
    walls = [b for w in cut_walls(model, storey) for b in (wall_shape(w).bounds,)]
    near = box(min(b[0] for b in walls) - _YARD_IN, min(b[1] for b in walls) - _YARD_IN,
               max(b[2] for b in walls) + _YARD_IN, max(b[3] for b in walls) + _YARD_IN) \
        if walls else None
    drawn: dict[str, Polygon] = {}
    for outline, _uid, tag in surface_outlines(model, storey):
        points = [to_in(p) for p in outline]
        shape = Polygon(points).buffer(0)
        # A tread cast as a slab is drawn by its stair; a room's own floor by its walls.
        if any(s.covers(shape) for s in stairs) or (
                rooms is not None and rooms.intersection(shape).area > 0.5 * shape.area):
            continue
        if any(other.buffer(0.5).covers(shape) for other in drawn.values()):
            continue
        ring = LineString([*points, points[0]])
        if near is not None:  # a drive runs on to the site plan: left open where it leaves
            shape, ring = shape.intersection(near), ring.intersection(near)
        if shape.is_empty:
            continue
        drawn[tag] = shape
        for part in getattr(ring, "geoms", (ring,)):
            if isinstance(part, LineString):
                c.line(list(part.coords), "A-FLOR-PLAN", LIGHT, soft=1.5)
    return drawn


def emit_guards(c: Canvas, model: ResolvedModel, storey: str) -> None:
    for solid in railing_outlines(model, storey):
        c.line([to_in(p) for p in solid.outline], STAIR, REFERENCE, closed=True, soft=1.5)


def emit_columns(c: Canvas, model: ResolvedModel, storey: str) -> None:
    """Columns the cut passes through, solid; one under a wall's poché adds nothing."""
    at = floor_z(model, storey) + PLAN_CUT_HEIGHT_M
    for solid in model.solids:
        if (solid.category == "column" and solid.storey == storey and len(solid.outline) >= 3
                and solid.z0_m < at < solid.z1_m):
            shape = Polygon([to_in(p) for p in solid.outline]).buffer(0)
            c.fill(shape, "#555555")
            c.line(list(shape.exterior.coords), "A-WALL", PROFILE, fixed=True)
            if c.holds((shape.centroid.x, shape.centroid.y)):
                c.keep_clear(shape, HARD)


def emit_placeables(c: Canvas, model: ResolvedModel, storey: str,
                    decks: dict[str, Polygon], rooms: frozenset[str] | None = None) -> None:
    """Fixtures and fixed casework in black, loose furniture screened, wall units dashed."""
    cut = floor_z(model, storey) + PLAN_CUT_HEIGHT_M
    symbols = memo(model, "plan symbols", lambda: {
        item["tag"]: item.get("plan_strokes", ())
        for item in canvas_object_types(model.plan, parts_for=())})
    fixed_types = {t.tag for t in model.plan.library.furniture_types if built_in(t)}
    storage = {t.tag for t in model.plan.library.furniture_types if t.storage}
    ground = [*decks.values()]
    items = [o for o in model.canvas_objects
             if o.storey == storey and len(o.footprint) >= 3
             and o.domain in ("furniture", "plumbing", "appliance")
             and (rooms is None or o.room in rooms)]
    shapes = {id(o): Polygon([to_in(p) for p in o.footprint]).buffer(0) for o in items}
    in_floor = {d.item.tag: d.at for d in drains(model, {o.room for o in items if o.room})
                if d.in_floor and d.at is not None and not d.water_closet}
    seen: set[tuple] = set()
    for item in items:
        shape = shapes[id(item)]
        low = item.body_z0_m if item.body_z0_m is not None else item.z_m
        high = item.body_z1_m if item.body_z1_m is not None else low
        key = (tuple(round(v, 1) for v in shape.bounds), low >= cut)
        if key in seen or _hidden(item, shape, low, high, items, shapes, cut):
            continue
        if item.room is None and not any(g.intersects(shape) for g in ground):
            continue  # loose in the yard: the site plan's
        seen.add(key)
        layer, weight, soft = FURNITURE, REFERENCE, 3.0
        if low >= cut:
            layer, soft = OVERHEAD, 0.4
        elif item.domain != "furniture":
            layer, weight, soft = FIXTURE, LIGHT, 4.0
        elif item.type_ref in fixed_types or (item.attachment_wall and item.type_ref in storage):
            layer, weight, soft = CASEWORK, LIGHT, 1.5
        over = low >= cut
        c.line(list(shape.exterior.coords), layer, weight, soft=soft,
               linetype="DASHED" if over else "CONTINUOUS")
        strokes = () if over else symbols.get(item.type_ref or "", ())
        if strokes and item.tag in in_floor:
            strokes = at_drain(strokes, _local(in_floor[item.tag], item))
        for stroke in strokes:
            placed = [to_in(p) for p in place_local(stroke["points"], item.position,
                                                    item.rotation_degrees)]
            if role := stroke.get("role"):  # inked as ``walls._emit_door`` inks a room door
                leaf = role == DOOR_ROLE
                c.line(placed, DOOR, PROFILE if leaf else LIGHT, closed=stroke["closed"],
                       soft=3.0 if leaf else 2.0)
                continue
            c.line(placed, layer, REFERENCE, closed=stroke["closed"], soft=soft * 0.6)


def _local(at: tuple[float, float], item) -> tuple[float, float]:
    """``at`` in the item's own frame: :func:`place_local` undone."""
    turn = math.radians(-(item.rotation_degrees or 0.0))
    x, y = at[0] - item.position[0], at[1] - item.position[1]
    return x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)


def built_in(kind) -> bool:
    """Fixed casework, off the type's own facts: a toe kick, a built-in's boards, a counter or a
    fixed ladder."""
    return bool(kind.toe_kick_depth or kind.built_in_bookcase or kind.built_in_bench
                or kind.work_surface or kind.ladder)


def _hidden(item, shape, low, high, items, shapes, cut) -> bool:
    """Too thin to be plan information, or standing in or on something already drawn."""
    ring = shape.minimum_rotated_rectangle
    if ring.is_empty or not isinstance(ring, Polygon):
        return True
    corners = list(ring.exterior.coords)
    thin = min(math.dist(corners[0], corners[1]), math.dist(corners[1], corners[2]))
    if low >= cut:
        return thin < _MIN_OVERHEAD_IN
    if item.domain != "plumbing" and thin < _MIN_DEPTH_IN and not (
            thin >= _MIN_PANEL_IN and high > cut + 24 * M_PER_IN):
        return True
    if item.domain == "plumbing" and thin < _MIN_DEPTH_IN - 1.0:
        return False
    for other in items:
        if other is item or other.body_z1_m is None or other.body_z0_m is None:
            continue
        host = shapes[id(other)]
        if host.area <= shape.area * 1.05 or other.body_z0_m >= cut:
            continue
        if shape.intersection(host).area > 0.9 * shape.area and (
                (high <= other.body_z1_m and low >= other.body_z0_m)
                or (item.domain != "plumbing" and low >= other.body_z1_m - 2 * M_PER_IN)):
            return True
    return False


def emit_stair_plan(c: Canvas, model: ResolvedModel, storey: str, rings,
                    spare: bool = False) -> None:
    """The stair symbol, its travel line re-lettered: one arrow a flight, the way it says.
    ``spare``: UP or DN alone, where there is clear paper."""
    b = SceneBuilder(name="stairs")
    emit_stairs(b, model, storey, rings)
    going = {s.uid: s for s in model.stairs}
    # A sunken court's stair may be filed on the storey it climbs to; its foot is on this plan.
    court = {s.uid: s.storey for s in model.stairs if s.storey != storey
             and any(w.cast is not None and w.cast.steps_ref == s.tag
                     for w in wells_on(model, storey))}
    far = SceneBuilder(name="court stairs")
    for other in sorted(set(court.values())):
        emit_stairs(far, model, other, rings)
    nodes = [n for n in b.build().nodes if n.uid not in court]
    nodes += [n for n in far.build().nodes if n.uid in court]
    linework, travels = split_travel(nodes)
    for node in linework:
        c.line(node.points, STAIR, node.lineweight, closed=node.closed, soft=1.0)
    runs = [(going[node.uid], list(node.points)) for node in travels]
    ways = [(stair, path if stair.storey == storey or stair.uid in court else path[::-1])
            for stair, path in runs]
    for index, (stair, path) in enumerate(ways):
        up = stair.storey == storey or stair.uid in court
        meets = any(math.dist(path[-1], other[-1]) < 0.4 * c.per
                    for i, (_s, other) in enumerate(ways) if i != index)
        way = "UP" if up else "DN"
        _emit_run(c, _shortened(path, 0.16 * c.per) if meets else path,
                  way if spare else f"{way} {stair.riser_count} R", spare)


def _shortened(path, by: float):
    """Two flights meet at the break line: each arrowhead stops short of it."""
    line = LineString(path)
    return list(substring(line, 0.0, max(line.length - by, line.length / 2)).coords)


def _emit_run(c: Canvas, path, label: str, spare: bool = False) -> None:
    """The line from its lettering to its arrowhead."""
    line = LineString(path)
    w, h = c.size(label, TAG)
    c.line(path, STAIR, PROFILE, soft=0.0)
    (hx, hy), (tx, ty) = path[-1], path[-2]
    run = math.hypot(hx - tx, hy - ty) or 1.0
    ux, uy, size = (hx - tx) / run, (hy - ty) / run, 0.11 * c.per
    back = (hx - ux * size, hy - uy * size)
    px, py = -uy * size * 0.35, ux * size * 0.35
    c.fill(Polygon([(hx, hy), (back[0] + px, back[1] + py), (back[0] - px, back[1] - py)]),
           "#111111")
    spots = []
    steps = max(4, int(line.length / (0.08 * c.per)))
    for i in range(steps + 1):
        at = line.interpolate(line.length * i / steps)
        spots.append(((at.x, at.y), 0.4 * i * line.length / steps / c.per))
        for side in (-1, 1):
            spots.append(((at.x + side * (w / 2 + 0.05 * c.per), at.y),
                          0.6 + 0.4 * i * line.length / steps / c.per))
    found = c.best((w, h), [s for s in spots if c.holds(s[0])])
    if found is not None and not (spare and found[1] >= HARD):
        c.text(found[0], label, TAG, layer="A-STAIR")
    c.keep_clear(line, 6.0)
    c.keep_clear(Point(hx, hy).buffer(size), HARD)


def standing_on(model: ResolvedModel, shape: Polygon, storey: str) -> list:
    """The equipment over ``shape`` (model inches)."""
    return [o for o in model.canvas_objects if o.domain == "mechanical" and o.storey == storey
            and shape.buffer(1.0).contains(Point(to_in(o.position)))]
