"""Points a route must pass (``--via``): the lattice copied once per point still to pass.

Node ``i`` after ``k`` points is ``i + k * n``, and a step onto the next point's node lands
in the next copy. The count is thus part of the state of whichever search runs, which is
unchanged: what a label carries (heading, straight since the last turn, a drain's developed
length and start band) crosses the point with it, so a bend there is priced once and one
straight through costs nothing. Chained searches would each start afresh at the join.

What the copies cannot see is the route's own earlier lane: in the second copy the nodes of
the first leg are new ground. ``Trail`` refuses a step along, across or too close beside a
leg laid before the last point. See docs/routing.md."""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

from typehaus.routing.grid import GRID_M

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.graph import Graph
    from typehaus.routing.space import RoutingSpace

Point3 = tuple[float, float, float]
Box = tuple[float, float, float, float, float, float]

#: A lattice line within a sixteenth of a point's coordinate was merged into it.
_AT_M = GRID_M + 1e-9
_EPS_M = 1e-6


@dataclass(frozen=True)
class WayPoint:
    """One ``--via``: a plan point in metres, its elevation or None for any, and as typed."""

    x: float
    y: float
    z: float | None = None
    text: str = ""

    def at(self, x: float, y: float, z: float) -> bool:
        return (abs(x - self.x) <= _AT_M and abs(y - self.y) <= _AT_M
                and (self.z is None or abs(z - self.z) <= _AT_M))


def way_nodes(graph: Graph, way: WayPoint) -> frozenset[int]:
    return frozenset(n.index for n in graph.nodes if way.at(n.x, n.y, n.z))


class _Folded:
    """A per-edge table of the plain lattice, read by copied node ids."""

    def __init__(self, table: dict, n: int) -> None:
        self.table, self.n = table, n

    def get(self, key: tuple[int, int], default: Any = None) -> Any:
        return self.table.get((key[0] % self.n, key[1] % self.n), default)

    def __contains__(self, key: tuple[int, int]) -> bool:
        return (key[0] % self.n, key[1] % self.n) in self.table


class _Nodes:
    def __init__(self, nodes: list, copies: int) -> None:
        self.nodes, self.copies = nodes, copies

    def __getitem__(self, index: int) -> Any:
        return self.nodes[index % len(self.nodes)]

    def __len__(self) -> int:
        return len(self.nodes) * self.copies


class Through:
    """``graph`` as the searches read one, its state counting the points passed.

    ``closed`` is where the run ends: entered only once every point is passed, since going
    on past its own tie would lay the run through what it ties into."""

    def __init__(self, graph: Graph, stations: Sequence[frozenset[int]],
                 closed: Iterable[int]) -> None:
        self.base, self.n = graph, len(graph.nodes)
        self.stations, self.last = list(stations), len(stations)
        self.closed = frozenset(closed)
        self.nodes = _Nodes(graph.nodes, self.last + 1)
        self.weights = _Folded(graph.weights, self.n)
        self.terms = _Folded(graph.terms, self.n)
        self.corridors = _Folded(graph.corridors, self.n)
        self.deepest = 0  #: the most points any searched state had passed

    def passed(self, node: int, count: int) -> int:
        """Points passed on reaching ``node`` with ``count`` behind."""
        while count < self.last and node in self.stations[count]:
            count += 1
        return count

    def enter(self, chain: Iterable[int]) -> int:
        """The state a route starts in after ``chain`` (one node, or a trap arm's)."""
        count, node = 0, 0
        for node in chain:
            count = self.passed(node, count)
        return node + count * self.n

    def goals(self, goals: Iterable[int]) -> set[int]:
        return {g + self.last * self.n for g in goals}

    def neighbours(self, index: int) -> list[tuple[int, str]]:
        count, node = divmod(index, self.n)
        self.deepest = max(self.deepest, count)
        out = []
        for other, axis in self.base.neighbours(node):
            onward = self.passed(other, count)
            if onward == self.last or other not in self.closed:
                out.append((other + onward * self.n, axis))
        return out

    def predecessors(self, index: int) -> list[tuple[int, str]]:
        """``neighbours`` backwards: a step onto a point has no way back."""
        count, node = divmod(index, self.n)
        if count < self.last and node in self.closed:
            return []
        before = [k for k in range(count + 1) if self.passed(node, k) == count]
        return [(other + k * self.n, axis) for other, axis in self.base.neighbours(node)
                for k in before if self.passed(other, k) == k]

    def estimate(self, space: RoutingSpace, goals: set[int],
                 plain: Callable[..., Callable[[int], float]]) -> Callable[[int], float]:
        """The search heuristic by way of every point still to pass: still a lower bound."""
        legs = [plain(self.base, space, set(s)) for s in self.stations]
        legs.append(plain(self.base, space, {g % self.n for g in goals}))
        rest = [0.0] * len(legs)
        for k in range(self.last - 1, -1, -1):
            rest[k] = min(legs[k + 1](node) for node in self.stations[k]) + rest[k + 1]

        def estimate(index: int) -> float:
            count, node = divmod(index, self.n)
            return legs[count](node) + rest[count]

        return estimate

    def trail(self, space: RoutingSpace) -> Trail:
        return Trail(self, 2.0 * space.radius_m + space.clearance_m)


