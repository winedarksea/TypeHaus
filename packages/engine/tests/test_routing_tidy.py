"""The straightening pass after a search: fewer bends, never dearer, nothing newly crossed."""

from __future__ import annotations

import pytest

pytest.importorskip("shapely")
from shapely.geometry import box

from typehaus.routing.cost import RouteCost
from typehaus.routing.duct_search import DuctFittingProblem
from typehaus.routing.graph import build_graph
from typehaus.routing.obstacles import HardPrism
from typehaus.routing.search import Route
from typehaus.routing.space import RoutingSpace
from typehaus.routing.tidy import tidy_all, tidy_route

#: East, a step north, on east, north: three turns where one does.
STEP = [(0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 1.0, 0.0), (6.0, 1.0, 0.0), (6.0, 5.0, 0.0)]


def _space(*hard) -> RoutingSpace:
    return RoutingSpace(radius_m=0.0, clearance_m=0.0,
                        cost=RouteCost(corridor_discount_per_ft=0.0), hard=list(hard), soft=[],
                        corridors=[], bbox=(-1.0, -1.0, 12.0, 12.0), storeys=("main",))


def _found(space, points) -> tuple:
    graph = build_graph(space, points, [0.0])
    return graph, Route(nodes=[], points=list(points), cost=1e9)


def _post(x0, y0, x1, y1) -> HardPrism:
    return HardPrism(tag="POST", kind="void", footprint=box(x0, y0, x1, y1), z0_m=-1.0, z1_m=1.0)


def test_a_needless_step_goes_and_both_ends_keep_their_directions() -> None:
    space = _space()
    graph, found = _found(space, STEP)
    made = tidy_route(graph, space, found)
    assert made.polyline() == [(0.0, 0.0, 0.0), (6.0, 0.0, 0.0), (6.0, 5.0, 0.0)]
    assert (made.bends, made.tidied) == (1, 2)
    assert made.cost < found.cost
    # Leaving north instead would be one bend too, but a port or a tee fixes the way out.
    assert made.polyline()[1][1] == 0.0


def test_a_step_round_something_or_through_a_named_point_stays() -> None:
    blocked = _space(_post(3.0, -0.5, 4.0, 0.5))
    graph, found = _found(blocked, STEP)
    assert tidy_route(graph, blocked, found) is found

    space = _space()
    graph, found = _found(space, STEP)
    assert tidy_route(graph, space, found, keep=[(4.0, 1.0, None)]) is found
    assert tidy_route(graph, space, found, keep=[(1.0, 0.0, 0.0), (6.0, 3.0, None)]).tidied == 2


def test_a_duct_keeps_room_for_its_elbows_and_twins_are_dropped() -> None:
    """Straightened, this route steps half a metre between two elbows: two 0.9 m take-offs do
    not fit in it, so a duct keeps the long way and a pipe does not."""
    detour = [(0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 3.0, 0.0), (6.0, 3.0, 0.0),
              (6.0, 0.5, 0.0), (9.0, 0.5, 0.0)]
    space = _space()
    graph, found = _found(space, detour)
    assert tidy_route(graph, space, found).bends == 2
    assert tidy_route(graph, space, found, duct=DuctFittingProblem(takeoff_m=0.9)) is found

    graph, found = _found(space, STEP)
    straight = Route(nodes=[], points=[STEP[0], (6.0, 0.0, 0.0), STEP[-1]], cost=1e9)
    assert len(tidy_all(graph, space, [found, straight])) == 1
