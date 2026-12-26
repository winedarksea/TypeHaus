"""What was framed behind a mount: an authored band's own boards, or a blocking course.

An authored band is a request. The framing pass stops it at a header, a rough sill and an
opening, so ``wall_backing_present`` reads the boards that were emitted, not the run authored.
"""

from __future__ import annotations

from collections.abc import Iterable

from typehaus.checks.advisory.backing_hung import STUD_CATEGORIES
from typehaus.checks.registry import CheckContext
from typehaus.quantities import M_PER_IN
from typehaus.resolve.backing_datum import band_datum_offset_m
from typehaus.resolve.framing.backing_panels import BackingBand
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember, ResolvedWall

_REACH_M = 1.0 * M_PER_IN
_STOPS = {"header": "header", "sill": "rough sill"}


def _run(wall: ResolvedWall, member: FramedMember) -> tuple[float, float]:
    """The member's extent along the wall; a vertical one is its own thickness."""
    (x0, y0), (x1, y1) = wall.axis
    axis_len = float(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5) or 1.0
    ends = sorted(((p[0] - x0) * (x1 - x0) + (p[1] - y0) * (y1 - y0)) / axis_len
                  for p in (member.p0, member.p1))
    half = cross_section(member.profile).width_m / 2 if ends[1] - ends[0] < 1e-6 else 0.0
    return ends[0] - half, ends[1] + half


def _band_z(ctx: CheckContext, wall: ResolvedWall, band: BackingBand) -> tuple[float, float]:
    low = (wall.base_ref_z_m + band.elevation_m
           + (band_datum_offset_m(ctx.model, wall, band) or 0.0))
    return low, low + band.height_m


def _crosses(member: FramedMember, z: tuple[float, float]) -> bool:
    return member.z1_m > z[0] + 1e-9 and member.z0_m < z[1] - 1e-9


def band_framed_at(ctx: CheckContext, wall: ResolvedWall, band: BackingBand,
                   bands: Iterable[BackingBand], station: float) -> bool:
    """Whether ``band`` put a board at ``station``. The studs its boards are cut between are
    part of the run; a stud with none of its boards beside it (a cripple on a header) is not.
    """
    # The emitter's own order and key (``framing/backing_panels.append_backing_members``).
    index = sorted(bands, key=lambda b: (b.elevation_m, b.tag)).index(band)
    z = _band_z(ctx, wall, band)
    spans = [(*_run(wall, m), m.child_key.startswith(f"backing-{index}-")) for m in wall.members
             if m.child_key.startswith(f"backing-{index}-")
             or (m.category in STUD_CATEGORIES and _crosses(m, z))]
    low, high, board = 0.0, float("-inf"), False
    for start, end, is_board in sorted(spans):
        if start > high + _REACH_M:
            if board and low - _REACH_M <= station <= high + _REACH_M:
                return True
            low, high, board = start, end, False
        high, board = max(high, end), board or is_board
    return board and low - _REACH_M <= station <= high + _REACH_M


def what_stops(ctx: CheckContext, wall: ResolvedWall, band: BackingBand,
               station: float) -> tuple[str, tuple[str, ...]]:
    """What stands where the band's board would be, in words, and the opening's tag."""
    over = next((o.tag for o in ctx.model.openings if o.host_wall == wall.tag
                 and abs(station - o.center_along_m) <= o.width_m / 2 + _REACH_M), None)
    at = f" at {over}" if over else ""
    tags = (over,) if over else ()
    z = _band_z(ctx, wall, band)
    for member in wall.members:
        if member.category in _STOPS and _crosses(member, z):
            low, high = _run(wall, member)
            if low <= station <= high:
                return f"the {member.profile} {_STOPS[member.category]}{at} stands there", tags
    return (f"the opening{at} is there" if over else "the wall has no height for it there"), tags


def blocking_course_behind(wall: ResolvedWall, low: float, station: float) -> bool:
    """Whether a ``FramingSpec.blocking_heights`` course stands at ``low`` behind ``station``.

    A course is a row of blocks fitted between the studs, so it is read as one run: its
    stations span from its first block's end to its last's.
    """
    base = wall.base_ref_z_m
    courses: dict[str, list[float]] = {}
    for member in wall.members:
        if member.category != "blocking" or not member.child_key.startswith("blocking-"):
            continue
        if not (member.z0_m - base - _REACH_M <= low <= member.z1_m - base + _REACH_M):
            continue
        courses.setdefault(member.child_key.split("-")[1], []).extend(_run(wall, member))
    return any(min(run) - _REACH_M <= station <= max(run) + _REACH_M
               for run in courses.values())
