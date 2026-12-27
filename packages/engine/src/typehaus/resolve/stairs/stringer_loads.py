"""What a stair's members carry: each stringer's strip, and the landing boards' loads."""

from __future__ import annotations

import math

from typehaus.loads import STAIR_DEAD_LOAD_PSF, STAIR_LIVE_LOAD_PSF
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import FramedMember, ResolvedStair
from typehaus.resolve.stairs.landing_joists import half_width, run_axis

_PSF_TO_PA = 47.880259
_N_PER_LB = 4.448222
_TOL = 1e-4
_NEAR_M = 2 * M_PER_IN  # a stringer end this close to a member's depth bears on it


def stringer_strips(stair: ResolvedStair) -> dict[str, list[tuple[FramedMember, float, float]]]:
    """Stringers by flight, each with its strip across the flight as plan coordinates
    (midpoints; at the ends the outer face, or the tread ends past it)."""
    groups: dict[str, list[FramedMember]] = {}
    for member in stair.members:
        if member.category == "stringer":
            groups.setdefault(member.child_key.rsplit("-", 1)[0], []).append(member)
    out = {}
    for key, stringers in groups.items():
        axis = 1 - run_axis(stringers[0])
        ordered = sorted(stringers, key=lambda m: m.p0[axis])
        cross = [m.p0[axis] for m in ordered]
        prefix = key.replace("stringer", "tread", 1) + "-"
        treads = [p[axis] for m in stair.members if m.category == "tread"
                  and m.child_key.startswith(prefix) for p in (m.p0, m.p1)] or cross
        rows = []
        for index, member in enumerate(ordered):
            left = ((cross[index] + cross[index - 1]) / 2.0 if index
                    else min(cross[index] - half_width(member), *treads))
            right = ((cross[index] + cross[index + 1]) / 2.0 if index + 1 < len(cross)
                     else max(cross[index] + half_width(member), *treads))
            rows.append((member, left, right))
        out[key] = rows
    return out


def stringer_tributaries(stair: ResolvedStair) -> dict[str, list[tuple[FramedMember, float]]]:
    """:func:`stringer_strips` as widths."""
    return {key: [(member, right - left) for member, left, right in rows]
            for key, rows in stringer_strips(stair).items()}


def _pound_per_m2() -> float:
    """(D + L) on a stair, in lb per square metre of plan."""
    return (STAIR_LIVE_LOAD_PSF + STAIR_DEAD_LOAD_PSF) * _PSF_TO_PA / _N_PER_LB


def _lever(member: FramedMember, at, end, length: float) -> float:
    """The share of a load at ``at`` that reaches ``end`` of a simple span; past it, over 1."""
    axis = run_axis(member)
    inward = 1.0 if sum((member.p0[axis], member.p1[axis])) > 2 * end[axis] else -1.0
    return max(0.0, 1.0 - inward * (at[axis] - end[axis]) / max(length, 1e-9))


def _lands_on(rim: FramedMember, foot) -> bool:
    """A joist end inside the rim's run, at its face or on its line."""
    axis = run_axis(rim)
    lo, hi = sorted((rim.p0[axis], rim.p1[axis]))
    return (abs(foot[1 - axis] - rim.p0[1 - axis]) <= half_width(rim) + _TOL
            and lo + _TOL < foot[axis] < hi - _TOL)


def _level_joists(stair: ResolvedStair, member: FramedMember) -> list[FramedMember]:
    return [m for m in stair.members if m.child_key.startswith("landing-joist-")
            and m.p0 != m.p1 and abs(m.z1_m - member.z1_m) <= M_PER_IN / 8]


def _joist_strip_m(stair: ResolvedStair, member: FramedMember) -> float:
    """A landing joist's tributary width: half the bay each side, its own half at an edge."""
    name = member.child_key.split("-")[2]
    axis = run_axis(member)
    here = member.p0[1 - axis]
    stations = [m.p0[1 - axis] for m in stair.members
                if m.child_key.startswith(f"landing-joist-{name}-") and m.p0 != m.p1
                and abs(m.p0[1 - axis] - here) > _TOL]
    below = [here - s for s in stations if s < here]
    above = [s - here for s in stations if s > here]
    return ((min(below) / 2.0 if below else half_width(member))
            + (min(above) / 2.0 if above else half_width(member)))


