"""Solar panels on the printed roof plan, and how far each group stands from the roof's edges."""

from __future__ import annotations

import math

from shapely.geometry import MultiPoint, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import NOTE, TAG, Canvas
from typehaus.emit.draw.floor_sheet.labels import _grid, _stack, _stack_size
from typehaus.emit.draw.floor_sheet.outdoor import leader
from typehaus.emit.draw.lineweights import PROFILE, REFERENCE
from typehaus.emit.draw.roof_dimensions import RIDGE_FORMS, footprint_box, ridge_line
from typehaus.emit.draw.siteplan_dims import dimension
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.overlay import polygons, union_all

SOLAR, PV_FILL = "A-ROOF-SOLR", "#e4e4e4"
_LEAST_IN = 1.0


def _groups(model: ResolvedModel):
    """``(roof, outline, panels)`` for each block of panels laid together, model inches."""
    for roof in model.roofs:
        panels = [p for p in model.solar_panels if p.roof_ref == roof.tag]
        rings = [Polygon([to_in(p[:2]) for p in panel.corners_top]) for panel in panels]
        for group in polygons(union_all([r.buffer(3.0, join_style=2) for r in rings])) \
                if rings else ():
            yield roof, group, [p for p, r in zip(panels, rings, strict=True)
                                if group.contains(r.centroid)]


def solar(c: Canvas, model: ResolvedModel) -> None:
    for panel in model.solar_panels:
        ring = Polygon([to_in(p[:2]) for p in panel.corners_top])
        c.fill(ring, PV_FILL)
        c.line(list(ring.exterior.coords), SOLAR, REFERENCE, soft=0.2)
    for _roof, group, inside in _groups(model):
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


def solar_clearances(c: Canvas, model: ResolvedModel) -> None:
    for roof, _group, inside in _groups(model):
        _clearances(c, roof, inside)


def _clearances(c: Canvas, roof: ResolvedRoof, panels) -> None:
    """In plan, from the panels' own outline (their lean counts) to the ridge, eave and ends."""
    x0, y0, x1, y1 = MultiPoint([to_in(q[:2]) for p in panels
                                 for q in (*p.corners_bottom, *p.corners_top)]).bounds
    west, east, south, north = (v / M_PER_IN for v in footprint_box(roof))
    if roof.form in RIDGE_FORMS:
        (rx, ry), _end = ridge_line(roof)
        rx, ry = rx / M_PER_IN, ry / M_PER_IN
        if roof.ridge_direction == "x":
            south, north = (ry, north) if ry <= y0 else (south, ry) if ry >= y1 else (south, north)
        else:
            west, east = (rx, east) if rx <= x0 else (west, rx) if rx >= x1 else (west, east)
    for edge, panel in ((west, x0), (east, x1)):
        _place(c, [((edge, y0 + (y1 - y0) * t), (panel, y0 + (y1 - y0) * t)) for t in _SPOTS])
    for edge, panel in ((south, y0), (north, y1)):
        _place(c, [((x0 + (x1 - x0) * t, edge), (x0 + (x1 - x0) * t, panel)) for t in _SPOTS])


_SPOTS = (0.75, 0.25, 0.65, 0.35, 0.85, 0.15, 0.5)


def _place(c: Canvas, ways) -> None:
    """One dimension from a roof line to the panels; a narrow one is lettered on the panels."""
    span = math.dist(*ways[0])
    if span < _LEAST_IN:
        return
    text = feet_inches_8th(span)
    text = text.removeprefix("0'-") if span < 12.0 else text
    w, h = c.size(text, TAG)
    if span < 0.3 * c.per:
        (ax, ay), (bx, by) = way = ways[0]
        dimension(c, *way, "")
        off = (w if ay == by else h) / 2.0 + 0.09 * c.per
        c.text((bx + (bx - ax) / span * off, by + (by - ay) / span * off), text, TAG,
               layer="A-ANNO-DIMS")
        return

    def cost(way) -> float:
        (ax, ay), (bx, by) = way
        x, y, flat = (ax + bx) / 2.0, (ay + by) / 2.0, ay == by
        dx, dy = (0.0, h / 2.0 + 0.05 * c.per) if flat else (w / 2.0 + 0.09 * c.per, 0.0)
        line = c.cost((min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)))
        return line + min(c.cost(c.extent((x + s * dx, y + s * dy), text, TAG)) for s in (1, -1))

    dimension(c, *min(ways, key=cost), text)
