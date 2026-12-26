"""The authored line of a run being re-routed: its vertices as lattice lines, so the drawn
lane can always be found, and the line itself put to the same search as a rival.

``--run`` for one run alone; a campaign lays runs against each other, not against the plan.
docs/routing.md."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.planmath import nearest_on_segment
from typehaus.routing.grid import GRID_M
from typehaus.routing.waypoints import WayPoint, missed

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.drive.endpoints import Endpoints

Point3 = tuple[float, float, float]

#: A lattice line this near a drawn coordinate is that coordinate's (lines merge at 1/16").
_AT_M = 2.0 * GRID_M
#: Two prices closer than this are one price, and the drawn lane wins it.
SAME_IN = 0.5


def drawn_line(model: Any, ends: Endpoints, target: str) -> list[Point3]:
    """The authored polyline in the search's own direction, or [] where none resolves."""
    if ends.kind == "conduit":
        from typehaus.resolve.mep_queries import conduit_vertical_profile

        run = next((r for r in model.conduits if r.tag == target), None)
        profile = None if run is None else conduit_vertical_profile(run)
        path, z = profile if profile is not None else ((), ())
    else:
        runs = model.ducts if ends.kind == "duct" else model.pipe_runs
        run = next((r for r in runs if r.tag == target), None)
        path, z = (run.path, run.z_m or ()) if run is not None else ((), ())
    if len(path) < 2 or len(path) != len(z):
        return []
    points = [(p[0], p[1], h) for p, h in zip(path, z, strict=True)]
    return points[::-1] if ends.tie_is_the_goal else points


def seeds(ends: Endpoints, line: Sequence[Point3], terminals: Sequence[Any]
          ) -> tuple[tuple[WayPoint, ...], tuple[WayPoint, ...]]:
    """``(ends.pins, the line's interior vertices)`` as lattice lines. A coordinate beside a
    terminal's is that terminal's: a second line there would merge with it and move it."""
    fixed: tuple[list[float], ...] = tuple(
        [*(t[k] for t in terminals if len(t) > k),
         *(v for w in ends.via if (v := (w.x, w.y, w.z)[k]) is not None)] for k in range(3))

    def at(value: float | None, k: int) -> float | None:
        if value is None:
            return None
        near = min(fixed[k], key=lambda v: abs(v - value), default=value)
        if abs(near - value) <= _AT_M:
            return near
        fixed[k].append(value)
        return value

    def way(p: Sequence[float | None]) -> WayPoint:
        return WayPoint(at(p[0], 0), at(p[1], 1), at(p[2], 2))  # type: ignore[arg-type]

    pins = tuple(way((w.x, w.y, w.z)) for w in ends.pins)
    return pins, tuple(way((*p[:2], None if ends.falls else p[2])) for p in line[1:-1])


class _Lane:
    """A lattice with one lane open: the drawn line's own steps, priced as they stand."""

    def __init__(self, graph: Any, nodes: Sequence[int]) -> None:
        self._graph = graph
        self._steps = {pair for a, b in zip(nodes, nodes[1:], strict=False)
                       for pair in ((a, b), (b, a))}

    def __getattr__(self, name: str) -> Any:
        return getattr(self._graph, name)

    def neighbours(self, index: int) -> list[tuple[int, str]]:
        return [(o, axis) for o, axis in self._graph.neighbours(index)
                if (index, o) in self._steps]

    predecessors = neighbours


def drawn_route(graph: Any, space: Any, ends: Endpoints, start: int, goals: set[int],
                line: Sequence[Point3], make: Callable[[Endpoints], tuple[Any, Any]]) -> Any:
    """What the search ``make(ends)`` returns first finds on the drawn line and nothing else: a
    route, by every rule and price a found one has, or None where the line is not on the
    lattice, breaks a rule, or turns only by an oblique offset, which is another line. A search
    of its own, so its refusals reach no report."""
    nodes = _walk(graph, ends, start, goals, line)
    if nodes is None:
        return None
    walked = [graph.nodes[i] for i in nodes]
    lane = tuple(WayPoint(n.x, n.y, None if ends.falls else n.z) for n in walked)
    turns = tuple(b for a, b, c in zip(lane, lane[1:], lane[2:], strict=False)
                  if [p == q for p, q in zip((a.x, a.y, a.z), (b.x, b.y, b.z), strict=True)]
                  != [p == q for p, q in zip((b.x, b.y, b.z), (c.x, c.y, c.z), strict=True)])
    for held in (ends, replace(ends, via=(), pins=turns)):  # square, where it was not
        found = make(held)[0](_Lane(graph, nodes), space, start, {nodes[-1]})
        if found is None or missed(found.polyline(), lane) is None:
            return found
    return None


