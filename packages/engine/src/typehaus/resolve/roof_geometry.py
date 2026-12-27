"""Shared roof-plane math for ``ToRoof`` walls and ``FollowRoof`` rooms.

Also owns the *final* elevation of a roof plane. A truss roof's deck is anchored on its
heel at the outside face of bearing, and that has to happen before anything reads the plane — see
:func:`apply_truss_heel_lift`.
"""

from __future__ import annotations

import math
from dataclasses import replace

from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry

from typehaus.model.assembly import FramingSpec
from typehaus.model.enums import LayerFunction
from typehaus.model.refs import ToRoof
from typehaus.model.spatial import Roof
from typehaus.quantities import inch
from typehaus.resolve.coatings import layer_depth_m
from typehaus.resolve.framing.profiles import (
    cross_section,
    truss_chord_depth_m,
)
from typehaus.resolve.framing.truss_heel import truss_heel_height_m
from typehaus.resolve.geometry import polygon_area
from typehaus.resolve.model import ResolvedModel, ResolvedRoof, ResolvedWall
from typehaus.resolve.overlay import difference, union_all
from typehaus.resolve.roof_bearing import RoofBearing, resolved_bearings


def roof_slope_coordinate(roof: ResolvedRoof, point: tuple[float, float]) -> float:
    """The plan coordinate the roof's slope runs along — perpendicular to the ridge."""
    return point[1] if roof.ridge_direction == "x" else point[0]


def roof_slope_extent(roof: ResolvedRoof) -> tuple[float, float]:
    """The footprint's ``(low, high)`` along the slope axis — the plane's own domain."""
    axis = 1 if roof.ridge_direction == "x" else 0
    values = [item[axis] for item in roof.footprint]
    return (min(values), max(values))


def roof_slope_factor(roof: ResolvedRoof) -> float:
    """``hypot(1, pitch)`` — what turns a *perpendicular* offset into a *vertical* one.

    An assembly's layers are stacked perpendicular to the plane they clad; an elevation is
    measured straight up. On a 4:12 the two differ by 5.4%, which is nothing on a wall and
    most of a layer on a roof: the whole stack over catlin's deck is 7.9" deep, so drawing
    its bands at their perpendicular offsets lands the vent-mat intake a third of an inch
    low — on the underlayment below it. ``houses/catlin/params/roof_trim.py`` has carried a
    hand-written copy of this number since the eave water chain was authored; this is the
    one the drawing side reads.
    """
    low, high = roof_slope_extent(roof)
    span = high - low
    if span <= 1e-9:
        return 1.0
    run = span if roof.form == "shed" else span / 2.0
    if run <= 1e-9:
        return 1.0
    return math.hypot(1.0, (roof.ridge_z_m - roof.eave_z_m) / run)


def roof_ridge_coordinate(roof: ResolvedRoof) -> float | None:
    """Where the ridge falls on the slope axis, or ``None`` for a shed (it has no fold).

    A section that crosses the ridge has to break its band lines there or the polygon
    short-cuts the peak.
    """
    if roof.form == "shed":
        return None
    low, high = roof_slope_extent(roof)
    return (low + high) / 2.0


def roof_plane_z(roof: ResolvedRoof, coordinate: float, *, clamp: bool = False) -> float:
    """Roof-plane elevation at a slope-axis ``coordinate`` (see :func:`roof_slope_coordinate`).

    The single copy of the roof plane's equation. ``clamp`` decides what happens *outside*
    the footprint on a gable: clamped, the plane flattens at the eave elevation (what a
    headroom or vent-termination query wants — there is no roof out there); unclamped, it
    keeps falling, which is what a layer band offset proud of the eave needs so its drip
    edge stays on the slope instead of kinking flat. A shed extrapolates either way; it has
    only one plane, so there is no ridge to fold about.

    Three modules had their own transcription of this: ``geometry_roofs._plane_z`` (the
    unclamped one), ``section._emit_roof_cut``'s ``z_at`` closure and
    ``joints._roof_underside_line``'s ``z_top``. They agreed by luck, not by construction.
    """
    low, high = roof_slope_extent(roof)
    span = high - low
    if span <= 1e-9:
        return roof.eave_z_m
    if roof.form == "shed":
        return roof.eave_z_m + (coordinate - low) / span * (roof.ridge_z_m - roof.eave_z_m)
    midpoint = (low + high) / 2.0
    ratio = 1.0 - abs(coordinate - midpoint) / (span / 2.0)
    if clamp:
        ratio = max(0.0, ratio)
    return roof.eave_z_m + ratio * (roof.ridge_z_m - roof.eave_z_m)


