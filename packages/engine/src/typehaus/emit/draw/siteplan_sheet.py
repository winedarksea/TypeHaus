"""The printed C-101: the lot, what is built on it, and the facts a zoning reviewer reads.

``siteplan.build_site_plan`` stays the bare geometry the DXF set and the viewer draw.
"""

from __future__ import annotations

import logging
import math

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import NAME, NOTE, TAG, Canvas, polygons
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.sheet_geometry import viewport_box
from typehaus.emit.draw.site_metrics import OPEN_ROOF, buildings, lot_line_dimensions
from typehaus.emit.draw.siteplan_annotate import (
    _nearest_point_to_edge,
    _offset_edge,
    _project_onto_segment,
)
from typehaus.emit.draw.siteplan_facts import (
    EROSION_WORDS,
    driveway_width_m,
    elevation,
    site_notes,
    site_tables,
    surface_words,
    unnamed,
)
from typehaus.emit.draw.siteplan_ground import (
    BUILDING,
    HOUSE_TINT,
    LOT,
    PAVED_TINT,
    PAVING,
    SETBACK,
    draw_shape,
    erosion,
    key,
    plant_names,
    planting,
    ring_in,
    slopes,
    spots,
    utilities,
    water,
)
from typehaus.emit.draw.siteplan_topo import contours_shown
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.trade_sheet import glyphs
from typehaus.emit.draw.trade_sheet.place import Labels, along
from typehaus.emit.draw.trade_sheet.sheet import Drawn, compose
from typehaus.model.project import Site
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, union_all

_LOG = logging.getLogger(__name__)

_BESIDE_IN = 10.0       #: paper the tables keep
_CAPTION_IN = 0.7
_ALONG = tuple(t / 20.0 for t in range(3, 18))


def site_sheet(model: ResolvedModel) -> Scene:
    """The ``SceneFn`` of C-101, at the largest scale that leaves its tables their paper."""
    paper = current_paper()
    _vx, _vy, vw, vh = viewport_box(paper)
    for beside in (_BESIDE_IN, _BESIDE_IN * 0.7, 0.0):
        for rung in ARCH_SCALES:
            c, drawn = _draw(model, rung[0]) if _might_fit(model, rung[0], vh) else (None, None)
            if c is None:
                continue
            x0, y0, x1, y1 = c.bounds() or (0.0, 0.0, 1.0, 1.0)
            if (x1 - x0) / c.per <= vw - beside and (y1 - y0) / c.per <= vh - _CAPTION_IN:
                return compose("site-plan", rung, paper, c, drawn, None)
    from typehaus.emit.draw.siteplan import build_site_plan

    lost = ", ".join(t.title for t in site_tables(model, model.plan.project.site))
    report(_LOG, "lost", f"the notes, {lost}", "the lot fits no standard scale",
           "site plan: the lot fits no standard scale on this paper, so the sheet prints "
           "without its notes and these tables: %s", lost)
    return build_site_plan(model)


def _might_fit(model: ResolvedModel, scale: float, vh: float) -> bool:
    ys = [p.xy_m[1] for p in model.plan.project.site.parcel]
    return not ys or (max(ys) - min(ys)) / M_PER_IN * scale / 12.0 <= vh - _CAPTION_IN


def _inches(polygon):
    from shapely.affinity import scale

    return scale(polygon, 1.0 / M_PER_IN, 1.0 / M_PER_IN, origin=(0, 0))


