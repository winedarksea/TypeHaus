"""The dimensions on C-101: what a zoning reviewer scales off a lot if they are not there."""

from __future__ import annotations

import math

from shapely.geometry import LineString
from shapely.ops import nearest_points

from typehaus.emit.draw.floor_sheet.canvas import NOTE, TAG, Canvas
from typehaus.emit.draw.lineweights import LIGHT, PROFILE
from typehaus.emit.draw.site_metrics import OPEN_ROOF
from typehaus.emit.draw.siteplan_annotate import (
    _offset_edge,
    _project_onto_segment,
)
from typehaus.emit.draw.siteplan_facts import nearest_yard_wall
from typehaus.emit.draw.siteplan_frame import shape_in, to_in
from typehaus.emit.draw.siteplan_ground import BUILDING, SETBACK
from typehaus.emit.draw.typography import made_ft_in_m
from typehaus.model.project import Site
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import polygons
from typehaus.resolve.setbacks import main_setback_shapes

ALONG = tuple(t / 20.0 for t in range(3, 18))
_LEAST_EDGE_IN = 48.0      #: a shorter jog in a footprint takes no figure
_WIDEST_GAP_IN = 40.0 * 12.0
_DRIVE_IN = 48.0           #: how far inside the street line a drive is measured


def beside(c: Canvas, a, b, text: str, off_in: float, style, layer: str,
           spots: tuple[float, ...] = (0.5,)) -> None:
    """Letter the line ``a`` to ``b`` (plan metres) along itself, ``off_in`` of paper to its
    left; negative is its right."""
    beside_in(c, to_in(a), to_in(b), text, off_in, style, layer, spots)


def beside_in(c: Canvas, a, b, text: str, off_in: float, style, layer: str,
               spots: tuple[float, ...], either_side: bool = False) -> None:
    (x0, y0), (x1, y1) = a, b
    run = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / run * off_in * c.per, (x1 - x0) / run * off_in * c.per
    angle = math.degrees(math.atan2(y1 - y0, x1 - x0))
    angle = round((angle + 90.0) % 180.0 - 90.0, 3)       # read from the bottom or the right
    angle = 90.0 if angle == -90.0 else angle
    at = [(x0 + (x1 - x0) * t + s * nx, y0 + (y1 - y0) * t + s * ny)
          for s in ((1, -1) if either_side else (1,)) for t in spots]
    c.text(min(at, key=lambda p: c.cost(c.extent(p, text, style, rotation=angle))), text, style,
           rotation=angle, layer=layer)


def setback_dims(c: Canvas, model: ResolvedModel, site: Site) -> None:
    """Each required line, and the distance the building really keeps."""
    parcel = [p.xy_m for p in site.parcel]
    if len(parcel) < 3:
        return
    built = [shape_in(shape) for _tag, shape in main_setback_shapes(model)]
    for spec in site.setbacks:   # every line first: a figure steers clear of them all
        a, b = parcel[spec.edge % len(parcel)], parcel[(spec.edge + 1) % len(parcel)]
        need = spec.distance.meters
        line = _offset_edge(a, b, need)
        c.line([to_in(p) for p in line], SETBACK, PROFILE, linetype="DASHED", soft=4.0)
        # Lettered near one end, inside the required yard or clear of a narrow one.
        inboard = 0.11 if need / M_PER_IN / c.per < 0.4 else -0.11
        beside(c, *line, f"{(spec.label or 'YARD').upper()} SETBACK {made_ft_in_m(need)} MIN.",
               inboard, NOTE, SETBACK, spots=ALONG)
    for spec in site.setbacks:
        a, b = parcel[spec.edge % len(parcel)], parcel[(spec.edge + 1) % len(parcel)]
        if (wall := nearest_yard_wall(model, a, b)) is not None:
            foot = _project_onto_segment(wall[0], a, b)
            dimension(c, to_in(foot), to_in(wall[0]), made_ft_in_m(wall[1]))
        edge = LineString([to_in(a), to_in(b)])
        if built:
            nearest = min(built, key=edge.distance)
            ends = _facing(c, edge, nearest)
            dimension(c, *ends, made_ft_in_m(math.dist(*ends) * M_PER_IN))


