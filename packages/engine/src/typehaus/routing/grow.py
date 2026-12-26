"""``haus route --grow``: which fixtures, registers and water points no drawn pipe or duct
reaches yet, and which drawn runs a branch to each may tie into.

A run the person drew is a seed. Whether something is served is read off where the pipe
stands, not off ``serves``: a crude trunk may name every fixture it will one day carry. What
cannot be derived is a :class:`Missing` with its reason, never a guess. docs/routing.md."""

from __future__ import annotations

import math
from collections.abc import Iterator
from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING, Any

from typehaus.model.enums import Service

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel

Point3 = tuple[float, float, float]

_IN = 0.0254
#: A run that names a fixture and starts over its floor may start this far from its drain
#: point (``mep_trap_arm.START_TOL_M``). Any other has to start on it, or a stack in the wall
#: behind a fixture, or a collector under it, would read as its arm.
_NAMED_M, _UNNAMED_M = 12.0 * _IN, 3.0 * _IN
#: A water run that names a fixture ends over its floor, no higher than a shower head.
_HEAD_M = 84.0 * _IN
#: A water run that names a fixture whose type states no port ends within this of it.
_BESIDE_M = 36.0 * _IN
WATER = {"water_cold": Service.WATER_COLD, "water_hot": Service.WATER_HOT}
SUFFIX = {"water_cold": "-CW", "water_hot": "-HW"}


@dataclass(frozen=True)
class Want:
    """One branch to lay. ``tag`` names the proposal, ``element`` what it runs to."""

    tag: str
    element: str
    trade: str  # "drain" | "duct" | "supply"
    system: str
    storey: str
    seeds: frozenset[str]  #: the drawn runs it may tie into
    point: Point3
    size_m: float = 0.0


@dataclass(frozen=True)
class Missing:
    """One thing no branch can be derived for, and what is missing."""

    element: str
    trade: str
    why: str
    type_ref: str = ""  #: set where the catalog type lacks the port
    services: tuple[str, ...] = ()


def trade_of(run: Any, kind: str) -> str | None:
    """The trade a drawn run seeds; None for one that nothing here grows from."""
    if kind == "duct":
        return "duct"
    if run.system == "drain":
        return "drain" if getattr(run, "sanitary", True) else None
    return "supply" if run.system in WATER else None


def seeds(model: ResolvedModel, tags: tuple[str, ...] = ()) -> dict[str, frozenset[str]]:
    """Trade -> the drawn runs a branch may tie into; all of them when ``tags`` is empty."""
    out: dict[str, set[str]] = {"drain": set(), "duct": set(), "supply": set()}
    for kind, runs in (("pipe", model.pipe_runs), ("duct", model.ducts)):
        for run in runs:
            trade = trade_of(run, kind)
            if (trade is not None and (not tags or run.tag in tags) and len(run.path) >= 2
                    and len(run.z_m or ()) == len(run.path)):
                out[trade].add(run.tag)
    return {trade: frozenset(found) for trade, found in out.items()}


def _plumbed(model: ResolvedModel) -> Iterator[tuple[str, float, Any, Any]]:
    """``(storey, datum, element, type)`` of every fixture and appliance with a known type."""
    types = {t.tag: t for t in (*model.plan.library.fixture_types,
                                *model.plan.library.appliance_types)}
    for storey in model.plan.storeys:
        for el in model.plan.storey_elements(storey.tag):
            if el.element_kind in ("Fixture", "Appliance") and el.type_ref in types:
                yield str(storey.tag), storey.elevation.meters, el, types[el.type_ref]


def _wants(kind: Any, service: Service) -> bool:
    return service in kind.needs or any(p.service is service for p in kind.ports)


def undrained(model: ResolvedModel, seeded: frozenset[str]) -> tuple[list[Want], list[Missing]]:
    """Every fixture and appliance that needs a drain and that no drain starts at."""
    from typehaus.model.fixture_class import FixtureClass
    from typehaus.model.placeable_symbols.symbol_classes import fixture_class
    from typehaus.resolve.mep_sleeves import _expected_drain_point, expected_port_point
    from typehaus.resolve.mep_trap_arm import arm_is_vented

    drains = [r for r in model.pipe_runs if r.system == "drain" and r.z_m]
    out: list[Want] = []
    missing: list[Missing] = []
    for storey, datum, el, kind in _plumbed(model):
        if not _wants(kind, Service.DRAIN) or getattr(el, "drain_receptor_ref", None):
            continue
        named = any(el.tag in r.serves for r in drains)
        if fixture_class(kind) is FixtureClass.DISHWASHER:
            if not named:
                missing.append(Missing(el.tag, "drain", "a dishwasher drains by its hose into "
                                       "the sink's branch: name it in that run's serves"))
            continue
        point = _expected_drain_point(model, el.tag)
        if point is None:
            if not named:
                missing.append(Missing(el.tag, "drain", "it has no drain point to start from "
                                       "(a washer's standpipe is one): draw its drain"))
            continue
        port = expected_port_point(model, el.tag, Service.DRAIN)
        at = (point[0], point[1], datum + (port[2] if port is not None else 0.0))
        arm = next((run for run in drains if _drains(run, el.tag, at, datum)), None)
        if arm is None:
            out.append(Want(el.tag, el.tag, "drain", "drain", storey, seeded, at))
        elif _wants(kind, Service.VENT) and el.tag in arm.serves and not arm_is_vented(
                model, el.tag, point)[0]:
            missing.append(Missing(el.tag, "drain", f"{arm.tag} is its trap arm, and no vent "
                                   "reaches it in time: draw one"))
    return out, missing


