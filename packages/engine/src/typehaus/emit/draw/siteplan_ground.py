"""The ground on C-101: grades and falls, drainage, buried services, planting and the key."""

from __future__ import annotations

import math

from shapely.geometry import LineString, Polygon

from typehaus.emit.draw.floor_sheet.canvas import NOTE, Canvas, polygons
from typehaus.emit.draw.lineweights import CUT, LIGHT, PROFILE, REFERENCE
from typehaus.emit.draw.plan_window_wells import well_title
from typehaus.emit.draw.siteplan_beds import bed_outlines, pocket_points
from typehaus.emit.draw.siteplan_frame import ring_in, shape_in, to_in
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.trade_sheet import glyphs, marks
from typehaus.emit.draw.trade_sheet.place import Labels
from typehaus.emit.draw.trade_sheet.sheet import swatch
from typehaus.model.placeable_symbols._yard_hydrant_config import HYDRANT_SYMBOLS
from typehaus.model.project import Site
from typehaus.quantities import M_PER_IN
from typehaus.resolve.building_enclosures import foundation_enclosures
from typehaus.resolve.landscape import espalier_ring
from typehaus.resolve.lot_falls import paving_falls, spot_falls
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import difference, union_all

LOT, SETBACK, BUILDING, PAVING = "C-PROP", "C-PROP-SETB", "A-SITE-ROOF", "A-SLAB"
ROOF_EDGE = "A-ANNO-SYMB"
STORM, BASIN, PLANT, EROSION = "C-STRM-DRAN", "C-STRM-BIOR", "L-PLNT", "C-EROS"
SLOPE, SYMBOL = "C-TOPO-GRAD", "A-ANNO-SYMB"
HOUSE_TINT, PAVED_TINT, _BASIN_TINT = "#dcdcdc", "#f0f0f0", "#e2ecdf"
_OVER_PLANT = 8.0      #: and of a plant's circle or a buried drain
_OVER_ARROW = 60.0     #: what a label pays for an inch of an arrow it covers


def _plural(word: str) -> str:
    return word[:-1] + "IES" if word.endswith("RY") else word + "S"


def draw_shape(c: Canvas, polygon, layer: str, weight: float, tint: str | None = None,
           linetype: str = "CONTINUOUS", soft: float = 2.0) -> None:
    for part in polygons(polygon):
        if tint:
            c.fill(part, tint)
        for ring in (part.exterior, *part.interiors):
            c.line(list(ring.coords), layer, weight, linetype=linetype, soft=soft)


# ------------------------------------------------------------------ ground and water
def spots(c: Canvas, labels: Labels, site: Site) -> None:
    floor = site.grade.meters if site.grade is not None else 0.0
    for spot in site.spot_elevations:
        at, r = to_in(spot.position.xy_m), 0.05 * c.per
        if spot.kind == "grade":
            c.line([(at[0] - r, at[1]), (at[0] + r, at[1])], SYMBOL, LIGHT, fixed=True)
            c.line([(at[0], at[1] - r), (at[0], at[1] + r)], SYMBOL, LIGHT, fixed=True)
        else:
            glyphs.closed(c, glyphs.square(at, r * 0.8), SYMBOL, weight=LIGHT)
    for spot in site.spot_elevations:
        text = f"{spot.elevation.meters / 0.3048:+.1f}'".replace("+0.0", "0.0")
        labels.near([to_in(spot.position.xy_m)],
                    text if spot.kind == "grade" else
                    f"{'TOP' if spot.elevation.meters > floor else 'FLOOR'} {text}", clear_in=0.05,
                    style=NOTE)


_ARROW_IN = 0.32


