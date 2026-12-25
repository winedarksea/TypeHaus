"""The hand-built lattice of the routing oracle note's §4, shared by two routing modules."""

from __future__ import annotations

import math

from typehaus.quantities import M_PER_IN
from typehaus.routing.cost import RouteCost
from typehaus.routing.graph import Graph, Node
from typehaus.routing.space import RoutingSpace


def hand_lattice() -> tuple[Graph, RoutingSpace]:
    """§4's world, built by hand: 3x3 at 24", the centre node absent, every edge 24" long.

    The graph is constructed rather than derived from `build_graph` on purpose — §4 is a
    statement about the SEARCH, and handing it the lattice is what makes the expansion
    table checkable without a house in the way.
    """
    step = 24.0 * M_PER_IN
    coords = [(i * step, j * step) for j in range(3) for i in range(3)]
    coords.pop(4)  # the blocked centre node, E, is removed and its id never used
    nodes = [Node(index=k, x=x, y=y, z=0.0) for k, (x, y) in enumerate(coords)]

    cost = RouteCost(bend_in=24.0, corridor_discount_per_ft=0.0)
    space = RoutingSpace(radius_m=0.0, clearance_m=0.0, cost=cost, hard=[], soft=[],
                         corridors=[], bbox=(0.0, 0.0, 2 * step, 2 * step),
                         storeys=("main",))
    graph = Graph(nodes=nodes)
    for a in nodes:
        for b in nodes:
            if b.index <= a.index:
                continue
            dx, dy = abs(b.x - a.x), abs(b.y - a.y)
            if not math.isclose(dx + dy, step, rel_tol=1e-9):
                continue
            axis = "x" if dx > dy else "y"
            graph.edges.setdefault(a.index, {}).setdefault(axis, []).append(b.index)
            graph.edges.setdefault(b.index, {}).setdefault(axis, []).append(a.index)
            graph.weights[(a.index, b.index)] = 24.0
            graph.weights[(b.index, a.index)] = 24.0
            graph.terms[(a.index, b.index)] = {"travel_in": 24.0}
            graph.terms[(b.index, a.index)] = {"travel_in": 24.0}
    return graph, space
