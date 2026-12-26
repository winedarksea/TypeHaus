"""A found route with the bends it does not need taken out, before it is printed.

The lattice has a line only where something puts one, so the cheapest path on it can step
round a corner no lattice line reaches. Here each stretch of up to five legs is tried as the
straight lines between its two ends, one axis at a time, and replaced only when the new
stretch is clear of every obstacle, cuts nothing illegal, has fewer bends and costs no more
by the router's own prices. Both ends keep their points and their directions (a port lead or
a tee fixes those), a duct keeps its elbows' take-offs, and a point named in ``keep`` stays
on the line.

A leg is graded whole for what it meets and cuts, and priced over the lattice's own steps,
because a corridor or a room is priced per step.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import replace
from itertools import permutations
from typing import TYPE_CHECKING

import numpy as np

from typehaus.routing.edge_prices import _CUT_TERMS, price_edge
from typehaus.routing.graph import Graph, Node
from typehaus.routing.graph_batch import soft_along
from typehaus.routing.grid import GRID_M
from typehaus.routing.search import Route, price_route

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.duct_search import DuctFittingProblem
    from typehaus.routing.space import RoutingSpace

Point3 = tuple[float, float, float]
#: A point to stay on; an elevation of None is any.
Way = tuple[float, float, float | None]
Leg = tuple[float, dict[str, float], tuple[str, ...]]

#: Legs in one stretch: a jog and the legs either side of it, once in plan and once in height.
_WINDOW = 5
_EPS = 1e-6


def tidy_all(graph: Graph, space: RoutingSpace, routes: list[Route], *,
             duct: DuctFittingProblem | None = None, keep: Iterable[Way] = ()) -> list[Route]:
    """Each route tidied, less any that comes out the same line as one before it."""
    kept, out = tuple(keep), []
    for route in routes:
        tidied = tidy_route(graph, space, route, duct=duct, keep=kept)
        if all(tidied.polyline() != other.polyline() for other in out):
            out.append(tidied)
    return out


def tidy_route(graph: Graph, space: RoutingSpace, found: Route, *,
               duct: DuctFittingProblem | None = None, keep: Iterable[Way] = ()) -> Route:
    """``found`` with its needless bends gone, or ``found`` itself. Not for a falling run,
    whose elevations are not on the lattice, nor one with an oblique offset."""
    points = _merged(found.polyline())
    if len(points) < 4 or any(_axis(a, b) is None for a, b in zip(points, points[1:],
                                                                  strict=False)):
        return found
    legs = _Legs(graph, space, duct, points)
    old = legs.route(points)
    if old is None:
        return found
    ruler = min(old.cost, found.cost)
    best, kept = old, tuple(keep)
    while (better := _shorter(best, legs, kept)) is not None:
        best = better
    if best is old or best.cost > ruler + _EPS:
        return found
    return replace(found, points=best.points, cost=best.cost, terms=best.terms,
                   bends=best.bends, corridor_tags=best.corridor_tags,
                   tidied=old.bends - best.bends)


def _shorter(now: Route, legs: _Legs, keep: tuple[Way, ...]) -> Route | None:
    """The cheapest route one stretch away with fewer bends, or None."""
    points, best = now.points, None
    for i in range(len(points) - 2):
        for j in range(i + 2, min(len(points), i + _WINDOW + 1)):
            a, b = points[i], points[j]
            axes = [k for k in range(3) if abs(a[k] - b[k]) > _EPS]
            for order in permutations(axes):
                at, bent = list(a), [a]
                for k in order:
                    at[k] = b[k]
                    bent.append((at[0], at[1], at[2]))
                new = _merged([*points[:i], *bent, *points[j + 1:]])
                if (len(new) >= len(points) or _ends(new) != _ends(points)
                        or not _passes(new, keep)):
                    continue
                made = legs.route(new)
                if (made is not None and made.bends < now.bends
                        and made.cost <= now.cost + _EPS
                        and (best is None or made.cost < best.cost - _EPS)):
                    best = made
    return best


class _Legs:
    """Grades and prices whole legs against one space, remembering each.

    The found route's own legs are legal as the search laid them (its first may leave a
    terminal through what that terminal stands in); any other leg has to be clear."""

    def __init__(self, graph: Graph, space: RoutingSpace, duct: DuctFittingProblem | None,
                 found: list[Point3]) -> None:
        self.space, self.duct = space, duct
        self.found = set(zip(found, found[1:], strict=False))
        self.xyz = graph.xyz
        self.seen: dict[tuple[Point3, Point3], Leg | None] = {}

    def route(self, points: list[Point3]) -> Route | None:
        """``points`` priced as the search prices them, or None where a leg is not legal."""
        if not self._fits(points):
            return None
        chain = Graph(nodes=[Node(i, *p) for i, p in enumerate(points)])
        bores = 0.0
        for i, (a, b) in enumerate(zip(points, points[1:], strict=False)):
            leg = self.leg(a, b)
            if leg is None:
                return None
            cost, terms, _tags = leg
            chain.weights[(i, i + 1)], chain.terms[(i, i + 1)] = cost, terms
            if self.duct is not None:
                from typehaus.routing.duct_search import _bore_premium

                bores += _bore_premium(terms, self.space.cost.duct_bore_factor)
        made = price_route(chain, self.space, list(range(len(points))))
        tags = dict.fromkeys(t for a, b in zip(points, points[1:], strict=False)
                             for t in self.seen[(a, b)][2])
        elbows = (self.space.cost.fabricated_elbow_in * made.bends
                  if self.duct is not None and self.duct.fabricated else 0.0)
        extra = {key: v for key, v in (("duct_bore_in", bores),
                                       ("fabricated_elbow_in", elbows)) if v}
        return replace(made, cost=made.cost + bores + elbows, terms={**made.terms, **extra},
                       corridor_tags=tuple(tags))

    def leg(self, a: Point3, b: Point3) -> Leg | None:
        if (a, b) not in self.seen:
            self.seen[(a, b)] = self._price(a, b)
        return self.seen[(a, b)]

    def _price(self, a: Point3, b: Point3) -> Leg | None:
        space, axis = self.space, _axis(a, b)
        own = (a, b) in self.found
        if axis is None or not (own or leg_clear(space, a, b)):
            return None
        name = "xyz"[axis]
        cuts = {} if space.members is None else space.members.cuts(a, b, name)
        if cuts is None and not own:
            return None
        total, terms, tags = 0.0, {}, {}
        stations = self._stations(a, b, axis)
        for lo, hi in zip(stations, stations[1:], strict=False):
            p, q = ((*a[:axis], v, *a[axis + 1:]) for v in (lo, hi))
            step = price_edge(space, Node(0, *p), Node(1, *q), name, soft_along(space, p, q),
                              cuts={} if cuts is not None else None)
            if step is None:
                return None
            cost, found, tag = step
            total += cost
            for key, value in found.items():
                terms[key] = terms.get(key, 0.0) + value
            if tag is not None:
                tags[tag] = None
        for kind, count in (cuts or {}).items():
            price = count * space.cost.cut_cost(kind)
            terms[_CUT_TERMS[kind]] = terms.get(_CUT_TERMS[kind], 0.0) + price
            total += price
        return total, terms, tuple(tags if a[axis] < b[axis] else reversed(tags))

    def _stations(self, a: Point3, b: Point3, axis: int) -> list[float]:
        """The leg's ends and every lattice line of its own level between them."""
        lo, hi = sorted((a[axis], b[axis]))
        rows = self.xyz if axis == 2 else self.xyz[np.abs(self.xyz[:, 2] - a[2]) < _EPS]
        between = np.unique(rows[:, axis][(rows[:, axis] > lo + GRID_M)
                                          & (rows[:, axis] < hi - GRID_M)])
        return [lo, *between.tolist(), hi]

    def _fits(self, points: list[Point3]) -> bool:
        """No leg meets another but its neighbour, and a duct's straights hold the take-offs
        of the elbows at their ends (``duct_search``'s own two rules)."""
        from typehaus.routing.duct_search import _box, _touches

        take, last = self.duct.takeoff_m if self.duct else 0.0, len(points) - 2
        pairs = list(zip(points, points[1:], strict=False))
        for i, (a, b) in enumerate(pairs):
            if math.dist(a, b) < ((i > 0) + (i < last)) * take - GRID_M:
                return False
            if _touches(a, b, tuple(_box(*p) for p in pairs[:i]), 1):
                return False
        return True


