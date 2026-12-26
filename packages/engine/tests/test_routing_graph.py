"""The escape graph and its search, on synthetic worlds where the answer is known by hand.

`test_routing_oracle.py` reproduces the house's own note. These are the properties that
have to hold on any world, checked where nothing else is in the way: the shape of a detour,
that a corridor discount actually pulls a route, and that the size guard raises rather than
coarsening.
"""

from __future__ import annotations

import math

import pytest

from typehaus.routing.corridors import Corridor
from typehaus.routing.cost import MAX_LATTICE_NODES, RouteCost, cost_from_preferences
from typehaus.routing.graph import build_graph, candidate_levels
from typehaus.routing.obstacles import HardPrism
from typehaus.routing.search import shortest_route
from typehaus.routing.space import RoutingSpace, RoutingSpaceTooLarge

pytestmark = pytest.mark.slow


def _space(*, hard=(), corridors=(), cost=None, radius_m=0.0):
    return RoutingSpace(radius_m=radius_m, clearance_m=0.0,
                        cost=cost or RouteCost(corridor_discount_per_ft=0.0),
                        hard=list(hard), soft=[], corridors=list(corridors),
                        bbox=(-1.0, -1.0, 12.0, 12.0), storeys=("main",))


def _route(space, terminals, levels=None):
    graph = build_graph(space, terminals, levels)
    start = min(graph.nodes,
                key=lambda n: math.dist((n.x, n.y), terminals[0][:2])).index
    goal = min(graph.nodes,
               key=lambda n: math.dist((n.x, n.y), terminals[-1][:2])).index
    return graph, shortest_route(graph, space, start, {goal})


def test_around_one_square_obstacle_is_two_bends_not_four() -> None:
    """The property the escape-graph formulation exists for.

    A uniform grid has nodes at the obstacle's corners and a route that hugs them takes
    four turns. Candidate lines are the obstacle's OFFSET edges, so the cheap route is one
    L past a single edge — two bends at most, and one when the terminals allow it."""
    from shapely.geometry import box

    obstacle = HardPrism(tag="CHASE", kind="void", footprint=box(3.0, 3.0, 6.0, 6.0),
                         z0_m=-1.0, z1_m=1.0)
    space = _space(hard=[obstacle])
    terminals = [(0.0, 0.0, 0.0), (9.0, 9.0, 0.0)]
    _graph, route = _route(space, terminals, levels=[0.0])
    assert route is not None
    assert route.bends <= 2, [route.bends, route.polyline()]
    # And it really does go round rather than through.
    for x, y, _z in route.polyline():
        assert not (3.0 < x < 6.0 and 3.0 < y < 6.0)


def test_the_lane_beside_an_obstacle_is_open() -> None:
    """Its own edge is blocked, so the line it gives runs just outside: here the only way by."""
    from shapely.geometry import box

    post = HardPrism(tag="POST", kind="void", footprint=box(3.0, 3.0, 6.0, 6.0),
                     z0_m=-1.0, z1_m=1.0)
    _graph, route = _route(_space(hard=[post]), [(5.0, 0.0, 0.0), (5.0, 9.0, 0.0)], [0.0])
    assert route is not None and route.bends == 2
    assert max(x for x, _y, _z in route.polyline()) == pytest.approx(6.0, abs=1e-3)


def test_a_corridor_discount_pulls_the_route_into_the_bay() -> None:
    """A discount on a line the graph never built is worth nothing, so a corridor has to
    seed a candidate line as well as a price. Two runs of the same problem, one with the
    discount and one without: the discounted one rides the bay."""
    bay = Corridor(tag="FS:bay", kind="bay", axis="x", station=4.0,
                   z0_m=-1.0, z1_m=1.0, clear_width_m=1.0, lo_m=-10.0, hi_m=20.0)
    terminals = [(0.0, 0.0, 0.0), (9.0, 8.0, 0.0)]

    plain = _space(corridors=[bay], cost=RouteCost(corridor_discount_per_ft=0.0))
    _g, without = _route(plain, terminals, levels=[0.0])
    cheap = _space(corridors=[bay], cost=RouteCost(corridor_discount_per_ft=8.0))
    _g2, with_bay = _route(cheap, terminals, levels=[0.0])

    assert without is not None and with_bay is not None
    on_bay = [p for p in with_bay.polyline() if abs(p[1] - 4.0) < 1e-6]
    assert on_bay, with_bay.polyline()
    assert with_bay.terms.get("corridor_in", 0.0) < 0.0


