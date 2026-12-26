"""One proposal pass per target: space, lattice, search, proposals; see docs/routing.md.

Bound into ``cmd_route`` (and its monkeypatch seams) by name; the campaign and scorecard
reach it through there too."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import partial
from typing import TYPE_CHECKING, Any

from typehaus.cli.route_support import _endpoints
from typehaus.routing.diagnostics import Refusal
from typehaus.routing.drive.lattice_nodes import (
    TIE_TOLERANCE_M,
    line_nodes,
    nearest_node,
    root_nodes,
)
from typehaus.routing.drive.model_reads import storey_datum
from typehaus.routing.drive.route_duct_search import search_for as _search_for
from typehaus.routing.drive.route_duct_search import z_radius_m
from typehaus.routing.drive.route_duct_ties import with_duct_ties
from typehaus.routing.drive.route_fixture_wet import wet_terminals
from typehaus.routing.drive.route_joined import open_joints
from typehaus.routing.drive.route_miss import Miss, MissLog
from typehaus.routing.drive.route_open_air import AIR, close_rooms, refusal_cause
from typehaus.routing.drive.route_pipe_ties import (
    left_behind,
    reachable_pins,
    with_pipe_ties,
    without_next,
)
from typehaus.routing.drive.route_ports import terminal_refusal
from typehaus.routing.drive.route_proposal import one_proposal as _one_proposal
from typehaus.routing.drive.route_roots import hold_upstream, reroot_supply
from typehaus.routing.grid import GRID_M
from typehaus.routing.risers import open_own_holes, stack_half_m

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel
    from typehaus.routing.cost import RouteCost
    from typehaus.routing.proposal import RouteProposal
    from typehaus.routing.waypoints import WayPoint

#: Letters an alternative is tagged with. Past 26 the caller has asked a different question
#: from "show me a few ways to do this", and `--alternatives` refuses rather than wrapping.
_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


@dataclass
class EndpointRefusal(Refusal):
    """A target whose terminals could not be derived: no lattice was built, so the search
    fields are empty and the record carries the cause, the element it names and the fix."""

    cause: str = ""
    element: str = ""
    fix: str = ""
    #: A fixture end standing in a door or duct: ``TerminalBlock.payload()`` (kinds, wall, shift).
    terminal: dict | None = None

    def render(self) -> str:
        return f"{self.target}: {self.cause}" + (f". {self.fix}" if self.fix else "")

    def payload(self) -> dict:
        return {**super().payload(), "cause": self.cause, "element": self.element,
                "fix": self.fix, **({"terminal": self.terminal} if self.terminal else {})}


def endpoint_refusal(model: Any, target: str, log: MissLog) -> EndpointRefusal:
    """The refusal for an ``_endpoints`` miss, from the structured miss the finder logged
    (the first one: later lines are context). A finder that logged none gets a generic one."""
    first = log.first or Miss(target, "its terminals are not derivable")
    service = next((str(r.system) for group in ("pipe_runs", "ducts", "conduits")
                    for r in getattr(model, group, ()) if r.tag == target and
                    hasattr(r, "system")), "")
    return EndpointRefusal(
        target=target, service=service, end="origin", reachable_nodes=0, total_nodes=0,
        attempts=("no search: the terminals are not derivable",),
        cause=first.cause, element=first.element or target, fix=first.fix)


def _way_refusal(target: str, ends: Any, graph: Any, lost: Any, attempts: tuple[str, ...]
                 ) -> EndpointRefusal:
    """The refusal for a ``--via`` that cannot be passed: which point, and what blocks it."""
    from typehaus.routing.drive.route_ways import order

    return EndpointRefusal(
        target=target, service=str(ends.system), end="origin", reachable_nodes=0,
        total_nodes=len(graph.nodes) if graph is not None else 0, attempts=attempts,
        blockers=list(lost.blockers), cause=f"--via: {lost.cause}", element=target,
        fix=order(ends),
        before_search=f"--via: {lost.cause}")  # what --summary prints as the reason


def _holes(model: ResolvedModel, ends: Any, target: str, lifted: frozenset[str],
           laid: list | None) -> list:
    """The campaign's laid runs, and for a drain the authored run it ties into: a touched
    run that stays still holds its D pockets and I-joist holes."""
    from typehaus.routing.holes import kept_lines

    if not ends.falls:
        return list(laid or ())
    replaced = {target, *lifted, *(r.tag for r in model.pipe_runs
                                   if ends.fixture and r.system == "drain"
                                   and target in r.serves)}
    return [*kept_lines(model, ends.touch | lifted, frozenset(replaced)), *(laid or ())]


def _propose(model: ResolvedModel, targets: list[str], *, mode: str,
             slope: float | None, margin_ft: float, band: tuple[float, float] | None,
             avoid: frozenset[Any], via: Sequence[WayPoint], explain: bool,
             cost: RouteCost, alternatives: int = 1, timing: list[str] | None = None,
             counterfactual: bool = False, extra_prisms: list | None = None,
             hold: int = 0, racks: list | None = None, lifted: frozenset[str] = frozenset(),
             root_lines: dict | None = None, laid: list | None = None,
             given: dict[str, Any] | None = None
             ) -> tuple[list[tuple[RouteProposal, str]], list[str], list[str], list]:
    """Return (proposal/storey pairs, problems, notices, structured refusals).

    ``extra_prisms`` are campaign occupancy grown by its clearance, to which this run's own
    radius is added; ``racks`` the laid proposals whose level legs offer rack lanes
    (``routing/rack.py``); ``lifted`` authored runs a campaign re-lays, never obstacles;
    ``root_lines`` a re-laid feeder's new line by tag, which a supply tees onto instead;
    ``laid`` (``holes.laid_lines``) the campaign's runs whose holes a crossing keeps clear of.
    ``given`` holds a target's ``Endpoints`` where the caller derived them; None lets a fixture
    tie in anywhere along its drain where that is cheaper (``route_tie_choice``).
    ``via`` are points every target's route passes, their elevations storey-relative.
    Every target refusal is reported; it never becomes an approximate route."""
    if given is None and mode in ("fixture", "unconnected"):
        from typehaus.cli.route_tie_choice import cheaper_tie

        def tied(target: str, at: dict[str, Any]):
            return _propose(
                model, [target], mode=mode, slope=slope, margin_ft=margin_ft, band=band,
                avoid=avoid, via=via, explain=explain, cost=cost, alternatives=alternatives,
                timing=timing, counterfactual=counterfactual, extra_prisms=extra_prisms,
                racks=racks, lifted=lifted, laid=laid, given=at)

        return cheaper_tie(tied, model, targets)
    from typehaus.routing import avoid as avoid_boxes
    from typehaus.routing.drive import route_drawn, route_ways
    from typehaus.routing.graph import build_graph
    from typehaus.routing.space import RoutingSpaceTooLarge, build_space
    from typehaus.routing.timing import Timer

    proposals: list[tuple[RouteProposal, str]] = []
    problems: list[str] = []
    notices: list[str] = []
    refusals: list[Refusal] = []

    for target in targets:
        why = MissLog()
        ends = (given or {}).get(target) or _endpoints(model, target, mode, why)
        if ends is not None and root_lines:
            ends = reroot_supply(model, ends, target, root_lines)
        if ends is not None and hold:
            ends = hold_upstream(model, ends, target, hold, why)
        if ends is None:
            # A miss that reports a cause is a refusal, not just a line.
            missed = endpoint_refusal(model, target, why)
            refusals.append(missed)
            problems.append(missed.render())
            problems.extend(why[1:])
            continue
        problems.extend(why)
        if ends.fixture is not None and mode == "fixture":
            from typehaus.routing.drive.route_fixture_vent import already_vented

            # Its authored arm already meets a vent: the drain is still proposed, alone.
            vented = already_vented(model, ends.fixture)
            if vented:
                notices.append(f"{target}: already vented ({vented}); no vent to search")
        if explain:
            notices.extend(ends.advice)
        if slope is not None and not ends.falls:
            notices.append(f"{target}: --slope is not used: this run holds no grade")
        datum = storey_datum(model, ends.storey)
        here = avoid_boxes.placed(avoid, 0.0 if ends.kind == "conduit" else datum)
        ends = replace(route_ways.place(ends, tuple(via), datum), avoid=here)
        # One run re-routed alone is held against the line it has: a campaign's are not.
        alone = mode == "run" and extra_prisms is None and not lifted
        if ends.kind == "duct":
            ends = with_duct_ties(model, ends, target, takeoffs=alone)
            if ends.via and ends.joined_by:
                notices.append(f"{target}: --via steers it, so where {', '.join(ends.joined_by)} "
                               "join it is not kept: move those with it")
        elif alone and cost.max_search_seconds is not None:
            notices.append(f"{target}: --max-seconds is not used: only a duct's search is timed")
        lost = route_ways.height_refusal(ends)
        if lost is not None:
            refusals.append(_way_refusal(target, ends, None, lost, ("no search",)))
            problems.append(refusals[-1].render())
            continue
        terminals = [ends.origin, ends.root]
        # Seed the lattice along the whole parent line where the tie may land anywhere on
        # it: a goal on a line the graph never built is worth nothing, which is the failure
        # mode `routing/corridors` exists to avoid and the same one applies here.
        # **Per-vertex z where the line carries one.** A vent chase is vertical so one
        # elevation describes its whole goal line; a supply trunk rises at both ends, and
        # seeding it at a single z builds the lattice at a height the trunk is nowhere near
        # for most of its length.
        terminals.extend((v[0], v[1], v[2] if len(v) > 2 else ends.root[2])
                         for path in ends.root_paths for v in path)
        terminals.extend(wet_terminals(model, ends))
        reach = [*terminals, *((w.x, w.y, ends.root[2] if w.z is None else w.z)
                               for w in ends.via)]
        drawn_line = route_drawn.drawn_line(model, ends, target) if alone else []
        if alone and ends.kind == "pipe":
            ends = with_pipe_ties(model, ends, target, drawn_line)
        reach.extend(_outside(drawn_line, reach, margin_ft))
        clock = Timer(target, enabled=timing is not None)
        space_band = band
        if band is None and ends.kind == "pipe" and ends.system == "vent":
            # A vent stays on the storeys its terminals span; `--level` still wins.
            from typehaus.routing.terminal_band import terminal_band

            space_band = terminal_band({s.elevation.meters for s in model.plan.storeys},
                                       [t[2] for t in reach if len(t) > 2])
        try:
            try:
                with clock.stage("build-space"):
                    space = build_space(model, radius_m=ends.radius_m, terminals=reach,
                                        margin_ft=margin_ft, avoid=here,
                                        touch=ends.touch | lifted, z_band=space_band,
                                        cost=cost.for_run(ends.kind, ends.system),
                                        cavity_radius_m=ends.cavity_radius_m or None,
                                        panel_space=ends.kind != "conduit",
                                        z_radius_m=z_radius_m(ends),
                                        laid=_holes(model, ends, target, lifted, laid))
                    space.bend_radius_m = ends.bend_radius_m
                    if mode == "run":
                        open_joints(model, space, ends, target)
                        open_own_holes(model, space, target, ends.radius_m)
                        # An end's pardon is one step, not its whole column through others.
                        space.runs_solid = True
                    if ends.kind == "duct":
                        close_rooms(model, space)
                        space.members.stack_m = stack_half_m(ends)
                    if ends.kind == "pipe" and not ends.falls and space.members is not None:
                        from typehaus.resolve.riser_cover import riser_cover

                        # A pipe riser stands in cover or a soffit, never a room's open air.
                        space.members.riser_cover = riser_cover(
                            model, space.bbox, [ends.origin, ends.root], serves=ends.serves)
                    if racks and ends.kind == "pipe":
                        from typehaus.routing.rack import rack_lanes

                        space.corridors.extend(rack_lanes(
                            racks, system=str(ends.system), radius_m=ends.radius_m,
                            spacing_m=space.cost.rack_spacing_in * 0.0254))
                        space._corridor_index = None
                    if extra_prisms:
                        # Grown by the clearance the campaign chose; what is left is this
                        # run's own reach, because the search tests a centreline. A sixteenth
                        # less: a rack lane lies on that edge, and an edge is blocked.
                        space.hard.extend(p.grown(space.radius_m - GRID_M, space.z_r - GRID_M)
                                          for p in extra_prisms)
                        space._hard_index = None
                    if ends.falls:
                        from typehaus.routing.gravity_band import prepare_falling

                        prepare_falling(space, (min(ends.lowest_tie, ends.origin[2]),
                                             max(ends.root[2], ends.origin[2])), model)
            except RoutingSpaceTooLarge as exc:
                problems.append(f"{target}: {exc}")
                continue
            unreachable = terminal_refusal(space, ends, band)
            if unreachable is not None:
                problems.append(f"{target}: {unreachable}")
                continue

            # **A falling run searches in PLAN, in the plane it has to ARRIVE at.** Its z is a
            # derived monotone potential, so a 3-D search would optimise an elevation the
            # profile is about to overwrite — and would happily dive through the floor into a
            # cheap mechanical room and climb back, which flattens into a plan detour nobody
            # asked for. A pressurised run, a duct and a raceway keep the full lattice: their
            # elevation IS a choice, and it is the search's to make.
            levels = [ends.root[2]] if ends.falls else None
            try:
                # The lattice cap raises from `build_graph`, not only from `build_space` —
                # the line caps do not bound the node count, so this is the guard that
                # actually holds on a duct, whose search is genuinely three-dimensional.
                with clock.stage("build-graph"):
                    pins, seeds = route_drawn.seeds(ends, drawn_line, terminals)
                    ends = replace(ends, pins=pins)
                    ways = (*ends.via, *pins)
                    try:
                        graph = build_graph(space, terminals, levels, via=(*ways, *seeds))
                    except RoutingSpaceTooLarge:
                        if not seeds:
                            raise
                        notices.append(f"{target}: the drawn route's own lines would make the "
                                       "search too large, so it is searched without them")
                        graph = build_graph(space, terminals, levels, via=ways)
            except RoutingSpaceTooLarge as exc:
                problems.append(f"{target}: {exc}")
                continue
            clock.lattice(graph)
            from typehaus.routing.drive.route_ports import forbid_port_reversal

            forbid_port_reversal(graph, ends)  # no doubling back over a port's stub
            start = nearest_node(graph, ends.origin)
            # **A vent ties in ANYWHERE along its parent, a drain at its invert.** A branch
            # vent joining a common vent is ordinary IRC P3104 work, and with the root
            # modelled as one vertex the search structurally could not propose the merge —
            # on catlin PR-S-BATH1-VENT runs 18.5 ft to the chase while its origin sits 0.9
            # INCHES from PR-S-SUITEBATH-VENT's north leg. `--tree` already does this for
            # drains (`lattice_nodes.line_nodes`); vents never reached that code.
            goals = set()
            for path in ends.root_paths:
                # The z gate applies exactly where the search is 3-D and the goal line has
                # an elevation of its own — the supply case. A vent's line carries plain
                # 2-tuples and `line_nodes` leaves it plan-only, as it always was.
                goals |= (line_nodes(graph, path, TIE_TOLERANCE_M) if ends.falls else
                          line_nodes(graph, path, z_tolerance=0.05))
            if not goals:
                goals = root_nodes(graph, ends.root, with_z=not ends.falls,
                                   exact=ends.tie_is_the_goal)
            if start is None or not goals:
                problems.append(
                    f"{target}: no lattice node at "
                    f"{'the origin' if start is None else 'the root'} — every candidate line "
                    "there is inside a hard obstacle, which is a statement about the model "
                    "rather than about the search")
                continue
            rooms = {p.tag for p in space.hard if p.kind == AIR}  # an end may open into one
            inside = [tag for tag in graph.blocked_terminals if tag not in rooms]
            if inside:
                problems.append(
                    f"{target}: a terminal stands inside {', '.join(inside)} "
                    "— routed anyway, because a route must reach where it is told, but the "
                    "tie itself is a detail somebody has to draw")
            notices.extend(f"{target}: {box.tag} lies outside the space searched, so it "
                           "changes nothing" for box in avoid_boxes.boxes(here)
                           if not box.meets(space.bbox))
            ends = reachable_pins(graph, ends, target, notices)
            lost = route_ways.blocked_way(space, graph, ends, goals)
            search, report = _search_for(model, graph, ends, slope)
            with clock.stage("search"):
                found_all = [] if lost is not None else _routes(
                    search, graph, space, start, goals, alternatives, ends)
                while not found_all and lost is None and ends.kind == "pipe" and ends.pins:
                    ends = without_next(ends, search)  # laid all the same, and says so
                    search, report = _search_for(model, graph, ends, slope)
                    found_all = _routes(search, graph, space, start, goals, alternatives, ends)
            if found_all and not ends.falls:
                from typehaus.routing.drive.route_duct_search import fitting_problem
                from typehaus.routing.tidy import tidy_all

                with clock.stage("tidy"):
                    kept = [(w.x, w.y, w.z) for w in ends.via or ends.pins]
                    found_all = tidy_all(
                        graph, space, found_all, keep=kept,
                        duct=fitting_problem(model, ends) if ends.kind == "duct" else None)
            with clock.stage("search"):
                drawn = None if lost is not None else route_drawn.drawn_route(
                    graph, space, ends, start, goals, drawn_line,
                    partial(_search_for, model, graph, slope=slope))
                found_all = route_drawn.with_drawn(found_all, drawn, alternatives,
                                                   whole_price=not ends.falls)
            for found in found_all:
                clock.route(found)
            if not found_all:
                from typehaus.cli.route_diagnose import refuse

                if ends.via:
                    tried = "no search" if lost is not None else "one search"
                    lost = lost or route_ways.lost_way(space, graph, ends, start, goals,
                                                       search, report)
                    refused = _way_refusal(target, ends, graph, lost, (tried,))
                else:
                    refused = refuse(space, graph, start, goals, target=target, ends=ends,
                                     report=report, alternatives=alternatives,
                                     margin_ft=margin_ft, band=band)
                    if ends.kind == "duct":
                        refused = _in_the_open(refused, refusal_cause(
                            space, drawn_line, partial(
                                _search_again, model, ends, slope, terminals, ways)))
                        if ends.pins and lost is None:
                            notices.append(f"{target}: the search had to pass where "
                                           f"{', '.join(ends.joined_by)} join it")
                refusals.append(refused)
                problems.append(refused.render())
                if counterfactual and refused.movable():
                    from typehaus.cli.route_diagnose import counterfactual_lines
                    notices.extend(counterfactual_lines(
                        model, ends, refused, margin_ft=margin_ft, band=band,
                        avoid=here, cost=cost, slope=slope,
                        search_for=_search_for))
                continue
            if alternatives > 1 and len(found_all) < alternatives:
                notices.append(f"{target}: {len(found_all)} distinct route(s) found of "
                               f"{alternatives} asked for — the rest were the same lane at a "
                               "higher price, which is not an alternative")

            ranked = []
            for index, found in enumerate(found_all):
                suffix = f"-{_LETTERS[index]}" if min(len(found_all), alternatives) > 1 else ""
                # The drawn lane beside another is a rival; what keeps it out is no problem.
                made = _one_proposal(model, ends, found, target, suffix, slope, explain,
                                     [] if found is drawn and len(found_all) > 1 else problems,
                                     space=space)
                if made is None:
                    continue
                if made.system == "drain":
                    made = _with_cleanouts(model, space, made)
                made = replace(made, after=made.after + left_behind(
                    model, ends, target, made.points))
                pair = [made]
                if found.vent is not None:
                    from typehaus.routing.drive.route_fixture_vent import vent_proposal

                    vent = vent_proposal(found, made, ends, target, suffix)
                    pair += [vent] if vent is not None else []
                ranked.append((pair, route_drawn.same_line(found, drawn)))
            # Ranked on the whole price — cleanout access panels included — not the search's.
            ranked.sort(key=lambda p: p[0][0].cost - route_drawn.SAME_IN * p[1])
            if drawn_line and ranked:
                price = next((p[0].cost for p, own in ranked if own),
                             None if drawn is None else drawn.cost)
                reason = route_drawn.off_limits(space, drawn_line) if drawn is None else ""
                for pair, own in ranked:
                    pair[0].notes.extend(filter(None, [
                        route_drawn.note(pair[0].cost, price, own, reason)]))
            for pair, _own in ranked[:alternatives]:
                proposals.extend((made, ends.storey) for made in pair)
        finally:
            # Measurements survive a refusal. A target that could not be routed is
            # exactly the one whose build-space and lattice counts say why.
            if timing is not None:
                timing.extend(clock.lines())
    return proposals, problems, notices, refusals


def _routes(search: Any, graph: Any, space: Any, start: int, goals: set[int],
            alternatives: int, ends: Any) -> list:
    if alternatives > 1:
        from typehaus.routing.alternatives import alternative_routes

        return alternative_routes(search, graph, space, start, goals, alternatives,
                                  service="drain" if ends.falls else "")
    one = search(graph, space, start, goals)
    return [] if one is None else [one]


def _in_the_open(refused: Refusal, cause: str) -> Refusal:
    """The refusal of a duct whose only lane is through a room, or ``refused`` as it is."""
    if not cause:
        return refused
    return EndpointRefusal(
        target=refused.target, service=refused.service, end=refused.end,
        reachable_nodes=refused.reachable_nodes, total_nodes=refused.total_nodes,
        blockers=refused.blockers, attempts=refused.attempts, cause=cause,
        element=refused.target, before_search=cause)  # what --summary prints as the reason


def _search_again(model: Any, ends: Any, slope: float | None, terminals: list,
                  ways: tuple, space: Any) -> Any:
    """A duct's search from the start on another ``space``, or None."""
    from typehaus.routing.drive.route_ports import forbid_port_reversal
    from typehaus.routing.graph import build_graph
    from typehaus.routing.space import RoutingSpaceTooLarge

    try:
        graph = build_graph(space, terminals, None, via=ways)
    except RoutingSpaceTooLarge:
        return None
    forbid_port_reversal(graph, ends)
    start, goals = nearest_node(graph, ends.origin), root_nodes(graph, ends.root, with_z=True)
    if start is None or not goals:
        return None
    return _search_for(model, graph, ends, slope)[0](graph, space, start, goals)


def _outside(line: Sequence[tuple], reach: Sequence[tuple], margin_ft: float) -> list[tuple]:
    """The drawn vertices the space round ``reach`` would leave out."""
    room = margin_ft * 0.3048
    spans = [(min(p[k] for p in reach) - room, max(p[k] for p in reach) + room)
             for k in (0, 1)]
    return [v for v in line if not all(lo <= v[k] <= hi
                                       for k, (lo, hi) in enumerate(spans))]


def _with_cleanouts(model, space, made):
    """Phase 5: the drain's UPC 707.4 cleanouts, their access panels priced into its cost."""
    from typehaus.routing.drive.route_cleanouts import place_cleanouts

    cleanouts, cost, notes = place_cleanouts(model, space, made)
    terms = dict(made.terms)
    if cost and terms:
        terms["cleanouts_in"] = cost
    return replace(made, cleanouts=cleanouts, cost=made.cost + cost, terms=terms,
                   notes=[*made.notes, *notes])
