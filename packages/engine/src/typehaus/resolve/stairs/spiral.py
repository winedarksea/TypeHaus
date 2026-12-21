"""``Stair.layout="spiral"``: a bought kit resolved to treads and one geometry record.

The treads are ``winder`` members so every nosing-line reader measures them; the column,
platform and rail are solids (:mod:`.spiral_solids`). Everything is ``supplied_by`` the kit,
so no lumber is billed for it (``takeoff/stair_kits.py``). A glued cover is ``finish_parts``.
"""

from __future__ import annotations

import math
from dataclasses import replace

from shapely.geometry import Point, Polygon

from typehaus.findings import Finding
from typehaus.findings import element_error as _error
from typehaus.model.floors import FloorOpening
from typehaus.model.spatial import Stair
from typehaus.resolve.model import FramedMember, ResolvedStair, StairFinishPart
from typehaus.resolve.overlay import intersection
from typehaus.resolve.stairs.spiral_geometry import ResolvedSpiral, resolve_spiral
from typehaus.resolve.stairs.spiral_solids import (
    drawn_hub_radius_m,
    drawn_platform,
    rail_line_radius_m,
)
from typehaus.resolve.stairs.spiral_solids_rail import tie_bars

#: The cover's corners, eased with a knife.
_COVER_CORNER_M = 0.5 * 0.0254

#: Authoring a site-built part on a kit would be dropped in silence, so it is refused.
_SITE_BUILT = ("finish_material", "riser_thickness", "underside_material", "top_protection",
               "head_nosing_material", "stringer_spacing", "winder_turn", "landing_depth",
               "tread_depth", "nosing_depth", "winder_count", "carriage", "bearing_refs")


def resolve_spiral_stair(stair: Stair, opening: FloorOpening, z0: float,
                         z_top: float) -> tuple[ResolvedStair | None, list[Finding]]:
    problem = _refusal(stair)
    if problem is not None:
        return None, [_error("integrity.stair_spiral", f"stair {stair.tag}: {problem}",
                             stair.tag)]
    spec = stair.spiral
    assert spec is not None and stair.tread_thickness is not None
    try:
        spiral = resolve_spiral(spec, stair.turn_direction or "right", stair.width.meters,
                                z0, z_top)
        tie_bars(spiral)
    except ValueError as exc:
        return None, [_error("integrity.stair_spiral", f"stair {stair.tag}: {exc}", stair.tag)]
    outline = [point.xy_m for point in opening.outline]
    hole = Polygon(outline).buffer(1e-6)
    # The rim passes through the deck, so its whole circle stands in the hole, and the
    # platform fills part of the same hole.
    rim = Point(spiral.center).buffer(spiral.radius_m, quad_segs=32)
    for what, shape in (("treads", rim), ("platform", Polygon(spiral.platform))):
        if not hole.covers(shape):
            return None, [_error("integrity.stair_opening", f"stair {stair.tag}'s {what} extend "
                                 f"outside floor opening {opening.tag!r}", stair.tag)]
    risers = spec.tread_count + 1
    riser = (z_top - z0) / risers
    thickness = stair.tread_thickness.meters
    if thickness >= riser:
        return None, [_error("integrity.stair_spiral", f"stair {stair.tag}: treads as thick as "
                             "the riser leave no riser", stair.tag)]
    cover = spiral.cover_thickness_m
    if cover >= thickness:
        return None, [_error("integrity.stair_spiral", f"stair {stair.tag}: the cover is as "
                             "thick as the tread it lies on", stair.tag)]
    # Drawn round the hub; the record's nosing rays stay the checks'.
    drawn = replace(spiral, hub_radius_m=drawn_hub_radius_m(spiral))
    treads = []
    for index in range(1, spec.tread_count + 1):
        nose = spiral.ray(spiral.nosing_angle(index))
        top = z0 + riser * index
        treads.append(FramedMember(
            stair.uid, f"winder-{index - 1:03d}", "winder", "tapered tread", *nose,
            top - thickness, top - cover, math.dist(*nose), plan_outline=drawn.wedge(index),
            riser_line=nose, nosing_line=nose, material=stair.tread_material or stair.material,
            supplied_by=spec.product_ref or stair.tag))
    depth = spiral.walkline_depth_m
    return ResolvedStair(
        stair.uid, stair.tag, stair.from_storey, stair.to_storey, outline, risers, riser,
        depth, stair.run_direction, stair.run_reversed, stair.layout, stair.turn_direction,
        0, tuple(treads), going_depth_m=depth, nosing_depth_m=0.0,
        base_elevation_m=z0, arrival_elevation_m=z_top, spiral=spiral,
        finish_material=spec.cover_material, finish_thickness_m=cover,
        finish_parts=_cover_parts(spec, drawn, treads)), []


def _cover_parts(spec, spiral: ResolvedSpiral, treads) -> tuple[StairFinishPart, ...]:
    """The cover on each tread and the platform, set back from every edge and the balusters."""
    if spec.cover_material is None:
        return ()
    setback, cover = spec.cover_setback.meters, spiral.cover_thickness_m
    tread_field = None
    if spiral.rail is not None:
        tread_field = Point(spiral.center).buffer(
            rail_line_radius_m(spiral) - spiral.rail.baluster_diameter_m / 2, quad_segs=12)

    def part(key: str, shape, z0: float) -> StairFinishPart | None:
        eased = shape.buffer(-setback - _COVER_CORNER_M, join_style="mitre").buffer(
            _COVER_CORNER_M, quad_segs=2)
        if not isinstance(eased, Polygon) or eased.is_empty:
            return None  # too small to cover
        return StairFinishPart(f"{key}:top", "walking", spec.cover_material,
                               tuple(eased.exterior.coords)[:-1], z0, z0 + cover)

    out = []
    for tread in treads:
        shape = Polygon(tread.plan_outline)
        if tread_field is not None:
            shape = intersection(shape, tread_field)
        out.append(part(tread.child_key, shape, tread.z1_m))
    out.append(part("platform", drawn_platform(spiral), spiral.platform_z1_m - cover))
    return tuple(item for item in out if item is not None)


def _refusal(stair: Stair) -> str | None:
    if stair.spiral is None:
        return "a spiral layout needs its SpiralSpec"
    if stair.turn_direction not in {"left", "right"}:
        return "a spiral needs a left or right turn direction"
    if stair.tread_thickness is None:
        return "a spiral states its tread_thickness"
    authored = [name for name in _SITE_BUILT
                if getattr(stair, name) != type(stair).model_fields[name].default]
    if authored:
        return f"a spiral kit takes no {', '.join(authored)}"
    return None
