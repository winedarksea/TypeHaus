"""The heights a falling run may hold at each lattice node and still tie in, before any search.

Every rule on a falling run reads its centreline's height where it stands: from a node at
height ``h`` a step at grade is legal for a fixed set of ``h``, whatever was laid before. So
the heights that still reach a tie spread backwards from the ties, one pass over the lattice.
The start holding none is a PROOF that no route falls, in the time of one pass; where it holds
some, the same table drops every label that cannot arrive and makes the rest comparable.

It reads levels, windows and prisms, and no turn: a corner's nipple and heel are the search's.
``houses/catlin/notes/mep_drain_routing_basis.md`` §13 is the hand-worked oracle.
"""

from __future__ import annotations

import heapq
from collections import deque
from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING, Any

from typehaus.quantities import M_PER_IN
from typehaus.routing.grid import GRID_M

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.gravity_band import Constraints, Obstacles
    from typehaus.routing.gravity_search import GravityProblem

Interval = tuple[float, float]
_INF = float("inf")
#: Any height: the step meets nothing.
FREE: tuple[Interval, ...] = ((-_INF, _INF),)
_TOL_M = GRID_M / 16.0
#: Going round a small loop burns head a hair at a time: past this many joins at one node its
#: top is read up to the next inch. The next step clips it, and a height kept in error drops
#: no label wrongly.
_SPREADS, _COARSE_M = 12, M_PER_IN

#: Nodes a refusal looks through for what stands between the start and the ties.
_NAMING = 15_000