def dimension(c: Canvas, p0, p1, text: str) -> None:
    span = math.dist(p0, p1)
    if span < 1.0:
        return
    c.line([p0, p1], "A-ANNO-DIMS", LIGHT, fixed=True)
    ux, uy = (p1[0] - p0[0]) / span, (p1[1] - p0[1]) / span
    t = 0.05 * c.per
    for x, y in (p0, p1):
        c.line([(x - (ux - uy) * t, y - (uy + ux) * t), (x + (ux - uy) * t, y + (uy + ux) * t)],
               "A-ANNO-DIMS", LIGHT * 1.4, fixed=True)
    if not text:
        return
    w, h = c.size(text, TAG)
    flat = abs(ux) > abs(uy)
    dx, dy = (0.0, h / 2.0 + 0.02 * c.per) if flat else (w / 2.0 + 0.05 * c.per, 0.0)
    spots = [(p0[0] + (p1[0] - p0[0]) * f + s * dx, p0[1] + (p1[1] - p0[1]) * f + s * dy)
             for f in (0.5, 0.35, 0.65, 0.2, 0.8) for s in (1, -1)]
    c.text(min(spots, key=lambda p: c.cost(c.extent(p, text, TAG))), text, TAG,
           layer="A-ANNO-DIMS")


def footprint_dims(c: Canvas, built) -> None:
    """Each side of each building, lettered inside its own wall, and the ground between two."""
    walled = [shape_in(b.footprint) for b in built if b.label != OPEN_ROOF]
    for shape in walled:
        for part in polygons(shape):
            ring = list(part.simplify(1.0).exterior.coords)
            if len(ring) == 5 and abs(math.dist(*ring[:2]) - math.dist(*ring[2:4])) < 1.0:
                ring = ring[:3]                     # a rectangle's sides, once each
            inside = 0.12 if part.exterior.is_ccw else -0.12
            for a, b in zip(ring, ring[1:], strict=False):
                if math.dist(a, b) >= _LEAST_EDGE_IN:
                    beside_in(c, a, b, made_ft_in_m(math.dist(a, b) * M_PER_IN), inside, TAG,
                               BUILDING, (0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8))
    for i, one in enumerate(walled):
        for other in walled[i + 1:]:
            if 1.0 < one.distance(other) <= _WIDEST_GAP_IN:
                ends = _facing(c, one, other)
                dimension(c, *ends, made_ft_in_m(math.dist(*ends) * M_PER_IN))


def _facing(c: Canvas, one, other) -> tuple:
    """The shortest way from one building to the other, slid to the clearest ground."""
    a, b = (tuple(p.coords[0]) for p in nearest_points(one, other))
    (ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1) = one.bounds, other.bounds
    upright = min(ax1, bx1) - max(ax0, bx0) > min(ay1, by1) - max(ay0, by0)
    lo, hi = ((max(ax0, bx0), min(ax1, bx1)) if upright else (max(ay0, by0), min(ay1, by1)))
    spots = []
    for t in (0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8, 0.1, 0.9):
        s = lo + (hi - lo) * t
        way = LineString([(s, -1e6), (s, 1e6)] if upright else [(-1e6, s), (1e6, s)])
        ends = [tuple(p.coords[0]) for p in nearest_points(way.intersection(one),
                                                           way.intersection(other))]
        if abs(math.dist(*ends) - math.dist(a, b)) < 1.0:
            spots.append(ends)
    if hi <= lo or not spots:
        return a, b
    half = 0.25 * c.per
    return tuple(min(spots, key=lambda e: c.cost((
        min(e[0][0], e[1][0]) - half, min(e[0][1], e[1][1]) - half * (not upright),
        max(e[0][0], e[1][0]) + half, max(e[0][1], e[1][1]) + half * (not upright)))))


def drive_dim(c: Canvas, site: Site, shape) -> bool:
    """The width of a drive just inside the street line; ``shape`` is as drawn."""
    parcel = [p.xy_m for p in site.parcel]
    for street in site.streets if len(parcel) >= 3 else ():
        a, b = (parcel[(street.edge + i) % len(parcel)] for i in (0, 1))
        at = LineString([to_in(p) for p in _offset_edge(a, b, _DRIVE_IN * M_PER_IN)])
        across = at.intersection(shape)
        parts = [p for p in getattr(across, "geoms", (across,)) if p.length > 60.0]
        if parts:
            ends = list(max(parts, key=lambda p: p.length).coords)
            dimension(c, ends[0], ends[-1], made_ft_in_m(math.dist(ends[0], ends[-1]) * M_PER_IN))
            return True
    return False
