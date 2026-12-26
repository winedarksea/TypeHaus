"""A falling run never meets its own line: not a node twice, nor within its own outside.

``gravity_search`` compares labels on the height they hold, and a way round a loop holds less:
a run made to pass over one thing and under the next would lose the head by circling. In plan
only, so a run that drops plumb may not turn back under itself either.
"""

from __future__ import annotations

from collections.abc import Sequence
from math import hypot
from typing import Any

from typehaus.routing.gravity_togo import DOWN, NONE, heading
from typehaus.routing.grid import GRID_M

_EPS_M = 1e-6


class Lane:
    """Per label, the plan straights behind it: the one it is on, and the closed ones."""

    def __init__(self, graph: Any, outside_m: float) -> None:
        self.nodes, self.gap = graph.nodes, max(outside_m - GRID_M / 16.0, _EPS_M)
        #: label -> ``(x, y its straight began at, heading, ((x0, x1, y0, y1, along x), older))``
        self.behind: list[tuple[float, float, int, tuple | None]] = []
        self.met = 0  #: steps refused

    def start(self, chain: Sequence[int]) -> None:
        """The first label of a run whose arm, if any, came along ``chain``."""
        at = self.nodes[chain[0]]
        state = (at.x, at.y, NONE, None)
        for a, b in zip(chain, chain[1:], strict=False):
            p, q = self.nodes[a], self.nodes[b]
            state = self._on(state, a, heading(p, q, "x" if abs(q.x - p.x) > _EPS_M else "y"))
        self.behind.append(state)

    def record(self, parent: int, node: int, way: int) -> None:
        """The next label: ``parent``'s, gone on ``way`` from ``node``."""
        self.behind.append(self._on(self.behind[parent], node, way))

    def _on(self, state: tuple, node: int, way: int) -> tuple:
        x, y, on, older = state
        if way in (DOWN, on):
            return state
        at = self.nodes[node]
        if on != NONE:
            older = ((min(x, at.x), max(x, at.x), min(y, at.y), max(y, at.y), on < 2), older)
        return (at.x, at.y, way, older)

    def meets(self, label: int, node: int, other: int, way: int) -> bool:
        """Whether the step ``node -> other`` comes back on the run's own line."""
        if way == DOWN:
            return False
        _x, _y, on, older = self.behind[label]
        if on != NONE and way == on ^ 1:
            self.met += 1
            return True  # straight back, under a drop or down its own arm
        if way == on and older is not None:
            older = older[1]  # the straight this one turned out of, which it leaves
        a, b = self.nodes[node], self.nodes[other]
        x0, x1, y0, y1 = min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y)
        along = way < 2
        while older is not None:
            (p0, p1, q0, q1, was), older = older
            dx, dy = max(p0 - x1, x0 - p1), max(q0 - y1, y0 - q1)
            if along == was and (dx if along else dy) > -_EPS_M:
                continue  # end to end past a jog, never side by side
            if hypot(max(dx, 0.0), max(dy, 0.0)) < self.gap:
                self.met += 1
                return True
        return False