def _drains(run: Any, tag: str, at: Point3, datum: float) -> bool:
    """Whether ``run`` is this drain point's own arm: it starts there, on its floor."""
    if run.serves and tag not in run.serves:
        return False
    if not run.serves:
        return math.dist((*run.path[0], run.z_m[0]), at) <= _UNNAMED_M
    low, high = min(at[2], datum) - 24.0 * _IN, max(at[2], datum) + _HEAD_M
    off = math.dist(run.path[0], at[:2])
    return low <= run.z_m[0] <= high and off <= (
        _NAMED_M if run.z_m[0] >= datum - 1.0 * _IN else _UNNAMED_M)


def unsupplied(model: ResolvedModel, seeded: frozenset[str]
               ) -> tuple[list[Want], list[Missing]]:
    """Every cold and hot point no run of its system ends at, cold first."""
    from typehaus.resolve.mep_sleeves import expected_port_point

    placed = {o.tag: o.position for o in model.canvas_objects}
    out: list[Want] = []
    lacking: dict[tuple[str, str], list[str]] = {}
    for system, service in WATER.items():
        runs = [r for r in model.pipe_runs if r.system == system and r.z_m]
        mine = frozenset(r.tag for r in runs) & seeded
        for storey, datum, el, kind in _plumbed(model):
            if not _wants(kind, service):
                continue
            port = expected_port_point(model, el.tag, service)
            if port is None:
                if not any(_beside(run, el.tag, placed.get(el.tag), datum) for run in runs):
                    lacking.setdefault((el.tag, str(kind.tag)), []).append(system)
                continue
            at = (port[0], port[1], datum + port[2])
            if any(math.dist((*p, z), at) <= _UNNAMED_M for run in runs
                   for p, z in ((run.path[0], run.z_m[0]), (run.path[-1], run.z_m[-1]))):
                continue
            out.append(Want(el.tag + SUFFIX[system], el.tag, "supply", system, storey, mine, at))
    return out, _machines(model) + [Missing(tag, "supply", f"its type {ref} states no port for "
                         f"{' or '.join(systems)}", ref, tuple(systems))
                 for (tag, ref), systems in lacking.items()]


def _beside(run: Any, tag: str, at: Any, datum: float) -> bool:
    """Whether a run naming the fixture ends beside it, over its own floor."""
    return tag in run.serves and at is not None and any(
        math.dist(p, at[:2]) <= _BESIDE_M and datum - 1.0 * _IN <= z <= datum + _HEAD_M
        for p, z in ((run.path[0], run.z_m[0]), (run.path[-1], run.z_m[-1])))


def _machines(model: ResolvedModel) -> list[Missing]:
    """Each machine none of whose cold, or hot, connections a run ends at: a water heater's
    are where the trunks start, so a person draws them. A manifold's spare ports are its own."""
    from typehaus.resolve.mep_ports import placed_ports

    ports: dict[tuple[str, str], list[Point3]] = {}
    for port in placed_ports(model):
        system = next((s for s, service in WATER.items() if service.value == port.service), None)
        if system is not None:
            ports.setdefault((port.equipment_tag, system), []).append(port.point)
    out = []
    for (tag, system), points in ports.items():
        ends = [(*p, z) for r in model.pipe_runs if r.system == system and r.z_m
                for p, z in ((r.path[0], r.z_m[0]), (r.path[-1], r.z_m[-1]))]
        if not any(math.dist(end, at) <= _UNNAMED_M for end in ends for at in points):
            out.append(Missing(tag, "supply", f"no run ends at its {system.replace('_', ' ')} "
                               f"connection: draw one there (PipeRun, {system.upper()})"))
    return out


