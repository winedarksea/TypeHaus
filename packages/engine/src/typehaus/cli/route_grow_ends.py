"""``--grow``: where each branch starts and what it may end on, best try first.

A try is ``(what to say if it lays, Endpoints)``; a :class:`MissLog` holds why there is none."""

from __future__ import annotations

import math
from collections.abc import Iterator
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from typehaus.routing.drive.endpoints import Endpoints
from typehaus.routing.drive.route_miss import MissLog
from typehaus.routing.grow import Want, lines, register_face

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel

#: Drawn drains a fixture is tried on, nearest first.
_DRAINS_TRIED = 3
#: A trunk's legs a wall stack is tried on by themselves, nearest first.
_LEGS_TRIED = 3
#: A collar's flange past its duct (``mep.takeoff_collar_fit``).
_FLANGE_M = 0.5 * 0.0254

Tries = Iterator[tuple[str, Endpoints]]


def drain_ends(work: ResolvedModel, want: Want, log: MissLog) -> Tries:
    """The arm with its vent to each of the nearest drains on its floor, then without."""
    from typehaus.cli.route_support import _fixture_ends
    from typehaus.routing.drive.drain_line import along_lines

    ends = _fixture_ends(work, want.element, log, tied=False)
    if ends is None:
        return
    wet = tuple(t for t in ends.wet_candidates if t in want.seeds)  # drawn, not grown
    ends = replace(ends, wet_candidates=wet, touch=frozenset(wet))
    of = {r.tag: r.material for r in work.pipe_runs if r.tag in want.seeds and r.material}
    tried = [replace(rung, echo={"material": of[tag]} if (
        tag := next(iter(rung.touch & want.seeds), None)) in of else {})
        for line in along_lines(work, ends, only=want.seeds, most=_DRAINS_TRIED) for rung in line]
    if not tried:
        log.append(f"{want.tag}: no drawn drain passes 2 ft below to 6 in above {want.storey} "
                   f"here ({', '.join(sorted(want.seeds)) or 'none drawn'}): draw a stack or a "
                   "collector there (PipeRun, system DRAIN)")
    yield from (("", rung) for rung in tried)
    yield from (("", replace(rung, fixture=None)) for rung in tried)


def duct_ends(work: ResolvedModel, want: Want, log: MissLog) -> Tries:
    """From the register's boot to anywhere along its trunk, leaving the boot straight."""
    from typehaus.routing.drive.route_ports import PortLead, _axis, stub_length_m

    if want.tag != want.element:  # a stack a person drew in a wall: the same duct, onward
        stack = next(d for d in work.ducts if d.tag == want.element)
        yield from (("", ends) for ends in _onward(work, want, stack))
        return
    face = register_face(work, want)
    if face is None:
        log.append(f"{want.tag}: its face cannot be placed, so there is no end to start from")
        return
    ends, why = _duct_section(work, want, face)
    if ends is None:
        log.append(f"{want.tag}: {why}")
        return
    found = _axis(face.normal)
    if found is not None:
        axis, sign = found
        length = stub_length_m(ends.radius_m)
        tip = tuple(c + sign * length if i == axis else c for i, c in enumerate(face.centre))
        lead = PortLead(want.tag, face.centre, tip, f"{'+' if sign > 0 else '-'}{'xyz'[axis]}")
        yield why, replace(ends, origin=tip, origin_lead=lead)
    yield f"{why}; it meets the boot on a turn", ends


def in_wall(work: ResolvedModel, want: Want) -> bool:
    """Whether a register hangs on a wall, so its duct belongs in the cavity behind it."""
    kind = next((o.mount.kind for o in work.canvas_objects if o.tag == want.element), None)
    return want.trade == "duct" and getattr(kind, "value", kind) == "wall"


