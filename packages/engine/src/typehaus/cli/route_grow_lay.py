"""``--grow``'s searches: one branch from each wanted point to the runs the person drew.

Each search sees the house with every branch laid so far in it, so a tie keeps its spacing,
a vent may join a vent and nothing crosses. Branches tie into drawn runs only: a branch hung
on a branch would fall with it when a campaign lifts one. docs/routing.md."""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any

from typehaus.cli.route_faults import Grader, drawn, vent_goes_nowhere, with_runs
from typehaus.cli.route_grow_ends import drain_ends, duct_ends, in_wall, supply_ends
from typehaus.routing.campaign import Outcome
from typehaus.routing.drive.route_miss import MissLog
from typehaus.routing.grow import Want

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.cli.route_options import RouteOptions
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.drive.endpoints import Endpoints


@dataclass
class Ground:
    """The house as drawn, and everything grown on it so far."""

    model: ResolvedModel
    opts: RouteOptions
    seeds: frozenset[str]
    #: Want tag -> its proposals (a drain, then its vent) and them resolved.
    made: dict[str, list] = field(default_factory=dict)
    solid: dict[str, list] = field(default_factory=dict)
    notices: dict[str, list[str]] = field(default_factory=dict)
    refusals: dict[str, list] = field(default_factory=dict)

    def __post_init__(self) -> None:
        # A drawn trunk's ``serves`` is a plan for it, not a pipe to each fixture on it.
        self.bare = replace(self.model, pipe_runs=[
            replace(r, serves=()) if r.tag in self.seeds else r for r in self.model.pipe_runs])
        self.grader = Grader.of(self.opts.directory)

    def standing(self, laid: set[str]) -> ResolvedModel:
        """The house with the ``laid`` wants' runs in it."""
        return with_runs(self.bare, [run for tag, held in self.solid.items() if tag in laid
                                     for run in held])

    def propose(self, want: Want, occupancy: list) -> Outcome:
        """``routing/campaign``'s ``propose``: the branch, or why there is none."""
        laid = {held for held, made in self.made.items()
                if any(p.tag == prism.tag for p in made for prism in occupancy)}
        work = self.standing(laid)
        try_ends = {"drain": drain_ends, "duct": duct_ends, "supply": supply_ends}
        first: tuple[str, list] | None = None
        spare: tuple[list, list, list[str]] | None = None
        log, unvented = MissLog(), ""
        for note, ends in try_ends[want.trade](work, want, log):
            if ends.fixture is None and spare is not None:
                break  # it lays without its vent already
            proposals, problems, notices, refusals = self._search(work, want, ends, laid)
            if not proposals:
                unvented = unvented or _no_vent(refusals)
                first = first or (problems[-1] if problems else "no route, no reason given",
                                  refusals)
                continue
            pipe = {k: v for k, v in ends.echo.items() if k == "material"}  # a vent's too
            # ``replaces`` naming no run: a branch grown stands in for nothing drawn.
            made = [replace(p, replaces=(want.tag,), echo={**pipe, **p.echo},
                            points=_corners(p.points) if p.system == "vent"
                            else _unjogged(p.points, ends) if p.kind == "duct" else p.points)
                    for p, _s in proposals]
            runs, solids = zip(*(drawn(self.model, p) for p in made), strict=True)
            runs = list(runs)
            # Which offered tie stood in something no longer matters: this one is asked now.
            said = [*notices, *(p for p in problems if " a terminal stands inside " not in p),
                    *([f"{want.tag}: {note}"] if note else []), *_gap(want, made[0])]
            faults = self.grader.faults(work, runs, sum(solids, []))
            vented = want.trade != "drain" or _vented(with_runs(work, runs), want)
            if len(runs) > 1 and (why := faults[0] if faults else (
                    "the vent it would join reaches no vent stack (VentRun)"
                    if vent_goes_nowhere(with_runs(work, runs), runs[1]) else
                    None if vented else "the only one found does not vent it")):
                # The arm may stand where only its vent does not, and no such vent is offered.
                made, runs, vented = made[:1], runs[:1], False
                faults = self.grader.faults(work, runs, solids[0])
                unvented = unvented or ("" if faults else f" ({why})")
            if faults:
                first = first or (f"does not stand: {faults[0]}", refusals)
                continue
            said += [f"{tag}: draw a FloorOpening in {deck} for it (penetration_for), it is too "
                     "wide to drill" for tag, deck in self.grader.wide_holes(
                         with_runs(replace(work, pipe_runs=[], ducts=[], conduits=[]), runs))]
            if vented:
                return self._keep(want, made, runs, said)
            if spare is None or made[0].cost < spare[0][0].cost:
                spare = made, runs, [
                    *said, f"{want.tag}: no vent reaches its trap arm{unvented}: draw one"]
        if spare is not None:
            return self._keep(want, *spare)
        reason, refusals = first or (log[0] if log else f"{want.tag}: nothing to tie into", [])
        self.refusals[want.tag] = refusals
        if in_wall(work, want):
            reason += (". Draw its stack in the wall (DuctRun, one point twice, two heights, "
                       "ending level with the trunk), name it in the register's duct_ref, "
                       "and run --grow <trunk> --grow <stack>")
        return Outcome(reason=reason.removeprefix(f"{want.tag}: "),
                       blockers=self._movable(refusals, laid))

    def _keep(self, want: Want, made: list, runs: list, said: list[str]) -> Outcome:
        self.made[want.tag], self.solid[want.tag] = made, runs
        self.notices[want.tag] = said
        self.refusals.pop(want.tag, None)
        return Outcome(proposal=made[0])

    def _search(self, work: ResolvedModel, want: Want, ends: Endpoints, laid: set[str]) -> tuple:
        from typehaus.cli.cmd_route import _propose
        from typehaus.routing.holes import laid_lines

        o, near = self.opts, [p for tag in sorted(laid) for p in self.made[tag]]
        return _propose(
            work, [want.tag], mode="fixture" if want.trade == "drain" else "run",
            slope=o.slope, margin_ft=o.margin_ft, band=o.band, avoid=o.avoid, via=[],
            explain=o.details, cost=o.cost, timing=o.timing, racks=near,
            laid=laid_lines(near), given={want.tag: ends},
            extra_prisms=_room_air(work, ends.radius_m, o.cost) if want.trade == "duct" else None)

    def _movable(self, refusals: list, laid: set[str]) -> tuple[str, ...]:
        """The laid wants in the way that a campaign may lift: none another's vent ends on."""
        owner = {p.tag: tag for tag in laid for p in self.made[tag]}
        blocked = {owner[b.tag] for r in refusals for b in r.blockers if b.tag in owner}
        vents = {p.tag: p for tag in laid for p in self.made[tag] if p.system == "vent"}
        held = {owner[a.tag] for a in vents.values() for b in vents.values()
                if a is not b and _ends_on(b.points[-1], a.points)}
        return tuple(sorted(blocked - held))


