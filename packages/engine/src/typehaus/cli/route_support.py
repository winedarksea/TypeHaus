"""Loading and endpoint derivation for haus route.

Pipes derive fixture/main ties; duct and raceway reroutes keep their authored ends.
Workflow and module map: docs/routing.md."""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Any

import typer

from typehaus.cli._shared import _resolve_house, load_model
from typehaus.cli.route_endpoints_duct import _conduit_endpoints, _duct_endpoints
from typehaus.routing.avoid import AvoidBox
from typehaus.routing.drive.endpoints import Endpoints
from typehaus.routing.drive.model_reads import branch_diameter_m, storey_datum, storey_of
from typehaus.routing.drive.route_metadata import run_metadata as _run_metadata
from typehaus.routing.drive.route_miss import miss
from typehaus.routing.drive.route_roots import (
    _discharge,
    _nearest_main,
    _supply_children,
    _supply_trunk,
    _vent_siblings,
    sleeve_hold,
    sump_endpoints,
)
from typehaus.routing.trades import pipe as pipe_trade
from typehaus.routing.waypoints import WayPoint

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel


def _load(house: Path | None) -> tuple[Path, Any]:

    directory = _resolve_house(house)
    _, model = load_model(directory)
    return directory, model


def _numbers(item: str) -> list[float] | None:
    try:
        values = [float(v) for v in item.split(",")]
    except ValueError:
        return None
    return values if all(math.isfinite(v) for v in values) else None


def _points(via: list[str]) -> tuple[WayPoint, ...]:
    """``--via`` in the order typed; elevations still storey-relative."""
    out = []
    for item in via:
        feet = _numbers(item)
        if feet is None or len(feet) not in (2, 3):
            raise typer.BadParameter(f'--via wants "X,Y" or "X,Y,Z" in feet, got {item!r}')
        out.append(WayPoint(*(v * 0.3048 for v in feet), text=item.replace(" ", "")))
    return tuple(out)


def _avoids(avoid: list[str]) -> frozenset[Any]:
    """``--avoid``: element tags as they are, a row of numbers as a box in metres."""
    out: set[Any] = set()
    for item in avoid:
        feet = _numbers(item)
        if feet is None:
            out.add(item)
            continue
        if len(feet) not in (4, 6):
            raise typer.BadParameter('--avoid wants an element tag, or a box "X0,Y0,X1,Y1" '
                                     f'or "X0,Y0,X1,Y1,Z0,Z1" in feet, got {item!r}')
        x0, y0, x1, y1, *z = (v * 0.3048 for v in feet)
        low, high = sorted(z) if z else (None, None)
        out.add(AvoidBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), low, high,
                         text=item.replace(" ", "")))
    return frozenset(out)


def _endpoints(model: ResolvedModel, target: str, mode: str,
               problems: list[str]) -> Endpoints | None:
    """:func:`_target_endpoints` with exact ports' and shower inlets' direction leads applied."""
    from typehaus.routing.drive.route_fixture_inlet import with_inlet_lead
    from typehaus.routing.drive.route_ports import with_port_leads

    ends = with_port_leads(model, _target_endpoints(model, target, mode, problems))
    ends = with_inlet_lead(model, ends)
    if ends is not None and mode == "run":  # a zone that excepts this run is no obstacle to it
        ends = replace(ends, touch=ends.touch | {
            z.tag for z in model.clear_zones if z.admits(target)})
    return ends


def _target_endpoints(model: ResolvedModel, target: str, mode: str,
                      problems: list[str]) -> Endpoints | None:
    """The terminals for one target, or None with the reason appended to ``problems``.

    ``touch`` is the set of existing runs this proposal may occupy — see
    :func:`~typehaus.routing.obstacles.hard_prisms`.

    A fixture's origin is its derived drain point at its own floor; a run's is its first
    vertex. The root is the nearest drain run's deepest vertex — which is the honest
    reading of "where does this discharge", and is the same derivation ``drain_tie_ins``
    uses to link the load.
    """
    if mode == "run":
        runs = {r.tag: r for r in model.pipe_runs}
        if target in runs:
            return _pipe_run_endpoints(model, runs[target], problems)
        duct = next((d for d in model.ducts if d.tag == target), None)
        if duct is not None:
            return _duct_endpoints(model, duct, problems)
        raceway = next((c for c in model.conduits if c.tag == target), None)
        if raceway is not None:
            return _conduit_endpoints(model, raceway, problems)

    if mode in ("fixture", "unconnected"):
        return _fixture_ends(model, target, problems)

    miss(problems, target, "not a run in this model")
    return None


def fixture_line_ends(model: ResolvedModel, target: str) -> list[Endpoints]:
    """``--fixture``'s terminals tied anywhere along the nearest drain on its floor, one per
    height tried up a plumb leg; empty where no drain passes there."""
    from typehaus.routing.drive.drain_line import along_lines

    ends = _fixture_ends(model, target, [], tied=False)
    lines = [] if ends is None else along_lines(model, ends)
    return lines[0] if lines else []


