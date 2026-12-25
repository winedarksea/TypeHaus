"""The printed roof plan (A-1xx): the roofs in the floor sheets' own hand, a table of each.

Everything is read off the resolved model: a plane's fall off its equation, gutters, downspouts,
snow guards and vent ends off their solids, the solar panels off their corners.
"""

from __future__ import annotations

import logging
import math
from functools import partial
from typing import Any

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.elevation_annotate import feet_inches_signed
from typehaus.emit.draw.floor_sheet import dims
from typehaus.emit.draw.floor_sheet.canvas import NAME, NOTE, TAG, Canvas
from typehaus.emit.draw.floor_sheet.labels import _grid, _stack, _stack_size
from typehaus.emit.draw.floor_sheet.outdoor import leader
from typehaus.emit.draw.floor_sheet.walls import wall_shape
from typehaus.emit.draw.lineweights import CUT, CUT_HEAVY, LIGHT, PROFILE
from typehaus.emit.draw.paper import ARCH_SCALES, ENG_SCALES
from typehaus.emit.draw.plan_series import Spot, drawn_once, landed, reach_of, spot_of
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.roof_dimensions import RIDGE_FORMS, footprint_box, ridge_line
from typehaus.emit.draw.roof_ice import LINE as ICE_LINE
from typehaus.emit.draw.roof_ice import ice_lines
from typehaus.emit.draw.roof_solar import PV_FILL, SOLAR, solar, solar_clearances
from typehaus.emit.draw.roof_tables import roof_blocks, roof_pitch
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.sheet_frame import view_scale
from typehaus.emit.draw.sheet_geometry import PAD_IN, content_box, keep_out, viewport_box
from typehaus.emit.draw.view_titles import roof_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.overlay import polygons, union_all
from typehaus.resolve.roof_finished import finished_roof_elevations

_LOG = logging.getLogger(__name__)
ROOF, BELOW, DRAIN = "A-ROOF", "A-WALL-BELW", "A-ROOF-DRAN"
SNOW, VENT, GUTTER_FILL = "A-ROOF-SNOW", "A-ROOF-VENT", "#bdbdbd"
CAPTION_IN, _TABLES_IN, _GAP_IN = 0.62, 9.0, 0.45
_LEAST_IN, _LEAST_UNDER_IN = 5.0, 2.0    #: the least paper tables take beside, and under
_NEAR_IN = 24.0          #: a gutter this near a roof's edge is that roof's
_MERGE_M = 2.0 * M_PER_IN


def roof_sheet(model: ResolvedModel, paper: tuple[float, float]) -> Scene | None:
    if not any(len(r.footprint) >= 3 for r in model.roofs):
        return None
    held = view_scale()
    if held is not None:
        c, _marks = _drawn(model, held[0])
        x0, y0, x1, y1 = _bounds(c)
        frame = Frame(paper=paper, viewport=(0.0, 0.0, *_size(c)), scale=held[0],
                      scale_label=held[1], center=((x0 + x1) / 2, (y0 + y1) / 2))
        return Scene(name="roof-plan", nodes=tuple(c.finished()), frame=frame)
    _vx, _vy, vw, vh = viewport_box(paper)
    spot, last = spot_of("roof.plan"), None
    rungs = spot.rungs((*ARCH_SCALES, *ENG_SCALES))
    for rung in rungs:
        drawn = drawn_once(("roof.plan", rung), partial(_drawn, model, rung[0]))
        w, h = _size(drawn[0])
        beside = w <= vw - _TABLES_IN and h <= vh - CAPTION_IN
        # Set for the series, the plan may take the width and its tables stand under it.
        if beside or (spot.scale is not None and w <= vw and h <= vh - CAPTION_IN):
            return _composed(model, paper, rung, *drawn, spot)
        last = rung, *drawn
    if spot.scale is not None or last is None:
        return None
    return _composed(model, paper, *last, spot)


def _composed(model: ResolvedModel, paper, rung, drawn: Canvas, marks: set[str],
              spot: Spot) -> Scene:
    """The plan at its spot, or the upper left; its key beside it, its tables there or under."""
    vx, vy, vw, vh = viewport_box(paper)
    box_, per, (w, h) = _bounds(drawn), drawn.per, _size(drawn)
    left, top = landed(box_, per, spot, vx, vy + vh)

    def model_at(x: float, y: float) -> tuple[float, float]:
        return box_[0] + (x - left) * per, box_[1] + (y - top + h) * per

    edge, right = left + w + _GAP_IN, vx + vw
    key = Canvas(rung[0])
    size = _key(key, model_at(edge, vy + vh), marks)
    pieces = _tables(model, paper, (edge, content_box(paper)[1] + 0.1, right, vy + vh), size,
                     (vx, vy + CAPTION_IN + 0.1, right, top - h - 0.3))
    frame = Frame(paper=paper, viewport=(vx, vy, vw, vh), scale=rung[0], scale_label=rung[1],
                  center=model_at(vx + vw / 2, vy + vh / 2))
    return Scene(name="roof-plan", nodes=(*drawn.finished(), *key.finished()), frame=frame,
                 paper_schedules=pieces, plan_stays=spot.origin is not None,
                 plan_reach=reach_of(box_, frame, edge + size[0], pieces))


