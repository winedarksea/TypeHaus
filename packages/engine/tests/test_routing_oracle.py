"""`houses/catlin/notes/mep_drain_routing_basis.md`, reproduced numerically.

CLAUDE.md's rule is that a calc which only agrees with itself is not verified. These tests
are the other half of that: every number here is read off the note, and the note's numbers
were hand-worked before this code existed.

§1 the four terminals and the gaps that said nobody had drawn the branches;
§2 the head budget the gravity profile has to reproduce, term by term;
§3 the bay, hand-derived from the authored `JoistSpec`;
§4 one escape graph — a 3x3 lattice, one removed node, and the eight-row A* expansion;
§5 the RSPH ordering, and the fact that route length is not a proxy for head slack.
"""

from __future__ import annotations

import math

import pytest

from typehaus.quantities import M_PER_IN
from typehaus.routing.cost import RouteCost
from typehaus.routing.graph import Graph, Node
from typehaus.routing.search import shortest_route
from typehaus.routing.space import RoutingSpace


def _in(metres: float) -> float:
    return metres / M_PER_IN


# --- §1 the terminals ------------------------------------------------------------------

#: The note's own table, in inches. The gaps below are computed from these and nothing else.
_TERMINALS = {
    "FX-S-SUITEBATH-WC": (134.81, 250.625),
    "FX-S-SUITEBATH-LAV": (165.5, 268.0),
    "FX-S-SUITEBATH-TUBSH": (197.615, 261.125),
}
_ROOT = (156.0, 202.8)


def test_the_derived_drain_points_are_what_the_note_says(catlin_model_ro) -> None:
    """§1's table, against the engine's own derivation.

    If this fails the note is stale, not the code — every downstream number in §1 and §5
    is computed from these three points.
    """
    from typehaus.resolve.mep import _expected_drain_point

    # Since 2026-11-28 (option R): the lav's stub on W-S-C2C, the right-drain tub's w-and-o.
    current_terminals = {**_TERMINALS, "FX-S-SUITEBATH-LAV": (212.75, 219.0),
                         "FX-S-SUITEBATH-WC": (134.81, 252.406),  # the 12" rough-in flange
                         "FX-S-SUITEBATH-TUBSH": (204.365, 250.0)}  # 8 1/4" off the end
    for tag, expected in current_terminals.items():
        point = _expected_drain_point(catlin_model_ro, tag)
        assert point is not None, tag
        assert (_in(point[0]), _in(point[1])) == pytest.approx(expected, abs=0.01), tag


def test_the_gaps_reproduce_what_fixture_drain_reach_measured() -> None:
    """§1's arithmetic: straight-line plan distance from each drain point to the stack head.

    52.31" / 65.89" / 71.65", which `mep.fixture_drain_reach` reported as 52.3 / 65.9 /
    71.6 before the branches were authored. This is the check's 12" threshold being
    derived rather than asserted."""
    gaps = {tag: math.dist(point, _ROOT) for tag, point in _TERMINALS.items()}
    assert gaps["FX-S-SUITEBATH-WC"] == pytest.approx(52.31, abs=0.01)
    assert gaps["FX-S-SUITEBATH-LAV"] == pytest.approx(65.89, abs=0.01)
    assert gaps["FX-S-SUITEBATH-TUBSH"] == pytest.approx(71.65, abs=0.01)


# --- §2 the head budget ----------------------------------------------------------------