def test_the_lattice_guard_raises_rather_than_coarsening() -> None:
    """AGENTS.md 2.3, made a test. A router that drops resolution to finish is answering a
    different question from the one asked, so the size guard is an exception and not a
    fallback — and it names the cap, so raising it is a decision somebody makes on purpose."""
    from shapely.geometry import box

    step = 0.05
    hard = [HardPrism(tag=f"P{i}", kind="void",
                      footprint=box(i * step, i * step, i * step + 0.01,
                                    i * step + 0.01),
                      z0_m=-1.0, z1_m=1.0)
            for i in range(600)]
    space = RoutingSpace(radius_m=0.0, clearance_m=0.0, cost=RouteCost(),
                         hard=hard, soft=[], corridors=[],
                         bbox=(-1.0, -1.0, 40.0, 40.0), storeys=("main",))
    with pytest.raises(RoutingSpaceTooLarge) as caught:
        build_graph(space, [(0.0, 0.0, 0.0), (30.0, 30.0, 0.0)], [0.0])
    assert "max_lattice_nodes" in str(caught.value) or "max_candidate_lines" in str(
        caught.value)
    assert MAX_LATTICE_NODES > 0


def test_overlapping_corridor_windows_share_one_level_and_terminals_stay() -> None:
    """Two bays whose windows both hold the lower midpoint give one plane, not two; a third
    whose window holds a terminal's z adds none, and the terminal's own z is never moved."""
    def bay(tag, z0, z1):
        return Corridor(tag=tag, kind="bay", axis="x", station=4.0, z0_m=z0, z1_m=z1,
                        clear_width_m=1.0, lo_m=-10.0, hi_m=20.0)

    space = _space(corridors=[bay("A", 2.0, 2.4), bay("B", 2.1, 2.4), bay("C", 0.9, 1.3)])
    assert candidate_levels(space, [(0.0, 0.0, 1.05), (9.0, 8.0, 1.05)]) == [1.05, 2.2]


def test_a_terminal_inside_an_obstacle_is_kept_and_reported() -> None:
    """A branch ties into the very run that blocks its tie point, so refusing to build a
    node there would refuse every tie in the house. The node is kept and the prism named,
    which is the difference between a search that says what it did and one that silently
    relaxed a rule."""
    from shapely.geometry import box

    obstacle = HardPrism(tag="PR-MAIN", kind="run", footprint=box(8.0, 8.0, 10.0, 10.0),
                         z0_m=-1.0, z1_m=1.0)
    space = _space(hard=[obstacle])
    graph = build_graph(space, [(0.0, 0.0, 0.0), (9.0, 9.0, 0.0)], [0.0])
    assert graph.blocked_terminals == ["PR-MAIN"]
    assert any(abs(n.x - 9.0) < 1e-9 and abs(n.y - 9.0) < 1e-9 for n in graph.nodes)