def roof_height_at(roof: ResolvedRoof, point: tuple[float, float]) -> float:
    """Return the exterior roof-plane elevation at a plan-frame point."""
    return roof_plane_z(roof, roof_slope_coordinate(roof, point), clamp=True)


def roof_structure_framing(model: ResolvedModel, roof: ResolvedRoof) -> FramingSpec | None:
    """The ``FramingSpec`` on the roof assembly's STRUCTURE layer (``None`` if unframed)."""
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    if assembly is None:
        return None
    layer = next((ly for ly in assembly.layers
                  if ly.function is LayerFunction.STRUCTURE and ly.framing is not None), None)
    return layer.framing if layer is not None else None


def roof_structure_depth_m(model: ResolvedModel, roof: ResolvedRoof) -> float:
    """Depth of the roof's structural plane: chord depth for a truss, member depth else."""
    spec = roof_structure_framing(model, roof)
    if spec is None:
        return 0.0
    if spec.roof_frame == "truss":
        return truss_chord_depth_m(spec)
    return cross_section(spec.member).depth_m


def roof_structure_plumb_depth_m(model: ResolvedModel, roof: ResolvedRoof) -> float:
    """The structure's depth measured straight up: perpendicular depth x the slope factor.

    What an elevation subtracts. The perpendicular depth read vertically is 1.40" short on an
    11 7/8" joist at 6:12 (decision #109).
    """
    return roof_structure_depth_m(model, roof) * roof_slope_factor(roof)


def roof_underside_depth_m(model: ResolvedModel, roof: ResolvedRoof,
                           room_tag: str | None = None) -> float | None:
    """Plumb depth from the deck plane to the finished face under it; ``None`` if unframed.

    Structure plus ``room_tag``'s resolved ceiling lining (``model.ceilings``); no room is
    the bare structure an unfinished attic stands under.
    """
    if roof_structure_framing(model, roof) is None:
        return None
    ceiling = next((c for c in model.ceilings if c.room_ref == room_tag), None) \
        if room_tag else None
    lining = sum(layer_depth_m(model.plan.library, layer)
                 for layer in (ceiling.layers if ceiling is not None else ()))
    return roof_structure_plumb_depth_m(model, roof) + lining * roof_slope_factor(roof)


def roof_underside_at(model: ResolvedModel, roof: ResolvedRoof,
                      point: tuple[float, float]) -> float:
    """Underside of the roof structure at a plan point — what a wall below must reach."""
    return roof_height_at(roof, point) - roof_structure_plumb_depth_m(model, roof)


def roof_bearing_walls(model: ResolvedModel, roof: ResolvedRoof) -> tuple[RoofBearing, ...]:
    """The roof's resolved bearings — a wall, or a standalone ``Beam`` under a canopy.

    Named "walls" because every caller and every roof in the house predates the beam case.
    What comes back carries the two things the callers actually read, ``axis`` and ``z1_m``;
    a caller needing a wall's polygons must go through ``RoofBearing.wall`` and handle None.
    """
    element = model.plan.by_tag(roof.tag)
    if not isinstance(element, Roof):
        return ()
    return resolved_bearings(model, element.bearing_refs)


def roof_is_trussed(model: ResolvedModel, roof: ResolvedRoof) -> bool:
    """True when the roof's STRUCTURE layer is framed as a truss rather than as rafters.

    The one fact that decides whether a roof has a *ceiling plane* distinct from its deck:
    a truss's bottom chord is flat, so the finish and the insulation below it lie in a
    horizontal plane, while a rafter roof's lining follows the slope. Do not substitute
    ``deck_rise_m() is None`` for this — that returns None for an unframed roof too.
    """
    spec = roof_structure_framing(model, roof)
    return spec is not None and spec.roof_frame == "truss"


