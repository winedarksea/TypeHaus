"""§8 of `houses/catlin/notes/mep_drain_routing_basis.md`, reproduced numerically.

Two paths, one world, and a quarter of an inch. The cheap path is cheap because it rides a
bay; it is also 4 ft longer, and 4 ft of 1/4"/ft is exactly enough head to put it under the
truss web it has to pass through. Every number below is read off the note.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.quantities import M_PER_IN
from typehaus.routing.cost import RouteCost
from typehaus.routing.graph import Graph, Node
from typehaus.routing.gravity_search import (
    GravityProblem,
    GravityRefusal,
    sloped_route,
)
from typehaus.routing.search import shortest_route
from typehaus.routing.space import RoutingSpace

STEP = 24.0 * M_PER_IN

#: §8's four numbers, in inches.
CEILING_IN = 116.50
GRADE_IN_PER_FT = 0.25
REQUIRED_IN = 114.00
WINDOW_IN = (115.50, 116.50)


def _world() -> tuple[Graph, RoutingSpace]:
    """§8's two rows of four, with the upper row priced as a corridor at zero.

    Built by hand rather than derived, for §4's reason: this is a statement about the
    SEARCH, and handing it the lattice is what makes the arithmetic checkable.
    """
    coords = [(i * STEP, j * STEP) for j in range(2) for i in range(4)]
    nodes = [Node(index=k, x=x, y=y, z=0.0) for k, (x, y) in enumerate(coords)]
    # §8 prices every turn at 6", the level-to-level sweeps included.
    cost = RouteCost(bend_in=6.0, dwv_sweep_in=6.0, corridor_discount_per_ft=8.0)
    space = RoutingSpace(radius_m=0.0, clearance_m=0.0, cost=cost, hard=[], soft=[],
                         corridors=[], bbox=(0.0, 0.0, 3 * STEP, STEP),
                         storeys=("main",))
    graph = Graph(nodes=nodes)
    # The upper row (E-F-G-H) rides a bay: 24" of travel less 2 ft x 8"/ft of discount is
    # 8" an edge. B-C crosses a bedroom and pays 24" of room penalty on top of its travel.
    # Everything else is its own 24". The cheapest inch is therefore 1 - 8/12 = 1/3, which
    # is what `heuristic_floor()` returns and what keeps the A* heuristic admissible here —
    # priced any cheaper than the cost function admits and A* stops being optimal without
    # saying so, which is the failure this lattice would otherwise demonstrate by accident.
    bay = {(4, 5), (5, 6), (6, 7)}
    for a in nodes:
        for b in nodes:
            if b.index <= a.index:
                continue
            dx, dy = abs(b.x - a.x), abs(b.y - a.y)
            if abs(dx + dy - STEP) > 1e-9:
                continue
            axis = "x" if dx > dy else "y"
            weight = (8.0 if (a.index, b.index) in bay
                      else 48.0 if (a.index, b.index) == (1, 2) else 24.0)
            graph.edges.setdefault(a.index, {}).setdefault(axis, []).append(b.index)
            graph.edges.setdefault(b.index, {}).setdefault(axis, []).append(a.index)
            graph.weights[(a.index, b.index)] = weight
            graph.weights[(b.index, a.index)] = weight
            graph.terms[(a.index, b.index)] = {"travel_in": weight}
            graph.terms[(b.index, a.index)] = {"travel_in": weight}
    return graph, space


def _problem() -> GravityProblem:
    return GravityProblem(ceiling_m=CEILING_IN * M_PER_IN,
                          grade_in_per_ft=GRADE_IN_PER_FT, diameter_m=0.0,
                          required_m={3: REQUIRED_IN * M_PER_IN})


def _truss(a: int, b: int) -> list[tuple[float, float, float]]:
    """`FS-ORACLE` crosses the bay at the middle of edge F-G, and nowhere else."""
    if {a, b} == {5, 6}:
        return [(0.5, WINDOW_IN[0] * M_PER_IN, WINDOW_IN[1] * M_PER_IN)]
    return []


def test_the_plain_search_takes_the_cheap_lane_and_is_right_to() -> None:
    """L costs 84 against S's 96, and everything about that answer is correct as far as a
    search that does not know the elevation can see."""
    graph, space = _world()
    route = shortest_route(graph, space, 0, {3})
    assert route is not None
    assert route.nodes == [0, 4, 5, 6, 7, 3]
    assert route.cost == pytest.approx(84.0)
    assert route.bends == 2


def test_the_sloped_search_takes_the_dearer_lane_because_the_cheap_one_hits_a_truss(
) -> None:
    """§8's whole point. S is 12" of equivalent travel dearer and is the only one of the
    two that can be built."""
    graph, space = _world()
    route = sloped_route(graph, space, 0, {3}, _problem(), constraints=_truss)
    assert route is not None
    assert route.nodes == [0, 1, 2, 3]
    assert route.cost == pytest.approx(96.0)
    assert route.bends == 0


def test_the_long_lane_passes_a_head_budget_taken_at_the_GOAL() -> None:
    """Which is why the test has to be taken at the crossing. 10.00 ft x 0.25 = 2.50", so L
    arrives at exactly 114.00" — the tie, to the inch — and a post-check would pass it."""
    problem = _problem()
    at_goal = problem.invert_at(10.0) / M_PER_IN
    assert at_goal == pytest.approx(REQUIRED_IN)


