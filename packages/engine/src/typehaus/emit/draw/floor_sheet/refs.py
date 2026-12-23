"""Where the other sheets look at this floor: section cuts, elevations, enlarged plans."""

from __future__ import annotations

import logging
import math

from shapely.geometry import Polygon

from typehaus.emit.draw.callouts import CALLOUT_LAYER
from typehaus.emit.draw.elevation import keys_by_display
from typehaus.emit.draw.floor_sheet.canvas import HARD, NOTE, TAG, Canvas
from typehaus.emit.draw.floor_sheet.dims import SIDES, Frame
from typehaus.emit.draw.floor_sheet.walls import floor_z
from typehaus.emit.draw.lineweights import CUT, CUT_HEAVY, LIGHT, PROFILE
from typehaus.emit.draw.plan_enlarged import enlarged_groups
from typehaus.emit.draw.print_report import Finding
from typehaus.emit.draw.section import center_section_view, section_plane
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.view_index import ViewRef, view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

MATCH = "A-ANNO-MTCH"
RADIUS_IN = 0.27
_CLEAR_IN = 0.10     #: of the paper the last string leaves, what a bubble may take
_STOREY_M = 48.0 * M_PER_IN   #: a cut shows this floor when it covers this much height over it
_FACING = {"S": "south", "N": "north", "W": "west", "E": "east"}


def emit_references(c: Canvas, model: ResolvedModel, storey: str, frame: Frame,
                    sides: str) -> None:
    _emit_sections(c, model, storey, frame, sides)
    index = view_index(model)
    names = {key: name for name, key in keys_by_display(model).items()}
    for side in sides:
        ref = index.ref(f"elevation.{names.get(_FACING[side])}")
        if ref is None:
            continue
        along, sign = SIDES[side]
        lo, hi = (v / M_PER_IN for v in frame.ends(side))
        level = _level(c, frame, side)
        size = 2.3 * RADIUS_IN * c.per
        spots = [((s, level) if along == 0 else (level, s), abs(t - 0.5) * 4.0)
                 for t in (0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8, 0.1, 0.9)
                 for s in (lo + (hi - lo) * t,)]
        found = c.best((size, size), spots)
        if found is None or found[1] >= HARD:
            c.issues.append(Finding(_LOG, "lost", f"{_FACING[side]} elevation mark",
                                    "no clear paper", "no clear paper for the %s elevation "
                                    "mark on %s", (_FACING[side], storey)))
        else:
            look = (0.0, -sign) if along == 0 else (-sign, 0.0)
            _bubble(c, found[0], ref, look)


def _level(c: Canvas, frame: Frame, side: str) -> float:
    """The centre line of the reference bubbles, past the last dimension string."""
    if not frame.rows[side]:  # nothing between it and the building: its point stands clear
        return frame.out[side] + SIDES[side][1] * 1.5 * RADIUS_IN * c.per
    # The north and west strings' figures stand outside them.
    clear = _CLEAR_IN - 0.08 if side in "NW" else _CLEAR_IN
    return frame.out[side] + SIDES[side][1] * (RADIUS_IN - clear) * c.per


def _emit_sections(c: Canvas, model: ResolvedModel, storey: str, frame: Frame,
                   sides: str) -> None:
    index, z = view_index(model), floor_z(model, storey)
    views = [("section.center", center_section_view(model))]
    views += [(f"section.{item.tag}", item) for item in model.plan.elements_of_kind("Slice")
              if item.kind.value == "section"]
    for view_id, view in views:
        ref = index.ref(view_id)
        if ref is None:
            continue
        crop = [p.xy_m for p in view.crop] if view.crop else None
        if crop and (min(crop[0][1], crop[1][1]) > z + _STOREY_M
                     or max(crop[0][1], crop[1][1]) < z + _STOREY_M):
            continue
        plane = section_plane(view)
        ends = "WE" if plane.axis == "x" else "SN"
        if not set(ends) & set(sides):
            continue
        lo, hi = (frame.faces[0], frame.faces[1]) if plane.axis == "x" else frame.faces[2:]
        cross = frame.faces[2:] if plane.axis == "x" else frame.faces[:2]
        if not cross[0] < plane.station_m < cross[1]:
            continue
        reach = (max(lo, min(crop[0][0], crop[1][0])), min(hi, max(crop[0][0], crop[1][0]))) \
            if crop else (lo, hi)
        if reach[0] >= reach[1]:
            continue
        # u runs to the right of the section, so an ``x`` cut looks up the sheet, ``y`` left.
        look = (0.0, 1.0) if plane.axis == "x" else (-1.0, 0.0)
        for side, edge, limit in ((ends[0], reach[0], lo), (ends[1], reach[1], hi)):
            _section_end(c, frame, side, plane.station_m / M_PER_IN, edge / M_PER_IN,
                         abs(edge - limit) < 0.05 and side in sides, look, ref)


