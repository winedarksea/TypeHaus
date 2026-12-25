"""Where the site earth sheet is cut away by the structures standing on it.

The translucent "site earth" plane is a single sheet at grade. Anything that has been
excavated out of the soil must punch a hole in it, or the sheet slices through the interior
spaces it should have been dug away for.

Slabs at or below grade displace soil, as do the walls and separation joints enclosing
below-grade floors. The shared earthwork outline includes that enclosure; slab footprints
alone leave a strip of fictitious soil between a sunken court and its house.

Consumers: the IFC site pad (``emit/ifc/site.py``), the serialized UI contract
(``server/model_json_document.py`` → ``site.earth_voids``), and the three.js site sheet.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import Polygon

from typehaus.resolve.model import ResolvedModel, ResolvedSolid, Ring
from typehaus.resolve.overlay import union_all
from typehaus.resolve.slab_clip import floor_outline
from typehaus.resolve.solid_categories import in_slab_family

# A slab-on-grade tops out level with the finished exterior grade, and rounding through
# feet → meters leaves it a hair either side. Treat that band as "at grade": the slab still
# sits in a hole that was dug for it.
EARTH_PLANE_SLAB_TOP_TOLERANCE_M = 0.02

# A rain garden's media sits in a dug basin; its rim ring is the depression in the sheet.
# Deliberately NOT an excavation floor for frost cover: a planted basin is backfilled soil.
_EARTH_DISPLACING_BASIN_CATEGORY = "rain_garden_media"
_MINIMUM_RING_VERTICES = 3


def site_grade_elevation_m(model: ResolvedModel) -> float:
    """Elevation of the site earth sheet (the authored grade; main-floor datum if absent)."""
    grade = model.plan.project.site.grade
    return grade.meters if grade is not None else 0.0


def earth_plane_void_rings(model: ResolvedModel) -> list[Ring]:
    """Plan rings the site earth sheet must be cut by, as disjoint outer boundaries.

    Slab footprints stack (a main-floor deck slab over the basement slab it shares a
    footprint with) and abut, so they are unioned first: ``IfcArbitraryProfileDefWithVoids``
    and the three.js ``Shape`` hole list both take *non-overlapping* inner rings, and a
    doubled hole reads there as no hole at all.
    """
    grade_z = site_grade_elevation_m(model)
    ceiling = grade_z + EARTH_PLANE_SLAB_TOP_TOLERANCE_M
    footprints = []
    for solid in sorted(model.solids, key=lambda item: item.uid):
        if not (in_slab_family(solid.category)
                or solid.category == _EARTH_DISPLACING_BASIN_CATEGORY):
            continue
        if solid.z1_m > ceiling:  # a raised deck sits *on* the earth, it does not displace it
            continue
        outline = floor_outline(model, solid)
        if len(outline) < _MINIMUM_RING_VERTICES:
            continue
        polygon = Polygon(outline)
        if polygon.is_valid and polygon.area > 0.0:
            footprints.append(polygon)
    # This is the enclosure kept clear of backfill, not the excavation's wider working
    # space or side slopes. Import here: earthwork_outline uses our floor classification.
    from typehaus.resolve.earthwork_outline import dug_outline

    enclosure = dug_outline(model)
    if enclosure is not None and not enclosure.is_empty:
        footprints.append(enclosure)
    for well in getattr(model, "window_wells", ()):  # an escape well is open to the sky
        polygon = Polygon(well.outer_ring)
        if polygon.is_valid and polygon.area > 0.0:
            footprints.append(polygon)
    if not footprints:
        return []
    merged = union_all(footprints)
    parts = merged.geoms if merged.geom_type == "MultiPolygon" else [merged]
    # Interior holes in the merged footprint are earth the excavation left standing, so only
    # the outer boundary of each part cuts the sheet.
    return [[(x, y) for (x, y) in part.exterior.coords[:-1]] for part in parts]


# How far an open excavation reaches sideways before it stops governing a footing's frost
# cover. IRC R403.1.4.1 measures the required depth from the **lowest adjacent finished
# grade** and never publishes a distance at which "adjacent" stops mattering, so this is a
# stand-in with a physical basis rather than a code citation: frost drives into the ground
# from every exposed face, so an excavation within roughly the frost depth of a footing has
# removed the soil column that was supposed to protect it. Callers pass their own profile's
# frost depth; this is the fallback for a profile that declares none.
DEFAULT_EXCAVATION_REACH_M = 42 * 0.0254


def _is_a_floor(model: ResolvedModel, solid: ResolvedSolid) -> bool:
    """Is this ``slab`` a surface something stands on, or a buried layer of the ground?

    A frost-protection wing is authored as a thin ``Slab`` because a horizontal band of rigid
    foam has no other element kind to be — ``Layer.extent`` measures from ``WALL_BASE`` /
    ``WALL_TOP`` / ``GRADE`` and is vertical-only, so it cannot describe a skirt reaching out
    sideways under a floor. Read as a floor, such a wing is a *lower* excavation floor than
    the garden slab it is buried under, and it would drop the derived grade another 3-1/2"
    for every footing beside it.

    An assembly says which it is: ``role="band"`` is the buried case. A slab with no
    assembly at all has said nothing and stays a floor, which is what keeps SL-SG-FLOOR —
    authored bare — the excavation floor it is.
    """
    if solid.assembly is None:
        return True
    assembly = model.plan.library.resolve_assembly(solid.assembly)
    return assembly is None or assembly.role != "band"


def _conditioned_room_footprint(model: ResolvedModel) -> Any | None:
    """Union of every conditioned room's clear face, in plan."""
    faces = []
    for room in model.rooms:
        if not room.conditioned or len(room.clear_face) < _MINIMUM_RING_VERTICES:
            continue
        polygon = Polygon(room.clear_face)
        if polygon.is_valid and polygon.area > 0.0:
            faces.append(polygon)
    return union_all(faces) if faces else None