def test_the_long_lane_is_a_quarter_inch_under_the_web_at_the_crossing() -> None:
    """5.00 ft developed at the middle of F-G, 1.25" of fall, 115.25" against the window's
    115.50" floor."""
    problem = _problem()
    at_truss = problem.invert_at(5.0) / M_PER_IN
    assert at_truss == pytest.approx(115.25)
    assert WINDOW_IN[0] - at_truss == pytest.approx(0.25)


def test_with_no_truss_in_the_way_the_cheap_lane_wins_again() -> None:
    """The constraint is doing the work, not the search preferring short routes."""
    graph, space = _world()
    route = sloped_route(graph, space, 0, {3}, _problem())
    assert route is not None
    assert route.nodes == [0, 4, 5, 6, 7, 3]


def test_a_tie_the_short_lane_cannot_reach_either_is_refused_with_the_number() -> None:
    """"No feasible route" is not actionable. Raise the tie to 115.50" and neither lane
    arrives: S is at 115.00", which is half an inch short, and the refusal says so."""
    graph, space = _world()
    problem = GravityProblem(ceiling_m=CEILING_IN * M_PER_IN,
                             grade_in_per_ft=GRADE_IN_PER_FT, diameter_m=0.0,
                             required_m={3: 115.50 * M_PER_IN})
    report = GravityRefusal()
    assert sloped_route(graph, space, 0, {3}, problem, constraints=_truss,
                        refusal=report) is None
    assert report.tightest is not None
    what, short = report.tightest
    assert "member window" in what or "tie" in what
    assert short == pytest.approx(0.25, abs=0.26)
    assert "no route falls" in report.sentence()


def test_a_rise_is_never_relaxed() -> None:
    """A drain falls. A lattice edge upward is not a lane, whatever it costs."""
    graph, space = _world()
    graph.nodes.append(Node(index=8, x=0.0, y=0.0, z=STEP))
    graph.edges.setdefault(0, {}).setdefault("z", []).append(8)
    graph.edges.setdefault(8, {}).setdefault("z", []).append(0)
    graph.weights[(0, 8)] = graph.weights[(8, 0)] = 0.0
    graph.terms[(0, 8)] = graph.terms[(8, 0)] = {"travel_in": 0.0}
    problem = GravityProblem(ceiling_m=CEILING_IN * M_PER_IN,
                             grade_in_per_ft=GRADE_IN_PER_FT, diameter_m=0.0,
                             required_m={8: 0.0})
    assert sloped_route(graph, space, 0, {8}, problem) is None


