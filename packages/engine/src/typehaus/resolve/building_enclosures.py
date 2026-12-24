"""The foundation-wall enclosures buildings stand in: what grade is measured away from.

Read by the R401.3 checks and by the finished-grade surface (``site_surface.py``).
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import LineString
from shapely.ops import polygonize

from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.overlay import union_all
from typehaus.resolve.site_earth import open_excavation_floors

#: Fraction of an enclosure that must be floored by an open excavation before the
#: enclosure is read as a hole rather than a building. The sunken court reads 0.93 and the
#: house and garage read 0.00, so anything in the middle of that range would do; a simple
#: majority is the one that needs no tuning.
_EXCAVATION_MAJORITY = 0.5

#: Plan tolerances for "this wall stands on that foundation line" (metres).
_ON_LINE_TOL_M = 0.0127      # 1/2" off the foundation run's line
_MIN_BEARING_OVERLAP_M = 0.3048  # and sharing at least a foot of it


def _bridging_walls(foundation: list, walls: list) -> list:
    """Walls collinear with, and bearing on, a foundation run — the ones that span its gaps.

    A stem gapped under a vehicle door is still a building: the wall above runs across the
    opening on its header. Such a wall adds nothing where the foundation already is, and
    closes the ring where it is not. Collinearity plus a real overlap keeps a freestanding
    wall that merely touches a foundation line from inventing a ring.
    """
    bridges = []
    for wall in walls:
        a, b = wall.axis[0], wall.axis[1]
        line = LineString([a, b])
        for run in foundation:
            p, q = run.coords[0], run.coords[-1]
            dx, dy = q[0] - p[0], q[1] - p[1]
            span = (dx * dx + dy * dy) ** 0.5
            if span < 1e-9:
                continue
            off = [abs((pt[0] - p[0]) * dy - (pt[1] - p[1]) * dx) / span for pt in (a, b)]
            if max(off) <= _ON_LINE_TOL_M and \
                    line.buffer(_ON_LINE_TOL_M).intersection(run).length >= \
                    _MIN_BEARING_OVERLAP_M:
                bridges.append(line)
                break
    return bridges


def _ground_floor_axes(model: ResolvedModel) -> list:
    """Each building's lowest walled storey, with whatever shares its level: the ring a house
    on a thickened slab, with no foundation wall of its own, stands in."""
    out = []
    for building in model.plan.buildings():
        storeys = sorted(model.plan.storeys_of(building.tag), key=lambda s: s.elevation.meters)
        walled = {wall.storey for wall in model.walls}
        lowest = next((s.tag for s in storeys if s.tag in walled), None)
        if lowest is not None:
            beside = {s.tag for s in storeys} & set(model.plan.level_of(lowest))
            out += [LineString([wall.axis[0], wall.axis[1]])
                    for wall in model.walls if wall.storey in beside]
    return out


def foundation_enclosures(model: ResolvedModel) -> list[Any]:
    """Every foundation-wall enclosure a **building** stands in, largest first.

    R401.3 asks that the ground fall away from "the building". A site with one house has
    one such ring; this one has three — the house at 1,296 sf, the detached garage at 576,
    and the sunken court's retaining run at 562 — and until 2026-09-10 the helper here kept
    only the largest and silently discarded the other two. The garage had therefore never
    been graded by anything, and no station had ever been authored around it.

    Two rings are returned here, not three. **An open excavation is not a building**: the
    sunken court is ground the site drains *into* by design, and asking grade to fall away
    from a retaining wall is asking the court to fill. That is earned from positive
    evidence rather than assumed from a tag — ``resolve.site_earth.open_excavation_floors``
    already identifies a below-grade slab with no conditioned room over it, and an
    enclosure a majority floored by one is a hole.

    A foundation run gapped under a door is closed by the wall standing on it
    (``_bridging_walls``): catlin's garage stem is an open U under its overhead door since
    2026-09-23, and read off the stem alone the garage stopped being graded at all.

    A plan with no foundation wall anywhere stands on slabs, and its ground-floor walls are
    the ring instead (``_ground_floor_axes``). Empty when nothing closes a ring.
    """
    segments = [LineString([wall.axis[0], wall.axis[1]])
                for wall in model.walls if wall.is_foundation]
    if segments:
        segments += _bridging_walls(
            segments, [wall for wall in model.walls if not wall.is_foundation])
    else:
        segments = _ground_floor_axes(model)
    if not segments:
        return []
    faces = list(polygonize(union_all(segments)))
    if not faces:
        return []
    merged = union_all(faces)
    polys = list(merged.geoms) if merged.geom_type == "MultiPolygon" else [merged]
    excavations = [polygon for _tag, polygon, _z in open_excavation_floors(model)]
    if excavations:
        dug = union_all(excavations)
        polys = [poly for poly in polys
                 if poly.intersection(dug).area <= _EXCAVATION_MAJORITY * poly.area]
    return sorted(polys, key=lambda poly: poly.area, reverse=True)
