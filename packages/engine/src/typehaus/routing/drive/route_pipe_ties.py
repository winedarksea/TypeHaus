"""The branches that end on a re-routed pipe, and whether a proposal still meets them.

As a duct keeps its takeoffs (``route_duct_ties``): each join between the drawn ends is a point
to pass, on the lattice copies ``--via`` uses. A pipe that cannot pass one is laid without
it, and the proposal names every branch it leaves behind. docs/routing.md."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.routing.drive.route_duct_ties import _SAME_M, _on_line
from typehaus.routing.waypoints import WayPoint, way_nodes

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.drive.endpoints import Endpoints

Point3 = tuple[float, float, float]
#: Lattice nodes times points to pass: 120,000 is some four seconds, 280,000 over a minute.
MOST_COPIED_NODES = 160_000


def with_pipe_ties(model: ResolvedModel, ends: Endpoints, target: str,
                   line: Sequence[Point3]) -> Endpoints:
    """``ends`` with every run that ends on ``line``, the drawn one in the search's direction,
    and the points between its ends to pass. ``--via`` steers it instead."""
    from typehaus.resolve.mep_envelopes import run_systems, systems_join
    from typehaus.routing.drive.route_supply_roots import _supply_children

    if len(line) < 2:
        return ends
    line, systems = list(line), run_systems(model)
    first = _on_line(line, ends.origin)
    start = first[0] if first is not None else (0, 0.0)
    children = _supply_children(model, next(
        r for r in model.pipe_runs if r.tag == target)) if ends.tie_is_the_goal else ()
    met: list[tuple[tuple[int, float], Point3, str]] = []
    ending: list[tuple[str, Point3 | None]] = []  # at an end, which the search keeps anyway
    for run in model.pipe_runs:
        if (run.tag == target or not run.z_m or len(run.z_m) != len(run.path)
                or not systems_join(systems[target], systems[run.tag])):
            continue
        for i in (0, -1):
            where = _on_line(line, (*run.path[i][:2], run.z_m[i]))
            if where is None:
                continue
            if min(math.dist(where[1], line[0]),
                   math.dist(where[1], line[-1])) > _SAME_M + ends.radius_m:
                met.append((*where, run.tag))
            elif run.tag in children or run.tag not in ends.touch:
                ending.append((run.tag, where[1]))
    met.sort()
    dims = 2 if ends.falls else 3
    pins: list[Point3] = []
    for key, at, _tag in met:
        if key > start and all(math.dist(at[:dims], p[:dims]) > _SAME_M for p in pins):
            pins.append(at)
    joins: list[tuple[str, Point3 | None]] = [*((tag, at) for _k, at, tag in met), *ending]
    seen = {tag for tag, _at in joins}  # a tee read off the line some other way may well move
    joins += [(tag, None) for tag in children if tag not in seen]
    return replace(ends, joins=tuple(joins), after_paste=(), pins=() if ends.via else tuple(
        WayPoint(x, y, None if ends.falls else z) for x, y, z in pins))


def reachable_pins(graph: Any, ends: Endpoints, target: str, notices: list[str]) -> Endpoints:
    """A pipe's points less those no lane reaches, and none, said, where the lattice copied
    for each would be past what a search gets through. A duct's stay: it is refused for them."""
    if ends.kind != "pipe" or not ends.pins:
        return ends
    pins = tuple(w for w in ends.pins if way_nodes(graph, w))
    if (len(pins) + 1) * len(graph.nodes) > MOST_COPIED_NODES:
        notices.append(f"{target}: too long a line to search by way of every branch on it, so "
                       "it is searched without them")
        pins = ()
    return replace(ends, pins=pins)


def without_next(ends: Endpoints, search: Any) -> Endpoints:
    """``ends`` less the first point ``search`` could not get to."""
    at = min(search.progress.points, len(ends.pins) - 1)
    return replace(ends, pins=(*ends.pins[:at], *ends.pins[at + 1:]))


def left_behind(ends: Endpoints, target: str, points: Sequence[Point3]) -> tuple[str, ...]:
    """What pasting ``points`` obliges: the branches that no longer end on the line."""
    line = list(points)
    return moved((tag for tag, at in ends.joins if at is None or _on_line(line, at) is None),
                 target)


def moved(tags: Any, target: str) -> tuple[str, ...]:
    tags = tuple(dict.fromkeys(tags))
    return (f"{', '.join(tags)} tee on {target} and their tees move with it: "
            "re-route each with `haus route --run <tag>`",) if tags else ()