def _size(c: Canvas) -> tuple[float, float]:
    x0, y0, x1, y1 = _bounds(c)
    return (x1 - x0) / c.per, (y1 - y0) / c.per


def _bounds(c: Canvas):
    found = c.bounds()
    assert found is not None
    return found


def _tables(model: ResolvedModel, paper, rect, key, below) -> tuple:
    """The tables beside the plan under its key, or in ``below`` under the plan."""
    from typehaus.emit.draw.schedules.paged_tables import Area, paginate

    x0, y0, x1, y1 = rect
    arrow = (x1 - 0.9, y1 - 0.9, x1 + 0.2, y1 + PAD_IN)
    avoid = tuple(r for r in (keep_out(paper), arrow) if r is not None)
    areas = [Area(x0, y0, x1, y1 - max(key[1], 0.9) - 0.3, avoid=avoid)]
    if x1 - x0 < _LEAST_IN:
        areas.pop()
    if below[3] - below[1] >= _LEAST_UNDER_IN:
        areas.append(Area(*below, avoid=avoid))
    blocks = roof_blocks(model)
    while blocks:
        for area in areas:
            pages = paginate(blocks, paper, (area,))
            if len(pages) == 1:
                return tuple(pages[0])
        dropped = blocks.pop(-2 if len(blocks) > 1 else -1).title
        report(_LOG, "lost", dropped, "no room beside the plan", "roof plan: no room for %s",
               dropped)
    return ()


