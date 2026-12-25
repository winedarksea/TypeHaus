"""Vectorised hard/soft/rail queries for a whole lattice at once.

Each function answers exactly what the scalar ``RoutingSpace`` method does, point for point
(same GEOS predicates, same float ops), so a graph built from them is bit-identical to the
scalar build. Only the call overhead goes: one STRtree query per level rather than per node
or edge. Which prism a lone terminal stands in stays on the scalar path. The scalar edge
query (``soft_along``) and the per-room length pricing (``room_lengths``) live here too:
a room bills the metres of an edge inside it, summed over rooms."""

from __future__ import annotations

from typing import TYPE_CHECKING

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


def _flags(tree: STRtree, geoms: np.ndarray, z: np.ndarray, z0: np.ndarray,
           z1: np.ndarray) -> np.ndarray:
    """True where a geometry meets a prism whose z range holds ``z``."""
    out = np.zeros(len(geoms), dtype=bool)
    if len(geoms) == 0:
        return out
    qi, pi = tree.query(geoms, predicate="intersects")
    keep = (z0[pi] <= z[qi]) & (z[qi] <= z1[pi])
    out[qi[keep]] = True
    return out


def points_blocked(space: RoutingSpace, xs: np.ndarray, ys: np.ndarray,
                   z: np.ndarray) -> np.ndarray:
    """``space.blocked(point, z) is not None`` for many points."""
    if not space.hard:
        return np.zeros(len(xs), dtype=bool)
    z0 = np.array([p.z0_m for p in space.hard])
    z1 = np.array([p.z1_m for p in space.hard])
    return _flags(space._index("hard"), shapely.points(np.column_stack((xs, ys))), z, z0, z1)


def edges_state(space: RoutingSpace, a: np.ndarray, b: np.ndarray, axis: np.ndarray):
    """``(blocked, soft)`` for level steps. ``a``/``b`` are (N, 3) x, y, z endpoints and
    ``axis`` is 0 for x, 1 for y. ``blocked`` mirrors ``edge_blocked(...) is not None`` with
    no ``ignore``; ``soft[i]`` is ``soft_along`` (soft prisms the edge meets)."""
    n = len(a)
    mx, my = (a[:, 0] + b[:, 0]) / 2.0, (a[:, 1] + b[:, 1]) / 2.0
    mz = (a[:, 2] + b[:, 2]) / 2.0
    blocked = np.zeros(n, dtype=bool)
    lines = shapely.linestrings(np.stack((a[:, :2], b[:, :2]), axis=1))
    if space.hard:
        z0 = np.array([p.z0_m for p in space.hard])
        z1 = np.array([p.z1_m for p in space.hard])
        blocked = _flags(space._index("hard"), shapely.points(np.column_stack((mx, my))),
                         mz, z0, z1)
        live = np.flatnonzero(~blocked)
        # Oblique or round footprints can be clipped between nodes: test the segment.
        shapes = [(k, s.context) for k, s in enumerate(space._exact_footprints())
                  if s is not None]
        if shapes and len(live):
            ids = np.array([k for k, _ in shapes])
            tree = STRtree([g for _, g in shapes])
            qi, pi = tree.query(lines[live], predicate="intersects")
            k = ids[pi]
            keep = (z0[k] <= mz[live][qi]) & (mz[live][qi] <= z1[k])
            blocked[live[qi[keep]]] = True
    # Rails are not hard prisms: checked even when ``hard`` is empty.
    live = np.flatnonzero(~blocked)
    if space.rails and len(live):
        blocked[live[_rail_hits(space, lines[live], a[live], b[live], axis[live])]] = True

    soft: list = [[]] * n
    if space.soft:
        szero = np.array([p.z0_m for p in space.soft])
        sone = np.array([p.z1_m for p in space.soft])
        # Level edges: every soft prism the segment meets at its z; _finish prices the length.
        qi, pi = space._index("soft").query(lines, predicate="intersects")
        keep = (szero[pi] <= mz[qi]) & (mz[qi] <= sone[pi])
        found: dict[int, list[int]] = {}
        for q, p in zip(qi[keep].tolist(), pi[keep].tolist(), strict=True):
            found.setdefault(q, []).append(p)
        for q, members in found.items():
            soft[q] = [space.soft[p] for p in sorted(members)]
    return blocked, soft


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
    key = None
    if space.reuse:
        key = (space._grid_key(a[:2], a[2]), space._grid_key(b[:2], b[2]))
        hit = space._soft_edge_memo.get(key)
        if hit is not None:
            return hit
    probe = Point(a[:2]) if a[:2] == b[:2] else LineString([a[:2], b[:2]])
    lo, hi = min(a[2], b[2]), max(a[2], b[2])
    found = [space.soft[i] for i in sorted(int(i) for i in space._index("soft").query(
        probe, predicate="intersects")) if space.soft[i].z0_m <= hi
        and lo <= space.soft[i].z1_m]
    if key is not None:
        space._soft_edge_memo[key] = found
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