def test_the_collector_profile_is_the_note_s_arithmetic(catlin_model_ro) -> None:
    """§2's table: six legs, their lengths, their falls and their slopes.

    An invert is `start - slope x developed plan length` and nothing else, which is what
    `GravityProfile.invert_at` has to reproduce. Read off the authored run so the note and
    the house cannot drift apart."""
    run = next(r for r in catlin_model_ro.pipe_runs
               if r.tag == "PR-M-S-SUITE-WC-DRAIN")
    z = [_in(v) for v in run.z_m]
    path = [(_in(p[0]), _in(p[1])) for p in run.path]

    assert z[0] == pytest.approx(120.75, abs=0.001)   # the finished floor
    assert z[1] == pytest.approx(115.4, abs=0.001)    # the drop bottom, D10's height
    assert z[-1] == pytest.approx(111.0, abs=0.001)   # on the stack barrel

    legs = [math.dist(path[i], path[i + 1]) for i in range(1, 6)]
    # north (the loop under W-S-SN3, off the flange's own x), east, south, south, east
    assert legs == pytest.approx([13.844, 9.19, 20.25, 30.0, 6.0], abs=0.001)
    slopes = [(z[i] - z[i + 1]) / (leg / 12.0) for i, leg in zip(range(1, 6), legs, strict=True)]
    assert slopes == pytest.approx([0.260, 0.326, 0.267, 0.720, 3.2], abs=0.001)

    developed_ft = sum(legs) / 12.0
    assert developed_ft == pytest.approx(6.607, abs=0.001)
    assert 0.25 * developed_ft == pytest.approx(1.652, abs=0.001)


def test_the_two_arms_arrive_above_the_collector_they_tie_into(catlin_model_ro) -> None:
    """§2's closing paragraph. The parent's centreline is interpolated at each tie station
    and each arm arrives above it — a side entry into the upper half, inside
    `_TIE_IN_INVERT_TOL_M` so `drain_tie_ins` still links the load. Both tie onto the
    collector's x=12'-0" leg: the tub at y=19'-0", the lav's branch at y=19'-3 3/4"
    (2026-11-28), inside the 3" collector's 1 1/2" upper half."""
    runs = {r.tag: r for r in catlin_model_ro.pipe_runs}
    for tag, parent_at, expected, upper in (
            ("PR-M-S-SUITE-TUB-DRAIN", 114.4 - 1.8 * (18 / 30), 113.32, 1.0),
            ("PR-M-S-SUITE-LAV-BRANCH", 112.6 + 1.8 * (3.75 / 30), 112.825, 1.5)):
        assert parent_at == pytest.approx(expected, abs=0.001)
        arrival = _in(runs[tag].z_m[-1])
        assert arrival > parent_at
        assert arrival - parent_at < upper, tag


# --- §3 the bay ------------------------------------------------------------------------

def test_the_bay_and_its_crossing_window_are_hand_derivable(catlin_model_ro) -> None:
    """§3, from the authored `JoistSpec`: lines at y = 16n, bay centres at 8 + 16n, a
    12.5" clear bay between 3.5" chords, and an 8 7/8" chord-to-chord crossing window
    from 109.625" to 118.5". The y = 0 edge is a 1 1/4" rim centred at 1.125"; its bay
    runs face to face, 1.75..14.25, centred at 8"."""
    from typehaus.resolve.mep_queries import clear_bay_width_m, joist_line_stations
    from typehaus.routing.corridors import crossing_window, floor_corridors

    floor = next(f for f in catlin_model_ro.floors if f.tag == "FS-S-WEST")
    assert floor.direction == "x"
    lines = {round(_in(v), 3) for v in joist_line_stations(floor)}
    assert {1.125, 16.0, 32.0, 48.0} <= lines and 0.0 not in lines
    assert _in(clear_bay_width_m(floor)) == pytest.approx(12.5, abs=0.001)

    low, high = crossing_window(catlin_model_ro, floor)
    assert _in(low) == pytest.approx(109.625, abs=0.001)
    assert _in(high) == pytest.approx(118.5, abs=0.001)
    assert _in(high - low) == pytest.approx(8.875, abs=0.001)

    bays = [c for c in floor_corridors(catlin_model_ro)
            if c.tag.startswith("FS-S-WEST")]
    assert bays and all(c.axis == "x" for c in bays)
    assert {round(_in(c.station), 3) for c in bays} >= {8.0, 24.0, 40.0}
    edge = next(c for c in bays if abs(_in(c.station) - 8.0) < 1e-3)
    assert not edge.gaps and _in(edge.clear_width_m) == pytest.approx(12.5, abs=0.001)