def unducted(model: ResolvedModel, seeded: frozenset[str], *, named: bool = False
             ) -> tuple[list[Want], list[Missing]]:
    """Every register no duct reaches, onto the ducts joined to the one its ``duct_ref``
    names. Which air it carries is stated there or not at all: a house may hold two supplies.
    ``named``: a person chose the seeds, and a register on another drawn duct is not asked."""
    from typehaus.model.enums import DuctSystem
    from typehaus.resolve.mep_envelopes import systems_join
    from typehaus.resolve.terminal_joints import UNREACHED, terminal_joints

    joints = terminal_joints(model)
    ducts = {d.tag: d for d in model.ducts}
    placed = {o.tag: o for o in model.canvas_objects}
    networks = duct_networks(model, seeded)
    stacks = [n for n in networks if all(_plumb(ducts[t]) for t in n)]
    if len(stacks) < len(networks):  # a stack alone feeds nothing: it waits for a branch too
        networks = [n for n in networks if n not in stacks]
    else:
        stacks = []
    out, missing = _stack_wants(model, stacks, networks, named)
    for storey in model.plan.storeys:
        for el in model.plan.storey_elements(storey.tag):
            if el.element_kind != "Register" or el.kind is DuctSystem.TRANSFER:
                continue
            joint = joints.get(el.tag)
            if joint is not None and joint.kind != UNREACHED:
                continue
            system, ref = el.kind.value, el.duct_ref
            if ref in ducts and named and ref not in seeded:
                continue
            mine = next((n for n in networks if ref in n), None)
            fed = frozenset(t for t in mine or () if systems_join(
                ("duct", system), ("duct", ducts[t].system)))
            if not ref:
                why = _unstated(system, networks, ducts)
            elif ref not in ducts:
                why = (f"its duct_ref names {ref}, which is not drawn: draw {ref}, or change "
                       "duct_ref")
            elif any(ref in n for n in stacks):
                why = (f"its duct_ref names the stack {ref}, which does not reach it: move one "
                       "to the other")
            elif mine is None:
                why = f"its duct_ref names {ref}, which has no height at each point: give it them"
            elif not fed or not systems_join(("duct", system), ("duct", ducts[ref].system)):
                why = (f"its duct_ref names {ref}, which carries {_air(ducts[ref])} air, and it is "
                       f"a {system} register: change one")
            elif (obj := placed.get(el.tag)) is None or obj.body_z0_m is None:
                why = "it is not placed: it has no type, or no wall or ceiling to stand in"
            else:
                out.append(Want(el.tag, el.tag, "duct", system, str(storey.tag), fed,
                                (*obj.position, obj.body_z0_m), el.design_cfm or 0.0))
                continue
            missing.append(Missing(el.tag, "duct", why))
    return out, missing


def _air(duct: Any) -> str:
    return str(getattr(duct.system, "value", duct.system))


def _unstated(system: str, networks: list[frozenset[str]], ducts: dict[str, Any]) -> str:
    """What to do for a register that names no duct: only ducts of its very system are offered,
    never a return to an exhaust."""
    same = sorted(t for n in networks for t in n if _air(ducts[t]) == system)
    return ("it states no duct_ref, so which air system it is on is not known: " + (
        f"set it to the {system} duct it is on ({', '.join(same)})" if same else
        f"draw its trunk (DuctRun, system {system.upper()}) and name that in duct_ref"))


def _plumb(duct: Any) -> bool:
    return all(math.dist(p, duct.path[0]) < 1e-6 for p in duct.path)


def _stack_wants(model: ResolvedModel, stacks: list[frozenset[str]],
                 trunks: list[frozenset[str]], named: bool) -> tuple[list[Want], list[Missing]]:
    """A branch from each stack drawn in a wall to the trunk named beside it. A stack has no
    field for its trunk, so ``--grow`` naming the two is where its air system is stated."""
    ducts = {d.tag: d for d in model.ducts}
    out: list[Want] = []
    missing: list[Missing] = []
    for tag in sorted(min(n) for n in stacks):
        duct, system = ducts[tag], _air(ducts[tag])
        mine = [n for n in trunks if any(_air(ducts[t]) == system for t in n)]
        if not named or len(mine) != 1:
            trunk = next(iter(sorted(t for n in mine for t in n)), "") if len(mine) == 1 else ""
            which = f" ({', '.join(min(n) for n in mine)})" if len(mine) > 1 else ""
            missing.append(Missing(tag, "duct", "this stack joins no trunk, and nothing says "
                                   "which it is on: " + (
                                       f"--grow {tag} --grow {trunk or '<its trunk>'} joins the "
                                       f"two{which}" if mine else
                                       f"draw its {system} trunk")))
            continue
        ends = [(*duct.path[i], duct.z_m[i]) for i in (0, -1)]
        line = lines(model, mine[0])
        foot = min(ends, key=lambda e: min(math.dist(e, p) for pts in line for p in pts))
        out.append(Want(f"{tag}-BRANCH", tag, "duct", system, str(duct.storey), mine[0], foot))
    return out, missing


