"""A drain searched where it actually falls, not searched flat and lowered afterwards.

**What this replaces.** ``gravity.py`` gives a drain its elevations from a monotone
potential — ``invert = ceiling − slope × developed`` — and the CLI applied that *after* the
plan route was found. The search therefore knew nothing about the run's real height at any
point on the way: a lane could be chosen because it was cheap, and only the profile
afterwards would discover that the invert at its third bend was six inches inside a truss
chord. The refusal, when it came, named a head budget rather than the crossing that broke
it, and a route that would have fitted one bay over was never offered.

**Every rule reads the height where the run stands.** From a node at height ``h`` a step at
grade is legal for a fixed set of ``h``: member windows, banded prisms (§8a: passed over or
under, so a label may split in two) and the ties are all read there. So the heights that still
tie in are spread back from the ties once (``gravity_heights``, then ``gravity_corners`` with
each corner's room), and a label carries the interval of them it may stand at. The start is not
pinned to the ceiling: head spent early is head the next branch has not got.

**Dominance.** Labels at one ``(node, heading)`` are compared on cost, that interval and the
straight behind them. Developed length does not count: what it spent is in the height.
Intervals within 1/16" are one, which may set aside the only label to survive the 1/16" snap;
where an arrival misses by no more than that, the search runs once more to 1/256".

**No loops** (``gravity_lane``). A loop loses head, so a step that comes back on the run's own
line is refused. The line behind is not part of dominance, so a label set aside for a cheaper
one may have been the one free to go on. A route found with no step refused this way is the
cheapest there is; past one it is a legal route that may not be, and a search that ends on none
says it is no proof. The refusals ``gravity_heights`` and ``gravity_corners`` make stand: they
allow loops, and still find nothing.

**Rises never.** A vertical edge downward lowers the ceiling for the remainder of the route
(a drop is free fall and takes no grade). A vertical edge upward is not relaxed at all.

``houses/catlin/notes/mep_drain_routing_basis.md`` §8 is the hand-worked oracle.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import NamedTuple

from typehaus.quantities import M_PER_IN
from typehaus.routing.graph import Graph
from typehaus.routing.gravity import drop_blocker, grid_allowance
from typehaus.routing.gravity_band import Constraints, Obstacles
from typehaus.routing.gravity_corners import Corners, Heels
from typehaus.routing.gravity_grid import grid_start
from typehaus.routing.gravity_heights import Heights
from typehaus.routing.gravity_lane import Lane
from typehaus.routing.gravity_togo import NONE, ToGo, Turns, heading
from typehaus.routing.grid import GRID_M
from typehaus.routing.search import Route, price_route
from typehaus.routing.space import RoutingSpace
from typehaus.routing.waypoints import trail_of

#: A sixteenth of slop on every elevation comparison: the repo's authoring grid, not noise.
_TOL_M = GRID_M / 16.0


@dataclass(frozen=True)
class GravityProblem:
    """Everything the elevation of a falling run depends on.

    ``required_m`` is **per goal node** rather than one number: a branch may tie onto the
    main at one invert and onto a branch already accepted at another, and grading it against
    the wrong one reads a tie twelve feet away and calls a route feasible that is not.
    """

    ceiling_m: float
    grade_in_per_ft: float
    #: The run's real OUTSIDE (OD plus lagging), which is what a member window must hold.
    diameter_m: float
    required_m: dict[int, float]
    #: ``routing/fitting_room``: the least straight between two turns, and how far behind a
    #: corner the hub and its tool reach. Zero leaves the lattice to decide (§8's worlds).
    nipple_m: float = 0.0
    heel_m: float = 0.0
    #: UPC 1002.2, a fixture's arm (``routing/trap_vent.arm_seeds``): ``node -> (cost,
    #: developed ft, the arm's nodes)`` for each take-off the arm reaches, its cost
    #: carrying that take-off's ``h_vent``. The search starts from these and not ``start``;
    #: an empty dict is an arm with nowhere to close. None: no arm.
    seeds: dict[int, tuple[float, float, tuple[int, ...]]] | None = None
    #: Labels expanded before the search gives up: an unreachable goal walks every front.
    max_labels: int = 1_500_000

    def fall_over(self, developed_ft: float) -> float:
        """Metres of fall over this developed plan length, at this grade."""
        return developed_ft * self.grade_in_per_ft * M_PER_IN

    def invert_at(self, developed_ft: float, start_m: float | None = None) -> float:
        """Where the centreline sits this far along, from a given start elevation.

        Defaults to starting at the ceiling, which is the HIGHEST the run may be and is what
        §8's hand arithmetic quotes. The search itself carries a band and settles the start
        at the end; this is the reading a note or a refusal message uses.
        """
        return (self.ceiling_m if start_m is None else start_m) - self.fall_over(
            developed_ft)


class _Label(NamedTuple):
    """One way to a node: its cost, and the heights its centreline may stand at there."""

    node: int
    into: int  #: the heading it came in on (``gravity_togo.AXES``)
    cost: float
    developed_ft: float
    #: Every height in ``low..high`` HERE keeps every rule met so far and still ties in.
    low_m: float
    high_m: float
    #: The free fall taken by vertical legs, which spends no grade.
    drop_m: float
    #: Straight run since the last fitting; the start is a trap's outlet, not a turn.
    since_m: float
    #: The take-off this label's arm closed at (a seed), or -1.
    takeoff: int
    parent: int  #: label id, or -1


@dataclass
class GravityRefusal:
    """Why no route fell. Every field is a number a person can act on.

    "No feasible route" is not actionable. "It ran out of head 14 ft in, at the truss line
    on FS-S-WEST, by 0.44 inches" is — and it is also how a caller knows whether to move the
    fixture, lower the tie or take the other lane.
    """

    reached: int = 0
    #: The deepest a label got, in developed feet, before every continuation was refused.
    furthest_ft: float = 0.0
    #: ``(what, shortfall in inches)``: on a refusal, the tightest refusal met by the
    #: furthest-reaching label — the obstacle that stopped the best attempt, not a near miss
    #: somewhere else in the search (the tightest anywhere stands only when it met none).
    tightest: tuple[str, float] | None = None
    notes: list[str] = field(default_factory=list)
    #: False until a search had goals to run on: an unsearched refusal is its notes alone.
    searched: bool = False
    #: A fixture arm's candidate take-offs (``routing/drive/route_takeoff_table.TakeoffRow``).
    takeoffs: list = field(default_factory=list)
    front: tuple[str, float] | None = field(default=None, repr=False)  # at the furthest
    expanding_front: bool = field(default=False, repr=False)

    def settle(self) -> None:
        """A refusal names what stopped the furthest-reaching label, where it has one."""
        if self.front is not None:
            self.tightest = self.front

    def sentence(self) -> str:
        notes = "; ".join(self.notes)
        if not self.reached and notes:
            return f"no route falls: {notes}"  # refused before any label: the notes say why
        head = (f"no route falls: {self.reached:,} label(s) expanded, the furthest reaching "
                f"{self.furthest_ft:.2f} ft of developed run")
        if self.tightest is not None:
            what, short = self.tightest
            head += f'; the tightest refusal was {what}, short {short:.3f}"'
        return head + (". " + notes if notes else "")


def sloped_route(graph: Graph, space: RoutingSpace, start: int, goals: set[int],
                 problem: GravityProblem, *, constraints: Constraints | None = None,
                 refusal: GravityRefusal | None = None,
                 obstacles: Obstacles | None = None,
                 heels: dict[tuple[int, int], bool] | None = None) -> Route | None:
    """The cheapest route whose invert is legal at every point along it, or None.

    The head budget is the **goal test**, not a post-check: a label arriving at a goal below
    that goal's own required invert is not a route that later fails, it is not a route.
    """
    if start in goals and problem.ceiling_m >= problem.required_m[start] - _TOL_M:
        node = graph.nodes[start]
        return Route(nodes=[start], points=[(node.x, node.y, node.z)], cost=0.0)

    report = refusal if refusal is not None else GravityRefusal()
    if not goals:  # nothing to reach: the heuristic is a min over goals
        if "no goal left to route to" not in report.notes:
            report.notes.append("no goal left to route to")
        return None
    report.searched = True
    ties = sorted(goals & set(problem.required_m))
    seeds = {start: (0.0, 0.0, (start,))} if problem.seeds is None else problem.seeds
    if not seeds:
        report.notes.append("the fixture's arm reaches no take-off to fall from")
        return None
    heights = Heights(graph, problem, constraints, obstacles)
    if not heights.open(ties, seeds):
        _prove(report, heights, seeds)
        return None
    # A corner's heel reads hard prisms only: a caller searching one space many times at
    # one heel (a tree's size group) may share the memo.
    search = _Search(graph, space, problem, heights, Turns(space),
                     Heels(graph, space, problem.heel_m, {} if heels is None else heels),
                     ties, seeds, report)
    found = search.run(min(_LOOK_ROUND, problem.max_labels), None)
    if found is not None:
        return found
    if problem.max_labels > _LOOK_ROUND:
        # Not a straight way in. Know every height there is, corners' room and all: a start
        # with none is refused here, and past it no label the search keeps is a dead end.
        heights.spread()
        corners = Corners(graph, heights, search.turns, search.heels, search.nipple)
        if not corners.open(seeds):
            report.notes.append("some height falls to a tie, but on no lane with room for its "
                                "corners (each elbow's straight, and its hub and tool clear). "
                                + _WHOLE)
            report.settle()
            return None
        found = search.run(problem.max_labels, corners)
        if found is None and not search.spent and search.missed_m <= _SAME_M:
            found = search.run(min(_FINE_ROUND, problem.max_labels), corners, _TOL_M)
            search.spent = False
    if found is None and search.lane.met and not search.spent:
        report.notes.append(f"{search.lane.met:,} step(s) would have come back on the run's own "
                            "line, and a lane set aside for one of those was not tried again: "
                            "not a proof")
    if found is None and search.spent:
        report.notes.append(f"the search stopped after {problem.max_labels:,} labels "
                            "with no legal arrival: a budget, not a proof")
    if found is None:
        report.settle()
    return found


_WHOLE = "Every lane and height in this space was tried; no budget ran out"
#: Labels before the heights are spread over the whole space, corners and all.
_LOOK_ROUND = 3000
#: Labels for the closer look at heights the 1/16" reading set aside.
_FINE_ROUND = 30_000
#: Two labels' heights this close are one: the 1/16" grid the profile is snapped to
#: (``gravity_grid``). ``Corners`` holds what this gives away: a label is only dropped for
#: one that can itself still tie in.
_SAME_M = GRID_M


class _Search:
    """Label-setting over ``(node, heading in)``, cheapest whole route first."""

    def __init__(self, graph: Graph, space: RoutingSpace, problem: GravityProblem,
                 heights: Heights, turns: Turns, heels: Heels, ties: list[int], seeds: dict,
                 report: GravityRefusal) -> None:
        self.graph, self.space, self.problem = graph, space, problem
        self.heights, self.turns, self.heels = heights, turns, heels
        self.ties, self.seeds, self.report = ties, seeds, report
        self.nipple = problem.nipple_m - _TOL_M
        self.spent = False  #: the last run stopped on its budget
        self.lane = Lane(graph, problem.diameter_m)
        self.missed_m = float("inf")  #: least head an arrival missed by, the snap included

    def run(self, budget: int, corners: Corners | None, same: float = _SAME_M) -> Route | None:
        graph, problem, heights, report = self.graph, self.problem, self.heights, self.report
        price, nipple, goals = self.turns.price, self.nipple, frozenset(self.ties)
        to_go = ToGo(graph, self.space, heights, self.turns, goals, self.seeds)
        trail = trail_of(graph, self.space)
        self.labels = labels = []
        self.lane = lane = Lane(graph, problem.diameter_m)
        gone = bytearray()  # by label: dominated since it was pushed
        # Per state, its labels as ``(cost, low, high, straight behind, label id)``.
        frontier: dict[tuple, list[tuple[float, float, float, float, int]]] = {}
        ways: dict[int, list[tuple]] = {}
        open_heap: list[tuple[float, float, int, int, int]] = []

        def push(label: _Label) -> None:
            # Everything ahead of a label reads its height HERE, so what it holds here is all
            # that sets it apart: cheaper, no less height either way, no less straight behind.
            node, into, cost, _ft, low, high, _drop, since, _takeoff, parent = label
            before = parent if parent >= 0 else None
            key = (node, into) if trail is None else (node, into, trail.side(before, node))
            straight = min(since, nipple)
            kept = frontier.setdefault(key, [])
            pruned = False
            for o_cost, o_low, o_high, o_straight, lid in kept:
                if (o_cost <= cost + 1e-9 and o_low <= low + same
                        and o_high >= high - same and o_straight >= straight - 1e-9):
                    return
                if (cost <= o_cost + 1e-9 and low <= o_low + same
                        and high >= o_high - same and straight >= o_straight - 1e-9):
                    gone[lid] = 1
                    pruned = True
            if pruned:
                kept[:] = [entry for entry in kept if not gone[entry[4]]]
            lid = len(labels)
            kept.append((cost, low, high, straight, lid))
            labels.append(label)
            gone.append(0)
            if before is None:
                lane.start(self.seeds[node][2])
            else:
                lane.record(before, labels[before].node, into)
            if trail is not None:
                trail.record(lid, before, node)
            heapq.heappush(open_heap, (cost + to_go(node, into, 0.0)[0], -cost, node, into, lid))

        for node, (seed_cost, seed_ft, _arm) in sorted(self.seeds.items()):
            held = heights.held(node, float("-inf"),
                                problem.ceiling_m - problem.fall_over(seed_ft))
            if held is not None:
                push(_Label(node, NONE, seed_cost, seed_ft, *held, 0.0, float("inf"),
                            -1 if problem.seeds is None else node, -1))

        expanded = 0  # this run's labels; ``report`` may be shared by a tree's searches
        self.spent = False
        while open_heap:
            total, _deep, index, into, lid = heapq.heappop(open_heap)
            if gone[lid]:
                continue  # superseded by a label that dominated this one after it was pushed
            label = labels[lid]
            after = open_heap[0][0] if open_heap else float("inf")
            rest, _exact = to_go(index, into, max(after, total) - label.cost + 1e-6)
            if rest == float("inf"):
                continue
            if label.cost + rest > total + 1e-6 and label.cost + rest > after:
                heapq.heappush(open_heap, (label.cost + rest, -label.cost, index, into, lid))
                continue
            expanded += 1
            if expanded > budget:
                self.spent = True
                return None
            report.reached += 1
            developed = label.developed_ft
            if developed > report.furthest_ft + 1e-9:
                report.front = None  # a new furthest label: what stops it is the news
            report.expanding_front = developed >= report.furthest_ft - 1e-9
            report.furthest_ft = max(report.furthest_ft, developed)

            if index in goals:
                found = self._arrive(lid)
                if found is not None:
                    return found
                # Not a dead end: another goal on the same stack may still accept it.

            if index not in ways:
                ways[index] = _ways(graph, heights, index)
            for other, way, weight, leg_m, plan_ft, drop, bands in ways[index]:
                turn = price[into][way]
                if turn is None or (trail is not None and trail.crosses(lid, other)) \
                        or lane.meets(lid, index, other, way):
                    continue
                since = label.since_m + leg_m
                span = (label.low_m, label.high_m)
                if turn:
                    # Not ``_note``d: a lattice step a hair under the nipple is never why.
                    if label.since_m < nipple or (
                            label.parent >= 0 and not self.heels.clear(index, into, way)):
                        continue
                    since = leg_m
                    if corners is not None and into != NONE:
                        span = corners.turned(index, way, *span)
                        if span is None:
                            continue
                fall = problem.fall_over(plan_ft) + drop
                fits = False
                for band_low, band_high in bands:
                    low, high = max(span[0], band_low), min(span[1], band_high)
                    if high < low - _TOL_M or (high < low + _TOL_M and not (
                            band_low <= span[0] and span[1] <= band_high)):
                        continue
                    held = (heights.held(other, low - fall, high - fall)
                            if corners is None or since < nipple else
                            corners.going(other, way, low - fall, high - fall))
                    if held is None:
                        continue
                    fits = True
                    push(_Label(other, way, label.cost + weight + turn, developed + plan_ft,
                                *held, label.drop_m + drop, since, label.takeoff, lid))
                if not fits and report.expanding_front:
                    said = heights.short(index, other, *span)
                    if said is not None:
                        _note(report, said[1], said[0])
        return None

    def _arrive(self, lid: int) -> Route | None:
        """The route a label at a tie makes, where its snapped profile still fits its band."""
        label, problem, report = self.labels[lid], self.problem, self.report
        index, required = label.node, problem.required_m[label.node]
        spent = problem.fall_over(label.developed_ft) + label.drop_m
        if required > label.high_m + _TOL_M:
            _note(report, f"the tie at node {index}", (required - label.high_m) / M_PER_IN)
            return None
        found = _rebuild(self.graph, self.space, self.labels, lid, self.seeds)
        arrival = max(required, label.low_m)  # over an obstacle: its band's floor
        # The 1/16" snap rounds each leg's fall UP, from the start the proposal will hang it
        # from (``gravity_grid``, one rule with ``route_fall``). An arm or a drop keeps the
        # tie-floor allowance: their profile is not one line.
        snapped = (grid_start(found.polyline(), arrival + spent, problem.grade_in_per_ft)
                   if label.takeoff < 0 and label.drop_m <= 0.0 else
                   required + spent
                   + grid_allowance(found, problem.grade_in_per_ft, required)) - spent
        blocker = drop_blocker(self.heights.obstacles, index, arrival, required)
        if blocker is not None:
            _note(report, f"{blocker} across the drop into the tie", 0.0)
        elif snapped > label.high_m + _TOL_M:
            self.missed_m = min(self.missed_m, snapped - label.high_m)
            _note(report, f"the tie at node {index}", (snapped - label.high_m) / M_PER_IN)
        else:
            found.start_m = arrival + spent
            return found
        return None


def _ways(graph: Graph, heights: Heights, index: int) -> list[tuple]:
    """The steps out of a node that can still tie in, with what each one costs."""
    out = []
    node = graph.nodes[index]
    for other, axis in graph.neighbours(index):
        if not heights.live(index, other):
            continue
        target = graph.nodes[other]
        plan_m = abs(target.x - node.x) + abs(target.y - node.y)
        drop = max(node.z - target.z, 0.0) if axis == "z" else 0.0
        out.append((other, heading(node, target, axis), graph.weights.get((index, other)),
                    drop if axis == "z" else plan_m, plan_m / 0.3048, drop,
                    heights.step(index, other)[1]))
    return out


def _prove(report: GravityRefusal, heights: Heights, seeds: dict) -> None:
    """No height the start may take reaches a tie: say so, and what stands between."""
    said = heights.stopper(seeds)
    count = f"{len(heights.tied):,} of {len(heights.graph.nodes):,} lattice nodes reach one"
    stopped, lane = heights.shut(seeds) if said is None else ([], True)
    if not lane:
        report.notes.append(f"no plan lane to any tie: {count}, the start is not among them"
                            + (f"; stopped by {', '.join(stopped[:6])}" if stopped else ""))
        return
    why = "" if said is None else f' where the two come closest ({count} from some height)'
    if said is None and (head := heights.head_short()) > 0.0:
        said = ("the head to any tie", head)  # by plan distance: no lane is shorter
        why = " at the least"
    elif said is None:
        report.notes.append("no height at the start falls to any tie"
                            + (f"; stopped by {', '.join(stopped[:6])}" if stopped else "")
                            + f". {_WHOLE}")
        return
    report.tightest = report.front = said
    report.notes.append(f'no height at the start falls to any tie: {said[0]}, short '
                        f'{said[1]:.3f}"{why}. {_WHOLE}')


def _note(report: GravityRefusal, what: str, shortfall_in: float) -> None:
    if report.tightest is None or shortfall_in < report.tightest[1]:
        report.tightest = (what, shortfall_in)
    if report.expanding_front and (report.front is None or shortfall_in < report.front[1]):
        report.front = (what, shortfall_in)


def _rebuild(graph: Graph, space: RoutingSpace, labels: list[_Label], lid: int,
             seeds: dict[int, tuple[float, float, tuple[int, ...]]]) -> Route:
    takeoff = labels[lid].takeoff
    nodes = []
    while lid >= 0:
        nodes.append(labels[lid].node)
        lid = labels[lid].parent
    nodes.reverse()
    if takeoff >= 0:
        nodes = [*seeds[takeoff][2][:-1], *nodes]  # the arm, trap to take-off
    found = price_route(graph, space, nodes, "drain")
    found.takeoff = takeoff if takeoff >= 0 else None
    if takeoff >= 0:
        node = graph.nodes[takeoff]
        found.takeoff_xy = (node.x, node.y)
    return found
