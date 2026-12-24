"""Where the other sheets look at this floor: section cuts, elevations, enlarged plans."""

from __future__ import annotations

import logging
import math
from dataclasses import dataclass

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw.callouts import CALLOUT_LAYER
from typehaus.emit.draw.elevation import keys_by_display
from typehaus.emit.draw.floor_sheet.canvas import HARD, NOTE, TAG, Canvas
from typehaus.emit.draw.floor_sheet.dims import SIDES, Frame
from typehaus.emit.draw.floor_sheet.walls import floor_z
from typehaus.emit.draw.lineweights import CUT, CUT_HEAVY, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.plan_enlarged import enlarged_groups
from typehaus.emit.draw.plan_window_wells import wells_on
from typehaus.emit.draw.print_report import Finding
from typehaus.emit.draw.section_cuts import building_cuts
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.view_index import ViewRef, view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

MATCH = "A-ANNO-MTCH"
RADIUS_IN = 0.27
_CLEAR_IN = 0.10     #: of the paper the last string leaves, what a bubble may take
_STOREY_M = 48.0 * M_PER_IN   #: a cut shows this floor when it covers this much height over it
_TAIL_IN = 0.45      #: how far in from the building's face a section line shows
_PAST_IN = 3.0       #: how far out from it one may run, through the strings to its bubble
_LINE_COST = 10.0    #: what an inch of a section line costs a mark or a name over it
_STOP_IN = 0.26      #: the tail and the turn of a cut that stops inside
_FLAG_IN, _OFF_IN = 24.0, 6.0   #: model inches of a flag past a court stair, and its gap
_FACING = {"S": "south", "N": "north", "W": "west", "E": "east"}


def emit_references(c: Canvas, model: ResolvedModel, storey: str, frame: Frame,
                    sides: str, cuts: list[SectionCut]) -> None:
    _emit_sections(c, frame, cuts)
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


@dataclass(frozen=True)
class SectionCut:
    """Where a building section cuts this floor, model inches along ``ends``' axis."""

    ends: str                           #: the sides its line runs between, "WE" or "SN"
    station: float
    edges: tuple[float, float]
    outside: tuple[bool, bool]          #: that end is at the building's face: a bubble there
    look: tuple[float, float]
    ref: ViewRef


def section_cuts(model: ResolvedModel, storey: str, faces, sides: str) -> list[SectionCut]:
    index, z = view_index(model), floor_z(model, storey)
    out = []
    for item in building_cuts(model):
        ref, crop = index.ref(item.id), item.crop
        if ref is None:
            continue
        if crop and (min(crop[0][1], crop[1][1]) > z + _STOREY_M
                     or max(crop[0][1], crop[1][1]) < z + _STOREY_M):
            continue
        plane = item.plane
        ends = "WE" if plane.axis == "x" else "SN"
        if not set(ends) & set(sides):
            continue
        lo, hi = (faces[0], faces[1]) if plane.axis == "x" else faces[2:]
        cross = faces[2:] if plane.axis == "x" else faces[:2]
        if not cross[0] < plane.station_m < cross[1]:   # walls in the yard, on their own floor
            if item.walls and crop and z < (crop[0][1] + crop[1][1]) / 2.0:
                out.append(SectionCut(ends, plane.station_m / M_PER_IN, tuple(sorted(  # type: ignore[arg-type]
                    (crop[0][0] / M_PER_IN, crop[1][0] / M_PER_IN))), (False, False),
                    _looks(plane), ref))
            elif (flag := _past_steps(model, storey, plane)) is not None:
                out.append(SectionCut(ends, plane.station_m / M_PER_IN, flag, (False, False),
                                      _looks(plane), ref))
            continue
        reach = (max(lo, min(crop[0][0], crop[1][0])), min(hi, max(crop[0][0], crop[1][0]))) \
            if crop else (lo, hi)
        if reach[0] >= reach[1]:
            continue
        outside = tuple(abs(edge - limit) < 0.05 and side in sides
                        for side, edge, limit in zip(ends, reach, (lo, hi), strict=True))
        out.append(SectionCut(ends, plane.station_m / M_PER_IN,
                              (reach[0] / M_PER_IN, reach[1] / M_PER_IN),
                              outside,  # type: ignore[arg-type]
                              _looks(plane), ref))
    return out