def open_excavation_floors(model: ResolvedModel) -> list[tuple[str, Any, float]]:
    """``(tag, plan polygon, top elevation)`` for every open excavation floor below grade.

    Returned as a list rather than reduced to one number because the caller wants to name
    the surface that governed: "8" below the sunken-garden floor" is a finding an owner can
    act on; "8" below grade" is one they would read as fine. See :func:`_below_grade_floors`
    for what makes an excavation *open*.
    """
    return _below_grade_floors(model)[0]


def heated_floor_footprint(model: ResolvedModel) -> Any | None:
    """Union of the below-grade floor slabs that lie under conditioned rooms, or ``None``.

    The other half of the same split. Where :func:`open_excavation_floors` is the ground a
    footing beside it is measured *down from*, this is the ground a footing standing *on*
    it is sheltered by: an interior footing under a heated basement floor is "otherwise
    protected from frost" in IRC R403.1.4.1's own words, which is why nobody digs the
    columns of a heated basement 42" below its slab.
    """
    footprints = _below_grade_floors(model)[1]
    return union_all(footprints) if footprints else None


def _below_grade_floors(
    model: ResolvedModel,
) -> tuple[list[tuple[str, Any, float]], list[Any]]:
    """Split every below-grade slab into ``(open excavation floors, heated floors)``.

    A slab is the bottom of a hole — that is the doctrine the earth-plane void above runs
    on — but only some holes stay *open*. The basement slab is the floor of conditioned
    rooms: the soil beside its footings was replaced by a wall and backfilled against, so
    the ground surface over those footings is still the site grade plane. A below-grade slab
    with **no conditioned room over it** is the other case — the sunken garden — and it is
    open ground at its own elevation. Weather reaches it, frost drives down from it, and a
    footing beside it is measured from *that* surface, not from the plane 6'-6" above.
    """
    grade_z = site_grade_elevation_m(model)
    ceiling = grade_z - EARTH_PLANE_SLAB_TOP_TOLERANCE_M
    conditioned = _conditioned_room_footprint(model)
    open_floors: list[tuple[str, Any, float]] = []
    heated: list[Any] = []
    for solid in sorted(model.solids, key=lambda item: item.uid):
        if not in_slab_family(solid.category):
            continue
        if solid.z1_m >= ceiling:  # at or above grade — not an excavation that lowers grade
            continue
        outline = floor_outline(model, solid)
        if len(outline) < _MINIMUM_RING_VERTICES:
            continue
        if not _is_a_floor(model, solid):
            continue
        polygon = Polygon(outline)
        if not polygon.is_valid or polygon.area <= 0.0:
            continue
        if conditioned is not None and polygon.intersection(conditioned).area > 0.5 * polygon.area:
            heated.append(polygon)  # the floor of a heated room, not of a hole left open
            continue
        open_floors.append((solid.tag, polygon, solid.z1_m))
    open_floors += [(well.tag, Polygon(well.inner_ring), well.floor_z_m)  # a cast court (#191)
                    for well in getattr(model, "window_wells", ()) if well.cast is not None]
    return open_floors, heated


