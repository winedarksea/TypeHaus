"""What a straight flight's stringers hang on and stand on, where the house names it.

``Stair.head_ledger`` is a board flat on the wall the flight climbs to, under the last tread:
the stringers stop at its face and hang on stringer connectors. ``Stair.foot_cleat`` is a flat
board anchored to the pour behind the first riser, the stringers notched over it: it stops the
foot sliding and carries nothing. Hand check: houses/catlin/notes/outside_stair_ends.md.
"""

from __future__ import annotations

import math
from dataclasses import replace

from shapely.geometry import Polygon, box

from typehaus.model.enums import ConnectorKind
from typehaus.model.spatial import Stair
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember
from typehaus.resolve.overlay import difference, intersection
from typehaus.resolve.stairs.common import plumb_depth
from typehaus.resolve.stairs.stringer_ends import FOOT, HEAD, TAB_END_M, is_free

#: The one flight of a straight stair, as the checks key it.
FLIGHT = "stringer"
#: Boards anchored to concrete, so no framing nail is counted for them.
ANCHORED = frozenset({HEAD + FLIGHT, FOOT + FLIGHT})
#: What holds the cleat: position only, no load is claimed for it.
CLEAT_SCREWS = "a 1/4 in. stainless concrete screw between each two stringers"


def head_seats(plan, stair_tag: str) -> int:
    """The bearing shims authored under the flight's stringer heads on a concrete wall."""
    return sum(getattr(e, "kind", None) is ConnectorKind.BEARING_STANDOFF
               and stair_tag in getattr(e, "connects", ()) for e in plan.all_elements())


def carry_straight_ends(stair: Stair, members: tuple[FramedMember, ...], riser: float,
                        going: float) -> tuple[FramedMember, ...]:
    """``members`` with the boards ``stair`` names, and the stringers cut to them."""
    free = [m for m in members if is_free(m)]
    if not free or not (stair.head_ledger or stair.foot_cleat):
        return members
    axis = 0 if stair.run_direction == "x" else 1
    first, sign = free[0], -1.0 if stair.run_reversed else 1.0
    run = math.dist(first.p0, first.p1)
    treads = sorted((m for m in members if m.category == "tread"), key=lambda m: m.z0_m)
    lo, hi = sorted((treads[0].p0[1 - axis], treads[0].p1[1 - axis]))
    half = cross_section(first.profile).width_m / 2.0
    slope, floor = riser / going, min(z for _, z in first.elevation_profile)
    under0 = first.z1_m - plumb_depth(first.profile, riser, going)

    def point(s: float, cross: float) -> tuple[float, float]:
        at = first.p0[axis] + sign * s
        return (at, cross) if axis == 0 else (cross, at)

    boards, head, cuts = [], run, []
    if stair.head_ledger:
        section = cross_section(stair.head_ledger)
        head, top = run - section.width_m, treads[-1].z0_m
        past = max(0.0, TAB_END_M - 2.0 * half)  # the outer connectors' tabs from its ends
        crosses = [m.p0[1 - axis] for m in free]
        a = min(crosses) - half - past
        b = max(crosses) + half + past
        s = run - section.width_m / 2.0
        boards.append(FramedMember(
            stair.uid, "head-ledger", "blocking", stair.head_ledger, point(s, a), point(s, b),
            top - section.depth_m, top, b - a, connection=HEAD + FLIGHT))
    if stair.foot_cleat:
        section = cross_section(stair.foot_cleat)
        start = min(s for s, _ in first.elevation_profile)
        s, top = start + section.depth_m / 2.0, floor + section.width_m
        cuts.append(box(start - 1.0, floor - 1.0, start + section.depth_m, top))
        boards.append(FramedMember(
            stair.uid, "foot-cleat", "blocking", stair.foot_cleat, point(s, lo), point(s, hi),
            floor, top, hi - lo, plan_width_m=section.depth_m, connection=FOOT + FLIGHT))
    out = []
    for member in members:
        if not is_free(member):
            out.append(member)
            continue
        shape = intersection(Polygon(member.elevation_profile), box(-1.0, -1e3, head, 1e3))
        for cut in cuts:
            shape = difference(shape, cut)
        if not isinstance(shape, Polygon) or shape.is_empty or shape.interiors:
            raise ValueError(f"{member.child_key}: its end cuts leave a disconnected stringer")
        cross = member.p0[1 - axis]
        out.append(replace(
            member, p1=point(head, cross), length_m=member.length_m * head / run,
            z0_end_m=under0 + slope * head, z1_end_m=first.z1_m + slope * head,
            elevation_profile=tuple(shape.exterior.coords[:-1])))
    return (*out, *boards)
