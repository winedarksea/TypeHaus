"""The machines, panels and pits a floor holds, in outline and by name, and the pipes in its walls.

The mechanical, plumbing and electrical plans size and mark them; this plan says they stand here.
Ductwork, wall units over head height and what is outdoors are left to those sheets.
"""

from __future__ import annotations

import math

from shapely.geometry import Point, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, NOTE, Canvas
from typehaus.emit.draw.floor_sheet.features import FIXTURE
from typehaus.emit.draw.floor_sheet.labels import _grid
from typehaus.emit.draw.floor_sheet.outdoor import leader, risers
from typehaus.emit.draw.floor_sheet.wall_stations import framing
from typehaus.emit.draw.floor_sheet.walls import cut_walls, floor_z
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.plan_labels import room_name
from typehaus.emit.draw.stair_symbol import PLAN_CUT_HEIGHT_M
from typehaus.model.enums import DeviceKind, EquipmentKind
from typehaus.resolve.model import ResolvedModel

_NAMES = {
    EquipmentKind.FURNACE: "FURNACE", EquipmentKind.AIR_HANDLER: "AIR HANDLER",
    EquipmentKind.DUCTED_AIR_HANDLER: "AIR HANDLER", EquipmentKind.WATER_HEATER: "WATER HEATER",
    EquipmentKind.ERV: "ERV", EquipmentKind.BATTERY: "BATTERY",
    EquipmentKind.INVERTER: "INVERTER", EquipmentKind.SAUNA_HEATER: "HEATER",
    DeviceKind.PANEL: "PANEL",
}
_PIPES = ("drain", "vent")
_DOT_IN = 0.045
BODY = 3.0      #: what a machine's outline costs lettering over it


def emit_equipment(c: Canvas, model: ResolvedModel, storey: str) -> list[tuple[str, Polygon]]:
    """Outlines; returns each with its name for :func:`name_equipment`."""
    cut, drawn = floor_z(model, storey) + PLAN_CUT_HEIGHT_M, []
    found = []
    for item in model.canvas_objects:
        name = _NAMES.get(getattr(model.plan.by_tag(item.tag), "kind", None))
        if name and item.storey == storey and item.room and len(item.footprint) >= 3:
            found.append((name, Polygon([to_in(p) for p in item.footprint]).buffer(0),
                          item.body_z0_m if item.body_z0_m is not None else item.z_m))
    found += [("SUMP", Polygon([to_in(p) for p in s.outline]).buffer(0), s.z0_m)
              for s in model.solids if s.category == "sump" and s.storey == storey
              and len(s.outline) >= 3]
    for name, shape, low in sorted(found, key=lambda f: f[2]):
        if not c.holds(shape.centroid.coords[0]) or any(
                shape.intersection(other).area > 0.5 * min(shape.area, other.area)
                for _name, other in drawn):
            continue   # set on another machine
        c.line(list(shape.exterior.coords), FIXTURE, LIGHT, soft=4.0,
               linetype="DASHED" if low >= cut else "CONTINUOUS")
        c.keep_clear(shape, BODY)   # another thing's mark inside reads as this one's
        drawn.append((name, shape))
    return drawn


def name_equipment(c: Canvas, drawn: list[tuple[str, Polygon]], model: ResolvedModel,
                   storey: str) -> None:
    """Inside the outline where the words fit; panels side by side are named once, and what a
    room is named for not at all."""
    rooms = [(room_name(model, r.tag).split(), Polygon([to_in(p) for p in r.clear_face]).buffer(0))
             for r in model.rooms if r.storey == storey and len(r.clear_face) >= 3]
    named: list[tuple[str, Polygon]] = []
    for name, shape in drawn:
        own = next((found for found in rooms if found[1].contains(shape.centroid)), ([], None))
        if name in own[0]:
            continue
        if any(name == other and shape.distance(near) < 0.3 * c.per for other, near in named):
            continue
        named.append((name, shape))
        words = name.split()
        for lines in ([name], words):
            sizes = [c.size(t, NOTE) for t in lines]
            size = max(w for w, _h in sizes), sum(h for _w, h in sizes)
            spot = c.best(size, _grid(c, shape, *size))
            if spot is not None and spot[1] < HARD:
                y = spot[0][1] + size[1] / 2.0
                for text, (_w, h) in zip(lines, sizes, strict=True):
                    c.text((spot[0][0], y - h / 2.0), text, NOTE)
                    y -= h
                break
        else:
            leader(c, _clear_point(c, shape), [(name, NOTE)], room=own[1])


def _clear_point(c: Canvas, shape: Polygon) -> tuple[float, float]:
    """Where in ``shape`` a leader lands: no mark stands there."""
    dot = 0.06 * c.per
    found = c.best((dot, dot), _grid(c, shape, dot, dot))
    return found[0] if found is not None and found[1] < HARD \
        else shape.representative_point().coords[0]


def wall_pipes(model: ResolvedModel, storey: str) -> list[tuple[float, float]]:
    """Where each drain or vent stands in a cut wall's studs, model inches."""
    at_z = floor_z(model, storey) + PLAN_CUT_HEIGHT_M
    studs = [shape for wall in cut_walls(model, storey) for shape in framing(wall)]
    found: list[tuple[float, float]] = []
    for system in _PIPES:
        for at in map(to_in, risers(model, system, at_z)):
            if any(shape.contains(Point(at)) for shape in studs) \
                    and all(math.dist(at, other) > 1.0 for other in found):
                found.append(at)
    return found


def emit_wall_pipes(c: Canvas, model: ResolvedModel, storey: str) -> bool:
    """A ring for each; whether there is one."""
    held = [at for at in wall_pipes(model, storey) if c.holds(at)]
    for at in held:
        pipe_ring(c, at)
    return bool(held)


def pipe_ring(c: Canvas, at: tuple[float, float]) -> None:
    ring = Point(at).buffer(min(_DOT_IN * c.per, 1.75), quad_segs=6)
    c.fill(ring, "#ffffff")
    c.line(list(ring.exterior.coords), "A-FLOR-PLAN", LIGHT * 1.4, fixed=True)