def _arrow(c: Canvas, at, toward, length_in: float = _ARROW_IN) -> None:
    run = math.dist(at, toward)
    if run < 1e-6:
        return
    ux, uy = (toward[0] - at[0]) / run, (toward[1] - at[1]) / run
    n, h = length_in * c.per, 0.07 * c.per
    tip = (at[0] + ux * n, at[1] + uy * n)
    c.line([at, tip], SLOPE, PROFILE, fixed=True)
    c.fill(Polygon([tip, (tip[0] - ux * h - uy * h * 0.45, tip[1] - uy * h + ux * h * 0.45),
                    (tip[0] - ux * h + uy * h * 0.45, tip[1] - uy * h - ux * h * 0.45)]),
           glyphs.INK)
    c.keep_clear(LineString([at, tip]).buffer(h * 0.6), _OVER_ARROW)


def slopes(c: Canvas, model: ResolvedModel, site: Site) -> list:
    """Fall away from each foundation in the first ten feet, soil and paving, as arrows; the
    figure each takes, for :func:`slope_figures` once every arrow is down."""
    enclosures = foundation_enclosures(model)
    found = [(f.foot, f.at, f.slope) for f in spot_falls(site, enclosures)
             if f.spot.kind == "grade"]
    for paving in paving_falls(site, enclosures):
        ring = [p.xy_m for p in paving.surface.outline]
        if len(ring) >= 3:
            mid = Polygon(ring).representative_point()
            found.append(((mid.x, mid.y), paving.far, paving.slope))
    out = []
    for tail, tip, fall in found:
        at, toward = to_in(tail), to_in(tip)
        _arrow(c, at, toward)
        run = math.dist(at, toward) or 1.0
        out.append(([tuple(a + (b - a) / run * _ARROW_IN * t * c.per
                           for a, b in zip(at, toward, strict=True)) for t in (0.5, 1.0, 0.0)],
                    f"{fall * 100:.0f}%"))
    return out


def slope_figures(labels: Labels, falls: list) -> None:
    for spots_along, figure in falls:
        labels.near(spots_along, figure, clear_in=0.06, style=NOTE)


def _under_hydrants(model: ResolvedModel, tag: str) -> bool:
    """Whether a soakaway takes only hydrants' own drainage: the stone a barrel drains into."""
    types = {t.tag: t for t in model.plan.library.fixture_types}
    fed = [model.plan.by_tag(ref) for ref in getattr(model.plan.by_tag(tag), "inlet_refs", ())]
    return bool(fed) and all(
        getattr(types.get(getattr(f, "type_ref", "")), "plan_symbol", None) in HYDRANT_SYMBOLS
        for f in fed)


def water(c: Canvas, model: ResolvedModel, covered) -> list:
    """Downspouts, their buried pipes, drywells and area drains, outside the buildings."""
    out = []
    for solid in model.solids:
        category = (solid.category or "").lower()
        if len(solid.outline) < 3:
            continue
        shape = ring_in(solid.outline)
        if category == "leader_extension":
            draw_shape(c, difference(shape, covered), STORM, PROFILE, None, "DASHED",
                       _OVER_PLANT)
        elif category in ("drywell", "area_drain"):
            draw_shape(c, shape, STORM, PROFILE, glyphs.WHITE,
                   "DASHED" if category == "drywell" else "CONTINUOUS", 9.0)
            word = "AREA DRAIN"
            if category == "drywell":
                word = ("STONE BED UNDER YARD HYDRANT" if _under_hydrants(model, solid.tag)
                        else "DRYWELL")
            out.append(((shape.centroid.x, shape.centroid.y), word))
        elif category == "downspout":
            glyphs.closed(c, glyphs.square((shape.centroid.x, shape.centroid.y),
                                           0.045 * c.per), STORM, fill=glyphs.INK)
            out.append(((shape.centroid.x, shape.centroid.y), "DS"))
    for well in getattr(model, "window_wells", ()):
        draw_shape(c, ring_in(well.outer_ring), BUILDING, PROFILE)
        mid = ring_in(well.outer_ring).centroid
        out.append(((mid.x, mid.y), well_title(well)))
    return out


