"""The drawing on C-101: the lot, what is built on it, and its labels, at one scale.

``siteplan.build_site_plan`` stays the bare geometry the DXF set and the viewer draw.
"""

from __future__ import annotations

import math

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw._shared import polygons
from typehaus.emit.draw.floor_sheet.canvas import NAME, NOTE, TAG, Canvas
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.open_items import item_ref
from typehaus.emit.draw.site_metrics import OPEN_ROOF, buildings, lot_line_dimensions
from typehaus.emit.draw.siteplan_beds import DROP, bed_drops
from typehaus.emit.draw.siteplan_dims import (
    ALONG,
    beside,
    beside_in,
    drive_dim,
    footprint_dims,
    setback_dims,
)
from typehaus.emit.draw.siteplan_facts import (
    DRIVE,
    EROSION_WORDS,
    elevation,
    floor_levels,
    site_notes,
    site_tables,
    surface_words,
    unnamed,
)
from typehaus.emit.draw.siteplan_frame import ring_in, shape_in, to_in
from typehaus.emit.draw.siteplan_ground import (
    BUILDING,
    HOUSE_TINT,
    LOT,
    PAVED_TINT,
    PAVING,
    ROOF_EDGE,
    draw_shape,
    erosion,
    key,
    plant_names,
    planting,
    slope_figures,
    slopes,
    spots,
    utilities,
    water,
)
from typehaus.emit.draw.siteplan_topo import contours_shown
from typehaus.emit.draw.trade_sheet import glyphs
from typehaus.emit.draw.trade_sheet.place import Labels, along
from typehaus.emit.draw.trade_sheet.sheet import Drawn
from typehaus.model.project import Site
from typehaus.resolve.assembly_material import is_flatwork
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, union_all

#: A pour higher than this over the finished ground's own depth is seen from above.
_SHALLOW_M = 0.45
_WALK_IN = 72.0      #: paving no wider than this is a walk
_PAVED_IN2 = 4.0 * 144.0


def draw_site(model: ResolvedModel, scale: float) -> tuple[Canvas, Drawn]:
    """The lot at ``scale``, turned as ``siteplan_frame`` says, and what goes beside it."""
    site = model.plan.project.site
    c, out = Canvas(scale), Drawn(title="SITE PLAN NOTES")
    built = buildings(model)
    covered = union_all([shape_in(b.footprint) for b in built])
    _lot(c, model, site)
    if contours_shown(site):
        for contour in site.contours:
            c.line([to_in(p.xy_m) for p in contour.points], "C-TOPO-MINR", REFERENCE, soft=0.5)
    basins = planting(c, model)
    paved = _paving(c, model, site, union_all(
        [Polygon(), *(shape_in(b.footprint) for b in built if b.label != OPEN_ROOF)]))
    court = _outworks(c, model, covered)
    for building in built:
        open_roof = building.label == OPEN_ROOF
        draw_shape(c, shape_in(building.footprint), BUILDING, PROFILE if open_roof else CUT,
               None if open_roof else HOUSE_TINT, "DASHED" if open_roof else "CONTINUOUS", 9.0)
    for roof in model.roofs:
        if len(roof.footprint) >= 3 and roof.host_roof is None:
            draw_shape(c, ring_in(roof.footprint), ROOF_EDGE, REFERENCE, None, "HIDDEN", 1.0)
    drains = water(c, model, covered)
    buried = utilities(c, site)
    controls = erosion(c, site)
    labels = Labels(c)
    roofed = covered.buffer(1.0)
    falls = slopes(c, model, site)
    setback_dims(c, model, site)
    footprint_dims(c, built)
    for words, shape in paved:
        if words == DRIVE:
            drive_dim(c, site, shape)
    _building_names(c, labels, model, built)
    spots(c, labels, site)
    slope_figures(labels, falls)
    for words, shape in paved:
        if difference(shape, roofed).area >= 0.4 * shape.area:
            labels.near(_inside(shape), words, clear_in=0.03)
    for shape, words in court:
        labels.near(_inside(shape), words, clear_in=0.02)
    for basin in basins:
        labels.near(_inside(basin[0]), basin[1], clear_in=0.03)
    if drops := bed_drops(model):
        labels.near([p for d in drops for p in _inside(shape_in(d.shape))],
                    ["PLANTED BED, NO GUARD", item_ref(DROP).upper()], clear_in=0.03)
    for kind, path in buried:
        _along(c, labels, path, kind, 0.04)
    for at, words in drains:
        labels.near([at], words, clear_in=0.08, style=NOTE)
    for control, path in controls:
        words = EROSION_WORDS.get(control.kind, control.kind.replace("_", " ")).upper()
        _along(c, labels, path, words, 0.05, roomy=2.5)
    plant_names(labels, model)
    if site.benchmark is not None:
        at = to_in(site.benchmark.position.xy_m)
        r = 0.07 * c.per
        glyphs.closed(c, [(at[0] - r, at[1] - r), (at[0] + r, at[1] - r), (at[0], at[1] + r)],
                      "C-ANNO-BMRK", fill=glyphs.INK)
        labels.near([at], ["BENCHMARK", elevation(site.benchmark.elevation.meters)],
                    clear_in=0.1)
    out.key = key(site, bool(basins), bool(controls), bool(buried), bool(falls), bool(drains),
                  model)
    out.tables = site_tables(model, site)
    out.notes = site_notes(model, site)
    return c, out


