"""Point, segment and ring helpers every package may use (plan or space, any one unit).

A root leaf: it imports nothing from ``typehaus``, so no layer has a reason for its own copy.
``vec`` holds the 3D vector algebra; what needs a resolved wall is ``resolve/geometry``."""

from __future__ import annotations

import math
from collections.abc import Sequence


def nearest_on_segment(point: Sequence[float], a: Sequence[float],
                       b: Sequence[float]) -> tuple[float, float]:
    """``(distance, t)`` from ``point`` to the segment ``a``->``b``, in plan or in space.

    ``t`` is held to [0, 1]. A segment of no length (a riser's two ends, in plan) answers the
    distance to that point at ``t = 0``.
    """
    d = [q - p for p, q in zip(a, b, strict=True)]
    span = sum(v * v for v in d)
    t = 0.0 if span == 0.0 else max(0.0, min(1.0, sum(
        (p - o) * v for p, o, v in zip(point, a, d, strict=True)) / span))
    return math.dist(point, [o + t * v for o, v in zip(a, d, strict=True)]), t


def distance_point_to_segment(point: tuple, p0: tuple, p1: tuple) -> float:
    """Shortest plan distance from ``point`` to the segment ``p0``→``p1``.

    Clamped to the segment, so a member ending beyond a beam's run is correctly *not*
    reported as touching it.
    """
    return nearest_on_segment(point[:2], p0[:2], p1[:2])[0]


def centerline_endpoints(ring: list) -> tuple:
    """The two ends of a thin plan strip's centreline (a sill plate, a beam footprint).

    Derived from the ring's longest edge rather than an axis-aligned bounding box, so a
    wall running on a diagonal reports its real ends.
    """
    if len(ring) < 2:
        raise ValueError("a centreline needs at least two ring points")
    edges = [(ring[index], ring[(index + 1) % len(ring)]) for index in range(len(ring))]
    start, end = max(edges, key=lambda edge: math.dist(edge[0], edge[1]))
    run = math.dist(start, end)
    if run <= 0.0:
        raise ValueError("degenerate ring has no centreline")
    direction = ((end[0] - start[0]) / run, (end[1] - start[1]) / run)
    center = (sum(point[0] for point in ring) / len(ring),
              sum(point[1] for point in ring) / len(ring))
    offsets = [(point[0] - center[0]) * direction[0] + (point[1] - center[1]) * direction[1]
               for point in ring]
    return (
        (center[0] + min(offsets) * direction[0], center[1] + min(offsets) * direction[1]),
        (center[0] + max(offsets) * direction[0], center[1] + max(offsets) * direction[1]),
    )


def merge_coincident_points(points: list, tolerance_m: float) -> list:
    """Collapse points within ``tolerance_m`` of each other to one representative point.

    Two sill runs that butt at a corner share one end; counting hardware at both would
    double the holdowns at every corner of the building.
    """
    merged: list = []
    for point in points:
        if not any(math.dist(point, kept) <= tolerance_m for kept in merged):
            merged.append(point)
    return merged


def point_in_ring(point: tuple, ring) -> bool:
    """Is ``point`` inside the closed plan ``ring``? Even-odd ray cast, boundary unspecified.

    A point exactly on an edge may answer either way, and every caller here is asking about a
    wall's MIDPOINT against a roof footprint — metres clear of the boundary either way — so
    the ambiguity is not reachable rather than merely tolerated.
    """
    points = list(ring)
    if len(points) < 3:
        return False
    x, y = point[0], point[1]
    inside = False
    previous = points[-1]
    for current in points:
        (x0, y0), (x1, y1) = previous, current
        if (y0 > y) != (y1 > y):
            t = (y - y0) / (y1 - y0)
            if x < x0 + t * (x1 - x0):
                inside = not inside
        previous = current
    return inside


def segment_crossing(a0: tuple, a1: tuple, b0: tuple, b1: tuple) -> tuple | None:
    """Where segment ``a`` crosses segment ``b`` in plan, as ``(point, t, u)``, or ``None``.

    ``t`` is the fraction along ``a`` and ``u`` the fraction along ``b``, which is what lets
    a caller interpolate an elevation on either member: a rafter's underside and a raked
    top plate are both functions of the fraction along their own run, and a crossing that
    reported only a point would make both unreadable.

    ``a`` is open and ``b`` is closed — ``0 < t < 1`` against ``-eps <= u <= 1+eps``. The
    asymmetry is deliberate and is the bearing case this was promoted out of
    (``joints/bearing``): a deck joist cantilevered past its outer beam has no END near that
    beam, yet it bears there, so a crossing strictly between ``a``'s ends is the question,
    while ``b`` counts at its own ends too. Parallel segments return ``None``.
    """
    (ax, ay), (bx, by) = a0, a1
    (cx, cy), (dx, dy) = b0, b1
    rx, ry, sx, sy = bx - ax, by - ay, dx - cx, dy - cy
    denom = rx * sy - ry * sx
    if abs(denom) < 1e-12:
        return None
    t = ((cx - ax) * sy - (cy - ay) * sx) / denom
    u = ((cx - ax) * ry - (cy - ay) * rx) / denom
    if not (0.0 < t < 1.0 and -1e-9 <= u <= 1.0 + 1e-9):
        return None
    return (ax + t * rx, ay + t * ry), t, u
