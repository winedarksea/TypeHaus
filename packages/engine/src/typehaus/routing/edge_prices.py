"""What one lattice edge costs, and a price list that works it out only when it is read.

A search reads a few per cent of the edges a lattice holds, and pricing one (rooms, bays,
studs, plates, joists) costs far more than knowing it is clear of every obstacle. So
``graph.build_graph`` settles what is blocked for the whole lattice at once and leaves the
price to :class:`EdgePrices`. An edge whose price is None needs an illegal cut: it leaves
the graph the first time it is read, and anything that reads the whole list reads it settled.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

from typehaus.routing.graph_batch import room_lengths

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.graph import Graph, Node
    from typehaus.routing.graph_batch import SoftRows
    from typehaus.routing.space import RoutingSpace

Edge = tuple[int, int]


def edge_keys(graph: Graph) -> list[Edge]:
    """Every edge, both ways round, without pricing one: some may prove to need an illegal cut."""
    prices = graph.weights
    if not isinstance(prices, EdgePrices):
        return list(prices)
    return [*dict.keys(prices), *(k for a, b in prices.pending for k in ((a, b), (b, a)))]


def is_refused(graph: Graph, a: int, b: int) -> bool:
    """Whether reading the edge ``a``-``b`` now finds that it needs an illegal cut."""
    prices = graph.weights
    return (isinstance(prices, EdgePrices) and (min(a, b), max(a, b)) in prices.pending
            and prices.get((a, b)) is None)


class EdgePrices(dict):
    """``Graph.weights`` priced on first read, with ``terms`` and ``corridors`` beside it.

    ``pending`` holds the unread edges, low node first, as ``(axis, row in soft)``. Reading
    one key prices one edge; iterating, or taking the length, prices them all.
    """

    def __init__(self, space: RoutingSpace, graph: Graph) -> None:
        super().__init__()
        self.space = space
        self.graph = graph
        self.pending: dict[Edge, tuple[str, int]] = {}
        self.soft: SoftRows | None = None
        self.priced = 0  #: edges read so far (``--timing``)

    def _settle(self, key: Edge) -> float | None:
        """Price ``key`` if it is waiting; None when it is no edge, or no legal one."""
        a, b = key if key[0] < key[1] else (key[1], key[0])
        waiting = self.pending.pop((a, b), None)
        if waiting is None:
            return None
        self.priced += 1
        axis, row = waiting
        graph = self.graph
        found = price_edge(self.space, graph.nodes[a], graph.nodes[b], axis,
                           self.soft.at(row) if self.soft is not None else [])
        if found is None:
            for here, there in ((a, b), (b, a)):
                others = graph.edges.get(here, {}).get(axis, [])
                if there in others:  # ``cut_nodes`` may have taken it already
                    others.remove(there)
            return None
        weight, terms, corridor = found
        for pair in ((a, b), (b, a)):
            dict.__setitem__(self, pair, weight)
            graph.terms[pair] = terms
            if corridor is not None:
                graph.corridors[pair] = corridor
        return weight

    def settle(self) -> None:
        for key in list(self.pending):
            self._settle(key)

    def get(self, key: Edge, default: Any = None) -> Any:
        found = dict.get(self, key)
        if found is None:
            found = self._settle(key)
        return default if found is None else found

    def __missing__(self, key: Edge) -> float:
        found = self._settle(key)
        if found is None:
            raise KeyError(key)
        return found

    def __contains__(self, key: object) -> bool:
        return self.get(key) is not None  # type: ignore[arg-type]

    def pop(self, key: Edge, *default: Any) -> Any:
        self._settle(key)
        return super().pop(key, *default)

    def __iter__(self) -> Iterator[Edge]:
        self.settle()
        return super().__iter__()

    def __len__(self) -> int:
        self.settle()
        return super().__len__()

    def keys(self) -> Any:
        self.settle()
        return super().keys()

    def items(self) -> Any:
        self.settle()
        return super().items()

    def values(self) -> Any:
        self.settle()
        return super().values()


def price_edge(space: RoutingSpace, a: Node, b: Node, axis: str, soft: list, *,
               cuts: dict[str, int] | None = None
               ) -> tuple[float, dict[str, float], str | None] | None:
    """``(cost, terms, corridor tag)`` for an edge clear of every hard prism, given the soft
    prisms it meets, or None when it would need an illegal cut. ``cuts`` stands in for the
    member cuts where the caller has already counted them."""
    midz = (a.z + b.z) / 2.0
    length_m = abs(b.x - a.x) + abs(b.y - a.y) + abs(b.z - a.z)
    if length_m <= 0:
        return None
    length_ft = length_m / 0.3048
    vertical = axis == "z"

    lo, hi = ((min(a.x, b.x), max(a.x, b.x)) if axis == "x"
              else (min(a.y, b.y), max(a.y, b.y)) if axis == "y"
              else (a.x, a.x))
    station = a.y if axis == "x" else a.x
    corridor = (None if vertical
                else space.corridor_at(axis, station, lo, hi, midz))

    if cuts is None:
        cuts = ({} if space.members is None else
                space.members.cuts((a.x, a.y, a.z), (b.x, b.y, b.z), axis,
                                   band=space.plan_band))
        if cuts is None:
            return None  # an illegal bore, notch or plate cut: not a lane

    rooms, bay = room_lengths(soft, a, b, space.radius_m)

    rack = corridor is not None and corridor.kind == "rack"
    cost = space.cost.segment_cost(
        length_ft, vertical=vertical, corridor=corridor is not None and not rack,
        rack=rack, rooms=rooms)
    terms = {"travel_in": space.cost.travel(length_ft, vertical=vertical)}
    if corridor is not None:
        terms["rack_in" if rack else "corridor_in"] = -space.cost.discount(
            length_ft, terms["travel_in"], corridor=not rack, rack=rack)
    if rooms:
        terms["room_in"] = sum(ft * space.cost.room_penalty(occ) for ft, occ in rooms)
    if bay is not None and space.cost.exterior_bay_in(bay, length_ft):
        terms[f"exterior_{bay}_in"] = space.cost.exterior_bay_in(bay, length_ft)
        cost += terms[f"exterior_{bay}_in"]
    for kind, count in cuts.items():
        price = count * space.cost.cut_cost(kind)
        name = _CUT_TERMS[kind]
        terms[name] = terms.get(name, 0.0) + price
        cost += price
    return cost, terms, (corridor.tag if corridor is not None else None)


#: ``--explain`` term per member-cut kind.
_CUT_TERMS = {"stud": "bore_stud_in", "plate": "plate_cut_in", "plate_tie": "plate_cut_in",
              "joist": "bore_joist_in", "engineered": "bore_engineered_in",
              "unpublished": "bore_unpublished_in"}