def local_grade_elevation_m(
    model: ResolvedModel,
    outline: Ring,
    reach_m: float = DEFAULT_EXCAVATION_REACH_M,
    floors: list[tuple[str, Any, float]] | None = None,
    sheltered_by: Any | None = None,
    stations: bool = True,
) -> tuple[float, str | None]:
    """The lowest exterior ground surface over or beside ``outline``, and what set it.

    ``stations=False`` skips the grade stations: a caller that knows the point is nearer a
    building than any station (where finished grade meets the site plane) passes it.

    ``(site grade, None)`` where nothing has been dug beside it, which is every footing in
    a house with no sunken court, walkout or window well — so this is a strict refinement of
    the single global plane, never a different answer for an undisturbed site.

    ``sheltered_by`` (normally :func:`heated_floor_footprint`) is the exception that keeps
    this from over-reaching *inward*. The Catlin basement's central spine footing sits 10"
    north of the sunken garden in plan and 9'-2" under a heated slab, and a bare distance
    test reads that 10" and lowers its grade by 6'-6". It is an interior footing inside the
    heated envelope; the excavation is on the far side of an insulated foundation wall from
    it, and no exterior ground surface is anywhere over it. Centroid rather than any
    overlap, because a perimeter footing straddles the line by half its width and belongs
    on the outside of it.
    """
    grade = site_grade_elevation_m(model)
    if len(outline) < _MINIMUM_RING_VERTICES:
        return grade, None
    here = Polygon(outline)
    if not here.is_valid or here.area <= 0.0:
        return grade, None
    # WHOLLY inside, not merely centred inside. A footing only stops being exposed to the
    # excavation beside it when no part of it reaches out from under the heated slab; the
    # spine footing this guard was written for is entirely inside and still is. Centroid
    # containment let a PERIMETER footing buy shelter by moving half its width inward:
    # nudging FT-B-S2/S3 2" north (to clear W-SG-BRKBM's isolation board) walked their
    # centroids from y=0 to y=+2", inside the slab, and their local grade jumped from the
    # sunken court's floor back to the site plane 6'-6" overhead — turning 3/4" of cover
    # into a reported 83" and PASSING the two footings the FPSF detail exists for. Silently,
    # at 0 FAIL. `contains(polygon)` shelters a strict subset of what the centroid did, so
    # it can only ever move a footing back INTO grading, never out of it.
    if sheltered_by is not None and sheltered_by.contains(here):
        return grade, None
    lowest, governing = grade, None
    for tag, polygon, top_m in (open_excavation_floors(model) if floors is None else floors):
        if top_m >= lowest:
            continue
        if here.distance(polygon) <= reach_m + 1e-9:
            lowest, governing = top_m, tag
    # The nearest station however far, and every one in reach: a nearer, higher one inside the
    # outline does not hide a lower one just off its edge.
    for station in ((nearest_grade_station(model, here), *(
            (label, z) for label, z, away in _lowered_stations(model, here)
            if away <= reach_m + 1e-9)) if stations else ()):
        if station is not None and station[1] < lowest:
            governing, lowest = station
    return lowest, governing


def _lowered_stations(model: ResolvedModel, here: Any) -> list[tuple[str, float, float]]:
    """``(label, elevation, distance from here)`` of each grade station below ``Site.grade``."""
    from shapely.geometry import Point

    grade = site_grade_elevation_m(model)
    out = []
    for index, spot in enumerate(model.plan.project.site.spot_elevations):
        if spot.kind == "grade" and spot.elevation.meters < grade:
            x_ft, y_ft = (value / 0.3048 for value in spot.position.xy_m)
            out.append((f"grade station {index} at ({x_ft:.1f}', {y_ft:.1f}')",
                        spot.elevation.meters, here.distance(Point(spot.position.xy_m))))
    return out