def _row_world(duct_in: tuple[float, float]):
    """§8a: A-B-C-D at 24" pitch, one inflated duct over x = 30"..42" of edge B-C."""
    from shapely.geometry import box

    from typehaus.routing.gravity_band import band_obstacles
    from typehaus.routing.obstacles import HardPrism

    nodes = [Node(index=k, x=k * STEP, y=0.0, z=0.0) for k in range(4)]
    graph = Graph(nodes=nodes)
    for a in range(3):
        graph.edges.setdefault(a, {}).setdefault("x", []).append(a + 1)
        graph.edges.setdefault(a + 1, {}).setdefault("x", []).append(a)
        for key in ((a, a + 1), (a + 1, a)):
            graph.weights[key] = 24.0
            graph.terms[key] = {"travel_in": 24.0}
    duct = HardPrism(tag="DU-ORACLE", kind="run",
                     footprint=box(30 * M_PER_IN, -6 * M_PER_IN, 42 * M_PER_IN, 6 * M_PER_IN),
                     z0_m=duct_in[0] * M_PER_IN, z1_m=duct_in[1] * M_PER_IN)
    space = RoutingSpace(radius_m=0.0, clearance_m=0.0, cost=RouteCost(bend_in=6.0),
                         hard=[], soft=[], corridors=[], bbox=(0.0, 0.0, 3 * STEP, 0.0),
                         storeys=("main",), banded=[duct])
    problem = GravityProblem(ceiling_m=CEILING_IN * M_PER_IN,
                             grade_in_per_ft=GRADE_IN_PER_FT, diameter_m=0.0,
                             required_m={3: REQUIRED_IN * M_PER_IN})
    return graph, space, problem, band_obstacles(space, graph)


@pytest.mark.parametrize(("duct_in", "start_in"), [
    ((114.50, 115.40), 116.275),  # row 1: the old plane search drew it through the duct
    ((114.50, 116.00), None),     # row 2: no start clears it and reaches the tie
    ((115.40, 116.20), 115.50),   # row 3: passes under at the arrival-anchored start
])
def test_a_banded_duct_is_passed_over_under_or_refused_as_section_8a_works_it(
        duct_in, start_in) -> None:
    graph, space, problem, obstacles = _row_world(duct_in)
    route = sloped_route(graph, space, 0, {3}, problem, obstacles=obstacles)
    if start_in is None:
        assert route is None
        return
    assert route is not None and route.nodes == [0, 1, 2, 3]
    # 2e-3": the duct is read 1/16" eroded (a run on its inflated edge is at clearance).
    assert route.start_m / M_PER_IN == pytest.approx(start_in, abs=2e-3)


def test_a_prism_spanning_tie_to_ceiling_refuses_before_any_label() -> None:
    """§13: a duct from below the tie to above the ceiling leaves the start no height that
    ties in, so nothing is expanded, the blocker is named and no budget is blamed."""
    graph, space, problem, obstacles = _row_world((113.00, 117.00))
    report = GravityRefusal()
    assert sloped_route(graph, space, 0, {3}, problem, obstacles=obstacles,
                        refusal=report) is None
    assert report.reached == 0
    assert "DU-ORACLE" in report.notes[0] and "Every lane and height" in report.notes[0]
    assert report.tightest is not None and report.tightest[0].startswith("DU-ORACLE ")


def test_a_height_a_hair_over_the_ceiling_does_not_hold_the_refusal_up() -> None:
    """A and B with no edge between them, C 48" (1.0") past the tie at B: C needs a hair more
    than the ceiling, which the naming once put back on its own list for ever."""
    graph, space = _world()
    graph.nodes[2] = replace(graph.nodes[2], x=3 * STEP)
    for key in list(graph.weights):
        if set(key) != {1, 2}:
            del graph.weights[key]
    problem = replace(_problem(), required_m={1: (CEILING_IN - 1.0 + 2.6 / 256) * M_PER_IN})
    report = GravityRefusal()
    assert sloped_route(graph, space, 0, {1}, problem, refusal=report) is None
    assert "no plan lane to any tie" in report.notes[0]


