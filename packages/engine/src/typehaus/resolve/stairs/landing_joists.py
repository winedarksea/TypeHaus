"""A U-stair landing's joists: where they stand, and the rim faces they stop at and hang on.

A landing joist frames end-on into a rim, so it is cut to the rim's near face and hangs there
(``joints/landing_hung.py``). Left as generated: a joist fastened along a wall, an end already
on a column's face, and an end with IRC R502.6's 1 1/2" on a post. Winder boxes bear through
their own decks. Hand check: houses/catlin/notes/stair_landing_post_hangers.md.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import replace

from typehaus.quantities import inch
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedModel
from typehaus.resolve.stairs.common import _grid_positions
from typehaus.resolve.stairs.post_cuts import _authored_post_spans
from typehaus.resolve.stairs.stringer_ends import HEAD

#: IRC R502.6: 1 1/2" of bearing on wood or metal.
MIN_BEARING_IN = 1.5
#: Closer than this to the end joist, a joist's hanger has no side a screw can be driven from.
_CLOSING_BAY_M = inch(4).meters
#: Hangers back to back on one rim stand this far apart: a seat is 1 9/16" wide, and screws
#: from both faces would meet in a single 2x.
_BACK_TO_BACK_M = inch(2).meters
_LEVEL_M = inch(1 / 8).meters
_TOL = 1e-4

Box = tuple[float, float, float, float]


def joist_offsets(depth: float, spacing: float,
                  opposite: Sequence[float] = ()) -> list[float]:
    """Joist stations from 0 to ``depth``, never past ``spacing``. ``opposite`` are the stations
    of joists hung on the other face of a shared rim."""
    if depth <= spacing + _TOL:
        return _grid_positions(depth, spacing)
    out = [0.0]
    while depth - out[-1] > spacing + _TOL:
        out.append(_clear_of(opposite, out[-1] + spacing, out[-1], depth, back_only=True))
    if depth - out[-1] < _CLOSING_BAY_M:
        out[-1] = _clear_of(opposite, (out[-2] + depth) / 2.0, out[-2], depth)
    return [*out, depth]


def _clear_of(opposite: Sequence[float], at: float, low: float, high: float,
              back_only: bool = False) -> float:
    """``at``, or the station beside it that clears the joist hung behind it and leaves the
    evener bays between ``low`` and ``high``."""
    behind = next((b for b in opposite if abs(at - b) < _BACK_TO_BACK_M - _TOL), None)
    if behind is None:
        return at
    before, after = behind - _BACK_TO_BACK_M, behind + _BACK_TO_BACK_M
    if back_only or before - low >= high - after:
        return before
    return after


def run_axis(member: FramedMember) -> int:
    return 0 if abs(member.p1[0] - member.p0[0]) >= abs(member.p1[1] - member.p0[1]) else 1


def half_width(member: FramedMember) -> float:
    return (member.plan_width_m or cross_section(member.profile).width_m) / 2.0


def landing_rims(members: Iterable[FramedMember]) -> list[FramedMember]:
    return _platform(members, "landing-rim-")


def landing_joists(members: Iterable[FramedMember]) -> list[FramedMember]:
    """The joists that need their ends carried: one fastened along a wall is left out."""
    return [m for m in _platform(members, "landing-joist-")
            if m.connection is None or m.connection.startswith(HEAD)]


def _platform(members: Iterable[FramedMember], prefix: str) -> list[FramedMember]:
    return [m for m in members if m.child_key.startswith(prefix)
            and not m.child_key.startswith(f"{prefix}winder") and m.p0 != m.p1]


def post_boxes(members: Iterable[FramedMember]) -> list[tuple[str, Box, float]]:
    """``(key, plan box, top)`` of the stair's own landing posts."""
    return [(m.child_key, (m.p0[0] - half_width(m), m.p0[1] - half_width(m),
                           m.p0[0] + half_width(m), m.p0[1] + half_width(m)), m.z1_m)
            for m in members if m.p0 == m.p1 and m.category == "landing_framing"]


def post_bearing_in(member: FramedMember, end, boxes) -> tuple[str, float] | None:
    """The best ``(label, bearing in)`` of a post topping out under this member end."""
    axis = run_axis(member)
    lo, hi = sorted((member.p0[axis], member.p1[axis]))
    best = None
    for label, box, top in boxes:
        if abs(top - member.z0_m) > _LEVEL_M:
            continue
        if not box[1 - axis] - _TOL <= end[1 - axis] <= box[3 - axis] + _TOL:
            continue
        if not box[axis] - _TOL <= end[axis] <= box[axis + 2] + _TOL:
            continue
        bearing = (min(hi, box[axis + 2]) - max(lo, box[axis])) / inch(1).meters
        if best is None or bearing > best[1]:
            best = (label, bearing)
    return best


def _reach(joist: FramedMember, end, rim: FramedMember) -> float | None:
    """How far ``end`` stands from ``rim``'s centreline on the joist's own side (negative past
    it), or ``None`` where the two do not cross at one level."""
    axis = run_axis(joist)
    if run_axis(rim) == axis or abs(rim.z1_m - joist.z1_m) > _LEVEL_M:
        return None
    lo, hi = sorted((rim.p0[1 - axis], rim.p1[1 - axis]))
    if not lo - _TOL <= end[1 - axis] <= hi + _TOL:
        return None
    other = joist.p1 if end == joist.p0 else joist.p0
    return (end[axis] - rim.p0[axis]) * math.copysign(1.0, other[axis] - end[axis])


def rim_faced(joist: FramedMember, end, rims: Iterable[FramedMember]) -> FramedMember | None:
    """The rim whose near face this joist end stands on."""
    return next((rim for rim in rims if (reach := _reach(joist, end, rim)) is not None
                 and abs(reach - half_width(rim)) <= _LEVEL_M), None)


def trim_landing_joists(model: ResolvedModel,
                        members: tuple[FramedMember, ...]) -> tuple[FramedMember, ...]:
    """``members`` with every landing joist end that runs into a rim cut to its near face,
    unless a landing post or an authored column tops out under it."""
    columns = [("column", box, top) for box, _, top in _authored_post_spans(model)]
    rims, posts = landing_rims(members), post_boxes(members) + columns
    joists = {m.child_key for m in landing_joists(members)}
    return tuple(_trimmed(m, rims, posts) if m.child_key in joists else m for m in members)


def _trimmed(joist: FramedMember, rims, posts) -> FramedMember:
    axis, ends = run_axis(joist), []
    for end, other in ((joist.p0, joist.p1), (joist.p1, joist.p0)):
        post = post_bearing_in(joist, end, posts)
        rim = None if post is not None and post[1] >= MIN_BEARING_IN - 1e-6 else next(
            (r for r in rims if (reach := _reach(joist, end, r)) is not None
             and abs(reach) <= half_width(r) + _TOL), None)
        if rim is not None:
            cut = list(end)
            cut[axis] = rim.p0[axis] + math.copysign(half_width(rim), other[axis] - end[axis])
            end = tuple(cut)
        ends.append(end)
    if ends == [joist.p0, joist.p1]:
        return joist
    return replace(joist, p0=ends[0], p1=ends[1], length_m=math.dist(*ends))