def _onward(work: ResolvedModel, want: Want, stack: Any) -> Iterator[Endpoints]:
    """From a stack a person drew in a wall, the same duct on to its trunk: from the stack's
    end, level into the trunk's side; then from where the stack passes the trunk's height;
    then on past its end. Never back up inside the stack."""
    from typehaus.routing.drive.route_ports import PortLead
    from typehaus.routing.trades import duct as duct_trade

    size = ({"diameter_m": stack.diameter_m} if stack.diameter_m
            else {"width_m": max(stack.width_m, stack.depth_m),
                  "depth_m": min(stack.width_m, stack.depth_m)})
    radius, foot = duct_trade.radius_m(**size), want.point
    paths = _collar_lines(work, want.seeds, radius)
    echo = {"material": stack.material, "design_cfm": stack.design_cfm}
    ends = Endpoints(
        origin=foot, root=_nearest_point(paths, foot), kind="duct",
        radius_m=radius, **size, storey=want.storey, system=want.system,
        touch=want.seeds | {stack.tag}, root_paths=paths,
        tie_is_the_goal=want.system == "supply",
        echo={k: v for k, v in echo.items() if v is not None})
    # A trunk deeper than the branch takes it anywhere up its side, not on its centreline only.
    deep = max((d.diameter_m or d.depth_m for d in work.ducts if d.tag in want.seeds), default=0.0)
    spare = max(0.0, (deep - (size.get("diameter_m") or size["depth_m"])) / 2.0) + 1e-6
    if level := tuple(tuple((*p[:2], foot[2]) for p in line) for line in paths
                      if all(abs(p[2] - foot[2]) <= spare for p in line)):
        yield replace(ends, root_paths=level, root=_nearest_point(level, foot))
        if len(level) > 1:  # the cheapest leg may have no room for the collar: each by itself
            for line in sorted(level, key=lambda line: math.dist(_nearest_point((line,), foot),
                                                                 foot))[:_LEGS_TRIED]:
                yield replace(ends, root_paths=(line,), root=_nearest_point((line,), foot))
    low, high = min(stack.z_m), max(stack.z_m)
    for z in sorted({p[2] for line in paths for p in line}, key=lambda z: abs(z - foot[2])):
        at = (*foot[:2], z)
        if low <= z <= high:
            yield replace(ends, origin=at, root=_nearest_point(paths, at))
        elif (z < low) == (foot[2] == low):  # on past this end, not back through the stack
            yield replace(ends, origin=at, origin_lead=PortLead(
                want.tag, foot, at, "-z" if z < low else "+z"))


def _nearest_point(paths: tuple, at: tuple) -> tuple:
    return min((p for line in paths for p in line), key=lambda p: math.dist(p, at))


def _collar_lines(work: ResolvedModel, seeds: frozenset[str], radius_m: float) -> tuple:
    """The trunks' level legs where a take-off has a straight face to stand on, clear of the
    trunk's turns and its end (``mep.takeoff_collar_fit``); the whole lines where none has."""
    out = []
    for duct in (d for d in work.ducts if d.tag in seeds):
        room = radius_m + _FLANGE_M + (duct.diameter_m or max(duct.width_m, duct.depth_m)) / 2.0
        points = [(*p, z) for p, z in zip(duct.path, duct.z_m, strict=True)]
        for a, b in zip(points, points[1:], strict=False):
            span = math.dist(a, b)
            if math.dist(a[:2], b[:2]) > 1e-6 and span > 2.0 * room:
                step = [(q - p) * room / span for p, q in zip(a, b, strict=True)]
                out.append((tuple(p + d for p, d in zip(a, step, strict=True)),
                            tuple(q - d for q, d in zip(b, step, strict=True))))
    return tuple(out) or lines(work, seeds)