def _draw(model: ResolvedModel, scale: float) -> tuple[Canvas, Drawn]:
    site = model.plan.project.site
    c, out = Canvas(scale), Drawn(title="SITE PLAN NOTES")
    built = buildings(model)
    covered = union_all([_inches(b.footprint) for b in built])
    _lot(c, model, site)
    if contours_shown(site):
        for contour in site.contours:
            c.line([to_in(p.xy_m) for p in contour.points], "C-TOPO-MINR", REFERENCE, soft=0.5)
    basins = planting(c, model)
    paved = _paving(c, model, site, covered)
    court = _outworks(c, model, covered)
    for building in built:
        open_roof = building.label == OPEN_ROOF
        draw_shape(c, _inches(building.footprint), BUILDING, PROFILE if open_roof else CUT,
               None if open_roof else HOUSE_TINT, "DASHED" if open_roof else "CONTINUOUS", 9.0)
    for roof in model.roofs:
        if len(roof.footprint) >= 3:
            draw_shape(c, ring_in(roof.footprint), "A-ANNO-SYMB", REFERENCE, None, "HIDDEN", 1.0)
    drains = water(c, model, covered)
    buried = utilities(c, site)
    controls = erosion(c, site)
    labels = Labels(c)
    roofed = covered.buffer(1.0)
    _setback_dims(c, model, site)
    spots(c, labels, site)
    falls = slopes(c, labels, model, site)
    _building_names(c, labels, model, built)
    for surface, shape in paved:
        words = surface_words(surface.label)
        if difference(shape, roofed).area < 0.4 * shape.area:
            continue
        lines = [words.upper()]
        if surface.kind == "driveway":
            width = driveway_width_m(site, surface)
            if width:
                lines.append(f"{feet_inches(width)} WIDE")
        labels.near(_inside(shape), lines, clear_in=0.03)
    for shape, words in court:
        labels.near(_inside(shape), words, clear_in=0.02)
    for basin in basins:
        labels.near(_inside(basin[0]), basin[1], clear_in=0.03)
    for kind, path in buried:
        a, b = max(zip(path, path[1:], strict=False), key=lambda leg: math.dist(*leg))
        if math.dist(a, b) > 1.3 * c.size(kind, NOTE)[0]:      # beside its own line, read along
            meters = [(p[0] * M_PER_IN, p[1] * M_PER_IN) for p in (a, b)]
            _beside(c, *meters, kind, 0.09, NOTE, LOT, spots=_ALONG)
        else:
            labels.near(along(path, c.per), kind, clear_in=0.04, style=NOTE)
    for at, words in drains:
        labels.near([at], words, clear_in=0.08, style=NOTE)
    for control, path in controls:
        labels.near(along(path, c.per) if len(path) > 1 else path,
                    EROSION_WORDS.get(control.kind, control.kind.replace("_", " ")).upper(),
                    clear_in=0.05, style=NOTE)
    plant_names(labels, model)
    if site.benchmark is not None:
        at = to_in(site.benchmark.position.xy_m)
        r = 0.07 * c.per
        glyphs.closed(c, [(at[0] - r, at[1] - r), (at[0] + r, at[1] - r), (at[0], at[1] + r)],
                      "C-ANNO-BMRK", fill=glyphs.INK)
        labels.near([at], ["BENCHMARK", elevation(site.benchmark.elevation.meters)],
                    clear_in=0.1)
    out.key = key(site, bool(basins), bool(controls), bool(buried), falls, bool(drains))
    out.tables = site_tables(model, site)
    out.notes = site_notes(model, site)
    return c, out


def _inside(shape) -> list[tuple[float, float]]:
    x0, y0, x1, y1 = shape.bounds
    mid = shape.representative_point()
    out = [(mid.x, mid.y)]
    for t in (0.05, 0.2, 0.5, 0.8, 0.95):
        for at in ((mid.x, y0 + (y1 - y0) * t), (x0 + (x1 - x0) * t, mid.y)):
            if shape.covers(Point(at)):
                out.append(at)
    return out


# ------------------------------------------------------------------------- the lot
def _lot(c: Canvas, model: ResolvedModel, site: Site) -> None:
    parcel = [p.xy_m for p in site.parcel]
    if len(parcel) < 3:
        return
    c.line([to_in(p) for p in parcel], LOT, CUT, closed=True, linetype="PHANTOM", soft=30.0)
    record = "" if site.parcel_basis == "survey" else " (R)"
    for edge, length_ft, bearing in lot_line_dimensions(site):
        a, b = parcel[edge], parcel[(edge + 1) % len(parcel)]
        _beside(c, a, b, f"{length_ft:.2f}'{record} {bearing}", -0.16, TAG, LOT)
    for easement in site.easements:
        if len(easement.outline) >= 3:
            shape = ring_in([p.xy_m for p in easement.outline])
            draw_shape(c, shape, "C-PROP-EASE", PROFILE, None, "DASHED")
            at = shape.representative_point()
            c.text((at.x, at.y), f"{easement.kind.upper()} EASEMENT", TAG, layer="C-PROP-EASE")
    for street in site.streets:
        a, b = (parcel[(street.edge + i) % len(parcel)] for i in (0, 1))
        name = "STREET NAME: TO BE CONFIRMED" if unnamed(street.name) else street.name.upper()
        wide = (f", {street.right_of_way_ft:g}' RIGHT OF WAY" if street.right_of_way_ft
                else "")
        _beside(c, a, b, name + wide, -0.42, NAME, LOT)