def roof_bearing_footprint(model: ResolvedModel,
                           roof: ResolvedRoof) -> tuple[tuple[float, float], ...] | None:
    """The roof's plan rectangle at the BEARING WALLS — the overhangs taken back off.

    ``ResolvedRoof.footprint`` is deliberately the *overhang-expanded* rectangle: it is the
    edge the deck, the roofing and the fascia run to, and it is also lapped out to clear the
    bearing wall's cladding (resolve/envelope.py). That is the right extent for everything
    bought by the roof surface — and the wrong one for anything that stops at the wall.
    A ceiling and its insulation stop at the wall. On catlin's garage the difference is not
    a rounding error: 26'-8" square with the 1'-4" eaves against 24'-0" square without, so
    billing a ceiling off the footprint orders 30% too much of it.

    Rebuilt from the bearing walls' axes rather than by subtracting the authored overhangs
    from ``footprint``, because the footprint also carries the cladding lap, and undoing two
    adjustments to recover a number the resolver already had is how the two drift apart.
    Returns None when the roof does not resolve two bearing walls — never a guess.
    """
    walls = roof_bearing_walls(model, roof)
    if len(walls) < 2:
        return None
    points = [point for wall in walls for point in wall.axis]
    xs, ys = [point[0] for point in points], [point[1] for point in points]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    if maxx - minx < 1e-6 or maxy - miny < 1e-6:
        return None
    return ((minx, miny), (maxx, miny), (maxx, maxy), (minx, maxy))


def roof_ceiling_area_m2(model: ResolvedModel, roof: ResolvedRoof) -> float | None:
    """Area of the plane a roof's ceiling finish and cavity insulation actually cover.

    Two different planes, decided by :func:`roof_is_trussed`:

    - a TRUSS roof ceilings out flat on the bottom chord, so the area is the bearing
      footprint as-is and the pitch never enters it;
    - a RAFTER roof carries its lining and its cavity up the slope, so the same footprint
      is multiplied by the slope factor — the identical ``sqrt(1 + (rise/run)^2)`` the
      resolver applies to the deck (resolve/envelope.py), just over the smaller rectangle.

    Neither is ``ResolvedRoof.surface_area_m2``, which is sloped *and* overhung and belongs
    to the deck. Returns None when the bearing footprint or the authored pitch is unknown.
    """
    footprint = roof_bearing_footprint(model, roof)
    if footprint is None:
        return None
    area = abs(polygon_area(list(footprint)))
    if roof_is_trussed(model, roof):
        return area
    element = model.plan.by_tag(roof.tag)
    if not isinstance(element, Roof):
        return None
    return area * math.sqrt(1.0 + (element.pitch.rise / element.pitch.run) ** 2)


def bearing_outside_face(roof: ResolvedRoof, bearing: RoofBearing) -> float:
    """The span coordinate of a bearing's OUTSIDE face of support — the one nearer its eave.

    A truss heel is measured there and the bottom chord ends there (decision #108).
    """
    axis = 1 if roof.ridge_direction == "x" else 0
    low, high = roof_slope_extent(roof)
    face_lo, face_hi = bearing.support_span(axis)
    return face_lo if bearing.axis[0][axis] < (low + high) / 2.0 else face_hi