def test_a_floor_bay_is_decremented_by_what_is_ALREADY_in_it(catlin_model_ro) -> None:
    """A bay's clear width was the purely structural 12.5" of §3, so ``admits`` answered
    "does this fit the bay" rather than "is the bay free" — and a campaign would lay a
    fourteenth ERV radial into ``FS-S-WEST``'s bays, which already hold thirteen at one
    elevation. ``soffit_corridors`` and ``chase_corridors`` already subtracted their
    occupants through ``mep_packing.pack``; floor bays did not.

    The two limits of that reading are DISCLOSED rather than papered over.
    """
    from typehaus.resolve.mep_queries import bay_edge_faces, clear_bay_width_m
    from typehaus.routing.corridors import floor_corridors

    floor = next(f for f in catlin_model_ro.floors if f.tag == "FS-S-WEST")
    structural = clear_bay_width_m(floor)
    bays = [c for c in floor_corridors(catlin_model_ro) if c.tag.startswith("FS-S-WEST")]
    occupied = [c for c in bays if c.gaps]
    empty = [c for c in bays if not c.gaps]
    assert occupied and empty, "FS-S-WEST holds the ERV radials in some of its bays"

    # An empty bay is its own face gap, capped at the field's: one beside a trimmer pack
    # is narrower than 12.5". The gap is read where the piece is (its mid-stretch): a joist
    # line that stops short or a short ply bounds a bay only over its own length.
    def gap(c):
        mid = (c.lo_m + c.hi_m) / 2.0
        faces = bay_edge_faces(floor, (mid, mid))
        return next(b[0] - a[1] for a, b in zip(faces, faces[1:], strict=False)
                    if abs((a[1] + b[0]) / 2.0 - c.station) < 1e-6)

    assert all(c.clear_width_m == pytest.approx(min(structural, gap(c))) for c in empty)
    assert all(c.clear_width_m < structural for c in occupied)
    # A 4" duct in the bay takes 4" of it, and the next 4" duct is graded against what is
    # left rather than against the joists.
    assert _in(max(structural - c.clear_width_m for c in occupied)) >= 4.0 - 1e-6

    disclosure = occupied[0].gaps[0]
    assert "MEAN elevation" in disclosure, "one band per run, not one per segment"
    assert "ConduitRun" in disclosure, "a raceway names no floor_ref and is not an occupant"


def test_an_occupied_bay_stops_admitting_what_no_longer_fits(catlin_model_ro) -> None:
    """The whole point of the decrement: ``admits`` is a question about free width."""
    from typehaus.routing.corridors import floor_corridors

    bays = [c for c in floor_corridors(catlin_model_ro) if c.tag.startswith("FS-S-WEST")]
    occupied = min((c for c in bays if c.gaps), key=lambda c: c.clear_width_m)
    radius = occupied.clear_width_m / 2.0 + 0.001
    assert occupied.admits(occupied.clear_width_m / 2.0)
    assert not occupied.admits(radius)