def nearest_grade_station(model: ResolvedModel, here: Any) -> tuple[str, float] | None:
    """``(label, elevation)`` of the grade station nearest ``here``, or ``None``.

    The second half of :func:`local_grade_elevation_m`. Excavation floors say where the
    ground has been dug away; grade stations say where the owner's finished yard sits, and
    on a site whose yard is a bench — flat at -3'-4", rising to the -2'-10" datum in the
    last few feet around each building — the two answers differ by half a foot over most
    of the lot. A retaining wall's exposure above grade is measured against the yard, not
    against the near-house plane it is thirty feet away from.

    Three disciplines, all inherited from the caller and all load-bearing:

    * **Clamped at the global plane.** A station reading ABOVE ``Site.grade`` is ignored
      here. The refinement is allowed to lower a local grade and never to raise one, so it
      can only ever make a finding more conservative — it cannot flip one to PASS.
    * **Degrades to the global plane.** Where nobody has authored a station there is no
      answer here, and the caller keeps ``Site.grade``. Interpolating a surface through
      three points thirty feet apart would be fiction with a number on it.
    * **``kind="grade"`` only.** A ``"structure"`` spot is the top of something standing on
      the ground — a court floor, a wall top — not a reading of the soil.

    Nearest station, not a triangulation. A contour type already exists for the surveyed
    case and is already drawn on the site plan; when a survey arrives, contours are the
    input and an interpolator built on design elevations is thrown away. These remain
    design elevations off the main-floor datum, not shots off a benchmark.
    """
    nearest = min(_lowered_stations(model, here), key=lambda s: s[2], default=None)
    return None if nearest is None else nearest[:2]


# --- the directional grade strip ---------------------------------------------------------
# How far out from a wall's exterior face to look for the ground surface that grades it.
# 18": a wall is graded by the soil against IT, and an excavation a foot and a half away is
# past the backfill wedge and no longer the surface heat leaves to.
_GRADE_STRIP_REACH_M = 18 * 0.0254
# What share of that strip an excavation floor must cover to be the grade there. A court
# floor clipping a corner of a thirty-foot wall's strip is not that wall's grade.
_GRADE_STRIP_MIN_OVERLAP = 0.10


def grade_strip(face_line: Any, outward: tuple[float, float],
                reach_m: float = _GRADE_STRIP_REACH_M) -> Any:
    """The strip of ground swept off a wall's exterior face, as a plan polygon.

    ``face_line`` is that face (or a probe line just off it) and ``outward`` a unit vector
    pointing away from the building. The strip is one-sided on purpose: a wall's grade is
    the soil on its *outside*, and a symmetric buffer reaches back through the wall into the
    room, where a court floor on the far side of the building would grade it.
    """
    coords = list(face_line.coords)
    far = [(x + outward[0] * reach_m, y + outward[1] * reach_m) for x, y in coords]
    ring = coords + list(reversed(far))
    polygon = Polygon(ring)
    return polygon if polygon.is_valid else polygon.buffer(0)


def strip_grade_elevation_m(
    model: ResolvedModel, strip: Any,
    floors: list[tuple[str, Any, float]] | None = None,
) -> tuple[float, str | None]:
    """The lowest exterior ground surface over ``strip``, and what set it.

    The sibling of :func:`local_grade_elevation_m` and the reason it has one: that function
    measures distance **radially**, which is right for frost (frost drives in from every
    exposed face) and wrong for a thermal ΔT (a wall is graded by the soil it is backfilled
    against, on one side). catlin's ``W-B-S1`` is collinear with the walkout and clips the
    sunken court's corner, so a radius cannot separate it from ``W-B-S2-FR`` — 0.148 m
    against 0.100 m — and a global plane buries 1.73 m of open-air walkout wall in soil ΔT,
    a 3.7× understatement on exactly the walls the envelope scope has just added. The strip
    separates them by about 25×.

    Never raises a grade: an excavation only lowers one, and
    :func:`nearest_grade_station` is already clamped at ``Site.grade``.
    """
    grade = site_grade_elevation_m(model)
    if strip is None or strip.is_empty or strip.area <= 0.0:
        return grade, None
    lowest, governing = grade, None
    for tag, polygon, top_m in (open_excavation_floors(model) if floors is None else floors):
        if top_m >= lowest:
            continue
        if strip.intersection(polygon).area / strip.area >= _GRADE_STRIP_MIN_OVERLAP:
            lowest, governing = top_m, tag
    # The nearest station however far, and every one standing in the strip: two at no distance
    # tie, and the lower of them is the ground there.
    for station in (nearest_grade_station(model, strip), *(
            (label, z) for label, z, away in _lowered_stations(model, strip) if away <= 1e-9)):
        if station is not None and station[1] < lowest:
            governing, lowest = station
    return lowest, governing