def same_line(a: Any, b: Any) -> bool:
    """By the points printed: straightening moves those and leaves the nodes."""
    return b is not None and a.polyline() == b.polyline()


def _walk(graph: Any, ends: Endpoints, start: int, goals: set[int],
          line: Sequence[Point3]) -> list[int] | None:
    dims = 2 if ends.falls else 3
    out, at = [start], start
    for vertex in _ahead(line, ends.origin, dims):
        while at not in goals:
            here = graph.nodes[at]
            gap = [vertex[k] - (here.x, here.y, here.z)[k] for k in range(dims)]
            k = max(range(dims), key=lambda i: abs(gap[i]))
            if abs(gap[k]) <= _AT_M:
                break  # on the vertex
            if any(abs(g) > _AT_M for i, g in enumerate(gap) if i != k):
                return None  # an oblique leg
            onward = next((o for o, axis in graph.neighbours(at) if axis == "xyz"[k]
                           and _toward(here, graph.nodes[o], k, gap[k])), None)
            if onward is None:
                return None
            out.append(onward)
            at = onward
        if at in goals:
            return out if len(out) > 1 else None
    return None


def _toward(here: Any, there: Any, k: int, gap: float) -> bool:
    step = (there.x - here.x, there.y - here.y, there.z - here.z)[k]
    return step * gap > 0 and abs(step) <= abs(gap) + _AT_M


def _ahead(line: Sequence[Point3], origin: Point3, dims: int) -> Sequence[Point3]:
    """The vertices still ahead of ``origin``, which may stand on a leg (a port's lead tip, a
    held run's join) rather than at the line's own start."""
    for i, (a, b) in enumerate(zip(line, line[1:], strict=False)):
        gap, t = nearest_on_segment(origin[:2], a[:2], b[:2])
        plumb = math.dist(a[:2], b[:2]) <= _AT_M
        low, high = sorted((a[2], b[2]))
        z_gap = (max(low - origin[2], origin[2] - high, 0.0) if plumb
                 else abs(a[2] + t * (b[2] - a[2]) - origin[2]))
        if gap <= _AT_M and (dims == 2 or z_gap <= _AT_M):
            return line[i + 1:]
    return line


def with_drawn(found: list, drawn: Any, asked: int, *, whole_price: bool) -> list:
    """``found`` with the drawn lane among them, cheapest first; it wins a tie.

    A gravity search's price is not its last (cleanouts follow), so there the lane is kept
    beside the best one and the caller cuts to ``asked`` once both are priced."""
    if drawn is None or any(same_line(r, drawn) for r in found):
        return found
    first = [r for r in found if r.cost < drawn.cost - SAME_IN]
    ranked = [*first, drawn, *found[len(first):]]
    return ranked[:asked] if whole_price else ranked


def note(made_in: float, drawn_in: float | None, is_drawn: bool, reason: str) -> str:
    """How a proposal stands against the drawn line; "" where nothing useful is known."""
    if is_drawn:
        return "the drawn route is already the best this search finds; this is its lane"
    if drawn_in is not None:
        return (f'the drawn route costs {drawn_in:.0f}" equivalent by the same prices, '
                f"{drawn_in - made_in:.0f} more than this")
    return f"the drawn route is not one this search may lay: {reason}" if reason else ""


def off_limits(space: Any, line: Sequence[Point3]) -> str:
    """What on the drawn line this search's rules refuse, or "": the first in line order. The
    end legs' own step is pardoned, as the lattice pardons it."""
    from typehaus.routing.drive.route_open_air import AIR, rooms_met

    if rooms := rooms_met(space, line):
        return f"it hangs in the open air of {', '.join(rooms)}"
    air = frozenset(p.tag for p in space.hard if p.kind == AIR)
    legs = [(a, b) for a, b in zip(line, line[1:], strict=False) if math.dist(a, b) > _AT_M]
    for i, (a, b) in enumerate(legs):
        gap = [abs(q - p) for p, q in zip(a, b, strict=True)]
        axis = max(range(3), key=lambda k: gap[k])
        pieces = max(1, round(math.dist(a, b) / 0.3048))
        for n in range(pieces):
            p, q = (tuple(u + (v - u) * t / pieces for u, v in zip(a, b, strict=True))
                    for t in (n, n + 1))
            ends_here = (i == 0 and n == 0) or (i == len(legs) - 1 and n == pieces - 1)
            if ends_here:
                continue
            tag = space.edge_blocked(p[:2], q[:2], p[2], q[2], ignore=air)
            if tag is not None:
                return f"{tag} stands in it, or nearer than the room this search keeps clear"
            if (sum(g > _AT_M for g in gap) == 1 and space.members is not None
                    and space.members.cuts(p, q, "xyz"[axis], space.plan_band) is None):
                return "it cuts framing this search will not cut"
    return ""