def _past_steps(model: ResolvedModel, storey: str, plane) -> tuple[float, float] | None:
    """A cut down a sunken court's steps flags just past the court, clear of the walking
    arrow and the window's strings; model inches."""
    along = 0 if plane.axis == "x" else 1
    stairs = {stair.tag: stair for stair in model.stairs}
    for well in wells_on(model, storey):
        stair = stairs.get(well.cast.steps_ref) if well.cast is not None else None
        if stair is None:
            continue
        across = [point[1 - along] for point in stair.outline]
        if min(across) < plane.station_m < max(across):
            start = max(p[along] for p in (*stair.outline, *well.outer_ring)) / M_PER_IN + _OFF_IN
            return (start, start + _FLAG_IN)
    return None


def _looks(plane) -> tuple[float, float]:
    """u runs to the right of the section, so an ``x`` cut looks up the sheet, ``y`` left."""
    return (0.0, 1.0) if plane.axis == "x" else (-1.0, 0.0)


def reserve_cuts(c: Canvas, cuts: list[SectionCut]) -> dict[str, list[float]]:
    """Keep marks and names off the lines to come; returns where they cross each side."""
    crossed: dict[str, list[float]] = {}
    for cut in cuts:
        for line in _strokes(c, cut):
            _keep_off(c, line)
        for side, edge, outside in zip(cut.ends, cut.edges, cut.outside, strict=True):
            if outside:
                crossed.setdefault(side, []).append(cut.station)
                out = edge + SIDES[side][1] * _PAST_IN * c.per
                _keep_off(c, (_on(cut, edge), _on(cut, out)))
            elif c.holds(_on(cut, edge)):
                line, arrow = _stop_strokes(c, cut, edge, SIDES[side][1])
                c.keep_clear(LineString([*line, *arrow]).buffer(0.04 * c.per),
                             HARD if any(cut.outside) else _LINE_COST)
        for at, _own in _inside_spots(c, cut)[:2]:
            c.keep_clear(Point(at).buffer(RADIUS_IN * c.per), _LINE_COST)
    return crossed


def _keep_off(c: Canvas, line) -> None:
    """The line and a little air each side of it."""
    for off in (0.0, 0.05 * c.per, -0.05 * c.per):
        c.keep_clear(LineString(line).parallel_offset(off) if off else LineString(line),
                     _LINE_COST)


def _on(cut: SectionCut, q: float) -> tuple[float, float]:
    return (cut.station, q) if cut.ends == "SN" else (q, cut.station)


def _strokes(c: Canvas, cut: SectionCut) -> list[tuple]:
    """What of the line stands inside: a tail in from each face, or the whole of a cut that
    stops in a room, so its arrow is not left alone there."""
    tail = _TAIL_IN * c.per
    low, high = cut.edges
    if not all(cut.outside):
        return [(_on(cut, low), _on(cut, high))]
    return [(_on(cut, low), _on(cut, low + tail)), (_on(cut, high - tail), _on(cut, high))]


def _inside_spots(c: Canvas, cut: SectionCut) -> list[tuple[tuple[float, float], float]]:
    """Where the bubble of a cut that reaches no face may stand: past an end of its line, or
    behind it, on the side it does not look to."""
    if any(cut.outside):
        return []
    r, (lx, ly) = RADIUS_IN * c.per, cut.look
    ends = [(edge, SIDES[side][1]) for side, edge in zip(cut.ends, cut.edges, strict=True)]
    past = [(_on(cut, edge + sign * by * r), 3.0 * by) for by in (1.0, 1.8, 2.8)
            for edge, sign in ends]
    behind = [((x - lx * by * r, y - ly * by * r), 10.0 + 3.0 * by) for by in (1.8, 2.6, 3.6, 5.0)
              for edge, _sign in ends for x, y in (_on(cut, edge),)]
    return [(at, cost) for at, cost in (*past, *behind) if c.holds(at)]


