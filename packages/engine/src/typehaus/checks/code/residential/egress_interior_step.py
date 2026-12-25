"""R311.3's interior side: the threshold's rise over the finished floor inside the door.

Minn. R. 1309.0311 subp. 1: R311.3.1 holds the required egress door's floor or landing to
1.5" below the top of the threshold on both sides (7.75" applies only to the exterior side
of a door that does not swing over it); MN R311.3.2 holds every other exterior door to 7.75".
The floor is read off the doorway assembly's ``adjacent_floors``, never assumed.
"""

from __future__ import annotations

from typehaus.jurisdictions.books import MINNESOTA
from typehaus.quantities import inch

EGRESS_INTERIOR_STEP = inch(1.5)
OTHER_INTERIOR_STEP = inch(7.75)
#: Said where the place has not adopted Minnesota's R311.3.2, the only text of it read here.
OTHER_DOORS_UNREAD = ("R311.3.2, for a door that is not the egress door, is read here only as "
                      "a state amendment this place does not adopt")


def interior_step_verdict(ctx, opening, threshold_m: float, egress: bool):
    """``(result, text)``: result is ``"pass"``, ``"fail"`` or ``"unknown"``."""
    assembly = getattr(opening, "doorway", None)
    placement = assembly.exterior_placement if assembly else None
    if placement is None:
        return "unknown", "no doorway assembly names the interior floor"
    interior = assembly.adjacent_floors[1 if placement.outward_sign < 0 else 0]
    if interior is None or interior.surface_m is None:
        stair = _flight_to_threshold(ctx, opening)
        if stair is not None:
            # No floor inside: the flight rises to the threshold, which R311.7.6's
            # exception governs (code.R311_7_6_door_at_stair_head grades the swing).
            return "pass", (f"{stair} rises to the threshold with no top landing "
                            "(R311.7.6 exception, code.R311_7_6_door_at_stair_head)")
        return "unknown", "interior finished floor is missing"
    step = threshold_m - interior.surface_m
    if not egress and not ctx.profile.adopts(MINNESOTA):
        said = f'threshold {step / .0254:.2f}" over the interior floor'
        if step <= EGRESS_INTERIOR_STEP.meters + 1e-6:
            return "pass", f"{said} (within the egress door's 1.50\", R311.3.1)"
        return "unknown", f"{said}; {OTHER_DOORS_UNREAD}"
    limit = (EGRESS_INTERIOR_STEP if egress else OTHER_INTERIOR_STEP).meters
    rule = "R311.3.1, egress" if egress else "MN R311.3.2"
    text = (f'threshold {step / .0254:.2f}" over the interior floor '
            f'({rule}: <= {limit / .0254:.2f}")')
    return ("pass" if step <= limit + 1e-6 else "fail"), text


#: MN R311.3.2's exception: the stairway outside is under this height.
_EXEMPT_STAIR_HEIGHT = inch(30)


def exterior_stair_exemption(ctx, opening, patch) -> str | None:
    """MN R311.3.2's exception for a door other than the egress door: no landing where a
    stairway under 30" high stands outside and the door does not swing over it.

    The height is taken to the flight's arrival, at or above the interior floor the rule
    measures from. No resolved swing earns nothing."""
    from shapely.geometry import Polygon

    from typehaus.resolve.mep_door_swing import door_sweep

    tag = _flight_to_threshold(ctx, opening)
    wall = ctx.model.wall(opening.host_wall)
    if tag is None or wall is None or len(opening.swing_clearance or ()) < 3:
        return None
    stair = next(s for s in ctx.model.stairs if s.tag == tag)
    flight = Polygon(stair.outline)
    height = stair.arrival_elevation_m - stair.base_elevation_m
    sweep = door_sweep(opening, wall, ctx.plan.library.door_types)
    if (not flight.intersects(patch) or height >= _EXEMPT_STAIR_HEIGHT.meters
            or sweep.intersection(flight).area > 0.0254 ** 2):
        return None
    return (f'{tag} rises {height / .0254:.1f}" to the threshold outside and the door swings '
            'clear of it (MN R311.3.2 exception, < 30")')


def _flight_to_threshold(ctx, opening):
    """The flight with no floor opening whose head is this door, or None."""
    from typehaus.checks.code.residential.stair_arrival import _door_at_head
    from typehaus.resolve.stairs.walkline import stair_walk_stations

    for stair in ctx.model.stairs:
        if getattr(ctx.plan.by_tag(stair.tag), "floor_opening", None):
            continue
        route = stair_walk_stations(stair)
        door = _door_at_head(ctx.model, stair, route) if len(route) >= 2 else None
        if door is not None and door.tag == opening.tag:
            return stair.tag
    return None
