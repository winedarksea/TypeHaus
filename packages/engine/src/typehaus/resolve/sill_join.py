"""A plate piece too short for two anchors is not cut: the plate in line with it runs on over it.

IRC R403.1.6 asks for two anchors in every plate section, whatever its length (decision #194).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace

from typehaus.hardware.plan_geometry import centerline_endpoints
from typehaus.resolve.geometry import add, length, project_onto_axis, scale, sub, unit
from typehaus.resolve.model import ResolvedConstructionReturn, ResolvedModel

_TOL_M = 0.001


def _board(plate: ResolvedConstructionReturn) -> tuple:
    """What two pieces must share to be one board."""
    return plate.storey, plate.material_ref, plate.takeoff_category, plate.gasket_product


def _run_on(host: ResolvedConstructionReturn, short: ResolvedConstructionReturn):
    """``host`` lengthened over ``short``, or None where they do not meet end to end in line."""
    if (_board(host) != _board(short) or abs(host.z0_m - short.z0_m) > _TOL_M
            or abs(host.thickness_m - short.thickness_m) > _TOL_M):
        return None
    start, end = centerline_endpoints(list(host.outline))
    along = unit(sub(end, start))
    at = []
    for point in centerline_endpoints(list(short.outline)):
        t = project_onto_axis(point, start, along)
        if length(sub(point, add(start, scale(along, t)))) > _TOL_M:
            return None
        at.append(t)
    lo, hi = sorted(at)
    if abs(hi) <= _TOL_M:
        hi = host.length_m
    elif abs(lo - host.length_m) <= _TOL_M:
        lo = 0.0
    else:
        return None
    outline = tuple(
        add(p, scale(along, lo if project_onto_axis(p, start, along) < host.length_m / 2.0
                     else hi - host.length_m)) for p in host.outline)
    tags = tuple(dict.fromkeys((*host.element_tags, *short.element_tags[1:])))
    return replace(host, outline=outline, length_m=hi - lo, element_tags=tags)


def join_short_pieces(model: ResolvedModel, plates: Iterable[ResolvedConstructionReturn]
                      ) -> list[ResolvedConstructionReturn]:
    """Each piece too short for two anchors joined to the longest plate it runs on into.

    One with no plate in line stays as it is and ``code.R403_1_6_foundation_anchorage`` fails
    it. A pinned partition's plate takes no anchor, so it neither joins nor is joined to.
    """
    from typehaus.joints.sill_spots import LEAST_TWO_ANCHOR_M
    from typehaus.joints.sills import pinned_test

    pieces, pinned = list(plates), pinned_test(model)
    alone: set[str] = set()
    while (short := min((p for p in pieces if p.length_m < LEAST_TWO_ANCHOR_M
                         and p.uid not in alone and not pinned(p)),
                        key=lambda p: p.length_m, default=None)) is not None:
        joined = [(host.length_m, i, longer) for i, host in enumerate(pieces)
                  if host is not short and not pinned(host)
                  and (longer := _run_on(host, short)) is not None]
        if not joined:
            alone.add(short.uid)
            continue
        _, index, longer = max(joined, key=lambda j: j[0])
        pieces[index] = longer
        pieces = [p for p in pieces if p is not short]
    return pieces