def truss_heel_lift_m(model: ResolvedModel, roof: ResolvedRoof) -> float:
    """How far a truss roof's deck plane moves so its heel sits on every bearing. SIGNED.

    The heel is top of bearing to top of top chord at the outside face of bearing (SBCA,
    decision #108), so the deck must be ``plate top + heel`` there. The envelope stage sets
    the eave at the plate top at the footprint edge, which over a standard heel and a long
    tail is ABOVE that, so the plane can drop. Zero for a rafter roof or an unresolvable
    bearing line — never a guess.
    """
    spec = roof_structure_framing(model, roof)
    element = model.plan.by_tag(roof.tag)
    if spec is None or spec.roof_frame != "truss" or not isinstance(element, Roof):
        return 0.0
    walls = roof_bearing_walls(model, roof)
    if len(walls) < 2:
        return 0.0
    plate_top = max(wall.z1_m for wall in walls)
    needed = plate_top + truss_heel_height_m(spec, element.pitch)
    axis = 1 if roof.ridge_direction == "x" else 0

    def at_face(wall: RoofBearing) -> float:
        point = list(wall.axis[0])
        point[axis] = bearing_outside_face(roof, wall)
        return roof_height_at(roof, (point[0], point[1]))

    return max(needed - at_face(wall) for wall in walls)


def apply_truss_heel_lift(model: ResolvedModel) -> None:
    """Move every truss roof plane by its signed heel lift, during the *envelope* stage.

    Established here, before ``apply_to_roof_wall_tops``, so every downstream consumer —
    raked wall tops, ``FollowRoof`` ceilings, headroom, framing — reads the same final plane
    rather than a ``ToRoof`` wall raking to a pre-lift plane and missing it.
    """
    model.roofs = [
        roof if abs(lift := truss_heel_lift_m(model, roof)) < 1e-12
        else replace(roof, eave_z_m=roof.eave_z_m + lift, ridge_z_m=roof.ridge_z_m + lift)
        for roof in model.roofs
    ]


def apply_to_roof_wall_tops(model: ResolvedModel) -> None:
    """Resolve raked wall endpoints after roof envelopes have been established.

    Raking runs a wall up to the roof **deck** plane, which is right for a gable end
    (its sheathing really does reach the deck) and wrong for an interior partition: the
    plate would sit inside the full depth of the rafter above it. Those walls belong to
    ``partition_top.apply_partition_tops``, which runs straight after this and rakes them
    to the rafter *soffit* less a deflection gap — so they are handed over here rather
    than raked twice to two different planes. A wall a ridge beam bears on stops flat at
    the beam soffit (:func:`ridge_beam_soffits`), and one the rafters bear on at their seat.
    """
    from typehaus.resolve.framing.roof_rakes import rake_ladder_m, rake_plate_drop_m
    from typehaus.resolve.layer_bands import reband
    from typehaus.resolve.layout_lines import lines_by_wall
    from typehaus.resolve.partition import bearing_ref_tags, takes_a_deflection_gap
    from typehaus.resolve.rafter_seat import bearing_wall_top_m
    from typehaus.resolve.topology import site_grade_elevation_m_from_plan

    bearing_refs = bearing_ref_tags(model.plan)
    roofs = {roof.tag: roof for roof in model.roofs}
    soffits = ridge_beam_soffits(model)
    grade_m = site_grade_elevation_m_from_plan(model.plan)
    lines = lines_by_wall(model.layout_lines)
    resolved: list[ResolvedWall] = []
    for wall in model.walls:
        authored = model.plan.by_tag(wall.tag)
        top = getattr(authored, "top", None)
        if not isinstance(top, ToRoof) or top.roof_ref not in roofs:
            resolved.append(wall)
            continue
        if takes_a_deflection_gap(model, wall, bearing_refs):
            resolved.append(wall)
            continue
        roof = roofs[top.roof_ref]
        flat = soffits.get((top.roof_ref, wall.tag), bearing_wall_top_m(model, roof, wall))
        if flat is not None:
            # The ridge beam or the rafters bear ON this wall's top plate, so framing and
            # body both stop there. Flat: it runs along the ridge, where nothing rakes.
            resolved.append(replace(
                wall, z1_m=flat, top_z0_m=None, top_z1_m=None, plate_top_z_m=None,
                layers=reband(wall, wall.z0_m, flat, grade_m, lines.get(wall.tag)),
            ))
            continue
        start_top = roof_height_at(roof, wall.axis[0])
        end_top = roof_height_at(roof, wall.axis[1])
        # ``replace``, not a fresh ``ResolvedWall``: an explicit constructor silently
        # reverts every field it does not list to its default, and by this stage
        # ``extend_walls_to_foundation`` has already written ``plate_base_z_m`` on any
        # clad gable that got the rim drop. Framing, anchors and uplift all read it.
        resolved.append(replace(
            wall, z1_m=max(start_top, end_top),
            top_z0_m=start_top, top_z1_m=end_top,
            rake_plate_drop_m=rake_plate_drop_m(model, roof, wall),
            rake_ladder_m=rake_ladder_m(model, roof, wall),
        ))
    model.walls = resolved