class Trail:
    """Per search label, the lane laid before its last point, which it may not meet again.

    The lane is not part of dominance (``duct_search`` makes the same concession for its
    loops), so a refusal here is this search's and not a proof. ``side`` is: which way the
    last point was reached decides which ways out of it are left."""

    def __init__(self, graph: Through, gap_m: float) -> None:
        self.graph, self.gap_m = graph, gap_m
        self.label: dict[int, tuple[int | None, int, str, tuple[Box, ...]]] = {}

    def side(self, parent: int | None, node: int) -> str:
        if parent is None:
            return ""
        _up, before, side, _legs = self.label[parent]
        if node // self.graph.n == before // self.graph.n:
            return side
        a, b = self.graph.nodes[before], self.graph.nodes[node]
        return next(f"{'+' if d > 0 else '-'}{k}" for k, d in
                    enumerate((b.x - a.x, b.y - a.y, b.z - a.z)) if abs(d) > 1e-9)

    def record(self, label: int, parent: int | None, node: int) -> None:
        if parent is None:
            self.label[label] = (None, node, "", ())
            return
        _up, before, _side, legs = self.label[parent]
        side = self.side(parent, node)
        if node // self.graph.n != before // self.graph.n:
            legs = (*legs, *self._leg(parent, node))
        self.label[label] = (parent, node, side, legs)

    def _leg(self, label: int | None, node: int) -> list[Box]:
        """The straights from the last point (or the start) to the point at ``node``."""
        n = self.graph.n
        chain = [node]
        while label is not None:
            label, at, _side, _legs = self.label[label]
            chain.append(at)
            if at // n != chain[1] // n:
                break  # the point before, which ends the leg already laid
        out: list[Box] = []
        for a, b in zip(chain, chain[1:], strict=False):
            box = _box(self._xyz(a), self._xyz(b))
            if out and (joined := _joined(out[-1], box)) is not None:
                out[-1] = joined
            else:
                out.append(box)
        return out

    def _xyz(self, node: int) -> Point3:
        at = self.graph.nodes[node]
        return (at.x, at.y, at.z)

    def crosses(self, label: int, other: int) -> bool:
        _up, node, _side, legs = self.label[label]
        if not legs:
            return False
        a, b = self._xyz(node), self._xyz(other)
        axis = max(range(3), key=lambda k: abs(b[k] - a[k]))
        length = abs(b[axis] - a[axis])
        if length <= 1e-9:
            return False
        # Just off its own start, which stands on the leg when that start is the point.
        off = min(1e-5, length / 2.0) / length
        step = _box(tuple(p + off * (q - p) for p, q in zip(a, b, strict=True)), b)
        for leg in legs:
            gaps = [max(leg[2 * k] - step[2 * k + 1], step[2 * k] - leg[2 * k + 1])
                    for k in range(3)]
            if max(gaps) <= _EPS_M:
                return True  # meets it
            beside = math.hypot(*(max(0.0, g) for k, g in enumerate(gaps) if k != axis))
            along = max(range(3), key=lambda k: leg[2 * k + 1] - leg[2 * k])
            if along == axis and gaps[axis] < -_EPS_M and beside < self.gap_m - _EPS_M:
                return True  # doubles back beside it, closer than the run is wide
        return False


def _box(a: Sequence[float], b: Sequence[float]) -> Box:
    return (min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]),
            min(a[2], b[2]), max(a[2], b[2]))


def _joined(a: Box, b: Box) -> Box | None:
    """Two touching straights along one line as one, or None."""
    long = [k for k in range(3)
            if max(a[2 * k + 1], b[2 * k + 1]) - min(a[2 * k], b[2 * k]) > 1e-9]
    if len(long) > 1:
        return None
    return tuple(f(a[i], b[i]) for i, f in enumerate((min, max) * 3))  # type: ignore[return-value]


def trail_of(graph: Any, space: RoutingSpace) -> Trail | None:
    """The trail a search keeps, or None on a lattice with no points to pass."""
    return graph.trail(space) if isinstance(graph, Through) else None


def folded(route: Any, n: int) -> Any:
    """A route found on ``Through``, its node ids the plain lattice's again."""
    if route is None:
        return None
    takeoff = route.takeoff
    return replace(route, nodes=[i % n for i in route.nodes],
                   takeoff=None if takeoff is None else takeoff % n)


def missed(points: Sequence[Sequence[float]], ways: Sequence[WayPoint],
           tolerance_m: float = 2.0 * GRID_M) -> int | None:
    """The index of the first way-point the polyline does not pass in order, or None."""
    leg, along = 0, 0.0
    for index, way in enumerate(ways):
        found = None
        for i in range(leg, max(1, len(points) - 1)):
            a, b = points[i], points[min(i + 1, len(points) - 1)]
            dims = 2 if way.z is None else 3
            want = (way.x, way.y, way.z)
            d = [b[k] - a[k] for k in range(dims)]
            span = sum(c * c for c in d)
            t = 0.0 if span < 1e-12 else sum(
                (want[k] - a[k]) * d[k] for k in range(dims)) / span  # type: ignore[operator]
            t = min(1.0, max(along if i == leg else 0.0, t))
            if math.dist([a[k] + t * d[k] for k in range(dims)],
                         want[:dims]) <= tolerance_m:  # type: ignore[arg-type]
                found = (i, t)
                break
        if found is None:
            return index
        leg, along = found
    return None
