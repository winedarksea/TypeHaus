"""The branches that end on a re-routed pipe, and whether a proposal still meets them.

As a duct keeps its takeoffs (``route_duct_ties``): each join between the drawn ends is a point
to pass, on the lattice copies ``--via`` uses. A pipe that cannot pass one is laid without
it, and the proposal names every branch it leaves behind. docs/routing.md."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.quantities import M_PER_IN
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


def vent_before_drop(model: ResolvedModel, ends: Endpoints, plan: Sequence[Point3],
                     fallen: Sequence[Point3]) -> tuple[float, float] | None:
    """Where the vent on a re-routed trap arm stands, if ``fallen`` drops more than the pipe's
    own diameter before it (``mep.trap_arm_length``'s limit, its sixteenth included): the drop
    goes below the vent instead. A water closet is its own trap, and a run that carries more
    than one fixture is no arm."""
    from typehaus.model.enums import Service
    from typehaus.model.fixture_class import FixtureClass
    from typehaus.model.placeable_symbols.symbol_classes import classes_by_tag
    from typehaus.planmath import nearest_on_segment
    from typehaus.resolve.mep_envelopes import run_systems
    from typehaus.resolve.mep_sleeves import expected_port_point
    from typehaus.resolve.mep_trap_arm import trap_weir_m
    from typehaus.routing.drive.model_reads import storey_datum, storey_of

    if len(ends.serves) != 1 or classes_by_tag(model.plan).get(
            ends.serves[0]) is FixtureClass.WATER_CLOSET:
        return None
    systems = run_systems(model)
    vent = next((at for tag, at in ends.joins if at is not None
                 and systems[tag] == ("pipe", "vent")), None)
    if vent is None:
        return None
    foot, feet, bore = None, 0.0, ends.diameter_m / 2.0  # a tee within the bore is on the pipe
    for a, b in zip(plan, plan[1:], strict=False):
        gap, t = nearest_on_segment(vent[:2], a[:2], b[:2])
        if gap <= bore:
            foot = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
            feet += t * math.dist(a[:2], b[:2])
            break
        feet += math.dist(a[:2], b[:2])
    if foot is None or feet <= bore:
        return None
    if math.dist(foot, plan[-1][:2]) <= bore:  # vented where it ties
        foot = plan[-1][:2]
    for a, b in zip(fallen, fallen[1:], strict=False):
        leg = math.dist(a[:2], b[:2])
        if leg > 1e-9 and feet <= leg + 1e-6:
            fixture = ends.serves[0]
            weir = trap_weir_m(model, fixture, storey_datum(model, storey_of(model, fixture)),
                               expected_port_point(model, fixture, Service.DRAIN), list(fallen))
            fall = weir - (a[2] + feet / leg * (b[2] - a[2]))
            return foot if fall > ends.diameter_m + M_PER_IN / 16 else None
        feet -= leg
    return None


def left_behind(model: ResolvedModel, ends: Endpoints, target: str,
                points: Sequence[Point3]) -> tuple[str, ...]:
    """What pasting ``points`` obliges: the branches that no longer end on the line."""
    from typehaus.planmath import nearest_on_segment
    from typehaus.resolve.mep_envelopes import run_systems
    from typehaus.resolve.mep_trap_arm import TEE_TOL_M

    line, systems = list(points), run_systems(model)

    def met(tag: str, at: Point3) -> bool:
        if not ends.falls:
            return _on_line(line, at) is not None
        # A drain ties to the nearest line in plan, which may be another storey's.
        aside = min(nearest_on_segment(at[:2], a[:2], b[:2])[0]
                    for a, b in zip(line, line[1:], strict=False))
        if systems[tag] == ("pipe", "drain") and aside > _SAME_M:
            return False
        return any(nearest_on_segment(at, a, b)[0] <= ends.diameter_m / 2.0 + TEE_TOL_M
                   for a, b in zip(line, line[1:], strict=False))  # as a drain's inlets are read

    return moved((tag for tag, at in ends.joins if at is None or not met(tag, at)), target)


def moved(tags: Any, target: str) -> tuple[str, ...]:
    tags = tuple(dict.fromkeys(tags))
    return (f"{', '.join(tags)} tee on {target} and their tees move with it: "
            "re-route each with `haus route --run <tag>`",) if tags else ()