def _beside(c: Canvas, a, b, text: str, off_in: float, style, layer: str,
            spots: tuple[float, ...] = (0.5,)) -> None:
    """Letter a line along itself, ``off_in`` of paper inside the ring; negative is outside."""
    (x0, y0), (x1, y1) = to_in(a), to_in(b)
    run = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / run * off_in * c.per, (x1 - x0) / run * off_in * c.per
    angle = math.degrees(math.atan2(y1 - y0, x1 - x0))
    angle = round((angle + 90.0) % 180.0 - 90.0, 3)       # read from the bottom or the right
    angle = 90.0 if angle == -90.0 else angle
    at = [(x0 + (x1 - x0) * t + nx, y0 + (y1 - y0) * t + ny) for t in spots]
    c.text(min(at, key=lambda p: c.cost(c.extent(p, text, style, rotation=angle))), text, style,
           rotation=angle, layer=layer)


def _setback_dims(c: Canvas, model: ResolvedModel, site: Site) -> None:
    """Each required line, and the distance the building really keeps."""
    parcel = [p.xy_m for p in site.parcel]
    if len(parcel) < 3:
        return
    corners = [p for wall in model.walls for p in wall.axis]
    for spec in site.setbacks:
        a, b = parcel[spec.edge % len(parcel)], parcel[(spec.edge + 1) % len(parcel)]
        need = spec.distance.meters
        line = _offset_edge(a, b, need)
        c.line([to_in(p) for p in line], SETBACK, PROFILE, linetype="DASHED", soft=4.0)
        # Lettered near one end, inside the required yard or clear of a narrow one.
        inboard = 0.11 if need / M_PER_IN / c.per < 0.4 else -0.11
        _beside(c, *line, f"{(spec.label or 'YARD').upper()} SETBACK {feet_inches(need)} MIN.",
                inboard, NOTE, SETBACK, spots=_ALONG)
        nearest = _nearest_point_to_edge(corners, a, b)
        if nearest is None:
            continue
        foot = _project_onto_segment(nearest, a, b)
        _dimension(c, to_in(foot), to_in(nearest), feet_inches(math.dist(nearest, foot)))


def _dimension(c: Canvas, p0, p1, text: str) -> None:
    span = math.dist(p0, p1)
    if span < 1.0:
        return
    c.line([p0, p1], "A-ANNO-DIMS", LIGHT, fixed=True)
    ux, uy = (p1[0] - p0[0]) / span, (p1[1] - p0[1]) / span
    t = 0.05 * c.per
    for x, y in (p0, p1):
        c.line([(x - (ux - uy) * t, y - (uy + ux) * t), (x + (ux - uy) * t, y + (uy + ux) * t)],
               "A-ANNO-DIMS", 0.5, fixed=True)
    w, h = c.size(text, TAG)
    flat = abs(ux) > abs(uy)
    dx, dy = (0.0, h / 2.0 + 0.02 * c.per) if flat else (w / 2.0 + 0.05 * c.per, 0.0)
    spots = [(p0[0] + (p1[0] - p0[0]) * f + s * dx, p0[1] + (p1[1] - p0[1]) * f + s * dy)
             for f in (0.5, 0.35, 0.65, 0.2, 0.8) for s in (1, -1)]
    c.text(min(spots, key=lambda p: c.cost(c.extent(p, text, TAG))), text, TAG,
           layer="A-ANNO-DIMS")