def _fixture_ends(model: ResolvedModel, target: str, problems: list[str], *,
                  tied: bool = True) -> Endpoints | None:
    """A drained fixture's own end, size and trap, rooted on the nearest drain vertex; with
    ``tied`` off on nothing yet (``drain_line.along_lines`` roots it)."""
    # Imported from the module that OWNS the derivation rather than re-derived: the same
    # point `mep.trap_arm_length` and `mep.fixture_drain_reach` measure from, so a router
    # aimed at a different point from the checks that judge it is impossible by construction.
    from typehaus.model.enums import Service
    from typehaus.resolve.mep import _expected_drain_point  # type: ignore[attr-defined]
    from typehaus.resolve.mep_sleeves import expected_port_point
    from typehaus.resolve.mep_trap_arm import under_floor_weir_m
    from typehaus.routing.drive.route_fixture_wet import wet_candidates

    point = _expected_drain_point(model, target)
    if point is None:
        miss(problems, target, "no resolvable drain point — the same wording "
             "mep.trap_arm_length uses, and the same cause")
        return None
    storey = storey_of(model, target)
    port = expected_port_point(model, target, Service.DRAIN)
    datum_m = storey_datum(model, storey)
    floor_m = datum_m + (port[2] if port is not None else 0.0)
    root, parents = (point[0], point[1], floor_m), frozenset()
    if tied:
        near = _nearest_main(model, point, floor_m, problems, target, exclude=target,
                             datum_m=datum_m)
        if near is None:
            return None
        root, parents = near[0], frozenset({near[1]})
    diameter_m = branch_diameter_m(model, (target,), problems, target)
    if diameter_m is None:
        return None
    # The runs that already serve this fixture are what the proposal REPLACES, so they
    # are not obstacles to it — and one of them is usually the run the tie point sits
    # on, which is why leaving them hard reports "no lattice node at the root" for a
    # root that is perfectly reachable.
    # Drains only: the hot and cold runs to the same basin are not replaced, and
    # touching them let the branch through its own supply lines.
    replaced = {run.tag for run in model.pipe_runs
                if target in run.serves and run.system == "drain"}
    wet = wet_candidates(model, target, point, floor_m)
    return Endpoints(
        origin=(point[0], point[1], floor_m), root=root, kind="pipe",
        radius_m=pipe_trade.radius_m(diameter_m),
        cavity_radius_m=pipe_trade.cavity_radius_m(diameter_m, "drain"),
        diameter_m=diameter_m, serves=(target,),
        storey=storey, system="drain", falls=True,
        touch=parents | {*replaced, *wet}, fixture=target,
        weir_m=under_floor_weir_m(model, target, datum_m, port), wet_candidates=wet)


#: The pressurised piping systems, which tee onto a trunk rather than discharging to one.
_SUPPLY_SYSTEMS = ("water_cold", "water_hot")