def test_a_run_that_could_only_lose_its_head_by_circling_is_refused() -> None:
    """Six 24" steps in a row and a loop off the middle. Over a duct on the first (100" up),
    under one on the fifth (97" down): four steps lose 2.0", the loop's four 2.0" more."""
    cells = [(i, 0) for i in range(7)] + [(2, 1), (3, 1)]
    graph, space = _world()
    graph = Graph(nodes=[Node(index=k, x=i * STEP, y=j * STEP, z=0.0)
                         for k, (i, j) in enumerate(cells)])
    for a, (i, j) in enumerate(cells):
        for b, (k, m) in enumerate(cells):
            if abs(i - k) + abs(j - m) == 1:
                graph.edges.setdefault(a, {}).setdefault("y" if i == k else "x", []).append(b)
                graph.weights[(a, b)] = 24.0
                graph.terms[(a, b)] = {"travel_in": 24.0}
    problem = replace(_problem(), ceiling_m=120 * M_PER_IN, required_m={6: 80 * M_PER_IN})

    def ducts(low_in: float):
        spans = {(0, 1): (-1e3, low_in * M_PER_IN), (4, 5): (97 * M_PER_IN, 1e3)}
        return lambda a, b: [(0.0, 1.0, *spans[k], "DU-X")
                             for k in [(min(a, b), max(a, b))] if k in spans]

    report = GravityRefusal()
    assert sloped_route(graph, space, 0, {6}, problem, obstacles=ducts(100),
                        refusal=report) is None
    assert "not a proof" in report.notes[-1]
    straight = sloped_route(graph, space, 0, {6}, problem, obstacles=ducts(98))
    assert straight is not None and straight.nodes == list(range(7))


@pytest.mark.parametrize(("tie_in", "short_in"), [(118.0, 3.0), (116.0, 1.0)])
def test_a_head_shortfall_says_head_and_not_that_there_is_no_lane(tie_in, short_in) -> None:
    """A to D is 6 ft, 1.5" of fall, under a 116.50" start: a tie at 118" is 3.0" short."""
    graph, space = _world()
    report = GravityRefusal()
    problem = replace(_problem(), required_m={3: tie_in * M_PER_IN})
    assert sloped_route(graph, space, 0, {3}, problem, refusal=report) is None
    assert report.tightest[0] == "the head to any tie"
    assert report.tightest[1] == pytest.approx(short_in, abs=0.01)
    assert "no plan lane" not in report.sentence()


def test_the_grid_allowance_covers_section_13s_three_legs() -> None:
    """§13: 5.1 + 3.3 + 2.0 ft at 1/4"/ft is 2.600" exact, 2.6875" on the grid."""
    from typehaus.routing.drive.route_fall import _on_grid
    from typehaus.routing.gravity import grid_allowance
    from typehaus.routing.search import Route

    ft = 0.3048
    points = [(0.0, 0.0, 0.0), (5.1 * ft, 0.0, 0.0), (5.1 * ft, 3.3 * ft, 0.0),
              (7.1 * ft, 3.3 * ft, 0.0)]
    snapped = _on_grid(points, 0.25)
    assert abs(snapped[0][2] / M_PER_IN - 2.6875) < 1e-9
    allowance = grid_allowance(Route(nodes=[0, 1, 2, 3], points=points, cost=0.0),
                                0.25, 0.0)
    assert abs(allowance / M_PER_IN - 0.0875) < 1e-3  # plan snap: 61.2" is 61.1875"


def test_the_head_bound_at_b_is_section_13s_number() -> None:
    """§13: at B, 2 ft developed and 4 ft of plan to D: 114.00 + 0.25 x 6 = 115.50"."""
    from typehaus.routing.gravity_heights import Heights

    graph, _space = _world()
    problem = _problem()
    heights = Heights(graph, problem, None, None)
    assert heights.open([3], [0])
    heights.spread()
    least = heights.tied[1][0][0] + problem.fall_over(2.0)
    assert least / M_PER_IN == pytest.approx(115.50, abs=5e-3)


