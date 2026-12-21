"""``Stair.layout="spiral"``: a bought kit resolved to treads and one geometry record.

The treads are ``winder`` members so every nosing-line reader measures them; the column,
platform and rail are solids (:mod:`.spiral_solids`). Everything is ``supplied_by`` the kit,
so no lumber is billed for it (``takeoff/stair_kits.py``).
"""

from __future__ import annotations

import math

from shapely.geometry import Point, Polygon

from typehaus.findings import Finding
from typehaus.findings import element_error as _error
from typehaus.model.floors import FloorOpening
from typehaus.model.spatial import Stair
from typehaus.resolve.model import FramedMember, ResolvedStair
from typehaus.resolve.stairs.spiral_geometry import resolve_spiral

#: Authoring a site-built part on a kit would be dropped in silence, so it is refused.
_SITE_BUILT = ("finish_material", "riser_thickness", "underside_material", "top_protection",
               "head_nosing_material", "stringer_spacing", "winder_turn", "landing_depth")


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
    treads = []
    for index in range(1, spec.tread_count + 1):
        nose = spiral.ray(spiral.nosing_angle(index))
        top = z0 + riser * index
        treads.append(FramedMember(
            stair.uid, f"winder-{index - 1:03d}", "winder", "tapered tread", *nose,
            top - thickness, top, math.dist(*nose), plan_outline=spiral.wedge(index),
            riser_line=nose, nosing_line=nose, material=stair.tread_material or stair.material,
            supplied_by=spec.product_ref or stair.tag))
    depth = spiral.walkline_depth_m
    return ResolvedStair(
        stair.uid, stair.tag, stair.from_storey, stair.to_storey, outline, risers, riser,
        depth, stair.run_direction, stair.run_reversed, stair.layout, stair.turn_direction,
        0, tuple(treads), going_depth_m=depth, nosing_depth_m=0.0,
        base_elevation_m=z0, arrival_elevation_m=z_top, spiral=spiral), []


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