def _along(c: Canvas, labels: Labels, path, words: str, clear_in: float,
           roomy: float = 1.2) -> None:
    """Name a line beside its longest leg, read along it, or near it where that is too short."""
    legs = list(zip(path, path[1:], strict=False))
    a, b = max(legs, key=lambda leg: math.dist(*leg)) if legs else (path[0], path[0])
    if math.dist(a, b) > roomy * c.size(words, NOTE)[0]:
        beside_in(c, a, b, words, 0.09, NOTE, LOT, ALONG, either_side=True)
    else:
        first, _, last = words.rpartition(" ") if words.count(" ") > 1 else (words, "", "")
        labels.near(along(path, c.per) if legs else path, [w for w in (first, last) if w],
                    clear_in=clear_in, style=NOTE)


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
        beside(c, a, b, f"{length_ft:.2f}'{record} {bearing}", -0.16, TAG, LOT)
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
        beside(c, a, b, name + wide, -0.42, NAME, LOT)


# --------------------------------------------------------------------- built work
def _building_names(c: Canvas, labels: Labels, model: ResolvedModel, built) -> None:
    for building in built:
        shape = shape_in(building.footprint)
        x0, y0, x1, y1 = shape.bounds
        lines = [(building.label, NAME), (f"{building.area_ft2:,.0f} SF", TAG)]
        for words, at in floor_levels(model, building):
            floor, edge, where = words.upper().partition(" AT ")
            lines += [(f"{floor} EL. {at}", TAG), *([(f"AT {where}", TAG)] if edge else [])]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0 + 0.17 * (len(lines) - 1) / 2.0 * c.per
        if building.label == OPEN_ROOF:
            labels.near(_inside(shape), [building.label, f"{building.area_ft2:,.0f} SF"],
                        clear_in=0.02, style=NOTE)
            continue
        for text, style in lines:
            c.text((x, y), text, style)
            y -= 0.17 * c.per


def _paving(c: Canvas, model: ResolvedModel, site: Site, covered) -> list[tuple[str, BaseGeometry]]:
    """Walks, drives, pads and steps past every building, each with what to call it."""
    from typehaus.resolve.solid_categories import is_pour_slab

    grade = site.grade.meters if site.grade is not None else 0.0
    surfaces = [(surface_words(s.label).upper(), ring_in([p.xy_m for p in s.outline]))
                for s in site.impervious_surfaces if len(s.outline) >= 3]
    named = union_all([shape for _words, shape in surfaces]) if surfaces else Polygon()
    loose: dict[bool, list] = {True: [], False: []}
    for solid in sorted(model.solids, key=lambda s: (s.z1_m, s.uid)):
        if (len(solid.outline) < 3 or not is_pour_slab(solid.category)
                or solid.z1_m < grade - _SHALLOW_M):
            continue
        shape = difference(ring_in(solid.outline), covered)
        holes = [getattr(model.plan.by_tag(tag), "outline", ())
                 for tag in getattr(model.plan.by_tag(solid.tag), "openings", ())]
        if cut := [ring_in([p.xy_m for p in ring]) for ring in holes if len(ring) >= 3]:
            shape = difference(shape, union_all(cut))
        draw_shape(c, shape, PAVING, LIGHT, PAVED_TINT)
        loose[is_flatwork(model.plan, solid)].append((difference(shape, named), solid.z1_m))
    out = []
    for flat, found in loose.items():
        for part in polygons(union_all([shape for shape, _z in found])) if found else ():
            if part.area >= _PAVED_IN2:
                levels = {round(z, 2) for shape, z in found if shape.intersects(part)}
                out.append((paved_word(part, site, flat, len(levels)), part))
    for _words, shape in surfaces:
        draw_shape(c, difference(shape, covered), PAVING, LIGHT, PAVED_TINT)
    return [*((DRIVE if s.kind == "driveway" else words, shape) for s, (words, shape) in zip(
        [s for s in site.impervious_surfaces if len(s.outline) >= 3], surfaces, strict=True)),
            *out]


def paved_word(shape, site: Site, flat: bool, levels: int) -> str:
    """What to call concrete the site names no surface for, by where it lies and its shape."""
    if not flat:
        return "STEPS" if levels > 1 else "PAD"
    parcel = [p.xy_m for p in site.parcel]
    for street in site.streets if len(parcel) >= 3 else ():
        line = LineString([to_in(parcel[(street.edge + i) % len(parcel)]) for i in (0, 1)])
        if line.buffer(1.0).intersection(shape).area > 2.0 * _WALK_IN:
            return DRIVE
    box = shape.minimum_rotated_rectangle.exterior.coords
    return "WALK" if min(math.dist(a, b) for a, b in zip(box[:2], box[1:3], strict=True)) \
        <= _WALK_IN + 1.0 else "PAVING"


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
        walls += [ring_in(layer.polygon) for layer in wall.layers if layer.thickness_m > 1e-9]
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