def test_a_blocked_terminal_keeps_its_node_when_another_line_stands_for_its_own() -> None:
    """CD-B-KITCHEN's end lay 0.046" from an obstacle's line, so its node was dropped and the
    search began 10" away, through a wall."""
    from shapely.geometry import box

    from typehaus.routing.drive.lattice_nodes import nearest_node

    end = (1.0, 1.0, 0.0)
    around = HardPrism(tag="AROUND", kind="run", footprint=box(0.5, 0.5, 1.5, 1.5),
                       z0_m=-1.0, z1_m=1.0)
    beside = HardPrism(tag="BESIDE", kind="run", footprint=box(0.0, 0.999, 0.1, 3.0),
                       z0_m=-1.0, z1_m=1.0)  # its lower lane is 1.1 mm under the end
    graph = build_graph(_space(hard=[around, beside]), [end, (3.0, 3.0, 0.0)], [0.0])
    at = graph.nodes[nearest_node(graph, end)]
    assert (at.x, at.y) == pytest.approx(end[:2], abs=0.0016)


def test_a_terminal_is_reported_only_at_its_own_level() -> None:
    """The whole column is pardoned, but a terminal stands in what is at ITS z, not in what
    shares its plan point on another plane."""
    from shapely.geometry import box

    foot = box(8.0, 8.0, 10.0, 10.0)
    here = HardPrism(tag="HERE", kind="run", footprint=foot, z0_m=-1.0, z1_m=1.0)
    above = HardPrism(tag="ABOVE", kind="run", footprint=foot, z0_m=2.0, z1_m=4.0)
    graph = build_graph(_space(hard=[here, above]), [(9.0, 9.0, 0.0), (0.0, 0.0, 3.0)])
    assert graph.blocked_terminals == ["HERE"]
    assert any(abs(n.z - 3.0) < 1e-9 and abs(n.x - 9.0) < 1e-9 for n in graph.nodes)


def test_a_riser_passes_a_plane_that_has_no_line_there() -> None:
    """Two bays share a line the plane between them never nominated: one riser joins them,
    unless something stands in its way at the height between."""
    from shapely.geometry import box

    bays = [Corridor(tag=tag, kind="bay", axis="y", station=4.0, z0_m=z - 0.1, z1_m=z + 0.1,
                     clear_width_m=1.0, lo_m=-10.0, hi_m=20.0)
            for tag, z in (("LOW", 0.0), ("HIGH", 2.0))]
    graph = build_graph(_space(corridors=bays), [(0.0, 0.0, 0.0), (9.0, 9.0, 2.0),
                                                 (2.0, 2.0, 1.0)])
    at = {(n.x, n.y, n.z): n.index for n in graph.nodes}
    assert (4.0, 2.0, 1.0) not in at
    assert at[(4.0, 2.0, 2.0)] in dict(graph.neighbours(at[(4.0, 2.0, 0.0)]))

    slab = HardPrism(tag="SLAB", kind="slab", footprint=box(3.0, 1.0, 5.0, 3.0),
                     z0_m=0.9, z1_m=1.1)
    graph = build_graph(_space(corridors=bays, hard=[slab]), [
        (0.0, 0.0, 0.0), (9.0, 9.0, 2.0), (2.0, 2.0, 1.0)])
    at = {(n.x, n.y, n.z): n.index for n in graph.nodes}
    assert at[(4.0, 2.0, 2.0)] not in dict(graph.neighbours(at[(4.0, 2.0, 0.0)]))


def test_a_vertical_leg_is_cheaper_per_foot_than_a_horizontal_one() -> None:
    """``riser_per_ft`` under 1.0 is what makes a drop the cheap way to change level — it
    is pipe in a wall or a bay rather than pipe across a room. Not free, because it still
    has to land somewhere and be reachable."""
    cost = RouteCost()
    horizontal = cost.segment_cost(10.0)
    vertical = cost.segment_cost(10.0, vertical=True)
    assert 0.0 < vertical < horizontal
    assert vertical == pytest.approx(horizontal * cost.riser_per_ft)


def test_an_unknown_occupancy_is_priced_as_a_living_room_not_as_free() -> None:
    """A new ``Occupancy`` member should cost something until somebody decides what. A
    router that treats an unknown room as a plenum is the failure mode that produces
    confident nonsense."""
    cost = RouteCost()
    assert cost.room_penalty("conservatory") == cost.room_penalty("living")
    assert cost.room_penalty(None) == 0.0
    assert cost.room_penalty("mechanical") == 0.0