def _room_air(model: ResolvedModel, radius_m: float, cost: Any) -> list:
    """The open air of every finished room, closed to a grown duct: one goes in a wall, a
    floor or a soffit, or a person draws it."""
    from typehaus.routing.obstacles import HardPrism, soft_prisms

    return [HardPrism(tag=s.tag, kind="clear_zone", footprint=s.footprint.buffer(radius_m),
                      z0_m=s.z0_m, z1_m=s.z1_m) for s in soft_prisms(model)
            if s.kind == "room" and cost.room_penalty(s.occupancy) > 0]


def _corners(points: list) -> list:
    """The points where a line turns: a vent's search leaves a vertex at each lattice line."""
    from typehaus.planmath import nearest_on_segment

    out = [points[0]]
    for here, after in zip(points[1:], points[2:], strict=False):
        if nearest_on_segment(here, out[-1], after)[0] > 1e-6:
            out.append(here)
    return [*out, points[-1]]


#: A sideways step at a duct's fixed end shorter than this is the grid's, not a turn.
_JOG_M = 2.0 * 0.0254


def _unjogged(points: list, ends: Endpoints) -> list:
    """``points`` with a grid step at the fixed end taken out: the leg beside it slides over,
    where the leg's other end still meets the trunk."""
    line = list(points) if ends.tie_is_the_goal else list(reversed(points))
    if len(line) == 3 and 0.0 < math.dist(line[1], line[2]) < _JOG_M:
        start = tuple(a + c - b for a, b, c in zip(*line, strict=True))
        if any(_ends_on(start, trunk, 1e-4) for trunk in ends.root_paths or ()):
            line = [start, line[2]]
    return line if ends.tie_is_the_goal else list(reversed(line))


def _ends_on(point: tuple, line: list, within: float = 0.05) -> bool:
    from typehaus.planmath import nearest_on_segment

    return any(nearest_on_segment(point, a, b)[0] < within
               for a, b in zip(line, line[1:], strict=False))


def _gap(want: Want, made: Any) -> list[str]:
    """Said when the search could only start beside the point it was given."""
    off = min(math.dist(p[:2], want.point[:2]) for p in (made.points[0], made.points[-1]))
    return [] if want.trade == "duct" or off < 0.0254 else [
        f'{want.tag}: starts {off / 0.0254:.1f}" from its {want.system.replace("_", " ")} '
        "point, which the search could not stand on: draw that stub"]


def _no_vent(refusals: list) -> str:
    """`` (why)``: what a search that wanted a vent said of it."""
    said = (part.removeprefix("no route falls: ").split(" (the take-off")[0]
            for r in refusals for short in r.shortages for part in short.split("; "))
    why = next((part for part in said if "vent" in part), "")
    return f" ({why})" if why else ""


def _vented(after: ResolvedModel, want: Want) -> bool:
    """Whether the arm just laid meets a vent in time, on the check's own walk."""
    from typehaus.resolve.mep_sleeves import _expected_drain_point
    from typehaus.resolve.mep_trap_arm import arm_is_vented

    return arm_is_vented(after, want.element, _expected_drain_point(after, want.element))[0]