def join(held: Sequence[Interval], low: float, high: float, ceiling: float, count: int
         ) -> tuple[list[Interval], Interval] | None:
    """``(held with low..high joined in, the interval it became)``; None when it adds none."""
    if any(a <= low + 1e-9 and b >= high - 1e-9 for a, b in held):
        return None
    if count > _SPREADS:
        high = min(ceiling, (high // _COARSE_M + 1.0) * _COARSE_M)
    merged = []
    for a, b in held:
        if b < low - 1e-9 or a > high + 1e-9:
            merged.append((a, b))
        else:
            low, high = min(a, low), max(b, high)
    merged.append((low, high))
    merged.sort()
    return merged, (low, high)


def within(held: Sequence[Interval], low: float, high: float) -> Interval | None:
    """From the first to the last of ``low..high`` that ``held`` admits, or None."""
    first = last = None
    for a, b in held:
        if b < low - 2 * _TOL_M or a > high + 2 * _TOL_M:
            continue
        if first is None:
            first = max(a, low)
        last = min(b, high)
    return None if first is None or last is None else (first, last)


class Heights:
    """Per step the heights it admits, per node the heights that still reach a tie."""

    def __init__(self, graph: Any, problem: GravityProblem, constraints: Constraints | None,
                 obstacles: Obstacles | None) -> None:
        self.graph, self.problem = graph, problem
        self.constraints, self.obstacles = constraints, obstacles
        self.per_m = problem.grade_in_per_ft * M_PER_IN / 0.3048
        self.radius = problem.diameter_m / 2.0
        self._steps: dict[tuple[int, int], tuple[float, tuple[Interval, ...]]] = {}
        #: node -> disjoint ``(low, high)``, low first; a node with no lane is absent.
        self.tied: dict[int, list[Interval]] = {}
        self._live: dict[tuple[int, int], bool] = {}
        self._near: dict[int, float] = {}
        self._count: dict[int, int] = {}
        self.ceiling = problem.ceiling_m + _TOL_M
        self.slack = _TOL_M
        self.starts: list[tuple[float, float]] = []
        self.ties: list[tuple[int, float, float]] = []  #: ``(node, lowest, highest)``
        self.heap: list[tuple[float, int, float, float]] = []
        self.known = -_INF  #: no height not in ``tied`` falls from the start with less head
        self.beyond: list[tuple[int, float, float]] = []

    def step(self, a: int, b: int) -> tuple[float, tuple[Interval, ...]]:
        """``(fall over the step, the heights at a that may take it)``, cached."""
        found = self._steps.get((a, b))
        if found is None:
            found = self._steps[(a, b)] = self._step(a, b)
        return found

    def _step(self, a: int, b: int) -> tuple[float, tuple[Interval, ...]]:
        first, second = self.graph.nodes[a], self.graph.nodes[b]
        fall = self.per_m * (abs(second.x - first.x) + abs(second.y - first.y))
        drop = max(first.z - second.z, 0.0)
        low, high = -_INF, _INF
        for t, window_low, window_high in (self.constraints(a, b) if self.constraints else ()):
            need_low = window_low + self.radius + fall * t + drop
            need_high = window_high - self.radius + fall * t + drop
            if need_high < need_low - _TOL_M:
                return fall + drop, ()
            low, high = max(low, need_low), min(high, need_high)
        if high < low - _TOL_M:
            return fall + drop, ()
        from typehaus.routing.gravity_band import subtract

        bands = [(low, high)]
        for t0, t1, z0, z1, _tag in (self.obstacles(a, b) if self.obstacles else ()):
            forbidden = (z0, z1 + drop) if drop > 0.0 else (z0 + fall * t0, z1 + fall * t1)
            bands = [piece for band in bands for piece in subtract(band, forbidden, _TOL_M)]
        return fall + drop, FREE if bands == [FREE[0]] else tuple(bands)

    def goal_top(self, node: int, required_m: float) -> float:
        """The highest a run may arrive over this tie: its plumb drop in meets nothing."""
        tops = [z0 for _a, _b, z0, z1, _tag in (self.obstacles(node, node)
                                               if self.obstacles else ())
                if z1 > required_m + GRID_M]
        return max(required_m, min(tops, default=_INF)) + GRID_M

    def open(self, ties: Iterable[int], starts: Iterable[int]) -> bool:
        """Spread from ``ties`` until one of ``starts`` holds a height; False when none can."""
        self.starts = [(self.graph.nodes[s].x, self.graph.nodes[s].y) for s in starts]
        for tie in ties:
            required = self.problem.required_m[tie]
            if required <= self.ceiling:
                self.ties.append((tie, required - _TOL_M,
                                  min(self.goal_top(tie, required), self.ceiling)))
                self._add(*self.ties[-1])
        self.spread(frozenset(starts))
        return any(s in self.tied for s in starts)

    def near(self, node: int) -> float:
        """The least fall between the start and here: plan distance at grade."""
        found = self._near.get(node)
        if found is None:
            at = self.graph.nodes[node]
            found = self._near[node] = self.per_m * min(
                abs(at.x - x) + abs(at.y - y) for x, y in self.starts)
        return found

    def _add(self, node: int, low: float, high: float) -> None:
        if low + self.near(node) > self.ceiling:
            self.beyond.append((node, low, high))
            return  # the start is too far to arrive here this high
        count = self._count.get(node, 0)
        joined = join(self.tied.get(node, ()), low, high, self.ceiling, count)
        if joined is None:
            return
        self._count[node] = count + 1
        self.tied[node], (low, high) = joined
        heapq.heappush(self.heap, (low + self.near(node), node, low, high))

    def spread(self, until: frozenset[int] = frozenset()) -> None:
        """Carry the known heights on, least head first, to the first of ``until``."""
        graph, weights, tied, ceiling = self.graph, self.graph.weights, self.tied, self.ceiling
        self._live.clear()
        while self.heap:
            _key, here, low, high = heapq.heappop(self.heap)
            if (low, high) not in tied[here]:
                continue  # since joined to a wider one, which is pushed too
            at = graph.nodes[here]
            for other, axis in graph.predecessors(here):
                held = tied.get(other)
                if held is not None and axis != "z":
                    # Lowest first, so half the steps lead back to a node that has it all.
                    to = graph.nodes[other]
                    rise = self.per_m * (abs(to.x - at.x) + abs(to.y - at.y))
                    top = min(high + rise, ceiling)
                    if any(a <= low + rise + 1e-9 and b >= top - 1e-9 for a, b in held):
                        continue
                if weights.get((other, here)) is None or (
                        axis == "z" and at.z - graph.nodes[other].z > _TOL_M):
                    continue
                fall, bands = self.step(other, here)
                for band_low, band_high in bands:
                    reach_low = max(low + fall, band_low)
                    reach_high = min(high + fall, band_high, ceiling)
                    if reach_high >= reach_low - _TOL_M:
                        self._add(other, reach_low, max(reach_low, reach_high))
            if here in until:
                break
        self.known = self.heap[0][0] if self.heap else _INF

    def _least(self, node: int) -> tuple[float, bool]:
        """``(least height that may still tie in, whether every height is known)``."""
        ahead = self.known - self.near(node)
        held = self.tied.get(node)
        return (min(held[0][0], ahead) if held else ahead), ahead > self.ceiling

    def held(self, node: int, low: float, high: float) -> Interval | None:
        """The span of ``[low, high]`` that may still reach a tie from ``node``, or None."""
        least, known = self._least(node)
        if not known:
            return None if least > high + 2 * _TOL_M else (max(low, least), high)
        return within(self.tied.get(node, ()), low, high)

    def live(self, a: int, b: int) -> bool:
        """Whether some height may take the step ``a -> b`` and still tie in."""
        found = self._live.get((a, b))
        if found is None:
            found = False
            least, known = self._least(b)
            if least < _INF and self.graph.weights.get((a, b)) is not None \
                    and self.graph.nodes[b].z - self.graph.nodes[a].z <= _TOL_M:
                fall, bands = self.step(a, b)
                over = self.tied.get(b, ()) if known else ((least, _INF),)
                found = any(min(high, top + fall) >= max(low, foot + fall) - 2 * _TOL_M
                            for low, high in bands for foot, top in over)
            self._live[(a, b)] = found
        return found

    # --- why the start holds none ---------------------------------------------------------

    def stopper(self, starts: Iterable[int]) -> tuple[str, float] | None:
        """``(what stands between, inches short)`` where the start's own heights come
        closest to the ones that tie in; None where the two never stand side by side."""
        self._near = dict.fromkeys(range(len(self.graph.nodes)), 0.0)
        beyond, self.beyond = self.beyond, []  # ``_add`` puts one at the ceiling back
        for node, low, high in beyond:  # what was too far for the start's head, too
            self._add(node, low, high)
        self.spread()
        best: tuple[float, str] | None = None
        for a, bands in self._from(starts).items():
            for b, axis in self.graph.neighbours(a):
                if b not in self.tied or self.graph.weights.get((a, b)) is None or (
                        axis == "z"
                        and self.graph.nodes[b].z - self.graph.nodes[a].z > _TOL_M):
                    continue
                for low, high in bands:
                    said = self.short(a, b, low, high)
                    if said is not None and (best is None or said < best):
                        best = said
        return None if best is None else (best[1], best[0])

    def _from(self, starts: Iterable[int]) -> dict[int, list[Interval]]:
        """The heights a run from ``starts`` can hold at each node: highest first, so the
        first to arrive is the most head; under and over a prism are both kept."""
        out: dict[int, list[Interval]] = {}
        heap = [(-self.problem.ceiling_m, s, -_INF) for s in starts]
        while heap and len(out) < _NAMING:
            neg, here, low = heapq.heappop(heap)
            high = -neg
            held = out.setdefault(here, [])
            if any(a <= low + _TOL_M and b >= high - _TOL_M for a, b in held) \
                    or len(held) >= 4:
                continue
            held.append((low, high))
            for other, axis in self.graph.neighbours(here):
                if self.graph.weights.get((here, other)) is None or (
                        axis == "z" and self.graph.nodes[other].z
                        - self.graph.nodes[here].z > _TOL_M):
                    continue
                fall, bands = self.step(here, other)
                for band_low, band_high in bands:
                    a, b = max(low, band_low), min(high, band_high)
                    if b >= a - _TOL_M and b - fall > min(
                            self.problem.required_m.values(), default=-_INF) - 0.3048:
                        heapq.heappush(heap, (-(b - fall), other, a - fall))
        return out

    def short(self, a: int, b: int, low: float, high: float) -> tuple[float, str] | None:
        """Inches and cause by which ``[low, high]`` at ``a`` misses what ``b`` needs."""
        fall, bands = self.step(a, b)
        need = [(p + fall, q + fall) for p, q in self.tied.get(b, ())]
        met = [(max(low, p), min(high, q)) for p, q in need if q >= low and p <= high]
        if not met:  # head alone: the step itself may be clear
            under = min((p - high for p, _q in need if p > high), default=None)
            return None if under is None else (under / M_PER_IN, "the head to any tie")
        said = self.blocked_by(a, b, met[0][0], met[-1][1])
        if said is None:
            return None
        # How far off is the nearest height that would do, not the edge of what is in the way.
        off = [max(p - high, low - q) for p, q in (
            (max(x, p), min(y, q)) for x, y in bands for p, q in need) if q >= p]
        return max(min(off, default=said[0] * M_PER_IN), 0.0) / M_PER_IN, said[1]

    def head_short(self) -> float:
        """Inches of head missing to the easiest tie, were the way there straight."""
        return min((z - self.ceiling + self.per_m * min(
            abs(self.graph.nodes[n].x - x) + abs(self.graph.nodes[n].y - y)
            for x, y in self.starts) for n, z in self.problem.required_m.items()),
            default=0.0) / M_PER_IN

    def shut(self, starts: Iterable[int]) -> tuple[list[str], bool]:
        """What closes in the starts' own region, and whether a lane may lead out to a tie:
        False only where every node in reach was read and none is one."""
        why: set[str] = set()
        seen, queue = set(starts), deque(starts)
        while queue and len(seen) < _NAMING:
            here = queue.popleft()
            for other, axis in self.graph.neighbours(here):
                if self.graph.weights.get((here, other)) is None or (
                        axis == "z" and self.graph.nodes[other].z
                        - self.graph.nodes[here].z > _TOL_M):
                    continue
                if self.step(here, other)[1]:
                    if other not in seen:
                        seen.add(other)
                        queue.append(other)
                elif (said := self.blocked_by(here, other, -_INF, _INF)) is not None:
                    why.add(said[1].removesuffix(" across the fall band"))
        return sorted(why), bool(queue) or not seen.isdisjoint(self.problem.required_m)

    def blocked_by(self, a: int, b: int, low: float, high: float
                   ) -> tuple[float, str] | None:
        """``(inches short, what)`` stops a run between ``low`` and ``high`` at ``a``."""
        fall, _bands = self.step(a, b)
        drop = max(self.graph.nodes[a].z - self.graph.nodes[b].z, 0.0)
        for t, window_low, window_high in (self.constraints(a, b) if self.constraints else ()):
            need_low = window_low + self.radius + (fall - drop) * t + drop
            need_high = window_high - self.radius + (fall - drop) * t + drop
            if need_high < need_low - _TOL_M:
                return ((need_low - need_high) / M_PER_IN,
                        "a member window too shallow for this pipe")
            if min(high, need_high) < max(low, need_low) - _TOL_M:
                return ((max(low, need_low) - min(high, need_high)) / M_PER_IN,
                        "a member window")
            low, high = max(low, need_low), min(high, need_high)
        from typehaus.routing.gravity_band import subtract

        level = fall - drop
        left = [(low, high)]
        for t0, t1, z0, z1, tag in (self.obstacles(a, b) if self.obstacles else ()):
            taken = (z0, z1 + drop) if drop > 0.0 else (z0 + level * t0, z1 + level * t1)
            after = [piece for band in left for piece in subtract(band, taken, _TOL_M)]
            if not after:
                short = min(min(p for p, _q in left) - taken[0],
                            taken[1] - max(q for _p, q in left)) + _TOL_M
                return (max(short, 0.0) / M_PER_IN if short < _INF else 0.0,
                        f"{tag} across the fall band")
            left = after
        return None