def duct_networks(model: ResolvedModel, seeded: frozenset[str]) -> list[frozenset[str]]:
    """The drawn ducts, grouped by which end on which."""
    from typehaus.resolve.mep_soffit import ducts_are_joined

    groups: list[set[str]] = []
    for tag in sorted(seeded):
        joined = [g for g in groups if any(ducts_are_joined(model, tag, t) for t in g)]
        groups = [g for g in groups if g not in joined]
        groups.append({tag}.union(*joined))
    return sorted((frozenset(g) for g in groups), key=min)


def wants(model: ResolvedModel, seeded: dict[str, frozenset[str]], trades: tuple[str, ...],
          *, named: bool = False) -> tuple[list[Want], list[Missing]]:
    """Every branch to lay in the order they are laid, and everything that has none."""
    out: list[Want] = []
    missing: list[Missing] = []
    for trade, read in (("drain", undrained), ("duct", partial(unducted, named=named)),
                        ("supply", unsupplied)):
        if trade in trades:
            found, lacking = read(model, seeded[trade])
            out += sorted(found, key=lambda w: _order(model, w))
            missing += lacking
    return out, missing


def _order(model: ResolvedModel, want: Want) -> tuple:
    """Lowest floor first; there the biggest air, then the shortest way to a drawn run."""
    level = next(s.elevation.meters for s in model.plan.storeys if s.tag == want.storey)
    return level, -want.size_m, round(nearest(model, want), 4), want.tag


def nearest(model: ResolvedModel, want: Want) -> float:
    """The plan distance to the nearest run it may tie into."""
    from typehaus.planmath import nearest_on_segment

    return min((nearest_on_segment(want.point[:2], a, b)[0]
                for run in (*model.pipe_runs, *model.ducts) if run.tag in want.seeds
                for a, b in zip(run.path, run.path[1:], strict=False)), default=math.inf)


def lines(model: ResolvedModel, tags: frozenset[str]) -> tuple[tuple[Point3, ...], ...]:
    """Each run's centreline, a height at every vertex: where a branch may tee on."""
    return tuple(tuple((p[0], p[1], z) for p, z in zip(run.path, run.z_m, strict=True))
                 for run in (*model.pipe_runs, *model.ducts) if run.tag in tags)


def register_face(model: ResolvedModel, want: Want) -> Any:
    """The face a duct lands on (``terminal_faces``): the side its neck states, else its back."""
    from typehaus.resolve.terminal_faces import inlet_face, terminal_face
    from typehaus.resolve.terminal_joints import entry_face

    obj = next(o for o in model.canvas_objects if o.tag == want.element)
    kind = next((t for t in model.plan.library.register_types if t.tag == obj.type_ref), None)
    toward = min((p for line in lines(model, want.seeds) for p in line),
                 key=lambda p: math.dist(p, want.point))
    neck = getattr(kind, "neck", None)
    if neck is not None and neck.inlet is not None:
        return inlet_face(model, want.element)
    placed = (entry_face(model, obj, neck, toward)
              if neck is not None and getattr(neck, "entry", None) not in (None, "back") else None)
    return placed or terminal_face(model, obj, kind, toward)


def loads(model: ResolvedModel, laid: list[Any]) -> dict[str, tuple[str, ...]]:
    """Water seeds whose ``serves`` has to grow: every fixture now fed through each. A drain's
    load rolls up by where its branches tie in, so a drain seed needs no edit."""
    from typehaus.planmath import nearest_on_segment
    from typehaus.resolve.mep_ports import placed_ports
    from typehaus.resolve.mep_tie_ins import supply_tie_in_records

    parent = {r.child: r.parent for r in supply_tie_in_records(model.pipe_runs,
                                                               placed_ports(model)) if r.parent}
    runs = {r.tag: r for r in model.pipe_runs if r.system in WATER and r.z_m}
    named = {tag: list(run.serves) for tag, run in runs.items()}
    for proposal in laid:
        tee = proposal.points[0]
        found = [(min(nearest_on_segment(tee, (*a, az), (*b, bz))[0] for a, b, az, bz in zip(
            run.path, run.path[1:], run.z_m, run.z_m[1:], strict=False)), tag)
            for tag, run in runs.items() if run.system == proposal.system]
        up = min(found, default=(0.0, None))[1]
        seen: set[str] = set()
        while up in named and up not in seen:
            seen.add(up)
            named[up] += [t for t in proposal.serves if t not in named[up]]
            up = parent.get(up)
    return {tag: tuple(tags) for tag, tags in named.items() if tags != list(runs[tag].serves)}
