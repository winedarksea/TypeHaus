"""Vectorised hard/soft/rail queries for a whole lattice at once.

Each function answers exactly what the scalar ``RoutingSpace`` method does, point for point
(same GEOS predicates, same float ops), so a graph built from them is bit-identical to the
scalar build. Only the call overhead goes: one tree query per elevation rather than per node
or edge. Which prism a lone terminal stands in stays on the scalar path. The scalar edge
query (``soft_along``) and the per-room length pricing (``room_lengths``) live here too:
a room bills the metres of an edge inside it, summed over rooms."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import LineString, Point

from typehaus.routing.grid import GRID_M

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.obstacles import SoftPrism
    from typehaus.routing.space import RoutingSpace

_GRID_M = GRID_M
_FT = 0.3048
_MIN_PIECE_M = 0.003175  # the check's 1/8": less is a vertex clipping the ring


def _meets(shapes: list[Any], z0: np.ndarray, z1: np.ndarray, geoms: np.ndarray,
           low: np.ndarray, high: np.ndarray, *, open_ends: bool = False
           ) -> tuple[np.ndarray, np.ndarray]:
    """``(geometry, shape)`` index pairs that meet in plan and in elevation.

    One query per elevation, of the shapes in it against a tree of the geometries: GEOS
    prepares the shape it asks with, and a lattice has many points to each obstacle.
    ``open_ends`` is a riser's reading: one standing on a shape's top is not in it."""
    gi, si = [], []
    footprints = np.array(shapes, dtype=object)
    spans, group = np.unique(np.column_stack((low, high)), axis=0, return_inverse=True)
    group = np.asarray(group).ravel()
    for k, (lo, hi) in enumerate(spans):
        here = ((z0 < hi - _GRID_M) & (z1 > lo + _GRID_M) if open_ends
                else (z0 <= hi) & (lo <= z1))
        chosen = np.flatnonzero(here)
        if not len(chosen):
            continue
        rows = np.flatnonzero(group == k)
        s, g = STRtree(geoms[rows]).query(footprints[chosen], predicate="intersects")
        gi.append(rows[g])
        si.append(chosen[s])
    if not gi:
        return np.zeros(0, dtype=int), np.zeros(0, dtype=int)
    return np.concatenate(gi), np.concatenate(si)


def _spans(prisms: list[Any]) -> tuple[list[Any], np.ndarray, np.ndarray]:
    return ([p.footprint for p in prisms], np.array([p.z0_m for p in prisms]),
            np.array([p.z1_m for p in prisms]))


def points_blocked(space: RoutingSpace, xs: np.ndarray, ys: np.ndarray,
                   z: np.ndarray) -> np.ndarray:
    """``space.blocked(point, z) is not None`` for many points."""
    out = np.zeros(len(xs), dtype=bool)
    if space.hard and len(xs):
        out[_meets(*_spans(space.hard), shapely.points(np.column_stack((xs, ys))), z, z)[0]] = True
    return out


def edges_state(space: RoutingSpace, a: np.ndarray, b: np.ndarray,
                axis: np.ndarray) -> np.ndarray:
    """``edge_blocked(...) is not None`` with no ``ignore``, for many edges. ``a``/``b`` are
    (N, 3) x, y, z endpoints and ``axis`` is 0 for x, 1 for y, 2 for a riser."""
    blocked = np.zeros(len(a), dtype=bool)
    if not len(a):
        return blocked
    mid = (a + b) / 2.0
    if space.hard:
        # An edge's middle; for a riser its whole height too.
        blocked = points_blocked(space, mid[:, 0], mid[:, 1], mid[:, 2])
        risers = np.flatnonzero((axis == 2) & ~blocked)
        if len(risers):
            low = np.minimum(a[risers, 2], b[risers, 2])
            high = np.maximum(a[risers, 2], b[risers, 2])
            hit, _ = _meets(*_spans(space.hard), shapely.points(a[risers, :2]), low, high,
                            open_ends=True)
            blocked[risers[hit]] = True
    level = np.flatnonzero((axis < 2) & ~blocked)
    if not len(level):
        return blocked
    lines = shapely.linestrings(np.stack((a[level, :2], b[level, :2]), axis=1))
    if space.hard:
        # Oblique or round footprints can be clipped between nodes: test the segment.
        exact = [(p, s.context) for p, s in zip(space.hard, space._exact_footprints(),
                                                strict=True) if s is not None]
        if exact:
            z0, z1 = (np.array([getattr(p, end) for p, _ in exact]) for end in ("z0_m", "z1_m"))
            hit, _ = _meets([g for _, g in exact], z0, z1, lines, mid[level, 2], mid[level, 2])
            blocked[level[hit]] = True
    # Rails are not hard prisms: checked even when ``hard`` is empty.
    live = np.flatnonzero(~blocked[level])
    if space.rails and len(live):
        rows = level[live]
        blocked[rows[_rail_hits(space, lines[live], a[rows], b[rows], axis[rows])]] = True
    return blocked


class SoftRows:
    """``soft_along`` for many edges, from one pass: ``at(i)`` is edge ``i``'s soft prisms."""

    def __init__(self, space: RoutingSpace, a: np.ndarray, b: np.ndarray,
                 axis: np.ndarray) -> None:
        self.prisms = space.soft
        self.start = np.zeros(len(a) + 1, dtype=int)
        self.index = np.zeros(0, dtype=int)
        if not space.soft or not len(a):
            return
        shapes = shapely.linestrings(np.stack((a[:, :2], b[:, :2]), axis=1))
        risers = axis == 2
        shapes[risers] = shapely.points(a[risers][:, :2])
        gi, si = _meets(*_spans(space.soft), shapes, np.minimum(a[:, 2], b[:, 2]),
                        np.maximum(a[:, 2], b[:, 2]))
        self.index = si[np.lexsort((si, gi))]
        self.start = np.concatenate(([0], np.cumsum(np.bincount(gi, minlength=len(a)))))

    def at(self, row: int) -> list[SoftPrism]:
        return [self.prisms[k] for k in self.index[self.start[row]:self.start[row + 1]]]