def _feet_on(stair: ResolvedStair, member: FramedMember) -> list[tuple[tuple, float]]:
    """``(plan point, lb)`` for each stringer end bearing on a landing joist."""
    axis = run_axis(member)
    here = member.p0[1 - axis]
    out = []
    for flight in stringer_tributaries(stair).values():
        for stringer, tributary_m in flight:
            ends = ((stringer.p0, stringer.z0_m, stringer.z1_m),
                    (stringer.p1, _or(stringer.z0_end_m, stringer.z0_m),
                     _or(stringer.z1_end_m, stringer.z1_m)))
            for foot, z0, z1 in ends:
                if abs(foot[1 - axis] - here) > half_width(member) + 1.5 * M_PER_IN:
                    continue
                if z1 < member.z0_m - _NEAR_M or z0 > member.z1_m + _NEAR_M:
                    continue  # a flight on another landing over the same plan point
                lo, hi = sorted((member.p0[axis], member.p1[axis]))
                if not lo - 2 * M_PER_IN <= foot[axis] <= hi + 2 * M_PER_IN:  # the rim's 2x
                    continue
                run = math.dist(stringer.p0, stringer.p1)
                out.append((foot, _pound_per_m2() * tributary_m * run / 2.0))
    return out


def hung_reaction_lb(stair: ResolvedStair, member: FramedMember, end) -> float:
    """(D + L) at a hung end, lever-ruled: a joist's uniform strip plus the stringer feet on
    it; a rim's joists framing into it (never less than its half-joist strip, smeared)."""
    length = math.dist(member.p0, member.p1)
    if member.child_key.startswith("landing-rim-"):
        # Both halves of a level landing hang on its shared rim; the deck over the rim is its own.
        joists = _level_joists(stair, member)
        width = max((math.dist(j.p0, j.p1) for j in joists), default=0.0) / 2.0
        smeared = _pound_per_m2() * width * length / 2.0
        own = _pound_per_m2() * 2 * half_width(member) * length / 2.0
        point = sum(hung_reaction_lb(stair, joist, foot) * _lever(member, foot, end, length)
                    for joist in joists for foot in (joist.p0, joist.p1)
                    if _lands_on(member, foot))
        return max(smeared, own + point)
    uniform = _pound_per_m2() * _joist_strip_m(stair, member) * length / 2.0
    return uniform + sum(load * _lever(member, foot, end, length)
                         for foot, load in _feet_on(stair, member))


def _on_a_wall(member: FramedMember) -> bool:
    return (member.connection or "").startswith(("framed-wall-ledger:", "concrete-wall-hanger:"))


def board_loads(stair: ResolvedStair, member: FramedMember
                ) -> tuple[float, list[tuple[float, float]]]:
    """All a board lying along a wall delivers to it: ``(uniform lb per metre of run,
    [(run coordinate, lb)])``. A stringer's strip; a landing rim's or end joist's own strip
    and every end framing into it (houses' notes/stair_wall_fastening.md §2)."""
    axis = run_axis(member)
    if member.category == "stringer":
        width = next(w for rows in stringer_tributaries(stair).values()
                     for m, w in rows if m.child_key == member.child_key)
        return _pound_per_m2() * width, []
    if member.child_key.startswith("landing-rim-"):
        points = [(foot[axis], hung_reaction_lb(stair, joist, foot))
                  for joist in _level_joists(stair, member) if not _on_a_wall(joist)
                  for foot in (joist.p0, joist.p1) if _lands_on(member, foot)]
        return _pound_per_m2() * 2 * half_width(member), points
    points = [(foot[axis], load) for foot, load in _feet_on(stair, member)]
    lo, hi = sorted((member.p0[axis], member.p1[axis]))
    for rim in stair.members:  # a rim not itself on a wall, ending on this joist
        if (not rim.child_key.startswith("landing-rim-") or _on_a_wall(rim)
                or abs(rim.z1_m - member.z1_m) > M_PER_IN / 8):
            continue
        points += [(end[axis], hung_reaction_lb(stair, rim, end)) for end in (rim.p0, rim.p1)
                   if abs(end[1 - axis] - member.p0[1 - axis]) <= half_width(member) + _TOL
                   and lo - _TOL <= end[axis] <= hi + _TOL]
    return _pound_per_m2() * _joist_strip_m(stair, member), points


def _or(value: float | None, default: float) -> float:
    return default if value is None else value