def test_a_lane_with_no_room_for_its_corners_is_refused_with_a_proof() -> None:
    """§8 with B-C gone: lane L turns at E and again at H, 72" apart. An 80" nipple leaves
    no second turn, though its heights fall; one of 72" does."""
    graph, space = _world()
    for key in ((1, 2), (2, 1)):
        del graph.weights[key]
    problem = replace(_problem(), nipple_m=80.0 * M_PER_IN)
    report = GravityRefusal()
    assert sloped_route(graph, space, 0, {3}, problem, refusal=report) is None
    assert "Every lane and height" in report.notes[-1] and "corners" in report.notes[-1]
    route = sloped_route(graph, space, 0, {3}, replace(problem, nipple_m=3 * STEP))
    assert route is not None and route.nodes == [0, 4, 5, 6, 7, 3]


def test_the_drop_into_the_tie_meets_a_heater_line_as_section_13_says() -> None:
    """§13: a plumb drop from -4.0" to -16.0" crosses PR-B-CW-WH's -9.61..-3.99" band."""
    from typehaus.routing.gravity import drop_blocker

    def at_node(_a: int, _b: int) -> list[tuple[float, float, float, float, str]]:
        return [(0.0, 1.0, -9.61 * M_PER_IN, -3.99 * M_PER_IN, "PR-B-CW-WH")]

    assert drop_blocker(at_node, 0, -4.0 * M_PER_IN, -16.0 * M_PER_IN) == "PR-B-CW-WH"
    assert drop_blocker(at_node, 0, -10.0 * M_PER_IN, -16.0 * M_PER_IN) is None


def test_the_step_into_a_tie_crosses_its_collector_and_riding_it_does_not() -> None:
    """§13: inside a tie's own run, an edge heading for the tie is the wye; along it is not."""
    from shapely.geometry import LineString, Point

    from typehaus.routing.gravity_band import band_obstacles
    from typehaus.routing.obstacles import HardPrism

    xs = [0.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 12.0, 14.0, 16.0]  # inches; the foot at 5"
    graph = Graph(nodes=[Node(index=k, x=x * M_PER_IN, y=0.0, z=0.0)
                         for k, x in enumerate(xs)])
    tall = (-20 * M_PER_IN, 0.0)
    drop = HardPrism(tag="WC", kind="run", footprint=Point(5 * M_PER_IN, 0).buffer(
        2.5 * M_PER_IN), z0_m=tall[0], z1_m=tall[1])
    leg = HardPrism(tag="LEG", kind="run", footprint=LineString(
        [(10 * M_PER_IN, 0), (30 * M_PER_IN, 0)]).buffer(1 * M_PER_IN),
        z0_m=tall[0], z1_m=tall[1])
    space = RoutingSpace(radius_m=0.0, clearance_m=0.0, cost=RouteCost(bend_in=6.0),
                         hard=[], soft=[], corridors=[], bbox=(0.0, 0.0, 30 * M_PER_IN, 0.0),
                         storeys=("main",), banded=[drop, leg])
    obstacles = band_obstacles(space, graph, {4: frozenset({"WC"}), 9: frozenset({"LEG"})})

    def tags(a: int, b: int) -> set[str]:
        return {o[4] for o in obstacles(a, b)}

    assert "WC" not in tags(2, 3)       # 3" -> 4", heading for the foot: the wye
    assert "WC" in tags(3, 2)           # the same edge leaving it
    assert "WC" in tags(5, 6)           # 6" -> 8", past the foot: through the drop
    assert "LEG" in tags(7, 8)          # 12" -> 14", along the leg for 16": riding
    # The same disc as the START's own wall: stepping out of it is excused, back in is not.
    out_of = band_obstacles(space, graph, {4: frozenset({"WC"})}, start=4)
    assert "WC" not in {o[4] for o in out_of(5, 6)}
    assert "WC" in {o[4] for o in out_of(6, 5)}