def _pipe_run_endpoints(model: ResolvedModel, run: Any,
                        problems: list[str]) -> Endpoints | None:
    if not run.z_m or len(run.z_m) != len(run.path):
        miss(problems, run.tag, "no resolved elevations, so it cannot be routed")
        return None
    falls = run.system == "drain"
    if run.system in _SUPPLY_SYSTEMS:
        # **Supply is the mirror of a vent: the GOAL is fixed and the ORIGIN is free.** The
        # fixture riser is where the water has to come out; where it tees onto the trunk is
        # the search's to choose, anywhere along the line. So the search runs from the
        # riser, and `tie_is_the_goal` puts the printed run back the way it is authored.
        supply = _supply_trunk(model, run, problems)
        if supply is None:
            return None
        root, chain, paths = supply
        # Children tee ON this run, so they may be touched — and their tees move with it.
        children = _supply_children(model, run)
        after = (f"{', '.join(children)} tee on {run.tag} and their tees move with it: "
                 "re-route each with `haus route --run <tag>`",) if children else ()
        return Endpoints(
            origin=(run.path[-1][0], run.path[-1][1], run.z_m[-1]), root=root, kind="pipe",
            radius_m=pipe_trade.radius_m(run.diameter_m, run.material, run.insulation),
            # **Never branch_diameter_m here.** That is a DFU drain table and says nothing
            # about a water branch, whose size comes off WSFU and pressure.
            diameter_m=run.diameter_m,
            bend_radius_m=pipe_trade.bend_radius_m(run.diameter_m, str(run.system),
                                                   run.material),
            serves=run.serves, storey=run.storey, system=run.system, falls=False,
            touch=frozenset({run.tag, *chain, *children}), root_paths=paths,
            tie_is_the_goal=True, after_paste=after,
            echo=_run_metadata(model, run.tag, ("material", "finish", "insulation",
                                                "sanitary", "freeze_protection")))
    if run.system == "sump_discharge":
        # A pumped line is pressure: no grade; the pit outlet is fixed and the wye lands
        # on the receiver's riser at the authored elevation (``sump_endpoints``).
        sump = sump_endpoints(model, run, problems)
        if sump is None:
            return None
        root, riser = sump
        # Through its cast sleeve, never under the footings at pit level (UPC 314.1).
        hold = sleeve_hold(model, run)
        start = hold[0] if hold else 0
        note = (f"{run.tag}: held through {hold[1]} to vertex {start}; the tail is searched"
                if hold else f"{run.tag}: no cast sleeve is on its authored line, so the "
                "search is free to cross the foundation anywhere")
        return Endpoints(
            origin=(run.path[start][0], run.path[start][1], run.z_m[start]),
            held=tuple((p[0], p[1], z) for p, z in zip(run.path[:start], run.z_m,
                                                         strict=False)),
            root=root, kind="pipe",
            radius_m=pipe_trade.radius_m(run.diameter_m, run.material, run.insulation),
            diameter_m=run.diameter_m,
            bend_radius_m=pipe_trade.bend_radius_m(run.diameter_m, str(run.system),
                                                   run.material),
            serves=run.serves, storey=run.storey, system=run.system, falls=False,
            touch=frozenset({run.tag}),
            advice=(f"{run.tag}: roots on {riser}, the receiver's derived riser", note),
            echo=_run_metadata(model, run.tag, ("material", "finish", "insulation",
                                                "sanitary", "freeze_protection")))
    if run.system == "refrigerant":
        return _lineset_endpoints(model, run)
    found = _discharge(model, run, problems if falls else [])
    if found is None and falls:
        return None
    if found is not None:
        root, chain, parent_path = found
        paths: tuple[tuple[tuple[float, ...], ...], ...] = ((), ) if falls else (parent_path,)
    else:
        # **A vent's downstream is a CHASE, not another run**, so ``drain_tie_ins`` derives
        # nothing for it: on catlin all eight vents simply end at the VentRun station and
        # none ends on a sibling. The legal tie points are that station and every sibling
        # already reaching it — which is what IRC P3104 calls a common vent.
        sibling = _vent_siblings(model, run, problems)
        if sibling is None:
            return None
        root, chain, paths = sibling
    return Endpoints(
        origin=(run.path[0][0], run.path[0][1], run.z_m[0]), root=root, kind="pipe",
        radius_m=pipe_trade.radius_m(run.diameter_m, run.material, run.insulation),
        cavity_radius_m=pipe_trade.cavity_radius_m(run.diameter_m, str(run.system),
                                                   run.material, run.insulation),
        diameter_m=run.diameter_m,
        serves=run.serves, storey=run.storey, system=run.system,
        falls=falls, touch=frozenset({run.tag, *chain}),
        root_paths=() if falls else tuple(p for p in paths if p),
        advice=(_slope_basis(run),) if falls and getattr(run, "sanitary", True) is False else (),
        echo=_run_metadata(model, run.tag, ("material", "finish", "insulation",
                                            "sanitary", "freeze_protection")))


def _lineset_endpoints(model: ResolvedModel, run: Any) -> Endpoints:
    """A lineset: pressure, no grade, both ends fixed. The search runs from the authored
    outdoor end (``--hold-upstream`` keeps the hand-drawn outside leg) to the head's port
    pair, else to the authored head end; the bundle's radius and the coil's bend rule."""
    from typehaus.resolve.mep_ports import placed_ports

    head = run.serves[0] if run.serves else None
    pair = [p.point for p in placed_ports(model) if p.equipment_tag == head
            and p.port_tag in ("liquid", "vapor")]
    root = (tuple(sum(c) / 2.0 for c in zip(*pair, strict=True)) if len(pair) == 2
            else (run.path[-1][0], run.path[-1][1], run.z_m[-1]))
    return Endpoints(
        origin=(run.path[0][0], run.path[0][1], run.z_m[0]), root=root, kind="pipe",
        radius_m=(run.bundle_diameter_m or run.diameter_m) / 2.0,
        diameter_m=run.diameter_m,
        bend_radius_m=pipe_trade.bend_radius_m(run.diameter_m, "refrigerant", run.material),
        serves=run.serves, storey=run.storey, system=run.system, falls=False,
        touch=frozenset({run.tag}),
        advice=(f"{run.tag}: roots on {head}'s port pair" if len(pair) == 2
                else f"{run.tag}: {head} declares no port pair; roots on the authored end",),
        echo=_run_metadata(model, run.tag, ("material", "insulation", "liquid_diameter",
                                            "outdoor_port")))


def _slope_basis(run: Any) -> str:
    from typehaus.routing.gravity import CONDENSATE_SLOPE_BASIS

    return f"{run.tag}: {CONDENSATE_SLOPE_BASIS}"
