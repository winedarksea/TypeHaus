"""What a run takes out of one plate ply over its whole crossing, however many legs that is.

A leg read alone misses a run that turns inside the plate: no one leg meets both long faces,
yet together they do. So the legs that follow one another through a ply are measured as one
cut: at each point across the ply's width, how much of its thickness the run takes.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import replace

from typehaus.quantities import M_PER_IN
from typehaus.resolve.mep_bore_geometry import MemberCut
from typehaus.resolve.model import FramedMember, ResolvedWall

#: ``(a, b, za, zb)``: one leg of a run, metres.
Leg = tuple[tuple[float, float], tuple[float, float], float, float]
_EPS = 1e-9
#: Slices between two points where the cut's depth can jump.
_SLICES = 40


def _reach(p: float, q: float, low: float, high: float) -> tuple[float, float] | None:
    """The part of a leg, as fractions of it, whose coordinate ``p..q`` is in ``low..high``."""
    if abs(q - p) < _EPS:
        return (0.0, 1.0) if low <= p <= high else None
    first, last = sorted(((low - p) / (q - p), (high - p) / (q - p)))
    first, last = max(0.0, first), min(1.0, last)
    return (first, last) if first <= last else None


def plate_loss_m(member: FramedMember, width_m: float, legs: Sequence[Leg], radius_m: float,
                 half_z_m: float) -> float:
    """The full-thickness width that equals the wood ``legs`` take from this ply together.

    A riser bored through takes its own diameter. A run laid across takes the whole width
    where it is as deep as the ply, and that share of it where it is shallower.
    """
    (x0, y0), (x1, y1) = member.p0, member.p1
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    thickness = member.z1_m - member.z0_m
    if length < _EPS or thickness < _EPS:
        return 0.0
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    lines = [[((p[0] - x0) * ux + (p[1] - y0) * uy, (p[1] - y0) * ux - (p[0] - x0) * uy)
              for p in (a, b)] for a, b, _za, _zb in legs]

    def depth(across: float, leg: Leg, ends: list[tuple[float, float]]) -> float:
        (s0, u0), (s1, u1) = ends
        za, zb = leg[2], leg[3]
        travel, rise = math.hypot(s1 - s0, u1 - u0), abs(zb - za)
        through = rise > travel or leg[0] == leg[1]
        half = min(radius_m, half_z_m) if leg[0] == leg[1] else radius_m
        if through and rise > _EPS:  # a leaning pipe is wider on the level than square across
            half *= math.hypot(travel, rise) / rise
        near = _reach(u0, u1, across - half, across + half)
        on_ply = _reach(s0, s1, -half, length + half)
        if near is None or on_ply is None:
            return 0.0
        first, last = max(near[0], on_ply[0]), min(near[1], on_ply[1])
        if first > last:
            return 0.0
        if through:
            low, high = sorted(za + t * (zb - za) for t in (first, last))
        else:
            middle = za + (first + last) / 2 * (zb - za)
            low, high = middle - half_z_m, middle + half_z_m
        return max(0.0, min(high, member.z1_m) - max(low, member.z0_m))

    marks = {-width_m / 2, width_m / 2}
    for (_s0, u0), (_s1, u1) in lines:
        for half in {radius_m, min(radius_m, half_z_m)}:
            marks |= {u for u in (min(u0, u1) - half, max(u0, u1) + half)
                      if abs(u) < width_m / 2}
    edges = sorted(marks)
    area = 0.0
    for low, high in zip(edges, edges[1:], strict=False):
        step = (high - low) / _SLICES
        for n in range(_SLICES):
            across = low + (n + 0.5) * step
            area += step * max(depth(across, leg, ends)
                               for leg, ends in zip(legs, lines, strict=True))
    return min(area / thickness, width_m)


def with_plate_loss(wall: ResolvedWall, cuts: Sequence[tuple[int, MemberCut]],
                    legs: Sequence[Leg], radius_m: float, half_z_m: float) -> list[MemberCut]:
    """``cuts``, each with the index of its leg, with ``lost_in`` read over every leg that
    follows on through the same ply."""
    from typehaus.resolve.framing.profiles import cross_section

    members = {member.child_key: member for member in wall.members}
    out: list[MemberCut] = []
    for index, cut in cuts:
        if cut.category != "plate":
            out.append(cut)
            continue
        met = {i for i, other in cuts if other.member_key == cut.member_key}
        first = last = index
        while first - 1 in met:
            first -= 1
        while last + 1 in met:
            last += 1
        section = cross_section(cut.profile)
        width = max(section.width_m, section.depth_m)
        group = legs[first:last + 1]
        lost = plate_loss_m(members[cut.member_key], width, group, radius_m, half_z_m)
        out.append(replace(cut, lost_in=lost / M_PER_IN))
    return out
