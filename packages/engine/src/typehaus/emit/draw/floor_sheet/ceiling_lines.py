"""Where a sloped ceiling is 5 and 7 feet over the floor: dashed lines across the room."""

from __future__ import annotations

import math

from shapely.geometry import LineString, Polygon
from shapely.ops import linemerge

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import HARD, NOTE, Canvas
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.quantities import M_PER_IN
from typehaus.resolve.coatings import layer_depth_m
from typehaus.resolve.model import ResolvedModel, ResolvedRoom
from typehaus.resolve.roof_geometry import roof_slope_factor, room_countable_polygon
from typehaus.resolve.room_floor import room_finished_floor_elevation
from typehaus.resolve.sloped_ceiling import sloped_plane

LAYER = "A-OVHD-PLAN"
HEADS_IN = (60.0, 84.0)     #: IRC R304.3 stops counting floor area at one, R305.1 height at both
_LEAST_IN = 12.0


def headroom_area(model: ResolvedModel, room: ResolvedRoom, head_in: float):
    """The floor of ``room`` with ``head_in`` from finished floor to finished ceiling, metres;
    ``None`` where no ceiling of it slopes."""
    slopes = [plane for ceiling in model.ceilings
              if ceiling.room_ref == room.tag and ceiling.z0_m is None
              and (plane := sloped_plane(model, model.plan, ceiling)) is not None]
    if not slopes:
        return None
    lining = max(sum(layer_depth_m(model.plan.library, layer) for layer in ceiling.layers)
                 for ceiling in model.ceilings if ceiling.room_ref == room.tag)
    level = room_finished_floor_elevation(model, room)
    return room_countable_polygon(
        model, room.clear_face, level,
        head_in * M_PER_IN + lining * max(roof_slope_factor(plane.roof) for plane in slopes))


def emit_ceiling_lines(c: Canvas, model: ResolvedModel, storey: str) -> list[tuple]:
    """Draws them; returns ``(line, words)`` for :func:`letter_ceiling_lines`."""
    out = []
    for room in model.rooms:
        if room.storey != storey or len(room.clear_face) < 3:
            continue
        inside = Polygon([to_in(p) for p in room.clear_face]).buffer(0).buffer(-1.0)
        for head in HEADS_IN:
            area = headroom_area(model, room, head)
            if area is None or area.is_empty:
                continue
            for part in getattr(area, "geoms", (area,)):
                edge = LineString([to_in(p) for p in part.exterior.coords]).intersection(inside)
                merged = linemerge(edge) if edge.geom_type == "MultiLineString" else edge
                for line in getattr(merged, "geoms", (merged,)):
                    if isinstance(line, LineString) and line.length >= _LEAST_IN:
                        c.line(list(line.coords), LAYER, LIGHT, linetype="DASHED", soft=2.0)
                        out.append((line, f"{head / 12:.0f}'-0\" CLG"))
    return out


def letter_ceiling_lines(c: Canvas, lines: list[tuple]) -> None:
    """Each line's height on it; a short one in line with one that has it goes without."""
    lettered: list[tuple[LineString, str]] = []
    for line, words in sorted(lines, key=lambda found: -found[0].length):
        coords = list(line.coords)
        a, b = max(zip(coords, coords[1:], strict=False), key=lambda pair: math.dist(*pair))
        upright = abs(b[1] - a[1]) > abs(b[0] - a[0])
        w, h = c.size(words, NOTE)
        run = math.dist(a, b)
        if run < w + 0.1 * c.per or min(abs(b[0] - a[0]), abs(b[1] - a[1])) > 0.02 * run:
            continue   # its neighbour's says it, or it is not square to the sheet
        if run < 5.0 * w and any(words == other and _in_line(a, b, long)
                                 for long, other in lettered):
            continue
        ends = (w / 2.0 / run, 1.0 - w / 2.0 / run)
        steps = 40
        spots = [((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), 1.5 * abs(t - 0.5))
                 for t in (ends[0] + (ends[1] - ends[0]) * i / steps for i in range(steps + 1))]
        air = 0.12 * c.per
        found = c.best((h + air, w + air) if upright else (w + air, h + air), spots)
        if found is None or found[1] >= HARD:
            c.lose(words, line.bounds, detail="no clear paper on its line")
            continue
        c.text(found[0], words, NOTE, rotation=90.0 if upright else 0.0)
        lettered.append((line, words))


def _in_line(a, b, other: LineString) -> bool:
    (ax, ay), (bx, by) = other.coords[0], other.coords[-1]
    axis = 0 if abs(bx - ax) < abs(by - ay) else 1
    return max(abs(p[axis] - (ax, ay)[axis]) for p in (a, b)) < 2.0