def test_a_three_inch_pipe_fits_the_crossing_window_only_in_a_band(
        catlin_model_ro) -> None:
    """The number the collector's drop bottom is set by, **at 3" DWV's real 3.500" OD**.

    A 3" pipe crossing the trusses has a centreline range of [111.375, 116.75]: 116.5 leaves
    0.25" of crown margin and 116.75 puts the crown exactly on the chord, which the router
    must treat as infeasible rather than tight.

    The band used to be written [111.125, 117.0] against the authored *nominal* 3", which is
    a quarter inch wider at each end than the pipe that gets installed —
    ``resolve/pipe_sections.py`` is the correction and this is the oracle moving with it.
    The note's §3 works the same two numbers by hand.
    """
    from typehaus.resolve.pipe_sections import pipe_outside_diameter_m
    from typehaus.routing.corridors import crossing_window

    floor = next(f for f in catlin_model_ro.floors if f.tag == "FS-S-WEST")
    low, high = crossing_window(catlin_model_ro, floor)
    radius = pipe_outside_diameter_m(3 * M_PER_IN, "pvc") / 2.0
    assert _in(2 * radius) == pytest.approx(3.500, abs=1e-9)
    assert _in(low + radius) == pytest.approx(111.375, abs=0.001)
    assert _in(high - radius) == pytest.approx(116.75, abs=0.001)


# --- §4 the escape graph ---------------------------------------------------------------

def _lattice() -> tuple[Graph, RoutingSpace]:
    """§4's world, built by hand: 3x3 at 24", the centre node absent, every edge 24" long.

    The graph is constructed rather than derived from `build_graph` on purpose — §4 is a
    statement about the SEARCH, and handing it the lattice is what makes the expansion
    table checkable without a house in the way.
    """
    step = 24.0 * M_PER_IN
    coords = [(i * step, j * step) for j in range(3) for i in range(3)]
    coords.pop(4)  # the blocked centre node, E, is removed and its id never used
    nodes = [Node(index=k, x=x, y=y, z=0.0) for k, (x, y) in enumerate(coords)]

    cost = RouteCost(bend_in=24.0, corridor_discount_per_ft=0.0)
    space = RoutingSpace(radius_m=0.0, clearance_m=0.0, cost=cost, hard=[], soft=[],
                         corridors=[], bbox=(0.0, 0.0, 2 * step, 2 * step),
                         storeys=("main",))
    graph = Graph(nodes=nodes)
    for a in nodes:
        for b in nodes:
            if b.index <= a.index:
                continue
            dx, dy = abs(b.x - a.x), abs(b.y - a.y)
            if not (math.isclose(dx + dy, step, rel_tol=1e-9)):
                continue
            axis = "x" if dx > dy else "y"
            graph.edges.setdefault(a.index, {}).setdefault(axis, []).append(b.index)
            graph.edges.setdefault(b.index, {}).setdefault(axis, []).append(a.index)
            graph.weights[(a.index, b.index)] = 24.0
            graph.weights[(b.index, a.index)] = 24.0
            graph.terms[(a.index, b.index)] = {"travel_in": 24.0}
            graph.terms[(b.index, a.index)] = {"travel_in": 24.0}
    return graph, space


def test_the_escape_graph_expansion_matches_the_note() -> None:
    """§4's table, line for line: eight pops, cost 120, one bend, A -> D -> G -> H -> I.

    Both tie-breaks are exercised. Steps 5-6 turn on the node id (F's 4 before H's 6);
    step 8 turns on the axis (`+x` before `+y` for two states of the same node at the same
    f). Without either, A* is non-deterministic and the note could not pin it."""
    graph, space = _lattice()
    route = shortest_route(graph, space, start=0, goals={7})
    assert route is not None
    assert route.cost == pytest.approx(120.0, abs=1e-9)
    assert route.bends == 1
    assert route.expansions == 8
    assert route.nodes == [0, 3, 5, 6, 7]


def test_going_round_the_obstacle_costs_two_bends_not_four() -> None:
    """The reason candidate lines come from OFFSET obstacle edges rather than a uniform
    grid: there are no nodes to hug, so the cheap route is the L and not the staircase.
    Four bends would cost 96 more than one, and the found route takes one."""
    graph, space = _lattice()
    route = shortest_route(graph, space, start=0, goals={7})
    assert route is not None
    assert route.cost < 96.0 + 4 * space.cost.bend_in


