"""What the rest of a falling run costs at least, turns included, from any label's state.

The search used to steer by plan distance times the cheapest inch, which prices no turn, no
bore and no way round: on a lattice full of them it opens everything. This is the exact cost of
the cheapest way on over the steps whose heights still tie in (``gravity_heights``), taking no
notice of the run's own height or of a corner's room, so it is never more than the truth. It
runs backwards from the ties towards the start, and only as far as the search asks.
"""

from __future__ import annotations

import heapq
from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

from typehaus.routing.search import _heuristic, turn_price

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.gravity_heights import Heights
    from typehaus.routing.space import RoutingSpace

_INF = float("inf")
#: Headings: +x, -x, +y, -y, down, and a start's "none yet". ``h ^ 1`` is back along ``h``.
AXES = ("x", "x", "y", "y", "z", "")
DOWN, NONE = 4, 5
#: States settled before the search back is worth steering by a pass out from the start.
_GUIDE_AFTER = 4000


def heading(a: Any, b: Any, axis: str) -> int:
    if axis == "z":
        return DOWN
    along = b.x - a.x if axis == "x" else b.y - a.y
    return (0 if axis == "x" else 2) + (along < 0.0)


class Turns:
    """``price[into][out of]`` a node, None where a drain makes no such turn."""

    def __init__(self, space: RoutingSpace) -> None:
        self.price = [[None if into < DOWN and out == into ^ 1
                       else turn_price(space, AXES[into], AXES[out]) for out in range(5)]
                      for into in range(6)]


class ToGo:
    def __init__(self, graph: Any, space: RoutingSpace, heights: Heights, turns: Turns,
                 goals: Iterable[int], starts: Iterable[int]) -> None:
        self.graph, self.heights, self.turns = graph, heights, turns
        self.goals, self.starts = frozenset(goals), sorted(set(starts))
        self.settled = 0
        # Guided to the start where the lattice is one plain sheet; a copied one is not.
        self.near = (_heuristic(graph, space, set(self.starts)) if hasattr(graph, "edges")
                     else lambda _node: 0.0)
        #: node -> per way out, the cheapest cost of leaving by it.
        self.out: dict[int, dict[int, float]] = {}
        self.heap: list[tuple[float, int, int, float]] = []
        self.best: dict[tuple[int, int], float] = {}
        for goal in sorted(self.goals):
            self._before(goal, None, 0.0)

    def _before(self, node: int, out: int | None, cost: float) -> None:
        """Offer every step into ``node``, the run going on by ``out``."""
        nodes, weights, live = self.graph.nodes, self.graph.weights, self.heights.live
        at = nodes[node]
        for other, axis in self.graph.predecessors(node):
            if not live(other, node):
                continue
            way = heading(nodes[other], at, axis)
            turn = 0.0 if out is None else self.turns.price[way][out]
            if turn is None:
                continue
            total = weights.get((other, node)) + turn + cost
            state = (other, way)
            if total < self.best.get(state, _INF) - 1e-12:
                self.best[state] = total
                if (near := self.near(other)) < _INF:
                    heapq.heappush(self.heap, (total + near, other, way, total))

    def __call__(self, node: int, into: int, enough: float = _INF) -> tuple[float, bool]:
        """``(least cost from here on, whether it is exact)``. It stops short, with a lower
        bound, once that bound passes ``enough``."""
        if node in self.goals:
            return 0.0, True
        price, near = self.turns.price[into], self.near(node)
        while True:
            ways = self.out.get(node)
            known = _INF
            if ways:
                known = min((cost + price[way] for way, cost in ways.items()
                             if price[way] is not None), default=_INF)
            bound = self.heap[0][0] - near if self.heap else _INF
            if known <= bound + 1e-9:
                return known, True
            if bound > enough:
                return bound, False
            _key, here, way, cost = heapq.heappop(self.heap)
            if cost > self.best[(here, way)] + 1e-12:
                continue
            settled = self.out.setdefault(here, {})
            if way in settled:
                continue
            settled[way] = cost
            self._before(here, way, cost)
            self.settled += 1
            if self.settled == _GUIDE_AFTER:
                self._guide()
                near = self.near(node)

    def _guide(self) -> None:
        """A long way round: steer by the real plan cost from the start, not by distance."""
        neighbours, weights = self.graph.neighbours, self.graph.weights
        cost: dict[int, float] = {}
        heap = [(0.0, start) for start in self.starts]
        while heap:
            here, node = heapq.heappop(heap)
            if node in cost:
                continue
            cost[node] = here
            for other, _axis in neighbours(node):
                if other not in cost and (step := weights.get((node, other))) is not None:
                    heapq.heappush(heap, (here + step, other))
        self.near = lambda node: cost.get(node, _INF)
        self.heap = [(total + near, node, way, total) for _key, node, way, total in self.heap
                     if (near := self.near(node)) < _INF]
        heapq.heapify(self.heap)
