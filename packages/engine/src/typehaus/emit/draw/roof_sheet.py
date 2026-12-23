"""The printed roof plan (A-1xx): the roofs in the floor sheets' own hand, a table of each.

Everything is read off the resolved model: a plane's fall off its equation, gutters, downspouts,
snow guards and vent ends off their solids, the solar panels off their corners.
"""

from __future__ import annotations

import logging
import math
from typing import Any

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.elevation_annotate import feet_inches_signed
from typehaus.emit.draw.floor_sheet import dims
from typehaus.emit.draw.floor_sheet.canvas import NAME, NOTE, TAG, Canvas, polygons
from typehaus.emit.draw.floor_sheet.labels import _grid, _stack, _stack_size
from typehaus.emit.draw.floor_sheet.outdoor import leader
from typehaus.emit.draw.floor_sheet.walls import wall_shape
from typehaus.emit.draw.lineweights import CUT, CUT_HEAVY, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.paper import ARCH_SCALES, ENG_SCALES
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.roof_dimensions import RIDGE_FORMS, footprint_box, ridge_line
from typehaus.emit.draw.roof_tables import roof_blocks, roof_pitch
from typehaus.emit.draw.scene import Frame, Scene
from typehaus.emit.draw.sheet_frame import view_scale
from typehaus.emit.draw.sheet_geometry import PAD_IN, content_box, keep_out, viewport_box
from typehaus.emit.draw.view_titles import roof_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.overlay import union_all
from typehaus.resolve.roof_finished import finished_roof_elevations

_LOG = logging.getLogger(__name__)
ROOF, BELOW, DRAIN = "A-ROOF", "A-WALL-BELW", "A-ROOF-DRAN"
SOLAR, SNOW, VENT = "A-ROOF-SOLR", "A-ROOF-SNOW", "A-ROOF-VENT"
PV_FILL, GUTTER_FILL = "#e4e4e4", "#bdbdbd"
CAPTION_IN, _TABLES_IN, _GAP_IN = 0.62, 9.0, 0.45
_NEAR_IN = 24.0          #: a gutter this near a roof's edge is that roof's
_MERGE_M = 2.0 * M_PER_IN


def roof_sheet(model: ResolvedModel, paper: tuple[float, float]) -> Scene | None:
    if not any(len(r.footprint) >= 3 for r in model.roofs):
        return None
    vx, vy, vw, vh = viewport_box(paper)
    held = view_scale()
    drawn, marks = None, set()
    rung = held or ARCH_SCALES[0]
    for rung in (held,) if held else (*ARCH_SCALES, *ENG_SCALES):
        drawn, marks = _drawn(model, rung[0])
        x0, y0, x1, y1 = _bounds(drawn)
        if (x1 - x0) / drawn.per <= vw - _TABLES_IN and (y1 - y0) / drawn.per <= vh - CAPTION_IN:
            break
    assert drawn is not None
    x0, y0, x1, y1 = _bounds(drawn)
    w, h = (x1 - x0) / drawn.per, (y1 - y0) / drawn.per
    if held is not None:
        frame = Frame(paper=paper, viewport=(0.0, 0.0, w, h), scale=rung[0],
                      scale_label=rung[1], center=((x0 + x1) / 2, (y0 + y1) / 2))
        return Scene(name="roof-plan", nodes=tuple(drawn.finished()), frame=frame)
    origin, per = (vx, vy + vh - h), drawn.per

    def model_at(x: float, y: float) -> tuple[float, float]:
        return x0 + (x - origin[0]) * per, y0 + (y - origin[1]) * per

    left, right, top = vx + w + _GAP_IN, vx + vw, vy + vh
    key = Canvas(rung[0])
    size = _key(key, model_at(left, top), marks)
    pieces = _tables(model, paper, (left, content_box(paper)[1] + 0.1, right, top), size)
    frame = Frame(paper=paper, viewport=(vx, vy, vw, vh), scale=rung[0], scale_label=rung[1],
                  center=model_at(vx + vw / 2, vy + vh / 2))
    return Scene(name="roof-plan", nodes=(*drawn.finished(), *key.finished()), frame=frame,
                 paper_schedules=pieces)


def _bounds(c: Canvas):
    found = c.bounds()
    assert found is not None
    return found


