"""How much of the heated plan under a roof has the roof itself for its lid.

A ``FollowRoof(flat_assembly=...)`` closes its room below a cold attic; the rest of the heated
plan, on any storey, is lidded by the rafters: a room that follows the roof, and heated space
with no deck over it, whether or not a Room claims it.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import Polygon

from typehaus.model.refs import FollowRoof
from typehaus.resolve.attic_regions import flat_pieces
from typehaus.resolve.ceiling_over import ceiling_decks_over, deck_void_face
from typehaus.resolve.conditioned_area import conditioned_floor_area
from typehaus.resolve.envelope_geometry import _wall_body
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.overlay import difference, intersection, union_all

#: The strip where a flat meets the notched rafters at the plate, and a share of the plan too
#: small to be a sloped ceiling.
_EDGE_M = 0.1
_SLIVER = 0.01
#: Unclaimed space narrower than twice this (3 ft) is a chase, and so narrow a strip of a room
#: left past a deck or an eave is its edge.
_HALF_ROOM_M = 0.4572


def slope_share(model: ResolvedModel, roof: ResolvedRoof) -> float:
    """1.0 with no ``flat_assembly`` ceiling anywhere under it, 0.0 over a cold attic whose
    flat ceilings close every heated space."""
    flats: dict[str, list[Any]] = {}
    for (_ref, storey, _roof), parts in flat_pieces(model).items():
        flats.setdefault(storey, []).extend(parts)
    if not flats:
        return 1.0
    level = {s.tag: s.elevation.meters for s in model.plan.storeys}
    lidded, sloped = [], []
    for storey in level:
        plan = _lidded(model, roof, storey, level)
        if plan.is_empty:
            continue
        lidded.append(plan)
        # a flat upstairs also closes the stair well under it
        over = [part for s, parts in flats.items() if level[s] >= level[storey] for part in parts]
        sloped.append(difference(plan, union_all(over).buffer(_EDGE_M, join_style=2)))
    under = union_all(lidded)
    if under.is_empty:
        return 1.0
    left = union_all(sloped).area / under.area
    return left if left > _SLIVER else 0.0


def _lidded(model: ResolvedModel, roof: ResolvedRoof, storey: str, level: dict[str, float]) -> Any:
    """The storey's heated plan with nothing between it and ``roof``."""
    footprint = Polygon(roof.footprint)
    named, spaces = [], []
    for room in model.rooms:
        if room.storey == storey and room.conditioned and len(room.clear_face) >= 3:
            ceiling = getattr(model.plan.by_tag(room.tag), "ceiling", None)
            follows = isinstance(ceiling, FollowRoof) and ceiling.roof_ref == roof.tag
            (named if follows else spaces).append(Polygon(room.clear_face))
    if level[storey] <= level[roof.storey]:
        # a wing's own roof, under this one's eave
        lower = [Polygon(r.footprint) for r in model.roofs if len(r.footprint) >= 3
                 and level[storey] <= level[r.storey] < level[roof.storey]]
        for space in (*spaces, _unclaimed(model, storey)):
            bare = intersection(_less_decks(model, storey, space), footprint)
            if lower:
                bare = difference(bare, union_all(lower))
            named.append(bare if bare.area > space.area - 1e-6 else _room_sized(bare))
    return intersection(union_all(named), footprint)


def _room_sized(space: Any) -> Any:
    return space.buffer(-_HALF_ROOM_M, join_style=2).buffer(_HALF_ROOM_M, join_style=2)


def _unclaimed(model: ResolvedModel, storey: str) -> Any:
    """Space no Room claims inside the boundary the conditioned floor area is measured to."""
    row = next((r for r in conditioned_floor_area(model).storeys if r.storey == storey), None)
    if row is None:
        return Polygon()
    claimed = [Polygon(r.clear_face) for r in model.rooms
               if r.storey == storey and len(r.clear_face) >= 3]
    bodies = [body for w in model.walls
              if w.storey == storey and (body := _wall_body(w)) is not None]
    return _room_sized(difference(row.polygon, union_all(claimed + bodies)))


def _less_decks(model: ResolvedModel, storey: str, space: Any) -> Any:
    """``space`` less every deck over it, a deck's own openings left open."""
    left = space
    while not left.is_empty:
        before = left
        for _storey, deck in ceiling_decks_over(model.plan, storey, before):
            void = deck_void_face(model.plan, storey, deck)
            cover = (Polygon([p.xy_m for p in deck.outline])
                     if getattr(deck, "outline", ()) else before)
            left = difference(left, cover if void is None else difference(cover, void))
        if left.area >= before.area - 1e-6:
            return before
    return left
