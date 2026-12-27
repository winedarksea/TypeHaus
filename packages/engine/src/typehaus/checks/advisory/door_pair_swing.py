"""``advisory.door_pair_swing``: two doors whose leaves sweep the same floor.

``integrity.door_swing_conflict`` compares a leaf with placeables only. House quality, no code.
"""

from __future__ import annotations

from itertools import combinations
from typing import Any

from shapely.geometry import LineString, Polygon

from typehaus.checks._authoring import not_applicable, passed, recommendation
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.resolve.mep_door_swing import door_leaves, leaf_stop_degrees
from typehaus.resolve.opening_hand import passive_leaf_index

_CID = "advisory.door_pair_swing"
_OVERLAP_M2 = 1e-4
#: Half a 1 3/8" slab: the body an open leaf puts in the other's way.
_HALF_LEAF_M = 0.0175


def _swept_leaves(ctx: CheckContext) -> list[tuple[Any, str, float, float, list, list]]:
    """(door, storey, foot z, head z, every leaf ring, the rings in daily use) per door."""
    walls = {wall.tag: wall for wall in ctx.model.walls}
    out = []
    for door in sorted(ctx.model.openings, key=lambda o: o.tag):
        wall = walls.get(door.host_wall)
        if not door.is_door or wall is None or len(door.swing_clearance) < 3:
            continue
        foot = wall.base_ref_z_m + door.sill_m
        leaves = door_leaves(door, wall, ctx.plan.library.door_types)
        word = door.hand.passive_leaf  # resolved: pairs only, None if it names neither jamb
        active = leaves
        if word:
            active = [leaf for i, leaf in enumerate(leaves)
                      if i != passive_leaf_index(word, leaves)]
        out.append((door, wall.storey, foot, foot + door.height_m, leaves, active))
    return out


def _overlapping(leaves_a: list, leaves_b: list) -> list[tuple[Any, Any]]:
    return [(a, b) for a in leaves_a for b in leaves_b
            if Polygon(a).intersection(Polygon(b)).area > _OVERLAP_M2]


def _reach(tag: str, other: str, stops: list[float]) -> str:
    if not stops:
        return f"{tag} opens fully with {other} standing open"
    return f"with {other} standing open, {tag} opens only to about {min(stops):.0f} degrees"


@check(Tier.ADVISORY, _CID)
def door_pair_swing(ctx: CheckContext) -> list[Finding]:
    """Doors on one storey whose leaves sweep the same floor."""
    doors = _swept_leaves(ctx)
    if len(doors) < 2:
        return [not_applicable(_CID, "fewer than two swinging doors")]
    out: list[Finding] = []
    for a, b in combinations(doors, 2):
        (door_a, storey_a, low_a, high_a, all_a, active_a) = a
        (door_b, storey_b, low_b, high_b, all_b, active_b) = b
        if storey_a != storey_b or min(high_a, high_b) <= max(low_a, low_b):
            continue
        hits = _overlapping(active_a, active_b)
        if not hits:
            if _overlapping(all_a, all_b):
                out.append(passed(
                    _CID, f"{door_a.tag} and {door_b.tag} are clear in daily use; they meet "
                    "only when a bolted leaf is opened", (door_a.tag, door_b.tag)))
            continue
        stops_a: list[float] = []
        stops_b: list[float] = []
        for leaf_a, leaf_b in hits:
            for leaf, other, stops in ((leaf_a, leaf_b, stops_a), (leaf_b, leaf_a, stops_b)):
                # The ring is hinge, closed tip, arc: its last point is the tip when open.
                open_leaf = LineString((other[0], other[-1])).buffer(_HALF_LEAF_M)
                if (stop := leaf_stop_degrees(leaf, open_leaf)) is not None:
                    stops.append(stop)
        how = (f"{_reach(door_a.tag, door_b.tag, stops_a)}; "
               f"{_reach(door_b.tag, door_a.tag, stops_b)}" if stops_a or stops_b else
               "each clears the other standing fully open, but they catch if both are part open")
        out.append(recommendation(
            _CID, f"{door_a.tag} and {door_b.tag} swing over the same floor: {how}",
            (door_a.tag, door_b.tag),
            fix="rehang, move or re-hand one door, or accept that they are used one at a time"))
    return out or [passed(_CID, "no two doors swing over the same floor in daily use")]