def test_rail_blocks_with_no_hard_prisms():
    """A window holding only I-joists has an empty ``hard``: the rail still blocks a step
    along the web, in both the scalar and the batched edge query."""
    import numpy as np

    from typehaus.routing.graph_batch import edges_state

    space = _space()
    space.rails = [("x", 5.0, 0.0, 10.0, 0.05, 0.0, 0.3, "J1")]
    assert space.edge_blocked((2.0, 5.0), (3.0, 5.0), 0.1, 0.1) == "J1"
    assert space.edge_blocked((2.0, 7.0), (3.0, 7.0), 0.1, 0.1) is None
    a = np.array([[2.0, 5.0, 0.1], [2.0, 7.0, 0.1]])
    b = np.array([[3.0, 5.0, 0.1], [3.0, 7.0, 0.1]])
    blocked = edges_state(space, a, b, np.array([0, 0]))
    assert blocked.tolist() == [True, False]


def test_an_edge_is_priced_when_read_and_an_illegal_cut_is_never_counted_reachable():
    """The price is lazy; what a refusal reports and what a whole-list reader sees are not."""
    from types import SimpleNamespace

    from typehaus.routing.diagnostics import reachable
    from typehaus.routing.edge_prices import edge_keys

    def walled():
        space = _space()  # a joist line at x = 4.5 no bore may cross
        space.members = SimpleNamespace(cuts=lambda a, b, axis, band=None: (
            None if axis == "x" and min(a[0], b[0]) < 4.5 < max(a[0], b[0]) else {}))
        return space, build_graph(space, [(0.0, 0.0, 0.0), (3.0, 3.0, 0.0), (9.0, 9.0, 0.0)],
                                  [0.0])

    space, graph = walled()
    assert graph.weights.priced == 0 and len(edge_keys(graph)) == 24
    start = next(n.index for n in graph.nodes if n.plan == (0.0, 0.0))
    side = {n.index for n in graph.nodes if n.x < 4.5}
    assert reachable(graph, start) == side
    whole = walled()[1]
    assert len(whole.weights) == len(dict(whole.weights)) == 18  # 3 of 12 edges cross it
    assert all(whole.terms[key]["travel_in"] == cost for key, cost in whole.weights.items())


def test_a_recessed_can_housing_is_a_hard_prism_over_its_body(catlin_model_ro):
    """``electrical.ceiling_can_framing`` grades the housing against runs; the router keeps out."""
    from typehaus.resolve.can_housings import can_housings
    from typehaus.routing.obstacles import hard_prisms

    tag, ring, z0, z1 = next(h for h in can_housings(catlin_model_ro) if h[0] == "ED-B-STAIR-CAN1")
    prism = next(p for p in hard_prisms(catlin_model_ro, 0.02) if p.tag == tag)
    cx = sum(x for x, _ in ring) / len(ring)
    cy = sum(y for _, y in ring) / len(ring)
    assert prism.kind == "can" and prism.blocks((cx, cy), (z0 + z1) / 2.0)
    assert prism.z0_m < z0 and prism.z1_m > z1


def test_a_house_raises_the_lattice_caps_in_mep_routing() -> None:
    cost = cost_from_preferences({"max_lattice_nodes": 800_000})
    assert (cost.max_lattice_nodes, cost.max_candidate_lines) == (800_000, 500)


def test_a_riser_between_nearly_equal_lines_keeps_its_corners() -> None:
    """The lattice joins two levels to 1e-6 m. Read as a step in x, such a riser lost its foot
    and CD-B-KITCHEN was printed slanting 9 ft across a room."""
    from typehaus.routing.search import Route

    points = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0 + 4e-7, 0.0, 2.0), (3.0, 0.0, 2.0)]
    route = Route(nodes=[0, 1, 2, 3], points=points, cost=0.0)
    assert route.polyline() == points
