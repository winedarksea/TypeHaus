"""Where each hood and vent terminal stands on the outside wall: along it, and up it."""

from __future__ import annotations

import math

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.walls import cut_walls, wall_shape
from typehaus.emit.draw.opening_level import COMPASS_WORDS
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.trade_sheet import marks
from typehaus.emit.draw.view_titles import storey_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.compass import facade_name
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all

_JOG_IN = 3.0       #: a face stepping less than this is one face
_OFF_IN = 24.0      #: farther from every outside face than this is not on the wall


def wall_openings_table(model: ResolvedModel, storey: str, machines) -> ScheduleTable | None:
    """``machines`` that hang on an outside face of ``storey``'s walls; ``None`` for none."""
    placed = {obj.uid: obj for obj in model.canvas_objects}
    shape = union_all([wall_shape(w) for w in cut_walls(model, storey)])
    rings = [Polygon(part.exterior).simplify(_JOG_IN) for part in getattr(
        shape, "geoms", (shape,)) if isinstance(part, Polygon) and not part.is_empty]
    floor = next(s.elevation.meters for s in model.plan.storeys if s.tag == storey)
    mark, rows = marks.equipment_marks(model), []
    for machine in machines:
        obj = placed.get(machine.uid)
        if obj is None or not obj.attachment_wall:
            continue
        at = Point(to_in(obj.position))
        if any(ring.contains(at) and ring.exterior.distance(at) > _JOG_IN for ring in rings):
            continue        # on an inside wall
        along = _along(rings, at, model.plan.project.site)
        if along is None:
            continue
        low, high = obj.body_z0_m, obj.body_z1_m
        middle = obj.z_m if low is None or high is None else (low + high) / 2.0
        rows.append((mark[machine.tag], marks.equipment_name(model, machine), along,
                     feet_inches(middle - floor)))
    if not rows:
        return None
    return ScheduleTable(
        "HOODS AND VENTS ON OUTSIDE WALLS",
        ("Mark", "Equipment", "Along the wall, to center", "Center above floor"),
        tuple(sorted(rows, key=lambda row: marks.mark_key(row[0]))),
        notes=("Along the wall: from the nearer outside corner of the finished wall. Height is "
               f"from the {storey_name(storey).lower()} level, top of the floor framing.",))


def _along(rings: list[Polygon], at: Point, site) -> str | None:
    """``9'-2" from its west end, north wall``: off the outside face ``at`` is nearest."""
    sides = [(LineString(pair).distance(at), pair) for ring in rings
             for pair in zip(ring.exterior.coords, list(ring.exterior.coords)[1:], strict=False)]
    if not sides:
        return None
    off, (a, b) = min(sides)
    if off > _OFF_IN:
        return None
    line = LineString((a, b))
    from_a = line.project(at)
    near, far, distance = (a, b, from_a) if from_a <= line.length / 2.0 else (
        b, a, line.length - from_a)
    held = feet_inches(distance * M_PER_IN).replace(" ", "\u00a0")
    return (f"{held} from its {_way(far, near, site)} end, "
            f"{_face(rings, line, site)} wall")


def _way(start, end, site) -> str:
    return COMPASS_WORDS[facade_name((end[0] - start[0], end[1] - start[1]), site)]


def _face(rings: list[Polygon], line: LineString, site) -> str:
    """The way ``line`` faces: out of the building it bounds."""
    (ax, ay), (bx, by) = line.coords
    long = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / long, (ax - bx) / long
    middle = line.interpolate(0.5, normalized=True)
    if any(ring.contains(Point(middle.x + nx, middle.y + ny)) for ring in rings):
        nx, ny = -nx, -ny
    return _way((0.0, 0.0), (nx, ny), site)
