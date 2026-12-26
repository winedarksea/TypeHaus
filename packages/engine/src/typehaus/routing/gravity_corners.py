"""The heights a falling run can still tie in from, corners' room and all.

``gravity_heights`` reads no turn, so a lane may hold a height and still have no way to turn
into it: every elbow needs a nipple's straight before the next one, and its heel clear for the
hub and the tool. This is the same spread over two states a node and heading: ``cruise``, come
in with the nipple behind it, so free to turn; and ``leave``, going out from a turn made here.
Together they are everything the search asks of a label but the 1/16" snap, so a start that
holds no height here is a proof, and a label that holds one is never a dead end.
"""

from __future__ import annotations

import heapq
from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

import numpy as np

from typehaus.routing.gravity_heights import Heights, Interval, join, within
from typehaus.routing.gravity_togo import DOWN, Turns, heading

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.space import RoutingSpace

UP = 5
_UNIT = ((1.0, 0.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, -1.0, 0.0),
         (0.0, 0.0, -1.0), (0.0, 0.0, 1.0))


class Heels:
    """Whether a corner's hub and tool have room (``fitting_room.heel_clear``), read once per
    node and side: ahead of the way in, and behind the way out. ``memo`` may be shared by
    every search of one space at one heel, since it reads hard prisms only."""

    def __init__(self, graph: Any, space: RoutingSpace, reach_m: float,
                 memo: dict[tuple[int, int], bool]) -> None:
        self.graph, self.space, self.reach, self.memo = graph, space, reach_m, memo

    def clear(self, node: int, into: int, way: int) -> bool:
        return self.reach <= 0.0 or (
            self._side(node, into) and self._side(node, UP if way == DOWN else way ^ 1))

    def _side(self, node: int, side: int) -> bool:
        found = self.memo.get((node, side))
        if found is None:
            at, unit = self.graph.nodes[node], _UNIT[side]
            found = self.memo[(node, side)] = self.space.blocked(
                (at.x + unit[0] * self.reach, at.y + unit[1] * self.reach),
                at.z + unit[2] * self.reach) is None
        return found

    def read_all(self, nodes: list[int], sides: int) -> None:
        from typehaus.routing.graph_batch import points_blocked

        want = [(n, s) for n in nodes for s in range(sides) if (n, s) not in self.memo]
        if self.reach <= 0.0 or not want:
            return
        at = np.array([[self.graph.nodes[n].x, self.graph.nodes[n].y, self.graph.nodes[n].z]
                       for n, _s in want]) + np.array([_UNIT[s] for _n, s in want]) * self.reach
        shut = points_blocked(self.space, at[:, 0], at[:, 1], at[:, 2])
        self.memo.update((key, not bool(b)) for key, b in zip(want, shut, strict=True))


class Corners:
    def __init__(self, graph: Any, heights: Heights, turns: Turns, heels: Heels,
                 nipple_m: float) -> None:
        self.graph, self.heights, self.turns = graph, heights, turns
        self.heels, self.nipple = heels, nipple_m
        #: ``(node, heading in)`` and ``(node, heading out)`` -> the heights that tie in.
        self.cruise: dict[tuple[int, int], list[Interval]] = {}
        self.leave: dict[tuple[int, int], list[Interval]] = {}
        self._count: dict[tuple, int] = {}
        self._heap: list[tuple[float, int, int, int, float, float]] = []
        self._ways: dict[int, list[list[tuple[int, float]]]] = {}

    def open(self, starts: Any) -> bool:
        """Spread from every tie over the whole space; whether a start holds a height."""
        nodes = list(self.heights.tied)
        flat = len({self.graph.nodes[n].z for n in nodes}) < 2
        self.heels.read_all(nodes, 4 if flat else 6)
        for tie, low, high in self.heights.ties:
            for way in range(5):
                self._gain(0, tie, way, low, high)
                self._walk(tie, way, low, high, tie=True)
        while self._heap:
            _key, kind, node, way, low, high = heapq.heappop(self._heap)
            if (low, high) not in (self.leave if kind else self.cruise)[(node, way)]:
                continue
            if kind:  # a turn made here: whatever heading may turn into this one
                price = self.turns.price
                for into in range(5):
                    if into != way and price[into][way] is not None \
                            and self._into(node)[into] and self.heels.clear(node, into, way):
                        self._gain(0, node, into, low, high)
                continue
            for before, _leg in self._into(node)[way]:
                for a, b in self._across(before, node, low, high):
                    self._gain(0, before, way, a, b)
            self._walk(node, way, low, high)
        return any((s, way) in self.cruise for s in starts for way in range(5))

    def _into(self, node: int) -> list[list[tuple[int, float]]]:
        """Per heading, the nodes one step back along it, and how far."""
        found = self._ways.get(node)
        if found is None:
            found = self._ways[node] = [[] for _ in range(5)]
            at = self.graph.nodes[node]
            for other, axis in self.graph.predecessors(node):
                if self.heights.live(other, node):
                    to = self.graph.nodes[other]
                    found[heading(to, at, axis)].append(
                        (other, abs(at.x - to.x) + abs(at.y - to.y) + abs(at.z - to.z)))
        return found

    def _across(self, a: int, b: int, low: float, high: float) -> Iterator[Interval]:
        """The heights at ``a`` that take the step to ``b`` and land in ``low..high``."""
        fall, bands = self.heights.step(a, b)
        for band_low, band_high in bands:
            first = max(low + fall, band_low)
            last = min(high + fall, band_high, self.heights.ceiling)
            if last >= first - self.heights.slack:
                yield first, max(first, last)

    def _walk(self, node: int, way: int, low: float, high: float, tie: bool = False) -> None:
        """Offer the turns behind ``node`` whose nipple is first made good here."""
        stack = [(node, 0.0, low, high)]
        while stack:
            here, run, a, b = stack.pop()
            for before, leg in self._into(here)[way]:
                for first, last in self._across(before, here, a, b):
                    if tie or run + leg >= self.nipple:
                        self._gain(1, before, way, first, last)
                    if run + leg < self.nipple:
                        stack.append((before, run + leg, first, last))

    def _gain(self, kind: int, node: int, way: int, low: float, high: float) -> None:
        near = self.heights.near(node)
        if low + near > self.heights.ceiling:
            return
        table, key = (self.leave if kind else self.cruise), (node, way)
        count = self._count.get((kind, *key), 0)
        joined = join(table.get(key, ()), low, high, self.heights.ceiling, count)
        if joined is None:
            return
        self._count[(kind, *key)] = count + 1
        table[key], (low, high) = joined
        heapq.heappush(self._heap, (low + near, kind, node, way, low, high))

    def turned(self, node: int, way: int, low: float, high: float) -> Interval | None:
        """The span of ``low..high`` that may turn at ``node`` onto ``way`` and tie in."""
        return within(self.leave.get((node, way), ()), low, high)

    def going(self, node: int, into: int, low: float, high: float) -> Interval | None:
        return within(self.cruise.get((node, into), ()), low, high)