def ridge_seat_plumb_m(model: ResolvedModel, roof: ResolvedRoof) -> float | None:
    """The joists' plumb depth when they BEAR on the ridge member, else ``None`` (hung)."""
    if getattr(model.plan.by_tag(roof.tag), "ridge_seat", "hung") != "bearing":
        return None
    return roof_structure_plumb_depth_m(model, roof)


def ridge_beam_top_m(roof: ResolvedRoof, beam_width_m: float,
                     bearing_plumb_m: float | None = None) -> float:
    """A ridge member's top: at the rafter underside on the centreline when they bear on it,
    else flush with the hung rafters' tops at its faces.

    The rafters are trimmed back half the beam's width, so the roof plane meets each face
    ``(width / 2) x pitch`` below the peak. A beam topped at the peak stands proud of them by
    that much (7/8" for 3 1/2" at 6:12), and the LSTA24 over each pair runs through its
    corners instead of across it.
    """
    if roof.form != "gable":
        return roof.ridge_z_m
    if bearing_plumb_m is not None:
        return roof.ridge_z_m - bearing_plumb_m
    pitch = math.sqrt(max(roof_slope_factor(roof) ** 2 - 1.0, 0.0))
    return roof.ridge_z_m - beam_width_m / 2.0 * pitch


def ridge_beam_soffits(model: ResolvedModel) -> dict[tuple[str, str], float]:
    """``(roof tag, wall tag) -> ridge beam soffit`` for each wall a rafter roof's ridge
    beam names in its ``bearing_refs``.

    The beam's top is fixed by the roof plane (:func:`ridge_beam_top_m`), so its soffit is
    known here, before framing. A truss roof carries its own ridge and has none.
    """
    from typehaus.resolve.framing.roof import _find_ridge_beams

    out: dict[tuple[str, str], float] = {}
    for roof in model.roofs:
        spec = roof_structure_framing(model, roof)
        if spec is not None and spec.roof_frame == "truss":
            continue
        for beam, _start, _end in _find_ridge_beams(model, roof):
            section = cross_section(beam.size)
            soffit = (ridge_beam_top_m(roof, section.width_m, ridge_seat_plumb_m(model, roof))
                      - section.depth_m)
            for ref in beam.bearing_refs:
                out[(roof.tag, ref)] = soffit
    return out


def roof_headroom_region(roof: ResolvedRoof, elevation_m: float,
                         threshold_m: float) -> Polygon:
    """The plan region under ``roof`` with at least ``threshold_m`` of height over ``elevation_m``.

    Gable roof halves are linear planes, so the qualifying region is a strip (or a
    half-plane, on a shed) — clipping against it keeps the answer exact for an arbitrary
    room polygon rather than relying on a display-resolution sample grid. The returned
    polygon is unbounded-ish: it is grown past the footprint on the non-slope axis, so a
    caller must intersect it with whatever area it is grading. An empty polygon means the
    roof never reaches the threshold.

    Measured to the roof PLANE — the deck top, not the ceiling anybody stands under. A
    caller that wants clear head must add :func:`roof_structure_plumb_depth_m` to its threshold;
    :func:`room_head_limited_area_m2` is the one that does.
    """
    xs = [item[0] for item in roof.footprint]
    ys = [item[1] for item in roof.footprint]
    extent = max(max(xs) - min(xs), max(ys) - min(ys)) + 1.0
    everywhere = Polygon([(min(xs) - extent, min(ys) - extent),
                          (max(xs) + extent, min(ys) - extent),
                          (max(xs) + extent, max(ys) + extent),
                          (min(xs) - extent, max(ys) + extent)])
    nowhere = Polygon()
    required_z = elevation_m + threshold_m
    low, high = (min(ys), max(ys)) if roof.ridge_direction == "x" else (min(xs), max(xs))
    rise = roof.ridge_z_m - roof.eave_z_m
    if rise <= 1e-9:
        return everywhere if roof.eave_z_m >= required_z else nowhere
    ratio = (required_z - roof.eave_z_m) / rise
    if ratio <= 0:
        return everywhere
    if ratio > 1:
        return nowhere
    midpoint = (low + high) / 2.0
    if roof.form == "shed":
        lo, hi = low + ratio * (high - low), high + extent
    else:
        lo, hi = low + ratio * (midpoint - low), high - ratio * (high - midpoint)
    if roof.ridge_direction == "x":
        return Polygon([(min(xs) - extent, lo), (max(xs) + extent, lo),
                        (max(xs) + extent, hi), (min(xs) - extent, hi)])
    return Polygon([(lo, min(ys) - extent), (hi, min(ys) - extent),
                    (hi, max(ys) + extent), (lo, max(ys) + extent)])