def _emit_inside(c: Canvas, cut: SectionCut) -> str:
    """That bubble, tied to the line; returns the side of the line it stands at."""
    size = 2.3 * RADIUS_IN * c.per
    found = c.best((size, size), _inside_spots(c, cut))
    if found is None or found[1] >= HARD:
        c.issues.append(Finding(_LOG, "lost", f"section mark {cut.ref}", "no clear paper",
                                "no clear paper for the mark of section %s", (cut.ref,)))
        return ""
    at = found[0]
    high = at[cut.ends == "SN"] > sum(cut.edges) / 2.0
    tie = LineString([_on(cut, cut.edges[high]), at]).difference(
        Point(at).buffer(RADIUS_IN * c.per))
    if tie.length > 0.01 * c.per:
        c.line(list(tie.coords), CALLOUT_LAYER, CUT)
    _bubble(c, at, cut.ref, cut.look)
    return cut.ends[high]


def _emit_sections(c: Canvas, frame: Frame, cuts: list[SectionCut]) -> None:
    for cut in cuts:
        named = "" if any(cut.outside) else _emit_inside(c, cut)
        if not all(cut.outside):
            (a, b), = _strokes(c, cut)
            c.line([a, b], CALLOUT_LAYER, REFERENCE, linetype="PHANTOM")
        for side, edge, outside in zip(cut.ends, cut.edges, cut.outside, strict=True):
            if outside:
                sign, level = SIDES[side][1], _level(c, frame, side)
                _bubble(c, _on(cut, level), cut.ref, cut.look)
                c.line([_on(cut, level - sign * RADIUS_IN * c.per),
                        _on(cut, edge - sign * _TAIL_IN * c.per)], CALLOUT_LAYER, CUT,
                       linetype="PHANTOM", anywhere=True)
            elif side != named and c.holds(_on(cut, edge)):
                _stop(c, cut, edge, SIDES[side][1])


def _stop_strokes(c: Canvas, cut: SectionCut, edge: float, sign: int) -> tuple:
    """The last of a cut's line, and its turn to the arrow's point."""
    tail, (x, y) = _STOP_IN * c.per, _on(cut, edge)
    return ([_on(cut, edge - sign * tail), (x, y)],
            [(x + cut.look[0] * tail, y + cut.look[1] * tail)])


def _stop(c: Canvas, cut: SectionCut, edge: float, sign: int) -> None:
    """The cut stops inside: a short tail turned the way it looks, with its section's number
    so that the arrow is not taken for a leader."""
    tail = _STOP_IN * c.per
    (x, y), (lx, ly) = _on(cut, edge), cut.look
    line, _arrow = _stop_strokes(c, cut, edge, sign)
    c.line(line, CALLOUT_LAYER, CUT)
    c.line([(x, y), (x + lx * tail * 0.5, y + ly * tail * 0.5)], CALLOUT_LAYER, CUT)
    wide = tail * 0.22
    point = Polygon([(x + lx * tail, y + ly * tail),
                     (x + lx * tail * 0.5 - ly * wide, y + ly * tail * 0.5 + lx * wide),
                     (x + lx * tail * 0.5 + ly * wide, y + ly * tail * 0.5 - lx * wide)])
    c.nodes += _solid(point)
    c.keep_clear(point, HARD)
    words = f"{cut.ref.bubble}/{cut.ref.sheet}"
    w, h = c.size(words, NOTE)
    out, by = (((h if vertical else w) / 2.0 + 0.1 * c.per) for vertical in (
        cut.ends == "SN", cut.ends != "SN"))   # past the end, and along the arrow
    px, py = (0.0, sign) if cut.ends == "SN" else (sign, 0.0)
    spots = [((x + a * px * out + b * lx * by, y + a * py * out + b * ly * by), cost)
             for a, b, cost in ((1.0, 0.8, 0.0), (1.0, 0.0, 0.3), (1.0, -1.0, 0.6),
                                (-1.0, -1.0, 0.9), (1.8, 0.0, 2.0), (-1.8, -1.0, 2.0))]
    found = c.best((w, h), [spot for spot in spots if c.holds(spot[0])])
    if found is not None and found[1] < HARD:
        c.text(found[0], words, NOTE, layer=CALLOUT_LAYER)


def _bubble(c: Canvas, at, ref: ViewRef, look) -> None:
    """Drawing over sheet in a circle, a solid point on the side it looks to."""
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
