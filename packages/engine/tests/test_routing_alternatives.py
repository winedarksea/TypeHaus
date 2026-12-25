"""§7 of `houses/catlin/notes/mep_drain_routing_basis.md`, reproduced numerically.

The note enumerates §4's lattice by hand and finds exactly two simple paths, edge-disjoint
and equally priced. Everything here is read off that enumeration.
"""

from __future__ import annotations

import pytest
from _routing_lattice import hand_lattice

from typehaus.routing.alternatives import alternative_routes, corridor_tolerance_m
from typehaus.routing.graph import Node
from typehaus.routing.search import price_route, shortest_route


def test_k_of_three_yields_exactly_the_two_paths_that_exist() -> None:
    """§7's enumeration: A-D-G-H-I and A-B-C-F-I, both at 120, and no third."""
    graph, space = hand_lattice()
    routes = alternative_routes(shortest_route, graph, space, 0, {7}, 3)
    assert [r.nodes for r in routes] == [[0, 3, 5, 6, 7], [0, 1, 2, 4, 7]]
    assert [r.cost for r in routes] == pytest.approx([120.0, 120.0])
    assert [r.bends for r in routes] == [1, 1]


def test_route_a_is_byte_identical_to_the_plain_search() -> None:
    """§4 is untouched by this module existing, and that is not an accident.

    A feature that quietly changed the default answer would invalidate every pinned number
    in the note — so the first alternative IS the plain search, node for node and inch for
    inch, and `k = 1` never enters the penalty loop at all.
    """
    graph, space = hand_lattice()
    plain = shortest_route(graph, space, 0, {7})
    assert plain is not None
    only = alternative_routes(shortest_route, graph, space, 0, {7}, 1)
    assert [r.nodes for r in only] == [plain.nodes]
    first = alternative_routes(shortest_route, graph, space, 0, {7}, 3)[0]
    assert first.nodes == plain.nodes
    assert first.cost == pytest.approx(plain.cost)


def test_the_second_route_is_priced_on_the_original_graph_not_the_penalised_one() -> None:
    """120, not the 120-at-a-tripled-weight it would have carried out of the copy.

    §7 works the arithmetic: route A's own penalised cost is 4 x 72 + 24 = 312. A router
    that quoted alternatives at their search-time weight would offer a reader two numbers
    measured with two different rulers.
    """
    graph, space = hand_lattice()
    routes = alternative_routes(shortest_route, graph, space, 0, {7}, 3)
    assert len(routes) == 2
    assert routes[1].cost == pytest.approx(120.0)
    assert routes[1].terms["travel_in"] == pytest.approx(96.0)
    assert routes[1].terms["bend_in"] == pytest.approx(24.0)


def test_a_third_alternative_is_refused_rather_than_padded() -> None:
    """Asking for five gets two, because two is how many there are.

    The rejected candidate on round 2 is route A again at a shared fraction of 1.0. A list
    padded to five with the same lane wearing a jog would be a worse answer than the truth.
    """
    graph, space = hand_lattice()
    assert len(alternative_routes(shortest_route, graph, space, 0, {7}, 5)) == 2


def test_the_penalty_band_is_a_lane_and_not_a_line() -> None:
    """§7: radius and clearance are zero here, so the band is the 12" floor.

    Without the floor a hair-thin run would penalise only literally-collinear edges and
    find "another route" one candidate line away from the one just offered.
    """
    _graph, space = hand_lattice()
    assert corridor_tolerance_m(space) == pytest.approx(0.3048)


def test_a_factor_below_one_is_refused_rather_than_discounting_a_taken_lane() -> None:
    """At 0.5 the tripled lane would be halved and round 1 would return route A at 60 —
    the same route offered as an alternative to itself."""
    graph, space = hand_lattice()
    with pytest.raises(ValueError, match="CHEAPER"):
        alternative_routes(shortest_route, graph, space, 0, {7}, 3, factor=0.5)


def test_an_unreachable_goal_returns_nothing_rather_than_raising() -> None:
    """A walled-off terminal is a statement about the model; it is not this module's to
    soften, and it must not become a traceback on the way out."""
    graph, space = hand_lattice()
    graph.nodes.append(Node(index=8, x=99.0, y=99.0, z=0.0))  # no edges at all
    assert alternative_routes(shortest_route, graph, space, 0, {8}, 3) == []


def test_a_gravity_alternative_keeps_its_metadata_and_its_drain_turn_price() -> None:
    """B is priced like A (`turn_price`, not `bend_price`) and keeps what price_route drops."""
    graph, space = hand_lattice()

    def drain_search(g, sp, start, goals):
        found = shortest_route(g, sp, start, goals)
        assert found is not None
        found = price_route(g, sp, found.nodes, "drain")
        found.start_m, found.vent, found.grade_in_per_ft = 1.5, "vent", 0.25
        return found

    first, second = alternative_routes(drain_search, graph, space, 0, {7}, 3,
                                       service="drain")
    assert first.terms["bend_in"] == pytest.approx(30.0)  # the sweep, not the 24" bend
    assert second.cost == pytest.approx(first.cost)
    assert (second.start_m, second.vent, second.grade_in_per_ft) == (1.5, "vent", 0.25)
