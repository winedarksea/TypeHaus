"""The stairs whose stringer heads hang on a floor beam's face, as loads on that beam.

The hanging rule is the hangers' own (``hardware/config`` tolerances, as ``joints/hung.py`` reads
them): a free stringer's upper end beside the beam, within its depth, not running along it. Each
brings half its run over its strip of the flight, and the flight one 300 lb foot at the middle of
what hangs here. Oracle: ``houses/catlin/notes/center_beams.md`` section 1.
"""

from __future__ import annotations

import math
from typing import Any

from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.loads import STAIR_DEAD_LOAD_PSF, STAIR_FOOT_LB, STAIR_LIVE_LOAD_PSF
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.model import FramedMember, ResolvedStair
from typehaus.resolve.stairs.landing_joists import run_axis
from typehaus.resolve.stairs.stringer_ends import is_free
from typehaus.resolve.stairs.stringer_loads import stringer_strips

Strip = tuple[FramedMember, float, float]  # a stringer, its strip's stations on the beam


def flights_on(model: Any, line: Any, lines: Any = ()) -> list[tuple[ResolvedStair, list[Strip]]]:
    """(stair, its stringers hung on ``line``) by flight. ``lines``: every beam that may be
    nearer, which then takes the stringer."""
    out = []
    for stair in model.stairs:
        for rows in stringer_strips(stair).values():
            hung = []
            for member, lo, hi in rows:
                off = _off_the_face(line, member)
                if off is None or any(
                        near < off for other in lines if other is not line
                        and (near := _off_the_face(other, member)) is not None):
                    continue
                head, _z0, _z1 = _head(member)
                across = 1 - run_axis(member)
                ends = [list(head), list(head)]
                ends[0][across], ends[1][across] = lo, hi
                a, b = sorted(line.station(p) for p in ends)
                hung.append((member, max(0.0, a), min(line.length_m, b)))
            if hung:
                out.append((stair, hung))
    return out


def hangs_wholly(model: Any, line: Any, lines: Any, tag: str) -> bool:
    """Whether stair ``tag`` puts nothing on ``line`` but its stringer heads: one straight
    flight, every free stringer hung here. A landing or a second flight may bear some other way."""
    stair = next((s for s in model.stairs if s.tag == tag), None)
    if stair is None or stair.layout != "straight":
        return False
    hung = {m.child_key for on, rows in flights_on(model, line, lines) if on.tag == tag
            for m, _lo, _hi in rows}
    return bool(hung) and hung == {m.child_key for m in stair.members if is_free(m)}


def stair_loads(model: Any, line: Any, lines: Any = ()) -> list[tuple]:
    """(lo, hi, (D, L, S), stair): plf over each stringer's strip, and the foot in lb."""
    out: list[tuple] = []
    for stair, hung in flights_on(model, line, lines):
        for member, lo, hi in hung:
            half = math.dist(member.p0, member.p1) / 2 / M_PER_FT
            out.append((lo, hi, (STAIR_DEAD_LOAD_PSF * half, STAIR_LIVE_LOAD_PSF * half, 0.0),
                        stair.tag))
        middle = (min(lo for _m, lo, _hi in hung) + max(hi for _m, _lo, hi in hung)) / 2
        out.append((middle, middle, (0.0, STAIR_FOOT_LB, 0.0), stair.tag))
    return out


def _head(member: FramedMember) -> tuple[tuple[float, float], float, float]:
    """The upper end: its plan point, bottom and top."""
    end = (member.z0_m if member.z0_end_m is None else member.z0_end_m,
           member.z1_m if member.z1_end_m is None else member.z1_end_m)
    return (member.p1, *end) if end[1] > member.z1_m else (member.p0, member.z0_m, member.z1_m)


def _off_the_face(line: Any, member: FramedMember) -> float | None:
    """How far off the beam's axis a stringer that hangs on it stands, or None."""
    rules = DEFAULT_HARDWARE_TAKEOFF_CONFIG.hanger_detection
    if not is_free(member):
        return None
    head, z0, z1 = _head(member)
    seat = rules.bearing_seat_tolerance_in * M_PER_IN
    if not (z0 < line.top_z - seat and z1 > line.soffit_z):
        return None
    run = math.dist(member.p0, member.p1)
    along = abs(sum(d * (b - a) for d, a, b in zip(line.direction, member.p0, member.p1,
                                                   strict=True)))
    if run <= 0.0 or along / run > math.cos(math.radians(rules.parallel_reject_deg)):
        return None
    s = line.station(head)
    if not 0.0 <= s <= line.length_m:
        return None
    off = math.dist(head, line.point(s))
    return off if off <= rules.end_gap_tolerance_in * M_PER_IN else None