def leg_clear(space: RoutingSpace, a: Point3, b: Point3) -> bool:
    """A whole axis-aligned leg, however long, against every hard prism and floor member."""
    from shapely.geometry import LineString, Point

    riser = a[:2] == b[:2]
    low, high = min(a[2], b[2]), max(a[2], b[2])
    probe = Point(a[:2]) if riser else LineString([a[:2], b[:2]])
    for index in space._index("hard").query(probe) if space.hard else ():
        prism = space.hard[int(index)]
        if riser:
            if (prism.z0_m < high - GRID_M and prism.z1_m > low + GRID_M
                    and prism.footprint.covers(probe)):
                return False
        elif (prism.z0_m <= low <= prism.z1_m
              and prism.footprint.buffer(-GRID_M).intersects(probe)):
            return False
    return riser or space._rail_blocked(a[:2], b[:2], low) is None


def _axis(a: Point3, b: Point3) -> int | None:
    moved = [k for k in range(3) if abs(a[k] - b[k]) > _EPS]
    return moved[0] if len(moved) == 1 else None


def _merged(points: list[Point3]) -> list[Point3]:
    """Repeated points and vertices a line runs straight through, gone."""
    out: list[Point3] = []
    for p in points:
        if out and math.dist(out[-1], p) < _EPS:
            continue
        if (len(out) > 1 and _axis(out[-2], out[-1]) is not None
                and _axis(out[-2], out[-1]) == _axis(out[-1], p)
                and _heading(out[-2], out[-1]) == _heading(out[-1], p)):
            out[-1] = p
            continue
        out.append(p)
    return out


def _heading(a: Point3, b: Point3) -> tuple[int, ...]:
    return tuple((b[k] > a[k] + _EPS) - (b[k] < a[k] - _EPS) for k in range(3))


def _ends(points: list[Point3]) -> tuple[tuple[int, ...], tuple[int, ...]]:
    return _heading(points[0], points[1]), _heading(points[-2], points[-1])


def _passes(points: list[Point3], ways: Iterable[Way]) -> bool:
    """Whether the line meets each of ``ways`` in turn, to the lattice's own grid."""
    legs = list(zip(points, points[1:], strict=False))
    leg, gone = 0, 0.0
    for way in ways:
        for k in range(leg, len(legs)):
            a, b = legs[k]
            near = [min(max(a[i] if v is None else v, min(a[i], b[i])), max(a[i], b[i]))
                    for i, v in enumerate(way)]
            on = all(v is None or abs(v - n) <= GRID_M for v, n in zip(way, near, strict=True))
            if on and (k > leg or math.dist(a, near) >= gone - GRID_M):
                leg, gone = k, math.dist(a, near)
                break
        else:
            return False
    return True