def utilities(c: Canvas, site: Site) -> list:
    out = []
    for line in site.utilities:
        path = [to_in(p.xy_m) for p in line.path]
        if len(path) < 2:
            continue
        c.line(path, f"C-UTIL-{line.kind.value.upper()}", PROFILE, linetype="CENTER", soft=5.0)
        glyphs.dot(c, to_in(line.entry.xy_m), 0.045, f"C-UTIL-{line.kind.value.upper()}")
        depth = f", {feet_inches(line.depth.meters)} DEEP" if line.depth is not None else ""
        out.append((f"{line.kind.value.upper()}{depth}", path))
    return out


def erosion(c: Canvas, site: Site) -> list:
    out = []
    for control in site.erosion_controls:
        path = [to_in(p.xy_m) for p in control.path]
        if len(path) > 1 and control.kind == "silt_fence":
            c.line(path, EROSION, 0.5, linetype="DASHED", soft=3.0)
        elif len(path) > 1:
            c.line(path, EROSION, PROFILE, linetype="CENTER", soft=3.0)
        elif path:
            glyphs.cross(c, path[0], layer=EROSION)
        if path:
            out.append((control, path))
    return out


# ------------------------------------------------------------------------ planting
def planting(c: Canvas, model: ResolvedModel) -> list:
    from typehaus.model.landscape import Plant, RainGarden, Trellis

    basins, beds = [], bed_outlines(model)
    for element in model.plan.all_elements():
        if isinstance(element, RainGarden):
            shape = ring_in([p.xy_m for p in element.outline])
            draw_shape(c, shape, BASIN, PROFILE, _BASIN_TINT)
            basins.append((shape, ["RAIN GARDEN",
                                   f'{element.ponding_depth.meters / M_PER_IN:g}" PONDING']))
        elif isinstance(element, Trellis):
            c.line([to_in(p.xy_m) for p in element.path], PLANT, PROFILE, soft=2.0)
    if beds:
        ground = union_all([shape.buffer(0.02) for _bed, shape in beds]).buffer(-0.02)
        draw_shape(c, difference(shape_in(ground), union_all(
            [Polygon(), *(basin.buffer(2.0) for basin, _words in basins)])), PLANT, LIGHT)
    specimens = {e.tag for e in model.plan.all_elements() if isinstance(e, Plant)}
    for plant in model.plants:
        at = to_in(plant.position)
        if plant.training == "espalier":
            draw_shape(c, ring_in(espalier_ring(plant)), PLANT, PROFILE, soft=_OVER_PLANT)
        elif plant.source_ref in specimens:
            c.line(glyphs.ring(at, plant.spread_m / M_PER_IN / 2.0), PLANT, PROFILE, closed=True,
                   soft=_OVER_PLANT)
        else:
            _dot(c, at)
    return basins


def plant_names(labels: Labels, model: ResolvedModel) -> None:
    """One label a kind on each side of the lot: the rest look alike."""
    from typehaus.model.landscape import Plant, Trellis

    named = {t.tag: t.common_name or t.botanical_name for t in model.plan.library.plant_types}
    trees = {t.tag for t in model.plan.library.plant_types if t.form == "tree"}
    specimens = {e.tag for e in model.plan.all_elements() if isinstance(e, Plant)}
    groups: dict[tuple, list] = {}
    for plant in model.plants:
        if plant.source_ref in specimens:
            word = marks.brief(named.get(plant.type_ref, "plant").split(",")[0])
            word += " tree" if plant.type_ref in trees and "tree" not in word.lower() else ""
            word = f"espaliered {word}" if plant.training == "espalier" else word
            groups.setdefault((word.upper(), round(plant.position[0])), []).append(plant)
    for (word, _x), plants in groups.items():
        # Off the circle, which is the plant's own spread.
        wide = max(0.0 if p.training == "espalier" else p.spread_m
                   for p in plants) / M_PER_IN / 2.0 / labels.c.per
        labels.near([to_in(p.position) for p in plants],
                    f"{len(plants)} {_plural(word)}" if len(plants) > 1 else word,
                    clear_in=wide + 0.03, style=NOTE)
    for element in model.plan.all_elements():
        if isinstance(element, Trellis):
            labels.near([to_in(p.xy_m) for p in element.path], "TRELLIS", clear_in=0.03,
                        style=NOTE)


