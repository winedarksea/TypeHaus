"""Complete girt support after opening packs move blocks off their usual stud grid."""

import math
from collections.abc import Callable, Iterable
from dataclasses import replace

from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import FramedMember

_SPACING_TOLERANCE_M = 1e-9
#: Members along the wall that a block bears on wherever it lands.
RAILS = frozenset({"plate", "raked_plate", "header", "sill", "blocking"})


def is_flat_header(member: FramedMember) -> bool:
    """The R602.7.4 head: a 2x laid on its face, with no cripples over it."""
    return (member.category == "header"
            and member.z1_m - member.z0_m <= cross_section(member.profile).width_m + 1e-6)


def screw_reach(face: float, edge: float) -> float:
    """How far off a ``face``-wide block's centre its screw may stand, ``edge`` inside the
    block; none where the screw's edge distance is not stated."""
    return max(0.0, face / 2.0 - edge) if edge > 0.0 else 0.0


def in_reach(bottom: float, top: float, z0: float, face: float, reach: float,
             radius: float) -> bool:
    """Whether the screw of a block at ``z0`` can be driven wholly between two heights."""
    centre = z0 + face / 2.0
    return (max(bottom + radius, centre - reach)
            <= min(top - radius, centre + reach) + _SPACING_TOLERANCE_M)


def rail_reader(members: Iterable[FramedMember], station_of: Callable[[FramedMember], float],
                face: float, posts: Iterable[tuple[float, float]] = (), reach: float = 0.0,
                radius: float = 0.0) -> Callable[[float, float], bool]:
    """``(station, z0) -> bool``: whether a block's screw there can reach a rail, raked or level, or
    one of the ``posts`` (``(centre, half)``) that stand in the wall for its whole height.
    A block over a flat header counts: it gets its own cripple (``head_backing``)."""
    posts = tuple(posts)
    rails = []
    for m in members:
        if m.category in RAILS and m.p0 != m.p1:
            lo = station_of(m)
            run = ((m.p1[0] - m.p0[0]) ** 2 + (m.p1[1] - m.p0[1]) ** 2) ** 0.5
            rise = 0.0 if m.z0_end_m is None else m.z0_end_m - m.z0_m
            top = math.inf if is_flat_header(m) else m.z1_m
            rails.append((lo, lo + run, m.z0_m, top, rise / run))

    def behind(station: float, z0: float) -> bool:
        return any(abs(station - c) <= half for c, half in posts) or any(
            lo <= station <= hi
            and in_reach(bottom + slope * (station - lo), top + slope * (station - lo), z0, face,
                         reach, radius) for lo, hi, bottom, top, slope in rails)
    return behind


def onto_wood(stations: Iterable[float], *, bay: float, limit: float, face: float, lap: float,
              verticals: tuple[tuple[float, float, float], ...], z0: float,
              behind: Callable[[float, float], bool], bounds: tuple[float, float],
              in_void: Callable[[float], bool]) -> list[float]:
    """Move a field block that laps no framing at all onto an upright of its own bay.

    Over a header the cripples keep the opening's rhythm, not the wall's, so a module block can
    stand between two of them. It takes the one that keeps the bays either side of it within
    ``limit``, then the nearer. ``bay`` is a stud bay: past it is another bay's upright.
    """
    half = face / 2
    out = sorted(stations)
    at_height = [c for c, bottom, top in verticals if bottom < z0 + face and top > z0]
    for i, station in enumerate(out):
        if min(station - bounds[0], bounds[1] - station) <= half + _SPACING_TOLERANCE_M:
            continue  # an end block: a corner post, a jamb post or `land_free_ends`
        if behind(station, z0) or any(abs(c - station) < half + lap for c in at_height):
            continue
        low = out[i - 1] if i else bounds[0]
        high = out[i + 1] if i + 1 < len(out) else bounds[1]
        out[i] = min((c for c in at_height
                      if abs(c - station) < bay - _SPACING_TOLERANCE_M
                      and bounds[0] + half <= c <= bounds[1] - half and not in_void(c)
                      and all(abs(c - other) >= face for other in out if other != station)),
                     key=lambda c: (max(c - low, high - c) > limit + _SPACING_TOLERANCE_M,
                                    abs(c - station)), default=station)
    return out


def complete_support_stations(stations: Iterable[float], *, spacing: float, face: float,
                              verticals: tuple[tuple[float, float, float], ...],
                              z0: float, bounds: tuple[float, float],
                              in_void: Callable[[float], bool]) -> list[float]:
    """Add an actual stud anchor only where snapping stretched a bay past its limit.

    Doubled opening packs can move two neighboring module blocks away from each
    other. The additional block must land on real framing, clear of the opening.
    """
    stations = sorted(set(stations))
    half = face / 2
    limit = spacing + face
    index = 0
    while index + 1 < len(stations):
        low, high = stations[index:index+2]
        if high - low <= limit + _SPACING_TOLERANCE_M:
            index += 1
            continue
        candidates = [center for center, bottom, top in verticals
                      if bottom < z0 + face and top > z0
                      and low + face <= center <= high - face
                      and bounds[0] + half <= center <= bounds[1] - half
                      and not in_void(center)]
        if not candidates:
            index += 1  # The structural support check reports a gap with no valid anchor.
            continue
        center = min(candidates, key=lambda center: abs(center - (low + high)/2))
        stations.insert(index + 1, center)
    return stations


def land_free_ends(stations: list[float], *, reach: float, face: float, lap: float,
                   verticals: tuple[tuple[float, float, float], ...], z0: float,
                   bounds: tuple[float, float], free: tuple[bool, bool],
                   in_void: Callable[[float], bool]) -> list[float]:
    """Move a free course end's block inward onto the nearest stud when it laps none.

    A course cut by a rake starts wherever the rake crosses it, so its end block can land
    between studs (decision #109 moved every catlin gable's by 2"). The girt end then
    cantilevers past the block; a block already on that stud absorbs it.
    """
    half = face / 2
    out = sorted(stations)
    for end, sign in ((0, 1.0), (-1, -1.0)):
        if not out or not free[end]:
            continue
        station = out[end]
        if abs(station - (bounds[end] + sign * half)) > _SPACING_TOLERANCE_M:
            continue
        at_height = [c for c, bottom, top in verticals if bottom < z0 + face and top > z0]
        if any(abs(c - station) <= half - lap + 1e-6 for c in at_height):
            continue
        inward = [c for c in at_height
                  if 0 < sign * (c - station) <= reach
                  and bounds[0] + half <= c <= bounds[1] - half and not in_void(c)]
        if not inward:
            continue
        target = min(inward, key=lambda c: abs(c - station))
        out.pop(end)
        if not any(abs(s - target) < face for s in out):
            out.append(target)
        out.sort()
    return out


def below_rake(field, rakes, station_of, face: float, reach: float) -> list:
    """``field`` with each block a rake nailer's block laps set down to clear it: a loose offcut,
    moved no further than ``reach``, which its screw through the course can still follow."""
    out = []
    for block in field:
        laps = [block.z1_m - r.z0_m for r in rakes
                if block.child_key[:8] == r.child_key[:8]  # one tier
                and abs(station_of(block) - station_of(r)) < face - 1e-6
                and block.z0_m < r.z0_m]
        drop = max(laps, default=0.0)
        out.append(replace(block, z0_m=block.z0_m - drop, z1_m=block.z1_m - drop)
                   if 1e-6 < drop <= reach + 1e-6 else block)
    return out
