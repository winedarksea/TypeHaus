"""Studs behind a cast-in hold-down strap (STHD), over its full width.

The strap is cast before the wall stands, so the framing goes to it: ``strap_points`` lists
the leaves per framed wall, ``strap_stud_stations`` the exact studs missing behind one, which
``frame_wall`` stands as ``stud-strap-<i>``. ``backed_m`` measures the result for
``structural.strap_hold_down_embedment``; a station something else occupies is left out, and
that check FAILs the strap.
"""

from __future__ import annotations

import math

from shapely.geometry import LineString, Polygon

from typehaus.hardware.catalog import allowable_for_model
from typehaus.hardware.esr2920 import is_strap_holdown
from typehaus.model.enums import ConnectorKind
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.intervals import subtract
from typehaus.resolve.overlay import union_all

__all__ = ["STRAP_WIDE_M", "TOL_M", "backed_m", "needs_double", "strap_points",
           "strap_stud_stations"]

STRAP_WIDE_M = 3.0 * M_PER_IN  # an STHD's width on the stud
TOL_M = 0.125 * M_PER_IN
_ON_FACE_M = 0.25 * M_PER_IN  # wood this near the leaf is what it lies on
_UPRIGHTS = frozenset({"stud", "king", "corner", "jack"})
_CUT_ROUND = frozenset({"plate", "raked_plate", "blocking"})  # never in a new stud's way
_NEEDS = "double 2x"  # the catalog's words for the member such a strap nails to


def needs_double(part: str, plan) -> bool:
    load = allowable_for_model(part, plan)
    return load is not None and _NEEDS in load.fasteners


def strap_points(plan, model) -> dict[str, list[tuple[float, float]]]:
    """Framed wall tag -> the leaf point of each STHD, authored or derived, nailed to it."""
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as config
    from typehaus.joints.sills import strap_holdown_model, strap_holdown_stations

    out: dict[str, list[tuple[float, float]]] = {}
    for el in plan.all_elements():
        if (getattr(el, "kind", None) is not ConnectorKind.HOLD_DOWN
                or getattr(el, "position", None) is None
                or not is_strap_holdown(el.size) or not needs_double(el.size, plan)):
            continue
        framed = next((tag for tag in el.connects if (w := model.wall(tag)) is not None
                       and not w.is_foundation), None)
        if framed is not None:
            out.setdefault(framed, []).append(el.position.xy_m)
    for station in strap_holdown_stations(model, config.sill_plate_anchors,
                                          config.sill_plate_takeoff_category):
        if station.framed_tag and needs_double(strap_holdown_model(model, station), plan):
            out.setdefault(station.framed_tag, []).append(station.point_m)
    return out


def _wood(wall, members, leaf, u) -> list[tuple[float, float]]:
    """Along-wall spans, off ``leaf``, of the uprights its face lies on: those on the side of
    the leaf the wall's own studs stand. A crossing wall's stud in front of it backs nothing."""
    ring = next(lyr.polygon for lyr in wall.layers
                if lyr.function == "structure" and lyr.polygon)
    n = (-u[1], u[0])
    off = [(p[0] - leaf[0]) * n[0] + (p[1] - leaf[1]) * n[1] for p in ring]
    side = 1.0 if min(off) + max(off) > 0 else -1.0
    v = (n[0] * side, n[1] * side)
    half = STRAP_WIDE_M / 2.0

    def at(s: float, d: float) -> tuple[float, float]:
        return (leaf[0] + u[0] * s + v[0] * d, leaf[1] + u[1] * s + v[1] * d)

    # Off the face itself, so wood that only touches the leaf's other side stays out.
    band = Polygon([at(-half, _ON_FACE_M / 2), at(half, _ON_FACE_M / 2),
                    at(half, _ON_FACE_M), at(-half, _ON_FACE_M)])
    spans = []
    for m in members:
        if m.category not in _UPRIGHTS or m.p0 != m.p1:
            continue
        hit = Polygon(member_footprint(m)[0]).intersection(band)
        if hit.is_empty or hit.area <= 0:
            continue
        along = [(p[0] - leaf[0]) * u[0] + (p[1] - leaf[1]) * u[1]
                 for p in hit.exterior.coords]
        spans.append((min(along), max(along)))
    return spans


def backed_m(model, strap) -> float | None:
    """How much of an ``EmbeddedStrap``'s width has a stud behind it; ``None``: no framed wall."""
    wall = model.wall(strap.framed_tag) if strap.framed_tag else None
    if wall is None or not wall.members:
        return None
    (x0, y0), (x1, y1) = wall.axis
    run = math.hypot(x1 - x0, y1 - y0)
    members = [m for other in model.walls if other.storey == wall.storey for m in other.members]
    spans = _wood(wall, members, strap.leaf_xy, ((x1 - x0) / run, (y1 - y0) / run))
    return union_all([LineString([(a, 0.0), (b, 0.0)]) for a, b in spans]).length


def strap_stud_stations(wall, points, p0, d) -> tuple[float, ...]:
    """Stations on ``wall``'s framing axis (``p0``, ``d``) of the studs missing behind each
    strap: tight to the stud already there, else side by side about the strap's centre."""
    def span(m) -> tuple[float, float]:
        s = [(x - p0[0]) * d[0] + (y - p0[1]) * d[1] for x, y in member_footprint(m)[0]]
        return min(s), max(s)

    taken = [span(m) for m in wall.members if m.category not in _CUT_ROUND]
    soles = [m for m in wall.members if m.child_key.startswith("plate-bottom")]
    if not soles:
        return ()
    thickness = next((cross_section(m.profile).width_m for m in wall.members
                      if m.category == "stud"), 1.5 * M_PER_IN)
    out: list[float] = []
    half = STRAP_WIDE_M / 2.0
    for point in points:
        s = (point[0] - p0[0]) * d[0] + (point[1] - p0[1]) * d[1]
        backed = [(s + a, s + b) for a, b in _wood(wall, wall.members, point, d)]
        for lo, hi in subtract(s - half, s + half, [*backed, *(
                (c - thickness / 2, c + thickness / 2) for c in out)]):
            if hi - lo <= TOL_M:
                continue
            count = math.ceil((hi - lo) / thickness - 1e-3)
            if lo > s - half + 1e-6:
                first = lo + thickness / 2
            elif hi < s + half - 1e-6:
                first = hi - (count - 0.5) * thickness
            else:
                first = (lo + hi) / 2 - (count - 1) / 2 * thickness
            for i in range(count):
                c = first + i * thickness
                a, b = c - thickness / 2, c + thickness / 2
                if (any(a < t1 - 1e-6 and b > t0 + 1e-6 for t0, t1 in taken)
                        or not any(q0 - 1e-6 <= a and b <= q1 + 1e-6
                                   for q0, q1 in map(span, soles))):
                    continue
                out.append(c)
                taken.append((a, b))
    return tuple(sorted(out))