# --------------------------------------------------------------------- built work
def _building_names(c: Canvas, labels: Labels, model: ResolvedModel, built) -> None:
    from typehaus.emit.draw.siteplan_facts import floor_level

    for building in built:
        shape = _inches(building.footprint)
        x0, y0, x1, y1 = shape.bounds
        level = floor_level(model, building)
        lines = [(building.label, NAME), (f"{building.area_ft2:,.0f} SF", TAG)]
        if level is not None:
            lines.append((level, TAG))
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0 + 0.17 * (len(lines) - 1) / 2.0 * c.per
        if building.label == OPEN_ROOF:
            labels.near(_inside(shape), f"{building.label}, {building.area_ft2:,.0f} SF",
                        clear_in=0.02, style=NOTE)
            continue
        for text, style in lines:
            c.text((x, y), text, style)
            y -= 0.17 * c.per


def _paving(c: Canvas, model: ResolvedModel, site: Site, covered) -> list:
    """Walks, drives and pads; each site surface with the shape left uncovered by a roof."""
    from typehaus.resolve.assembly_material import is_flatwork
    from typehaus.resolve.solid_categories import in_slab_family

    for solid in sorted(model.solids, key=lambda s: s.uid):
        if in_slab_family(solid.category) and len(solid.outline) >= 3 \
                and is_flatwork(model.plan, solid):
            shape = difference(ring_in(solid.outline), covered)
            holes = [getattr(model.plan.by_tag(tag), "outline", ())
                     for tag in getattr(model.plan.by_tag(solid.tag), "openings", ())]
            cut = [ring_in([p.xy_m for p in ring]) for ring in holes if len(ring) >= 3]
            draw_shape(c, difference(shape, union_all(cut)) if cut else shape, PAVING, LIGHT,
                   PAVED_TINT)
    out = []
    for surface in site.impervious_surfaces:
        if len(surface.outline) < 3:
            continue
        shape = ring_in([p.xy_m for p in surface.outline])
        draw_shape(c, difference(shape, covered), PAVING, LIGHT, PAVED_TINT)
        out.append((surface, shape))
    return out


def _outworks(c: Canvas, model: ResolvedModel, covered) -> list:
    """Decks, and walls standing outside every building: a court, a retaining run."""
    out = []
    decks = [ring_in(f.deck_outline) for f in model.floors if len(f.deck_outline) >= 3]
    outside = [p for p in polygons(difference(union_all(decks), covered.buffer(1.0)))
               if p.area > 20.0 * 144.0] if decks else []
    for part in outside:
        draw_shape(c, part, PAVING, PROFILE, PAVED_TINT)
        out.append((part, "DECK"))
    walls = []
    for wall in model.walls:
        line = LineString([to_in(p) for p in wall.axis])
        if line.length < 1.0 or covered.buffer(12.0).covers(line.centroid):
            continue
        thick = sum(layer.thickness_m for layer in wall.layers) / M_PER_IN
        walls.append(line.buffer(max(thick, 6.0) / 2.0, cap_style=2))
    if walls:
        standing = union_all(walls)
        draw_shape(c, standing, BUILDING, PROFILE, HOUSE_TINT, soft=6.0)
        for part in polygons(union_all([covered.buffer(9.0), *(w.buffer(6.0) for w in walls)])):
            for hole in part.interiors:
                inner = Polygon(hole)
                if inner.area > 60.0 * 144.0:
                    words = _court_words(model, inner)
                    if words:
                        out.append((inner, words))
    return out


def _court_words(model: ResolvedModel, shape) -> list[str]:
    """A walled yard by its own room's name, and its floor."""
    from typehaus.emit.draw.plan_labels import room_name

    named = [r for r in model.rooms if len(r.clear_face) >= 3
             and shape.covers(ring_in(r.clear_face).representative_point())]
    spots = [s.elevation.meters for s in model.plan.project.site.spot_elevations
             if shape.covers(Point(to_in(s.position.xy_m)))]
    if not named:
        floors = [e for s in model.plan.project.site.spot_elevations if s.kind != "grade"
                  and (e := s.elevation.meters) < -1.5
                  and shape.buffer(24.0).covers(Point(to_in(s.position.xy_m)))]
        beds = any(shape.covers(Point(to_in(p.position))) for p in model.plants)
        if floors and not beds:
            return ["SUNKEN COURT", f"FLOOR {elevation(min(floors))}"]
        return ["PLANTED BED"] if beds else []
    words = [room_name(model, named[0].tag)]
    if spots:
        words.append(f"FLOOR {elevation(min(spots))}")
    return words