def test_the_heuristic_never_over_estimates() -> None:
    """Admissibility, asserted rather than argued. Every penalty is additive and
    non-negative and the one discount is capped, so Manhattan x `heuristic_floor()` is a
    lower bound on the true remaining cost from every node the search touches."""
    graph, space = _lattice()
    route = shortest_route(graph, space, start=0, goals={7})
    assert route is not None
    goal = graph.nodes[7]
    remaining = route.cost
    for index, previous in zip(route.nodes, [None, *route.nodes], strict=False):
        node = graph.nodes[index]
        manhattan = (abs(node.x - goal.x) + abs(node.y - goal.y)) / 0.3048 * 12.0
        assert manhattan * space.cost.heuristic_floor() <= remaining + 1e-9
        if previous is not None:
            remaining -= graph.weights[(previous, index)]


def test_a_discount_makes_the_heuristic_floor_drop() -> None:
    """The trap the cap exists for. With a corridor discount configured, an inch of travel
    can cost less than an inch, so a heuristic scaled at 1.0 would over-estimate and A*
    would quietly stop being optimal."""
    assert RouteCost(corridor_discount_per_ft=0.0).heuristic_floor() == 1.0
    assert RouteCost(corridor_discount_per_ft=8.0).heuristic_floor() == pytest.approx(1 / 3)
    assert RouteCost(corridor_discount_per_ft=99.0).heuristic_floor() == 0.0


# --- §5 deepest first ------------------------------------------------------------------

#: §5's table: the rectilinear route each terminal would take, its start ceiling from §3's
#: chord window, and the arrival the root demands.
_SLACK_INPUTS = {
    "FX-S-SUITEBATH-WC": (3.0, 117.00),
    "FX-S-SUITEBATH-TUBSH": (1.5, 117.75),
    "FX-S-SUITEBATH-LAV": (1.5, 117.75),
}
_ROOT_Z = 115.5


def _slack(tag: str) -> tuple[float, float]:
    x, y = _TERMINALS[tag]
    rectilinear_ft = (abs(_ROOT[0] - x) + abs(_ROOT[1] - y)) / 12.0
    _diameter, ceiling = _SLACK_INPUTS[tag]
    return rectilinear_ft, ceiling - 0.25 * rectilinear_ft - _ROOT_Z


def test_the_slack_table_is_the_note_s() -> None:
    """§5's three rows, recomputed. Routes are rectilinear because that is what the router
    produces and what §4's lattice can express — not the straight lines of §1."""
    assert _slack("FX-S-SUITEBATH-WC") == pytest.approx((5.7513, 0.0622), abs=0.001)
    assert _slack("FX-S-SUITEBATH-TUBSH") == pytest.approx((8.3283, 0.1679), abs=0.001)
    assert _slack("FX-S-SUITEBATH-LAV") == pytest.approx((6.2250, 0.6937), abs=0.001)


def test_length_and_slack_order_the_terminals_differently() -> None:
    """The whole content of "deepest first": **length is not a proxy for slack.**

    The tub has the longest route and the second-tightest budget; the lavatory has a
    shorter route and four times the head. So the two orderings agree about the water
    closet — by luck, and by six inches of pipe — and disagree about everything after it.
    RSPH gives the second terminal the direct lane and makes the third bend round it, so
    which of the tub and the lavatory goes second decides whether the tighter of the two
    fits."""
    by_length = sorted(_TERMINALS, key=lambda tag: _slack(tag)[0])
    by_slack = sorted(_TERMINALS, key=lambda tag: _slack(tag)[1])
    assert by_length == ["FX-S-SUITEBATH-WC", "FX-S-SUITEBATH-LAV",
                         "FX-S-SUITEBATH-TUBSH"]
    assert by_slack == ["FX-S-SUITEBATH-WC", "FX-S-SUITEBATH-TUBSH",
                        "FX-S-SUITEBATH-LAV"]
    assert by_length[0] == by_slack[0], "they agree about the closet, and only by luck"
    assert by_length[1:] == by_slack[1:][::-1]
