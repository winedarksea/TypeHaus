"""Which lattice nodes stand at a terminal, on a root or along a goal line."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import numpy as np

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.graph import Graph


def nearest_node(graph: Graph, point: tuple[float, float, float]) -> int | None:
    if not graph.nodes:
        return None
    away = np.abs(graph.xyz - np.array(point[:3]))
    return graph.nodes[int(np.argmin(away[:, 0] + away[:, 1] + away[:, 2]))].index


def root_nodes(graph: Graph, root: tuple[float, float, float],
               *, with_z: bool = False, exact: bool = False) -> set[int]:
    """Nodes on the root's plan point; with_z also filters elevation for 3-D searches.

    Gravity searches one plane and derives its profile separately, so its root has no z gate.
    ``exact`` requires the node on a supply equipment port rather than a cheaper neighbour."""
    tolerance = 0.05
    near = {node.index for node in graph.nodes
            if abs(node.x - root[0]) < tolerance and abs(node.y - root[1]) < tolerance
            and (not with_z or abs(node.z - root[2]) < tolerance)}
    if exact:
        on = {i for i in near if max(abs(graph.nodes[i].x - root[0]),
                                     abs(graph.nodes[i].y - root[1]),
                                     abs(graph.nodes[i].z - root[2])) < 1e-4}
        return on or near
    return near


#: A tie is ON a laid line: each group's lattice has lines through every accepted vertex,
#: so this only covers the 1/16" snap. Two inches made a band of near-ties a branch could
#: chain through and a wye that missed its collector's centreline (§13).
TIE_TOLERANCE_M = 0.0032


def line_nodes(graph: Graph, path: Any, tolerance: float = 0.05,
               z_tolerance: float | None = None) -> set[int]:
    """Nodes on a goal polyline, optionally gated by its interpolated vertex elevations.

    A supply feeder requires per-vertex z and z_tolerance: plan-only arrival could land below
    its horizontal leg. Gravity plan searches need no z gate."""
    # A stack's tie is ONE plan point, so the degenerate polyline is the common case here
    # rather than an edge case, and zipping it against its own tail would produce no goals.
    segments = (list(zip(path, path[1:], strict=False)) if len(path) > 1
                else [(path[0], path[0])])
    x, y, z = graph.xyz.T
    found = np.zeros(len(x), dtype=bool)
    for start, end in segments:
        (ax, ay), (bx, by) = start[:2], end[:2]
        dx, dy = bx - ax, by - ay
        span = dx * dx + dy * dy
        t = (np.zeros(len(x)) if span <= 0 else
             np.clip(((x - ax) * dx + (y - ay) * dy) / span, 0.0, 1.0))
        on = (ax + t * dx - x) ** 2 + (ay + t * dy - y) ** 2 <= tolerance ** 2
        if z_tolerance is not None and len(start) > 2 and len(end) > 2:
            # A RISER — one plan point, two elevations — holds every z between its ends;
            # interpolating at t=0 would put its whole rise at its foot.
            low, high = ((min(start[2], end[2]), max(start[2], end[2])) if span <= 0
                         else (start[2] + t * (end[2] - start[2]),) * 2)
            on &= (low - z_tolerance <= z) & (z <= high + z_tolerance)
        found |= on
    return {graph.nodes[i].index for i in np.flatnonzero(found).tolist()}