# ------------------------------------------------------------------------------- the plan
def _drawn(model: ResolvedModel, scale: float) -> tuple[Canvas, set[str]]:
    c, marks = Canvas(scale), set()
    c.name = "roof plan"
    roofs = [r for r in model.roofs if len(r.footprint) >= 3]
    solids = _drainage(model, roofs)
    for roof in roofs:
        if _walls_below(c, model, roof):
            marks.add("below")
    for roof in roofs:
        if _outline(c, roof, _hidden(roof, roofs)):
            marks.add("under")
    if ice_lines(c, model, lambda roof: union_all(
            [_hidden(roof, roofs), _dormers_on(model, roof)])):
        marks.add("ice")
    for gutter in union_parts([s for s in solids if s[0] == "gutter"]):
        c.fill(gutter, GUTTER_FILL)
        c.line(list(gutter.exterior.coords), DRAIN, LIGHT, soft=2.0)
        marks.add("gutter")
    spouts: list[tuple[float, float]] = []
    for kind, shape in solids:
        if kind == "downspout":
            at = shape.centroid
            ring = box(at.x - 0.06 * c.per, at.y - 0.06 * c.per, at.x + 0.06 * c.per,
                       at.y + 0.06 * c.per)
            c.fill(ring, "#111111")
            c.keep_clear(ring, 1000.0)
            marks.add("downspout")
            spouts.append((at.x, at.y))
    for solid in model.solids:
        shape = Polygon([to_in(p) for p in solid.outline]).buffer(0) \
            if solid.category == "snow_guard" and len(solid.outline) >= 3 else None
        if shape is not None and max(_span(shape)) > 24.0:
            x0, y0, x1, y1 = shape.bounds
            ends = [((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)] if y1 - y0 > x1 - x0 else [
                (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)]
            c.line(ends, SNOW, CUT_HEAVY, linetype="DASHED", soft=4.0)
            marks.add("snow")
    if model.solar_panels:
        solar(c, model)
        marks.add("solar")
    vents = vent_ends(model)
    for at, *_said in vents:
        c.keep_clear(at.buffer(0.09 * c.per), 1000.0)
    for x, y in spouts:
        w, h = (0.1 * c.per + s / 2.0 for s in c.size("DS", NOTE))
        c.text(min(((x + i * w, y + j * h) for i, j in (
            (1, 0), (-1, 0), (0, -1), (0, 1), (1, -1), (-1, -1), (1, 1), (-1, 1))),
            key=lambda at: c.cost(c.extent(at, "DS", NOTE))), "DS", NOTE)
    for roof in roofs:
        _slopes(c, model, roof)
    for roof in sorted(roofs, key=lambda r: r.surface_area_m2):
        _name(c, model, roof)
    marks |= _vents(c, vents, roofs)
    solar_clearances(c, model)
    _strings(c, roofs)
    return c, marks


def _span(shape: Polygon) -> tuple[float, float]:
    x0, y0, x1, y1 = shape.bounds
    return x1 - x0, y1 - y0


def union_parts(items) -> list[Polygon]:
    return polygons(union_all([shape.buffer(0.6, join_style=2) for _k, shape in items])) \
        if items else []


def _drainage(model: ResolvedModel, roofs) -> list[tuple[str, Polygon]]:
    """Gutters at a roof's own eave, and the downspouts that serve them."""
    gutters: list[Polygon] = []
    for roof in roofs:
        ring = LineString([to_in(p) for p in (*roof.footprint, roof.footprint[0])])
        over = union_all([Polygon([to_in(p) for p in r.footprint]).buffer(0) for r in roofs
                          if r.host_roof is None and r.eave_z_m > roof.eave_z_m + 0.3])
        for member in roof.members:
            if member.category == "gutter":
                a, b = to_in(member.p0[:2]), to_in(member.p1[:2])
                gutters.append(LineString([a, b]).buffer(1.5, cap_style=2).difference(over))
        for solid in model.solids:
            if solid.category != "gutter" or len(solid.outline) < 3 \
                    or abs(solid.z1_m - roof.eave_z_m) > _NEAR_IN * M_PER_IN:
                continue
            shape = Polygon([to_in(p) for p in solid.outline]).buffer(0)
            if shape.distance(ring) < _NEAR_IN / 2:
                gutters.append(shape.difference(over))
    gutters = [g for g in gutters if g.area > 1.0]
    spouts = [Polygon([to_in(p) for p in s.outline]).buffer(0) for s in model.solids
              if s.category == "downspout" and len(s.outline) >= 3]
    return [*(("gutter", g) for g in gutters),
            *(("downspout", s) for s in spouts
              if any(s.distance(g) < _NEAR_IN / 2 for g in gutters))]


def _walls_below(c: Canvas, model: ResolvedModel, roof: ResolvedRoof) -> bool:
    if roof.host_roof is not None:
        return False
    x0, x1, y0, y1 = footprint_box(roof)
    under = [w for w in model.walls if w.storey == roof.storey and all(
        x0 - 0.05 <= p[0] <= x1 + 0.05 and y0 - 0.05 <= p[1] <= y1 + 0.05 for p in w.axis)]
    shape = union_all([wall_shape(w) for w in under]) if under else None
    if shape is None or shape.is_empty or len(under) < 3:
        return False
    for part in polygons(shape.buffer(1.0, join_style=2).buffer(-1.0, join_style=2)):
        if part.area > 0 and Polygon(part.exterior).area > 5000.0:
            c.line(list(part.exterior.coords), BELOW, LIGHT, linetype="DASHED", soft=0.5)
    return True


def _hidden(roof: ResolvedRoof, roofs: list[ResolvedRoof]):
    """Where another roof passes over this one, plan inches."""
    found = []
    for over in roofs:
        if over is roof or roof.tag == over.host_roof or over.tag == roof.host_roof:
            continue
        for low in roof.planes:
            for high in over.planes:
                both = Polygon([to_in(p) for p in low.outline]).buffer(0).intersection(
                    Polygon([to_in(p) for p in high.outline]).buffer(0))
                if both.area < 1.0:
                    continue
                a, b, k = (h - lo for h, lo in zip(high.equation, low.equation, strict=True))
                run = math.hypot(a, b)
                if run < 1e-9:
                    found += [both] if k > 0.0 else []
                    continue
                # The half of the plan where the other plane is the higher: a wide box off the
                # line the two planes meet on.
                x, y = to_in((-a * k / run**2, -b * k / run**2))
                u, v, far = a / run, b / run, 1e5
                found.append(both.intersection(Polygon([
                    (x - v * far, y + u * far), (x + v * far, y - u * far),
                    (x + (u + v) * far, y + (v - u) * far),
                    (x + (u - v) * far, y + (v + u) * far)])))
    return union_all([shape.buffer(0.5) for shape in found if shape.area > 1.0])


def _edge(c: Canvas, points, weight: float, hidden) -> bool:
    """A roof edge or ridge, dashed where another roof covers it. Whether any of it is."""
    line = LineString(points)
    parts = [(line, False)] if hidden.is_empty else [
        (line.difference(hidden), False), (line.intersection(hidden), True)]
    covered = False
    for shape, under in parts:
        for run in getattr(shape, "geoms", [shape]):
            if run.length < 1.0:
                continue
            covered |= under
            c.line(list(run.coords), ROOF, LIGHT if under else weight,
                   linetype="DASHED" if under else "CONTINUOUS", soft=2.0 if under else 20.0)
    return covered


def _outline(c: Canvas, roof: ResolvedRoof, hidden) -> bool:
    """The roof's edges and ridge; whether another roof covers part of them."""
    covered = False
    if roof.host_roof is None:
        edge = [to_in(p) for p in (*roof.footprint, roof.footprint[0])]
        covered = _edge(c, edge, CUT, hidden)
        c.keep_clear(LineString(edge).buffer(0.05 * c.per), 40.0)
        if roof.form in RIDGE_FORMS:
            covered |= _edge(c, [to_in(p) for p in ridge_line(roof)], CUT_HEAVY, hidden)
    else:
        for plane in roof.planes:
            c.line([to_in(p) for p in plane.outline], ROOF, CUT, closed=True, soft=3.0)
    for junction in roof.junctions:
        if junction.kind == "valley":
            c.line([to_in(junction.p0[:2]), to_in(junction.p1[:2])], ROOF, CUT_HEAVY, soft=6.0)
    return covered


def _dormers_on(model: ResolvedModel, roof: ResolvedRoof):
    return union_all([Polygon([to_in(p) for p in plane.outline]).buffer(1.0)
                      for r in model.roofs if r.host_roof == roof.tag for plane in r.planes])


def _slopes(c: Canvas, model: ResolvedModel, roof: ResolvedRoof) -> None:
    """One arrow a plane, down the fall, its pitch at the tail."""
    pitch = roof_pitch(model, roof)
    above = _dormers_on(model, roof)
    for plane in roof.planes:
        a, b, _k = plane.equation
        run = math.hypot(a, b)
        shape = Polygon([to_in(p) for p in plane.outline]).buffer(0).difference(above)
        shape = max(polygons(shape), key=lambda p: p.area, default=Polygon())
        if run < 1e-6 or shape.area < 2000.0:
            continue
        ux, uy = -a / run, -b / run
        long = min(0.55 * c.per, 0.4 * min(_span(shape)))
        w, h = c.size(pitch, TAG)
        size = (max(long * abs(ux), w) + 4.0, max(long * abs(uy), 0.0) + h * 1.4)
        found = c.best(size, _grid(c, shape, *size))
        x, y = found[0] if found is not None else shape.representative_point().coords[0]
        head = (x + ux * long / 2, y + uy * long / 2)
        tail = (x - ux * long / 2, y - uy * long / 2)
        c.line([tail, head], ROOF, PROFILE, fixed=True)
        s = 0.11 * c.per
        back = (head[0] - ux * s, head[1] - uy * s)
        c.fill(Polygon([head, (back[0] - uy * s * 0.35, back[1] + ux * s * 0.35),
                        (back[0] + uy * s * 0.35, back[1] - ux * s * 0.35)]), "#111111")
        at = (x, y + 0.11 * c.per) if abs(ux) > abs(uy) else (x + w / 2 + 0.08 * c.per, y)
        c.text(at, pitch, TAG)
        c.keep_clear(LineString([tail, head]).buffer(0.1 * c.per), 1000.0)


def _name(c: Canvas, model: ResolvedModel, roof: ResolvedRoof) -> None:
    eave, ridge = finished_roof_elevations(model, roof)
    lines = [(roof_name(model, roof.tag).upper(), NAME),
             (f"RIDGE EL. {feet_inches_signed(ridge)}", NOTE),
             (f"EAVE EL. {feet_inches_signed(eave)}", NOTE)]
    size = _stack_size(c, lines)
    spots = [s for plane in roof.planes
             for s in _grid(c, Polygon([to_in(p) for p in plane.outline]).buffer(0), *size)]
    found = c.best(size, spots)
    if found is not None and found[1] < 1000.0:
        _stack(c, found[0], lines)
    else:
        at = Polygon([to_in(p) for p in roof.planes[0].outline]).representative_point()
        leader(c, (at.x, at.y), lines)


def vent_ends(model: ResolvedModel) -> list[tuple[Point, str, float, str]]:
    """Each plumbing and radon vent's open end: its system, the height of its top, its run."""
    systems = {f"{run.tag}-{system.value}-TERM": (system.value, run.tag)
               for run in model.plan.elements_of_kind("VentRun") for system in run.systems}
    return [(Polygon([to_in(p) for p in solid.outline]).centroid, systems[solid.tag][0],
             solid.z1_m, systems[solid.tag][1])
            for solid in model.solids if solid.tag in systems and len(solid.outline) >= 3]


def _vents(c: Canvas, vents, roofs) -> set[str]:
    """Through a roof, or up outside a wall."""
    drawn = set()
    for at, system, top, _run in vents:
        through = any(Polygon([to_in(p) for p in r.footprint]).contains(at) for r in roofs)
        ring = Point(at).buffer(0.065 * c.per, quad_segs=6)
        c.fill(ring, "#ffffff")
        c.line(list(ring.exterior.coords), VENT, PROFILE, fixed=True)
        c.keep_clear(ring, 1000.0)
        name = "RADON VENT" if system == "radon" else "PLUMBING VENT"
        leader(c, (at.x, at.y), [(name, NOTE), (
            "THROUGH ROOF" if through else "OUTSIDE WALL", NOTE),
            (f"TOP EL. {feet_inches_signed(top)}", NOTE)])
        drawn.add("vent")
    return drawn


def _strings(c: Canvas, roofs) -> None:
    """Roof edges and ridges, then the overall, on the south and west."""
    main = [footprint_box(r) for r in roofs if r.host_roof is None]
    frame = dims.Frame((min(b[0] for b in main), max(b[1] for b in main),
                        min(b[2] for b in main), max(b[3] for b in main)))
    found = {"S": [], "W": []}
    for roof in roofs:
        if roof.host_roof is not None:
            continue
        x0, x1, y0, y1 = footprint_box(roof)
        found["S"] += [x0, x1]
        found["W"] += [y0, y1]
        if roof.form in RIDGE_FORMS:
            (rx, ry), _end = ridge_line(roof)
            found["W" if roof.ridge_direction == "x" else "S"].append(
                ry if roof.ridge_direction == "x" else rx)
    for side, stations in found.items():
        frame.rows[side] = 0
        frame.out[side] = dims._reach(c, frame, side) - dims.FIRST_IN * c.per
        lo, hi = frame.ends(side)
        kept = [lo]
        for s in sorted(stations):
            if s - kept[-1] > _MERGE_M and hi - s > _MERGE_M:
                kept.append(s)
        if len(kept) > 1:
            dims._row(c, frame, side, [*kept, hi])
        dims._row(c, frame, side, [lo, hi])


# -------------------------------------------------------------------------------- the key
def _key(c: Canvas, at: tuple[float, float], marks: set[str]) -> tuple[float, float]:
    x, y = at
    p, wide = c.per, 0.0
    c.text((x, y - 0.1 * p), "ROOF KEY", NAME, align="left")
    y -= 0.42 * p
    middle, words = x + 0.28 * p, x + 0.68 * p
    a, b = middle - 0.22 * p, middle + 0.22 * p

    def swatch(fill: str, layer: str) -> None:
        shape = box(a, y - 0.06 * p, b, y + 0.06 * p)
        c.fill(shape, fill)
        c.line(list(shape.exterior.coords), layer, LIGHT, fixed=True)

    rows: list[tuple[str, str, Any]] = [
        ("", "Ridge or valley", lambda: c.line([(a, y), (b, y)], ROOF, CUT_HEAVY)),
        ("below", "Wall or roof edge below" if "under" in marks else "Wall below",
         lambda: c.line([(a, y), (b, y)], BELOW, LIGHT, linetype="DASHED")),
        ("ice", "Upper edge of the ice barrier",
         lambda: c.line([(a, y), (b, y)], ROOF, LIGHT, linetype=ICE_LINE)),
        ("gutter", "Gutter", lambda: swatch(GUTTER_FILL, DRAIN)),
        ("downspout", "DS: downspout", lambda: c.fill(box(
            middle - 0.06 * p, y - 0.06 * p, middle + 0.06 * p, y + 0.06 * p), "#111111")),
        ("snow", "Snow guard", lambda: c.line([(a, y), (b, y)], SNOW, CUT_HEAVY,
                                              linetype="DASHED")),
        ("solar", "Solar panel", lambda: swatch(PV_FILL, SOLAR)),
        ("vent", "Vent pipe", lambda: c.line(list(Point(middle, y).buffer(
            0.065 * p, quad_segs=6).exterior.coords), VENT, PROFILE)),
    ]
    for mark, text, draw in rows:
        if mark and mark not in marks:
            continue
        draw()
        c.text((words, y), text, TAG, align="left")
        wide = max(wide, c.size(text, TAG)[0])
        y -= 0.24 * p
    return 0.68 + wide / p, (at[1] - y) / p
