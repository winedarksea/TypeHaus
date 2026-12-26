"""``--fixture`` and ``--unconnected``: the tie at a drain's nearest vertex, or anywhere along
the drain, whichever comes out cheaper.

Both are searched and compared on the whole price (the drain, its cleanouts and its vent), so
an answer is never worse than the vertex tie's. docs/routing.md."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

Outcome = tuple[list, list[str], list[str], list]


def cheaper_tie(propose: Callable[..., Outcome], model: Any, targets: list[str]
                ) -> Outcome:
    """``propose(target, given)`` over both kinds of tie for each target, the better kept."""
    out: Outcome = ([], [], [], [])
    for target in targets:
        for held, more in zip(out, _one(propose, model, target), strict=True):
            held.extend(more)
    return out


def _one(propose: Callable[..., Outcome], model: Any, target: str) -> Outcome:
    from typehaus.cli.route_support import fixture_line_ends

    vertex = propose(target, {})
    last = None
    for ends in fixture_line_ends(model, target):
        last = propose(target, {target: ends})
        if last[0]:
            break
    if last is None:
        return vertex
    if last[0]:
        if vertex[0] and price(vertex[0]) <= price(last[0]) + 1e-6:
            return vertex
        x, y, z = last[0][0][0].points[-1]
        saved = (f', {price(vertex[0]) - price(last[0]):.0f}" cheaper than to its nearest '
                 "vertex" if vertex[0] else "")
        last[2].append(f"{target}: ties in part way along the drain, at "
                       f"({x / 0.3048:.2f}, {y / 0.3048:.2f}) ft{saved}")
        return last
    if vertex[0]:
        return vertex
    if vertex[3] and not vertex[3][0].total_nodes:
        return last  # no vertex to search to: the line's refusal is the only one there is
    spent = any("a budget, not a proof" in line for line in last[1])
    vertex[2].append(f"{target}: anywhere along the drain was tried too, and "
                     + ("its search stopped at its budget: not a proof there is none"
                        if spent else "refused"))
    return vertex


def price(proposals: list) -> float:
    """The cheapest alternative's whole cost: a drain with the vent of its own suffix."""
    totals: dict[str, float] = {}
    for made, _storey in proposals:
        suffix = made.tag.rsplit("-PROPOSED", 1)[-1]
        totals[suffix] = totals.get(suffix, 0.0) + made.cost
    return min(totals.values())