def key(site: Site, basins: bool, erosion: bool, utilities: bool, slopes: bool,
        water: bool, model: ResolvedModel) -> list:
    rows = [(swatch(LOT, CUT, "PHANTOM", half_in=0.28), "Lot line")]
    if site.setbacks:
        rows.append((swatch(SETBACK, PROFILE, "DASHED"), "Required setback"))
    rows += [(_tinted(HOUSE_TINT), "Building, or wall standing alone"),
             (_tinted(PAVED_TINT), "Paving, pad, step or deck"),
             (swatch(ROOF_EDGE, REFERENCE, "HIDDEN"), "Edge of a roof above")]
    if basins:
        rows.append((_tinted(_BASIN_TINT), "Rain garden"))
    if bed_outlines(model):
        rows.append((_bed_sample, "Planting bed, one dot a plant"))
    if pocket_points(model):
        rows.append((_pocket_sample, "Planting pocket in the paving"))
    if list(model.plan.elements_of_kind("Trellis")):
        trained = any(p.training == "espalier" for p in model.plants)
        rows.append((swatch(PLANT, PROFILE, "CONTINUOUS"),
                     "Trellis; an espaliered tree is the flat bar on it" if trained
                     else "Trellis, posts and wires"))
    if utilities:
        rows.append((swatch("C-UTIL-SEWER", PROFILE, "CENTER"), "Buried utility, to its entry"))
    if any(s.kind == "grade" for s in site.spot_elevations):
        rows.append((_spot_sample, "Proposed finished grade"))
    if slopes:
        rows.append((lambda c, at: _arrow(c, (at[0] - 0.16 * c.per, at[1]), (at[0] + 1e3, at[1])),
                     "Fall away from the building"))
    if water:
        rows.append((lambda c, at: glyphs.closed(c, glyphs.square(at, 0.045 * c.per), STORM,
                                                 fill=glyphs.INK), "DS: downspout"))
        rows.append((_drain_sample, "Buried storm drain, both sides of the pipe"))
    if erosion:
        rows.append((swatch(EROSION, 0.5, "DASHED"), "Silt fence during construction"))
    return rows


def _tinted(tint: str):
    def sample(c: Canvas, at) -> None:
        w, h = 0.2 * c.per, 0.06 * c.per
        glyphs.closed(c, [(at[0] - w, at[1] - h), (at[0] + w, at[1] - h), (at[0] + w, at[1] + h),
                          (at[0] - w, at[1] + h)], BUILDING, weight=LIGHT, fill=tint)

    return sample


def _bed_sample(c: Canvas, at) -> None:
    w, h = 0.2 * c.per, 0.06 * c.per
    c.line([(at[0] - w, at[1] - h), (at[0] + w, at[1] - h), (at[0] + w, at[1] + h),
            (at[0] - w, at[1] + h)], PLANT, LIGHT, closed=True, fixed=True)
    for n in (-2, -1, 0, 1, 2):
        _dot(c, (at[0] + n * 0.075 * c.per, at[1]))


def _dot(c: Canvas, at) -> None:
    c.line(glyphs.ring(at, 0.012 * c.per, 6), "L-PLNT-SYMB", REFERENCE, closed=True, soft=0.05)


def _pocket_sample(c: Canvas, at) -> None:
    c.line(glyphs.ring(at, 0.08 * c.per), PAVING, LIGHT, closed=True, fixed=True)
    _dot(c, at)


def _drain_sample(c: Canvas, at) -> None:
    for up in (-0.025, 0.025):
        c.line([(at[0] - 0.2 * c.per, at[1] + up * c.per),
                (at[0] + 0.2 * c.per, at[1] + up * c.per)], STORM, PROFILE, linetype="DASHED",
               fixed=True)


def _spot_sample(c: Canvas, at) -> None:
    r = 0.05 * c.per
    c.line([(at[0] - r, at[1]), (at[0] + r, at[1])], SYMBOL, LIGHT, fixed=True)
    c.line([(at[0], at[1] - r), (at[0], at[1] + r)], SYMBOL, LIGHT, fixed=True)