def _section_end(c: Canvas, frame: Frame, side: str, station: float, edge: float,
                 outside: bool, look, ref: ViewRef) -> None:
    along, sign = SIDES[side]

    def at(q: float) -> tuple[float, float]:
        return (station, q) if along == 0 else (q, station)

    if not outside:  # the cut stops inside: a short tail turned the way it looks
        if c.holds(at(edge)):
            tail = 0.26 * c.per
            c.line([at(edge - sign * tail), at(edge)], CALLOUT_LAYER, CUT)
            (x, y), (lx, ly) = at(edge), look
            c.line([(x, y), (x + lx * tail * 0.5, y + ly * tail * 0.5)], CALLOUT_LAYER, CUT)
            wide = tail * 0.22
            point = Polygon([
                (x + lx * tail, y + ly * tail),
                (x + lx * tail * 0.5 - ly * wide, y + ly * tail * 0.5 + lx * wide),
                (x + lx * tail * 0.5 + ly * wide, y + ly * tail * 0.5 - lx * wide)])
            c.nodes += _solid(point)
            c.keep_clear(point, HARD)
        return
    level = _level(c, frame, side)
    _bubble(c, at(level), ref, look)
    near = level - sign * RADIUS_IN * c.per
    c.line([at(near), at(edge - sign * 0.45 * c.per)], CALLOUT_LAYER, CUT, linetype="PHANTOM",
           anywhere=True)


def _bubble(c: Canvas, at, ref: ViewRef, look) -> None:
    """Drawing over sheet in a circle, a solid point on the side it looks to."""
    from shapely.geometry import Point

    r = RADIUS_IN * c.per
    ring = [(at[0] + r * math.cos(math.radians(a)), at[1] + r * math.sin(math.radians(a)))
            for a in range(0, 360, 15)]
    side = (-look[1], look[0])
    tip = [(at[0] + look[0] * r * 1.42, at[1] + look[1] * r * 1.42),
           *((at[0] + s * side[0] * r, at[1] + s * side[1] * r) for s in (1, -1))]
    c.nodes += _solid(Polygon(tip).difference(Point(at).buffer(r)))
    c.keep_clear(Polygon(ring), HARD)
    c.line(ring, CALLOUT_LAYER, PROFILE, closed=True, fixed=True, anywhere=True)
    c.line([(at[0] - r, at[1]), (at[0] + r, at[1])], CALLOUT_LAYER, LIGHT, anywhere=True,
           fixed=True)
    c.text((at[0], at[1] + r * 0.42), ref.bubble, TAG, layer=CALLOUT_LAYER, hard=False)
    c.text((at[0], at[1] - r * 0.36), ref.sheet, NOTE, layer=CALLOUT_LAYER, hard=False)


def _solid(shape) -> list:
    from typehaus.emit.draw.floor_sheet.canvas import polygons
    from typehaus.emit.draw.scene import Hatch

    return [Hatch(boundary=tuple(p.exterior.coords[:-1]), pattern="SOLID", layer=CALLOUT_LAYER,
                  fill="#111111") for p in polygons(shape)]


def emit_match_line(c: Canvas, y: float, frame: Frame, above: bool,
                    lines: tuple[str, str]) -> None:
    """The heavy line across the plan and, on its far side, what stands past it: east of the
    dimension strings, which run past the line too."""
    near = [b for b in c.boxes() if b[1] <= y + 0.05 * c.per and b[3] >= y - 0.05 * c.per]
    start = frame.faces[1] / M_PER_IN + 0.15 * c.per
    x0 = min([frame.out["W"], *(b[0] for b in near)])
    x1 = max([frame.out["E"], start + max(c.size(text, TAG)[0] for text in lines),
              *(b[2] for b in near)])
    c.line([(x0, y), (x1, y)], MATCH, CUT_HEAVY, linetype="PHANTOM", fixed=True, anywhere=True)
    for row, text in enumerate(lines if not above else reversed(lines)):
        c.text((start, y + (1 if above else -1) * (0.12 + 0.17 * row) * c.per), text, TAG,
               align="left")


def enlarged_refs(model: ResolvedModel, storey: str) -> dict[str, str]:
    """Room tag -> the sheet of its enlarged plan, for the baths and mechanical rooms."""
    index, out = view_index(model), {}
    for kind in ("bath", "mechanical"):
        occupancies = frozenset({"bathroom" if kind == "bath" else "mechanical"})
        for group in enlarged_groups(model, occupancies, current_paper()):
            view_id = f"enlarged.{kind}.{group.rooms[0]}"
            ref = index.refs.get(view_id)
            if ref is not None and group.level == storey:
                out.update({room: str(ref) for room in group.rooms})
    return out