def _rail_hits(space: RoutingSpace, lines: np.ndarray, a: np.ndarray, b: np.ndarray,
               axis: np.ndarray) -> np.ndarray:
    """Indices into ``lines`` that ``space._rail_blocked`` would block."""
    if space._rail_index is None:
        space._rail_blocked((0.0, 0.0), (1.0, 0.0), 0.0)  # builds the index
    rails = space.rails
    r_axis = np.array([0 if r[0] == "x" else 1 for r in rails])
    r_station, r_lo, r_hi, r_half, r_z0, r_z1 = (
        np.array([r[i] for r in rails]) for i in (1, 2, 3, 4, 5, 6))
    grow = space.radius_m + space.clearance_m
    qi, pi = space._rail_index.query(lines, predicate="intersects")
    ax = axis[qi]
    station = np.where(ax == 0, a[qi, 1], a[qi, 0])
    lo_e = np.where(ax == 0, np.minimum(a[qi, 0], b[qi, 0]), np.minimum(a[qi, 1], b[qi, 1]))
    hi_e = np.where(ax == 0, np.maximum(a[qi, 0], b[qi, 0]), np.maximum(a[qi, 1], b[qi, 1]))
    z = ((a[qi, 2] + b[qi, 2]) / 2.0)
    ok = ((r_axis[pi] == ax)
          & ~(np.abs(station - r_station[pi]) >= r_half[pi] + grow - _GRID_M)
          & (r_z0[pi] - grow < z) & (z < r_z1[pi] + grow)
          & (np.minimum(hi_e, r_hi[pi]) - np.maximum(lo_e, r_lo[pi]) > _GRID_M))
    return np.unique(qi[ok])


def soft_along(space: RoutingSpace, a: tuple[float, float, float],
               b: tuple[float, float, float]) -> list[SoftPrism]:
    """Soft prisms whose footprint meets the edge ``a``-``b`` and whose band overlaps its z span."""
    if not space.soft:
        return []
    probe = Point(a[:2]) if a[:2] == b[:2] else LineString([a[:2], b[:2]])
    lo, hi = min(a[2], b[2]), max(a[2], b[2])
    found = [space.soft[i] for i in sorted(int(i) for i in space._index("soft").query(
        probe, predicate="intersects")) if space.soft[i].z0_m <= hi
        and lo <= space.soft[i].z1_m]
    return found


def room_lengths(soft: list[SoftPrism], a, b, radius_m: float = 0.0
                 ) -> tuple[list[tuple[float, str | None]], str | None]:
    """``([(ft inside, occupancy) per room], bay)`` for the edge ``a``-``b``.

    ``bay`` is ``"cold"`` when the edge reaches the cold side of an exterior bay (or a bay
    with no reading), ``"warm"`` when it stays in the warm lane, else None. It prices a
    cavity, not a length: the caller bills the whole edge.
    """
    if not soft:
        return [], None
    mid = Point((a.x + b.x) / 2.0, (a.y + b.y) / 2.0)
    vertical = a.x == b.x and a.y == b.y
    line = None if vertical else LineString([(a.x, a.y), (b.x, b.y)])
    lo, hi = min(a.z, b.z), max(a.z, b.z)
    rooms: list[tuple[float, str | None]] = []
    bay: str | None = None
    for prism in soft:
        if prism.kind == "wall":
            if prism.occupancy == "exterior" and bay != "cold":
                bay = _bay(prism, a, b, mid, line, lo, hi, radius_m) or bay
        elif prism.kind == "room":
            if vertical:
                inside = (min(hi, prism.z1_m) - max(lo, prism.z0_m)) / _FT
                if inside > 0 and prism.footprint.covers(mid):
                    rooms.append((inside, prism.occupancy))
            elif prism.z0_m <= a.z <= prism.z1_m:
                whole = (abs(b.x - a.x) + abs(b.y - a.y)) / _FT
                inside = (whole if prism.footprint.covers(line)
                          else prism.footprint.intersection(line).length / _FT)
                if inside > 0:
                    rooms.append((inside, prism.occupancy))
    return rooms, bay


def _bay(prism: SoftPrism, a, b, mid, line, lo: float, hi: float,
         radius_m: float) -> str | None:
    """``"cold"``/``"warm"`` for an edge with 1/8" or more in an exterior bay, else None.

    Graded at the deepest point the edge reaches, where ``mep.supply_freeze_exposure``
    grades a piece's worst end. A bay with no reading (no design temp) is all cold.
    """
    z0, z1 = max(lo, prism.z0_m), min(hi, prism.z1_m)
    if line is None:
        if z1 - z0 < _MIN_PIECE_M or not prism.footprint.covers(mid):
            return None
        points, zs = [(a.x, a.y)], (z0, z1)
    else:
        if not prism.z0_m <= a.z <= prism.z1_m:
            return None
        inside = prism.footprint.intersection(line)
        if inside.length < _MIN_PIECE_M:
            return None
        points = [p for part in getattr(inside, "geoms", [inside])
                  for p in getattr(part, "coords", ())]
        zs = (a.z,)
    if prism.bay is None:
        return "cold"
    deepest = max(prism.bay.depth_t(x, y) for x, y in points)
    return "cold" if any(prism.bay.cold(deepest, z, radius_m) for z in zs) else "warm"
