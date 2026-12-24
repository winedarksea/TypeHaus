"""Where the parts that hold one plate piece down stand along it."""

from __future__ import annotations

import math

from typehaus.hardware.config import FT_TO_M, SillPlateAnchorRules
from typehaus.hardware.plan_geometry import centerline_endpoints
from typehaus.quantities import M_PER_IN
from typehaus.resolve.sill_solids import framed_on_the_pour

#: An anchor's least distance from a plate's end: 7 bolt diameters is 3 1/2" (R403.1.6), and
#: the MASA's own is 4" (ESR-2555).
LEAST_END_M = 4.0 * M_PER_IN
#: R403.1.6's most.
MOST_END_M = 12.0 * M_PER_IN
#: Two anchors in one plate stand at least a 3" washer apart.
_LEAST_APART_M = 3.0 * M_PER_IN
#: Two run ends this close are one corner.
_CORNER_M = 6.0 * M_PER_IN
#: Two framed plates this close end to end lie on one sill board.
_MEET_M = 0.002
#: The shortest plate piece that holds two anchors.
LEAST_TWO_ANCHOR_M = 2.0 * LEAST_END_M + _LEAST_APART_M


def anchor_spots(length_m: float, rules: SillPlateAnchorRules) -> list[float]:
    """Distances along one plate piece of its anchors (IRC R403.1.6; Minn. R. 1309.0403).

    Two or more, one near each end, none farther apart than the pitch. A piece two do not fit
    in is joined to the plate in line with it (``resolve/sill_join``); one left alone draws the
    one that fits, and the check fails it.
    """
    if length_m < LEAST_TWO_ANCHOR_M:
        return [length_m / 2.0]
    end = min(rules.end_distance_in * M_PER_IN, max(length_m / 4.0, LEAST_END_M))
    between, pitch = length_m - 2.0 * end, rules.mudsill_anchor_pitch_ft * FT_TO_M
    count = max(rules.minimum_anchors_per_run, math.ceil(between / pitch - 1e-9) + 1)
    return [end + between * index / (count - 1) for index in range(count)]


def _overlap(line, run: float, member) -> tuple[float, float]:
    """The stretch of ``run`` a framed plate covers; empty where it covers none."""
    (x, y), (ux, uy) = line
    a, b = sorted((p[0] - x) * ux + (p[1] - y) * uy for p in (member.p0, member.p1))
    return max(0.0, a), min(run, b)


def _touching(spans) -> list[tuple[float, float]]:
    """``spans`` with those that meet end to end joined."""
    out: list[tuple[float, float]] = []
    for lo, hi in sorted(s for s in spans if s[1] > s[0]):
        if out and lo <= out[-1][1] + _MEET_M:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def board_span(model, ret, returns) -> tuple[float, float]:
    """``(from, to)`` along ``ret`` that its board surely covers; the run itself goes corner to
    corner. A wall's own bottom plate is as framed. Of two sills under joists that meet at
    a corner one stops at the other's edge, so both ends are measured from there: 6" on is
    still within 12" of the corner."""
    start, end = centerline_endpoints(list(ret.outline))
    run = ret.length_m
    if run <= 0.0:
        return 0.0, run
    ux, uy = (end[0] - start[0]) / run, (end[1] - start[1]) / run
    if framed_on_the_pour(model, ret):
        boards = [_overlap((start, (ux, uy)), run, m) for tag in ret.element_tags[1:]
                  if (wall := model.wall(tag)) is not None
                  for m in wall.members if m.child_key.startswith("plate-bottom")]
        lo, hi = max(_touching(boards), key=lambda b: b[1] - b[0], default=(0.0, run))
        return (lo, hi) if hi > lo else (0.0, run)
    trims = [0.0, 0.0]
    for other in returns:
        a, b = centerline_endpoints(list(other.outline))
        if (other is ret or abs(other.z0_m - ret.z0_m) > _CORNER_M
                or abs((b[0] - a[0]) * ux + (b[1] - a[1]) * uy) > 0.1 * other.length_m):
            continue
        for index, point in enumerate((start, end)):
            if min(math.dist(point, a), math.dist(point, b)) <= _CORNER_M:
                trims[index] = min(other.thickness_m, _CORNER_M)
    return (trims[0], run - trims[1]) if run - sum(trims) > 0.0 else (0.0, run)


def one_anchor_pieces(model, returns) -> list:
    """The plate pieces too short for two anchors."""
    return [ret for ret in returns
            if (span := board_span(model, ret, returns))[1] - span[0] < LEAST_TWO_ANCHOR_M]


def joined_pieces(model, returns) -> list:
    """The plates that run on over a short piece under a second wall (``resolve/sill_join``)."""
    return [ret for ret in returns
            if sum(model.wall(tag) is not None for tag in ret.element_tags[1:]) > 1]


def pin_spots(length_m: float, rules: SillPlateAnchorRules) -> list[float]:
    """The same for a partition's pins: at the pitch, inset from the ends."""
    pitch = rules.partition_pin_pitch_in * M_PER_IN
    count = max(rules.minimum_anchors_per_run, int(math.floor(length_m / pitch + 1e-9)) + 1)
    if count == 1:
        return [length_m / 2.0]
    end = min(rules.end_distance_in * M_PER_IN, length_m / 4.0)
    return [end + (length_m - 2.0 * end) * index / (count - 1) for index in range(count)]
