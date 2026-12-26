"""A drain searched where it actually falls, not searched flat and lowered afterwards.

**What this replaces.** ``gravity.py`` gives a drain its elevations from a monotone
potential — ``invert = ceiling − slope × developed`` — and the CLI applied that *after* the
plan route was found. The search therefore knew nothing about the run's real height at any
point on the way: a lane could be chosen because it was cheap, and only the profile
afterwards would discover that the invert at its third bend was six inches inside a truss
chord. The refusal, when it came, named a head budget rather than the crossing that broke
it, and a route that would have fitted one bay over was never offered.

**The insight that makes it cheap.** The invert is a function of *developed length alone*,
so a search state that already carries "how far have I come" carries everything the
elevation needs. Put the developed length in the label and every constraint on the run's
height becomes testable at relaxation time, where it can actually steer the search.

**What the label carries is a BAND, not a height.** The run does not have to start at the
ceiling — ``gravity.profile_for`` deliberately builds the profile from the arrival *upward*,
because head spent early is head unavailable to whatever ties in downstream — so the real
question at a truss is not "does the ceiling-anchored profile fit" but "is there ANY legal
start elevation that fits here and everywhere else". Every constraint is linear in the start
elevation, so the set of legal starts is an interval, and a label carries it: a member window
``[w0, w1]`` at developed ``d`` says ``start ∈ [w0 + r + slope·d, w1 − r + slope·d]``, and a
tie at ``required`` says ``start ≥ required + slope·D``. Intersect as you go; empty is a
refusal, and the number to report is how far the intersection missed by.

Anchoring at the ceiling instead reports a route infeasible because a pipe that nobody would
build there does not fit — which is a true statement about the wrong run.

**Label-setting, with a Pareto frontier per state.** A label is
``(node, incoming axis, developed_ft, start band)`` with cost ``g``. At one ``(node, axis)``
a label dominates another when its cost is no greater, its developed length is no greater
**and** its band of legal starts is no narrower: cheaper is better, shorter is better and
more room is better, and none of the three implies the others on a weighted lattice — a
corridor discount buys length with money, and a detour round a truss buys head with length.
So a state keeps a frontier rather than a single best, which is what the extra dimensions
cost.

**Why dominance is valid.** Every constraint tested here is monotone in the invert once the
start ceiling is fixed: a longer route arrives lower, and lower is worse at a member window
and worse at a goal. So a label that is both cheaper and shorter can never be beaten later.

**The one non-monotone case.** A prism that spans only part of the run's band is NOT
monotone — the run may pass over it or under it. ``gravity_band`` turns each into a
forbidden interval of start elevations per edge, and a label whose band it splits becomes
two, an "under" and an "over" (§8a).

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
    if found is None and search.spent:
        report.notes.append(f"the search stopped after {problem.max_labels:,} labels "
                            "with no legal arrival: a budget, not a proof")
    if found is None:
        report.settle()
    return found


_WHOLE = "Every lane and height in this space was tried; no budget ran out"
#: Labels before the heights are spread over the whole space, corners and all.
_LOOK_ROUND = 3000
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

    def run(self, budget: int, corners: Corners | None) -> Route | None:
        graph, problem, heights, report = self.graph, self.problem, self.heights, self.report
        price, nipple, goals = self.turns.price, self.nipple, frozenset(self.ties)
        to_go = ToGo(graph, self.space, heights, self.turns, goals, self.seeds)
        trail = trail_of(graph, self.space)
        self.labels = labels = []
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
                if (o_cost <= cost + 1e-9 and o_low <= low + _SAME_M
                        and o_high >= high - _SAME_M and o_straight >= straight - 1e-9):
                    return
                if (cost <= o_cost + 1e-9 and low <= o_low + _SAME_M
                        and high >= o_high - _SAME_M and straight >= o_straight - 1e-9):
                    gone[lid] = 1
                    pruned = True
            if pruned:
                kept[:] = [entry for entry in kept if not gone[entry[4]]]
            lid = len(labels)
            kept.append((cost, low, high, straight, lid))
            labels.append(label)
            gone.append(0)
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
                if turn is None or (trail is not None and trail.crosses(lid, other)):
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
    if said is None:
        stopped = heights.shut(seeds)
        report.notes.append(f"no plan lane to any tie: {count}, the start is not among them"
                            + (f"; stopped by {', '.join(stopped[:6])}" if stopped else ""))
        return
    report.tightest = report.front = said
    report.notes.append(f'no height at the start falls to any tie: {said[0]}, short '
                        f'{said[1]:.3f}" where the two come closest ({count} from some '
                        f"height). {_WHOLE}")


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