def _truss_world(pocket_in: tuple[float, float], held: dict[str, str]):
    """framing_bore_limits.md §13: §8's row, one truss at x = 36", one pocket in it."""
    from types import SimpleNamespace

    from typehaus.resolve.open_web import OpenWebShape, WebOpening
    from typehaus.routing.gravity_band import band_obstacles
    from typehaus.routing.members import _Floor

    bottom = 114.0
    low, high = ((z - bottom) * M_PER_IN for z in pocket_in)
    span = 24.0 * M_PER_IN
    ring = ((0.0, low), (span, low), (span, high), (0.0, high))
    shape = OpenWebShape(stock_m=span, trim_lo_m=0.0, trim_hi_m=0.0, length_m=span,
                         chase_run_m=None, pitch_m=span, sticks=(), assumptions=(),
                         openings=(WebOpening("D1", "D", ring, 5.0 * M_PER_IN, None),),
                         window_z_m=(0.0, 3.0 * M_PER_IN))
    x, z0, z1 = 36.0 * M_PER_IN, bottom * M_PER_IN, 117.0 * M_PER_IN
    member = SimpleNamespace(web=shape, z0_m=z0, child_key="joist-0", p0=(x, -span / 2),
                             p1=(x, span / 2))
    floor = _Floor(tag="FS-ORACLE", across="x", kind="open_web", window=(z0, z1), stations=[x],
                   joists=[(x, -span / 2, span / 2, z0, z1)], parts=[member], pockets=[held])
    graph, space, problem, _none = _row_world((100.0, 100.5))
    space.members = SimpleNamespace(floors=[floor], radius_m=0.0)
    return graph, space, problem, band_obstacles(space, graph)


def test_a_free_pocket_narrows_the_start_and_a_taken_one_refuses_and_names_it() -> None:
    """§13's working: a pocket 115.50..116.50 at 0.75" of fall, inset 1/16", starts at
    116.3125, where the tie alone wanted 115.50."""
    graph, space, problem, obstacles = _truss_world((115.50, 116.50), {})
    route = sloped_route(graph, space, 0, {3}, problem, obstacles=obstacles)
    assert route is not None and route.nodes == [0, 1, 2, 3]
    assert route.start_m / M_PER_IN == pytest.approx(116.3125, abs=2e-3)

    graph, space, problem, obstacles = _truss_world((115.50, 116.50), {"D1": "PR-HOLDER"})
    report = GravityRefusal()
    assert sloped_route(graph, space, 0, {3}, problem, obstacles=obstacles,
                        refusal=report) is None
    assert 'FS-ORACLE joist-0 y=0.00": D1 held by PR-HOLDER' in report.notes[0]


def test_a_stack_offers_ties_down_its_leg_inside_the_tie_band() -> None:
    """`mep_tree_ripup_basis.md` §6: PR-M-S-SUITE-DRAIN's stack at (150, 216), z 115.5 / 107.875
    / 0 / -5, tied from a floor at 120 (band 96 .. 126). STUBATH's prism holds the head."""
    from typehaus.routing.drive.route_tree import _main_line, _stack_rungs, _tie_points
    from typehaus.routing.drive.route_tree_branches import Branches

    p = (150.0 * M_PER_IN, 216.0 * M_PER_IN)
    zs = [z * M_PER_IN for z in (115.5, 107.875, 0.0, -5.0)]
    band = (96.0 * M_PER_IN, 126.0 * M_PER_IN)
    ties = _tie_points([p] * 4, zs, band)
    assert [round(z / M_PER_IN, 3) for _p, z in ties] == [115.5, 107.875, 96.0]
    rungs = _stack_rungs(ties)
    assert {k: [round(z / M_PER_IN, 3) for z in v] for k, v in rungs.items()} == {
        (round(p[0], 6), round(p[1], 6)): [115.5, 107.875, 96.0]}
    assert _main_line(ties, rungs, 0)[1] == [115.5 * M_PER_IN]
    assert _main_line(ties, rungs, 2)[1] == [96.0 * M_PER_IN]
    assert 115.18 < 115.5 < 120.43  # STUBATH's span holds the head, not the rung below
    main = Branches.of_main("M", [(p[0], p[1], z) for _p, z in ties])
    assert main.drop_top(0, p) == pytest.approx(115.5 * M_PER_IN)
