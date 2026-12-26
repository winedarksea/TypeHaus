"""``--via`` on one target: its points placed, every search made to pass them, and a point
that cannot be passed refused by name. The lattice half is ``routing/waypoints``."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

from typehaus.routing.waypoints import Through, WayPoint, folded, missed, way_nodes

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.diagnostics import Blocker
    from typehaus.routing.drive.endpoints import Endpoints

#: What a blocker's kind is called where a person reads it.
_KINDS = {"opening": "a door or window opening", "clear_zone": "space kept clear",
          "void": "a floor opening", "concrete": "concrete", "member": "a truss web or chord",
          "rail": "a floor member", "flange": "an I-joist flange",
          "exterior": "an exterior insulated wall", "outside": "outside the house",
          "stair": "a stair", "beam": "a beam", "can": "a recessed light",
          "air": "a finished room's open air", "run": "an existing run",
          "avoid": "your own --avoid"}
_MOST = 4


@dataclass
class Progress:
    """How many points the furthest searched state had passed, for the refusal."""

    points: int = 0


def place(ends: Endpoints, ways: tuple[WayPoint, ...], datum_m: float) -> Endpoints:
    """``ends`` with its points, their elevations absolute (a raceway's already are)."""
    base = 0.0 if ends.kind == "conduit" else datum_m
    return replace(ends, via=tuple(
        w if w.z is None else replace(w, z=w.z + base) for w in ways))


def passing(search: Callable[..., Any], ways: tuple[WayPoint, ...],
            fallback: Callable[..., Any] | None = None) -> Callable[..., Any]:
    """``search`` made to pass ``ways`` in order; unchanged where there are none.

    ``fallback`` is tried when what ``search`` found slides off a point (a duct's oblique
    offset leaves the lattice between its two corners)."""
    if not ways:
        return search
    progress = Progress()

    def through(graph: Any, space: Any, start: int, goals: set[int]) -> Any:
        copied = _copied(graph, ways, goals)
        if copied is None or not goals:
            return None
        for attempt in filter(None, (search, fallback)):
            route = folded(attempt(copied, space, copied.enter([start]), copied.goals(goals)),
                           copied.n)
            progress.points = max(progress.points, copied.deepest)
            if route is None or missed(route.polyline(), ways) is None:
                return route
        return None

    through.progress = progress  # type: ignore[attr-defined]
    return through


def sloped(graph: Any, space: Any, start: int, goals: set[int], problem: Any, *,
           ways: tuple[WayPoint, ...] = (), progress: Progress | None = None,
           constraints: Any = None, refusal: Any = None, obstacles: Any = None) -> Any:
    """``gravity_search.sloped_route``, by way of ``ways``. One search with one head budget:
    the developed length and the start band cross each point in the label."""
    from typehaus.routing.gravity_search import sloped_route

    if not ways:
        return sloped_route(graph, space, start, goals, problem, constraints=constraints,
                            refusal=refusal, obstacles=obstacles)
    copied = _copied(graph, ways, goals)
    if copied is None:
        return None
    n, last = copied.n, copied.last * copied.n
    if problem.seeds is not None:  # an arm may itself pass a point on its way
        problem = replace(problem, seeds={
            copied.enter(arm): (cost, feet, arm)
            for cost, feet, arm in problem.seeds.values()})
    problem = replace(problem, required_m={g + last: z for g, z in problem.required_m.items()})

    def plain(read: Any) -> Any:
        return None if read is None else lambda a, b: read(a % n, b % n)

    found = sloped_route(copied, space, copied.enter([start]), copied.goals(goals), problem,
                         constraints=plain(constraints), refusal=refusal,
                         obstacles=plain(obstacles))
    if progress is not None:
        progress.points = max(progress.points, copied.deepest)
    return folded(found, n)


def _copied(graph: Any, ways: tuple[WayPoint, ...], goals: set[int]) -> Through | None:
    stations = [way_nodes(graph, way) for way in ways]
    return Through(graph, stations, goals) if all(stations) else None


def order(ends: Endpoints) -> str:
    """Which way the points run, with both ends' plan points in the feet ``--via`` takes."""
    return f"Points are passed in the order given, {_from_to(ends)}"


def _from_to(ends: Endpoints) -> str:
    start, end = end_names(ends)
    return f"from {start} at {_feet(ends.origin)} to {end} at {_feet(ends.root)}"


def end_names(ends: Endpoints) -> tuple[str, str]:
    if ends.tie_is_the_goal:
        return "its fixture end" if ends.serves else "its free end", "what feeds it"
    if ends.falls:
        return "its upstream end", "the drain it ties into"
    if ends.kind == "pipe" and ends.system == "vent":
        return "its fixture end", "the vent or stack it ties into"
    return "its first authored end", "its last authored end"


def note(ends: Endpoints) -> str:
    said = " then ".join(f"({w.text or _feet((w.x, w.y))[1:-1]})" for w in ends.via)
    alone = ("; the vent found with it is not steered"
             if ends.fixture is not None and ends.falls else "")
    return f"--via: passes {said}, {_from_to(ends)}{alone}"


@dataclass(frozen=True)
class LostWay:
    """Why the points cannot be passed: the sentence, and what stands in the way."""

    cause: str
    blockers: tuple[Blocker, ...] = ()


def height_refusal(ends: Endpoints) -> LostWay | None:
    """A falling run's elevation is its grade's to give, not a point's."""
    stated = [i for i, way in enumerate(ends.via) if way.z is not None]
    if not ends.falls or not stated:
        return None
    return LostWay(f"{_name(ends, stated[0])} states an elevation, and a drain's height "
                   'follows from its fall; give the point as "X,Y"')


def blocked_way(space: Any, graph: Any, ends: Endpoints, goals: set[int]) -> LostWay | None:
    """The first point no route may stand on, before any search."""
    from typehaus.routing.diagnostics import Blocker, _prism_at, mobility_of

    for index, way in enumerate(ends.via):
        nodes = way_nodes(graph, way)
        if nodes:
            if index + 1 < len(ends.via) and nodes <= goals:
                return LostWay(f"{_name(ends, index)} stands on {end_names(ends)[1]}, where "
                               "the route ends, so it can only be the last point")
            continue
        heights = [way.z] if way.z is not None else sorted({n.z for n in graph.nodes})
        met: dict[str, Blocker] = {}
        for z in heights:
            prism = _prism_at(space, (way.x, way.y), z)
            if prism is not None and prism.tag not in met:
                met[prism.tag] = Blocker(prism.tag, prism.kind, mobility_of(prism.kind),
                                         way.x, way.y, z)
        if not met:
            return LostWay(f"{_name(ends, index)} is at no height this search may use; "
                           "check its elevation, and --level if given")
        any_height = "" if way.z is not None else " at every height searched"
        return LostWay(f"{_name(ends, index)} is inside {_list(met.values())}{any_height}, "
                       "the run's own size and clearance included", tuple(met.values()))
    return None


def lost_way(space: Any, graph: Any, ends: Endpoints, start: int, goals: set[int],
             search: Any, report: Any) -> LostWay:
    """Which leg between points a finished search could not lay, and what stands there."""
    from typehaus.routing.diagnostics import blockers, reachable

    copied = _copied(graph, ends.via, goals)
    if copied is None:  # ``blocked_way`` speaks first; kept so nothing is ever silent
        return LostWay("one of its points is on no lane of the search")
    seen = reachable(copied, copied.enter([start]))  # type: ignore[arg-type]
    furthest = max(i // copied.n for i in seen)
    open_lane = furthest == copied.last and bool(seen & copied.goals(goals))
    shortage = ""
    if open_lane:
        progress = getattr(search, "progress", None)
        furthest = progress.points if progress is not None else copied.last
        if report is not None and (report.tightest is not None or report.notes):
            shortage = f" ({report.sentence()})"
    here = end_names(ends)[0] if furthest == 0 else _name(ends, furthest - 1)
    there = end_names(ends)[1] if furthest == copied.last else _name(ends, furthest)
    if open_lane:
        if (stopped := getattr(report, "stopped", None)) is not None:
            what = "time" if stopped == "seconds" else "steps"
            return LostWay(f"the search ran out of {what} on the way from {here} to {there}: "
                           "that is where it stopped, not a sign that no way exists")
        rule = ("its fall and its fittings' straights" if ends.falls else "its fittings' straights")
        return LostWay(f"no way on from {here} to {there} was found that keeps {rule} and "
                       f"stays off the lane it has already laid{shortage}. That is this "
                       "search's answer, not a proof")
    far = goals if furthest == copied.last else copied.stations[furthest]
    near = {start} if furthest == 0 else copied.stations[furthest - 1]
    for name, nodes in ((there, far), (here, near)):
        met = {b.tag: b for node in sorted(nodes)[:_MOST]
               for b in blockers(space, graph, node)}
        if met:
            return LostWay(f"no lane leads from {here} to {there}; within a foot of {name} "
                           f"stands {_list(met.values())}", tuple(met.values()))
    return LostWay(f"no lane leads from {here} to {there}; nothing solid stands within a "
                   "foot of either, so what stops it is farther along, or framing that may "
                   "not be cut")


def _name(ends: Endpoints, index: int) -> str:
    way = ends.via[index]
    return f"point {index + 1} ({way.text or _feet((way.x, way.y))})"


def _list(met: Any) -> str:
    met = list(met)
    said = ", ".join(f"{b.tag} ({_KINDS.get(b.kind, b.kind)})" for b in met[:_MOST])
    return said + (f" and {len(met) - _MOST} more" if len(met) > _MOST else "")


def _feet(point: Any) -> str:
    return f"({point[0] / 0.3048:.2f}, {point[1] / 0.3048:.2f})"
