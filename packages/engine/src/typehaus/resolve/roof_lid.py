"""How much of the heated plan under a roof has the roof itself for its lid.

A ``FollowRoof(flat_assembly=...)`` closes its room below a cold attic; the rest of the heated
plan, on any storey, is lidded by the rafters: a room that follows the roof, and heated space
with no deck over it, whether or not a Room claims it. Rafters over an insulated flat get no
fill of their own: the attic insulation lies on the ceiling (owner, 2026-12-25). A flat with no
insulation closes nothing: the rafters over it keep theirs. A floor deck between storeys is
never read here, so its sound batts are never the thermal layer.

What fills a roof's rafters is answered here alone: ``unfilled_rafter_plan`` says where they
are empty and ``built_assemblies`` what the roof is made of there and elsewhere.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import Polygon

from typehaus.model.assembly import Assembly
from typehaus.model.enums import ControlLayer, LayerFunction
from typehaus.model.refs import FollowRoof
from typehaus.resolve.attic_regions import _BRIDGE_M, capped_flat, flat_pieces
from typehaus.resolve.ceiling_over import ceiling_decks_over, deck_void_face
from typehaus.resolve.conditioned_area import conditioned_floor_area
from typehaus.resolve.envelope_geometry import _wall_body
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.overlay import difference, intersection, union_all
from typehaus.resolve.roof_geometry import roof_bearing_footprint, roof_is_trussed

#: The strip where a flat meets the notched rafters at the plate, and a share of the plan too
#: small to be a sloped ceiling.
_EDGE_M = 0.1
_SLIVER = 0.01
#: Unclaimed space narrower than twice this (3 ft) is a chase, and so narrow a strip of a room
#: left past a deck or an eave is its edge.
_HALF_ROOM_M = 0.4572
#: What a finding adds to an assembly's tag where it grades the empty bays.
EMPTY_BAYS = " where its rafters are empty over an insulated flat ceiling"


def slope_share(model: ResolvedModel, roof: ResolvedRoof) -> float:
    """1.0 with no insulated flat ceiling anywhere under it, 0.0 over a cold attic whose
    insulated flats close every heated space."""
    flats: dict[str, list[Any]] = {}
    for (_ref, storey, _roof), parts in insulated_flats(model).items():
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


def unfilled_rafter_plan(model: ResolvedModel, roof: ResolvedRoof) -> Any:
    """The plan where ``roof``'s rafters stay empty: over each insulated flat, out across the
    walls round it, and out to the eaves where those flats close every heated room. Never over
    another room's ceiling beside them."""
    flats, others, storeys = [], [], set()
    for ceiling in model.ceilings if not roof_is_trussed(model, roof) else ():
        if len(ceiling.outline) < 3:
            continue
        follows = getattr(model.plan.by_tag(ceiling.room_ref), "ceiling", None)
        flat = (capped_flat(model, ceiling, [roof])
                if _insulated(model, getattr(follows, "flat_assembly", None)) else None)
        board = Polygon(ceiling.outline)
        if flat is None:
            others.append((ceiling.storey, board))
        else:
            storeys.add(ceiling.storey)
            flats.append(intersection(board.buffer(_BRIDGE_M, join_style=2), flat[0]))
    if not flats:
        return Polygon()
    closed = slope_share(model, roof) == 0.0
    beside = [board for storey, board in others if storey in storeys]
    return difference(Polygon(roof.footprint) if closed else union_all(flats),
                      union_all(beside))


def rafter_fill_share(model: ResolvedModel, roof: ResolvedRoof) -> float:
    """The share of the bearing plan whose rafter bays carry their assembly's fill."""
    empty, footprint = unfilled_rafter_plan(model, roof), roof_bearing_footprint(model, roof)
    if empty.is_empty or footprint is None:
        return 1.0
    whole = Polygon(footprint)
    return difference(whole, empty).area / whole.area


def built_assemblies(model: ResolvedModel, roof: ResolvedRoof) -> tuple[Assembly, ...]:
    """``roof``'s assembly as built, one for each way its bays are: filled as authored, then
    empty and unlined where an insulated flat below carries the insulation and the board."""
    assembly = model.plan.library.resolve_assembly(roof.assembly) if roof.assembly else None
    if assembly is None:
        return ()
    if not any(layer.cavity_fills for layer in assembly.layers):
        return (assembly,)
    share = rafter_fill_share(model, roof)
    empty = assembly.model_copy(update={"default_lining": (), "layers": tuple(
        layer.model_copy(update={"cavity": None,
                                 "control": layer.control - {ControlLayer.THERMAL}})
        if layer.cavity_fills else layer for layer in assembly.layers)})
    return (assembly,) * (share > 0.0) + (empty,) * (share < 1.0)


def insulated_flats(model: ResolvedModel) -> dict[tuple[str, str, str], list[Any]]:
    """``flat_pieces`` whose assembly insulates: the ones that are the room's thermal lid."""
    return {key: parts for key, parts in flat_pieces(model).items()
            if _insulated(model, key[0])}


def _insulated(model: ResolvedModel, ref: str | None) -> bool:
    assembly = model.plan.library.resolve_assembly(ref) if ref else None
    return any(layer.cavity_fills or layer.function is LayerFunction.INSULATION
               for layer in getattr(assembly, "layers", ()))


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