def _tables(model: ResolvedModel, paper, rect, key) -> tuple:
    """The tables beside the key, under the north arrow."""
    from typehaus.emit.draw.schedules.paged_tables import Area, paginate

    x0, y0, x1, y1 = rect
    arrow = (x1 - 0.9, y1 - 0.9, x1 + 0.2, y1 + PAD_IN)
    avoid = tuple(r for r in (keep_out(paper), arrow) if r is not None)
    area = Area(x0, y0, x1, y1 - max(key[1], 0.9) - 0.3, avoid=avoid)
    blocks = roof_blocks(model)
    while blocks:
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
        _outline(c, roof)
    for gutter in union_parts([s for s in solids if s[0] == "gutter"]):
        c.fill(gutter, GUTTER_FILL)
        c.line(list(gutter.exterior.coords), DRAIN, LIGHT, soft=2.0)
        marks.add("gutter")
    for kind, shape in solids:
        if kind == "downspout":
            at = shape.centroid
            ring = box(at.x - 0.06 * c.per, at.y - 0.06 * c.per, at.x + 0.06 * c.per,
                       at.y + 0.06 * c.per)
            c.fill(ring, "#111111")
            c.keep_clear(ring, 1000.0)
            marks.add("downspout")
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
        _solar(c, model)
        marks.add("solar")
    vents = _vent_ends(model)
    for at, _system, _top in vents:
        c.keep_clear(at.buffer(0.09 * c.per), 1000.0)
    for roof in roofs:
        _slopes(c, model, roof)
    for roof in sorted(roofs, key=lambda r: r.surface_area_m2):
        _name(c, model, roof)
    marks |= _vents(c, vents, roofs)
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
        for member in roof.members:
            if member.category == "gutter":
                a, b = to_in(member.p0[:2]), to_in(member.p1[:2])
                gutters.append(LineString([a, b]).buffer(1.5, cap_style=2))
        for solid in model.solids:
            if solid.category != "gutter" or len(solid.outline) < 3 \
                    or abs(solid.z1_m - roof.eave_z_m) > _NEAR_IN * M_PER_IN:
                continue
            shape = Polygon([to_in(p) for p in solid.outline]).buffer(0)
            if shape.distance(ring) < _NEAR_IN / 2:
                gutters.append(shape)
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


def _outline(c: Canvas, roof: ResolvedRoof) -> None:
    if roof.host_roof is None:
        c.line([to_in(p) for p in roof.footprint], ROOF, CUT, closed=True, soft=20.0)
        edge = [to_in(p) for p in (*roof.footprint, roof.footprint[0])]
        c.keep_clear(LineString(edge).buffer(0.05 * c.per), 40.0)
        if roof.form in RIDGE_FORMS:
            c.line([to_in(p) for p in ridge_line(roof)], ROOF, CUT_HEAVY, soft=20.0)
    else:
        for plane in roof.planes:
            c.line([to_in(p) for p in plane.outline], ROOF, CUT, closed=True, soft=3.0)
    for junction in roof.junctions:
        if junction.kind == "valley":
            c.line([to_in(junction.p0[:2]), to_in(junction.p1[:2])], ROOF, CUT_HEAVY, soft=6.0)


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


def _solar(c: Canvas, model: ResolvedModel) -> None:
    rings = [Polygon([to_in(p[:2]) for p in panel.corners_top]) for panel in model.solar_panels]
    for ring in rings:
        c.fill(ring, PV_FILL)
        c.line(list(ring.exterior.coords), SOLAR, REFERENCE, soft=0.2)
    for group in polygons(union_all([r.buffer(3.0, join_style=2) for r in rings])):
        inside = [p for p, r in zip(model.solar_panels, rings, strict=True)
                  if group.contains(r.centroid)]
        c.line(list(group.buffer(-3.0, join_style=2).exterior.coords), SOLAR, PROFILE, soft=1.0)
        lines = [("SOLAR PANELS", NOTE),
                 (f"{len(inside)} AT {inside[0].watts:g} W" if len({p.watts for p in inside}) == 1
                  else f"{len(inside)} PANELS", NOTE)]
        size = _stack_size(c, lines)
        found = c.best(size, _grid(c, group, *size))
        if found is not None and found[1] < 1000.0:
            _stack(c, found[0], lines)
        else:
            at = group.representative_point()
            leader(c, (at.x, at.y), lines)


def _vent_ends(model: ResolvedModel) -> list[tuple[Point, str, float]]:
    """Each plumbing and radon vent's open end, its system and the height of its top."""
    systems = {f"{run.tag}-{system.value}-TERM": system.value
               for run in model.plan.elements_of_kind("VentRun") for system in run.systems}
    return [(Polygon([to_in(p) for p in solid.outline]).centroid, systems[solid.tag], solid.z1_m)
            for solid in model.solids if solid.tag in systems and len(solid.outline) >= 3]


def _vents(c: Canvas, vents, roofs) -> set[str]:
    """Through a roof, or up outside a wall."""
    drawn = set()
    for at, system, top in vents:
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
        ("below", "Wall below", lambda: c.line([(a, y), (b, y)], BELOW, LIGHT,
                                               linetype="DASHED")),
        ("gutter", "Gutter", lambda: swatch(GUTTER_FILL, DRAIN)),
        ("downspout", "Downspout", lambda: c.fill(box(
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