def _duct_section(work: ResolvedModel, want: Want, face: Any) -> tuple[Endpoints | None, str]:
    """A round duct for the register's air; in a wall, the register's own neck."""
    from typehaus.cli.route_endpoints_duct import _friction_rate
    from typehaus.resolve.duct_sizing import size_for_cfm
    from typehaus.routing.trades import duct as duct_trade

    trunk = min((d for d in work.ducts if d.tag in want.seeds),
                key=lambda d: min(math.dist(p, want.point[:2]) for p in d.path))
    size: dict[str, float] = {"width_m": face.width_m, "depth_m": face.height_m}
    why = "its duct is the size of the register's neck, which nothing has checked for its air"
    if not (in_wall(work, want) and face.source == "neck"):
        if not want.size_m:
            return None, "it states no design_cfm, so its duct has no size"
        made, basis = size_for_cfm(work.plan.library, want.size_m, material=trunk.material,
                                   rate_in_wg_per_100ft=_friction_rate(work))
        if made is None:
            return None, basis
        size, why = {"diameter_m": made.nominal_m}, f"sized {basis}"
    radius = duct_trade.radius_m(**size)
    paths = _collar_lines(work, want.seeds, radius)
    echo = {"material": trunk.material, "design_cfm": want.size_m or None,
            "end_terminal_ref": want.element if face.source == "inlet" else None}
    return Endpoints(
        origin=face.centre, root=_nearest_point(paths, face.centre), kind="duct",
        radius_m=radius, **size,
        storey=want.storey, system=want.system, touch=want.seeds, root_paths=paths,
        # Supply air runs trunk to register, return air the other way.
        tie_is_the_goal=want.system == "supply",
        echo={k: v for k, v in echo.items() if v is not None}), why


def supply_ends(work: ResolvedModel, want: Want, log: MissLog) -> Tries:
    """From the fixture's water point to anywhere along the drawn runs of its system."""
    from typehaus.resolve.fixture_units import fixture_units
    from typehaus.routing.drive.route_fixture_inlet import with_inlet_lead
    from typehaus.routing.trades import pipe as pipe_trade
    from typehaus.takeoff.plumbing_calc import branch_load, required_supply_size_in

    if not want.seeds:
        log.append(f"{want.tag}: no {want.system} run is drawn to tee from: draw its trunk "
                   f"(PipeRun, system {want.system.upper()})")
        return
    units = {row.tag: row for row in fixture_units(work.plan)}
    load, _unknown = branch_load((want.element,), units, want.system)
    size_in = None if load is None else required_supply_size_in(load)
    if size_in is None:
        log.append(f"{want.tag}: {want.element} carries no {want.system} fixture-unit row, so "
                   "its pipe has no size")
        return
    paths, size = lines(work, want.seeds), size_in * 0.0254
    trunk = min((r for r in work.pipe_runs if r.tag in want.seeds),
                key=lambda r: min(math.dist((*p, z), want.point)
                                  for p, z in zip(r.path, r.z_m, strict=True)))
    root = min((p for line in paths for p in line), key=lambda p: math.dist(p, want.point))
    echo = {"material": trunk.material} if trunk.material else {}
    ends = Endpoints(
        origin=want.point, root=root, kind="pipe", system=want.system, storey=want.storey,
        radius_m=pipe_trade.radius_m(size, trunk.material, None), diameter_m=size,
        bend_radius_m=pipe_trade.bend_radius_m(size, want.system, trunk.material),
        serves=(want.element,), touch=want.seeds, root_paths=paths, tie_is_the_goal=True,
        echo=echo)
    ends = with_inlet_lead(work, ends)  # a shower inlet is entered along its axis
    yield "", ends
    level = min((p[2] for line in paths for p in line), key=lambda z: abs(z - want.point[2]))
    if abs(level - want.point[2]) > 1e-6:
        yield "", _plumb_first(want, ends, level)


def _plumb_first(want: Want, ends: Endpoints, z_m: float) -> Endpoints:
    """``ends`` leaving its point plumb to ``z_m``, out of the floor it stands on."""
    from typehaus.routing.drive.route_ports import PortLead

    turn = "+z" if z_m > want.point[2] else "-z"
    inlet = ends.origin_lead
    if inlet is None:
        tip = (*want.point[:2], z_m)
        lead = PortLead(want.tag, want.point, tip, turn)
    else:  # out of the inlet along its axis first, then plumb
        tip = (*inlet.tip[:2], z_m)
        lead = PortLead(inlet.label, inlet.port, tip, inlet.direction, inlet.tip, turn)
    return replace(ends, origin=tip, origin_lead=lead)