def roof_headroom_areas(room_ring: list[tuple[float, float]], roof: ResolvedRoof,
                        elevation_m: float, threshold_m: float) -> tuple[float, float]:
    """Return room area under ``roof`` and the part of it at/above a headroom threshold."""
    room = Polygon(room_ring).intersection(Polygon(roof.footprint))
    if room.is_empty:
        return (0.0, 0.0)
    region = roof_headroom_region(roof, elevation_m, threshold_m)
    if region.is_empty:
        return room.area, 0.0
    return room.area, room.intersection(region).area


# R304.3: floor area with a ceiling under 5'-0" "shall not be considered as contributing to
# the minimum required habitable area" — and the same 5'-0" is the line ANSI Z765 draws when
# it measures a sloped-ceiling storey. One constant, so the reported area and the code check
# cannot disagree about where a rake stops being floor.
MIN_COUNTABLE_HEAD_M = inch(60).meters


def room_countable_polygon(model: ResolvedModel,
                           ring: list[tuple[float, float]] | BaseGeometry,
                           elevation_m: float,
                           threshold_m: float = MIN_COUNTABLE_HEAD_M) -> BaseGeometry:
    """The part of ``ring`` (a ring or a floor polygon) with ``threshold_m`` of head.

    Floor is what gets sheathed and heated; under a raking roof that is not usable room
    (catlin's attic pocket: 134 sf of deck, 5'-3" of head at best). Head is measured to the
    roof's UNDERSIDE (plumb structure depth off the plane). Each roof's low part is cut by
    polygon difference, so overlapping roofs never double count. Floor no roof covers is
    kept: a deck or soffit overhead is ``ResolvedRoom.clear_height_m``'s question.
    """
    floor = ring if isinstance(ring, BaseGeometry) else Polygon(ring)
    if floor.is_empty or floor.area <= 1e-12:
        return Polygon()
    lows = []
    from typehaus.resolve.roof_headroom import headroom_region, over_its_host

    for roof in model.roofs:
        if not roof.footprint or over_its_host(roof):
            continue
        under = floor.intersection(Polygon(roof.footprint))
        if under.is_empty or under.area <= 1e-12:
            continue
        region = headroom_region(
            model, roof, elevation_m, threshold_m, roof_structure_plumb_depth_m(model, roof))
        low = under if region.is_empty else difference(under, region)
        # A fully clearing roof must cut nothing exactly, or noise shaves flat rooms.
        if low.area > 1e-9:
            lows.append(low)
    return difference(floor, union_all(lows)) if lows else floor


def room_head_limited_area_m2(model: ResolvedModel, ring: list[tuple[float, float]],
                              elevation_m: float,
                              threshold_m: float = MIN_COUNTABLE_HEAD_M) -> float:
    """Area of :func:`room_countable_polygon`: a room's floor less what a roof rakes below head."""
    return float(room_countable_polygon(model, ring, elevation_m, threshold_m).area)
