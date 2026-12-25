"""A truss attic, read as the ceilings under it (decision #173).

A truss roof's bottom chord is a ceiling only where a room hangs one: an open garage under the
same trusses has no attic at all. So an attic is the storey's flat ceilings (closed across the
interior walls between them) inside the trussed roofs' footprints, split into connected
regions; each region is its own attic and needs its own way in. Under rafters the same holds
of a flat ceiling hung below them (``rafter_attics``); a room that follows the roof has none.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shapely.geometry import Polygon

from typehaus.resolve.coatings import layer_depth_m
from typehaus.resolve.framing.profiles import truss_chord_depth_m
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.overlay import difference, intersection, polygons, union_all
from typehaus.resolve.roof_geometry import (
    roof_headroom_region,
    roof_is_trussed,
    roof_structure_framing,
    roof_underside_depth_m,
)

#: Half the widest interior wall a ceiling closes across (a 2x6 wall and two boards, ~7").
_BRIDGE_M = 0.15
#: Under this much ceiling, a roof hangs none: a lapped footprint edge over a wall top.
_MIN_REGION_M2 = 0.1
#: The strip where a flat meets the notched rafters at the plate, and a share of the plan too
#: small to be a sloped ceiling.
_EDGE_M = 0.1
_SLIVER = 0.01


@dataclass(frozen=True)
class AtticRegion:
    polygon: Any  # shapely Polygon
    roofs: tuple[str, ...]


def trussed_roofs(model: ResolvedModel, storey: str) -> list[ResolvedRoof]:
    return [r for r in model.roofs if r.storey == storey and r.footprint
            and roof_is_trussed(model, r)]


def attic_floor_z(model: ResolvedModel, roof: ResolvedRoof) -> float | None:
    """Top of the bottom chord: the plate the truss bears on plus the chord's depth."""
    spec = roof_structure_framing(model, roof)
    if spec is None or roof.bearing_z_m is None:
        return None
    return roof.bearing_z_m + truss_chord_depth_m(spec)


def attic_regions(model: ResolvedModel, storey: str) -> list[AtticRegion]:
    """Each connected attic over ``storey``'s ceilings, with the trussed roofs over it."""
    roofs = trussed_roofs(model, storey)
    boards = [Polygon(c.outline) for c in model.ceilings
              if c.storey == storey and c.z0_m is not None and len(c.outline) >= 3]
    if not roofs or not boards:
        return []
    return [AtticRegion(part, over) for part, over in _connected(boards, roofs)]


def _connected(boards: list[Any], roofs: list[ResolvedRoof],
               ) -> list[tuple[Any, tuple[str, ...]]]:
    """The boards closed across their walls and split into parts, with the roofs over each."""
    closed = union_all([b.buffer(_BRIDGE_M, join_style=2) for b in boards]) \
        .buffer(-_BRIDGE_M, join_style=2)
    under = intersection(closed, union_all([Polygon(r.footprint) for r in roofs]))
    out = []
    for part in polygons(under):
        if part.area < _MIN_REGION_M2:
            continue
        over = tuple(r.tag for r in roofs
                     if intersection(part, Polygon(r.footprint)).area >= _MIN_REGION_M2)
        out.append((part, over))
    return out


@dataclass(frozen=True)
class RafterAttic:
    """One attic over flat ceilings hung under rafters."""

    polygon: Any  # shapely Polygon
    roofs: tuple[str, ...]
    framing_z_m: float  # bottom of the ceiling framing
    floor_z_m: float  # its top, where the model draws ceiling joists


def rafter_attics(model: ResolvedModel, storey: str,
                  roofs: list[ResolvedRoof]) -> list[RafterAttic]:
    """Each connected attic over ``storey``'s flat ceilings under its rafter ``roofs``.

    A flat ceiling is a level board, or the flat of a ``FollowRoof(flat_at=...)`` room where
    the slope has risen past it.
    """
    flats: list[tuple[Any, float]] = []
    for ceiling in model.ceilings:
        if ceiling.storey != storey or len(ceiling.outline) < 3:
            continue
        board = Polygon(ceiling.outline)
        if ceiling.z1_m is not None:
            flats.append((board, ceiling.z1_m))
        elif (capped := capped_flat(model, ceiling, roofs)) is not None:
            flats.append((intersection(board, capped[0]), capped[1]))
    flats = [(board, z) for board, z in flats if not board.is_empty]
    out = []
    for part, over in _connected([board for board, _z in flats], roofs) if flats else ():
        bottom = min(z for board, z in flats if intersection(part, board).area > 0)
        joists = [m.z1_m for roof in roofs if roof.tag in over for m in roof.members
                  if m.child_key.startswith("ceiling-joist-")]
        out.append(RafterAttic(part, over, bottom, max(joists, default=bottom)))
    return out


def capped_flat(model: ResolvedModel, ceiling: Any,
                 roofs: list[ResolvedRoof]) -> tuple[Any, float] | None:
    """``(where the flat hangs, its framing's bottom)`` under a ``flat_at`` cap, else None."""
    follows = getattr(model.plan.by_tag(ceiling.room_ref), "ceiling", None)
    flat_at = getattr(follows, "flat_at", None)
    roof = next((r for r in roofs if r.tag == getattr(follows, "roof_ref", None)), None)
    depth = None if roof is None else roof_underside_depth_m(model, roof, ceiling.room_ref)
    if flat_at is None or roof is None or depth is None:
        return None
    storey = next(s for s in model.plan.storeys if s.tag == ceiling.storey)
    face = storey.elevation.meters + flat_at.meters
    lining = sum(layer_depth_m(model.plan.library, layer) for layer in ceiling.layers)
    return roof_headroom_region(roof, face, depth), face + lining


def flat_pieces(model: ResolvedModel) -> dict[tuple[str, str, str], list[Any]]:
    """``(FollowRoof.flat_assembly, storey, roof)`` -> the plan its fill covers, closed over the
    partitions.

    A truss roof whose own assembly fills its bottom chords is left out: that fill is the one
    over the flat.
    """
    boards: dict[tuple[str, str, str], list[Any]] = {}
    for ceiling in model.ceilings:
        follows = getattr(model.plan.by_tag(ceiling.room_ref), "ceiling", None)
        ref = getattr(follows, "flat_assembly", None)
        capped = capped_flat(model, ceiling, model.roofs) if ref else None
        if capped is None:
            continue
        roof = next(r for r in model.roofs if r.tag == follows.roof_ref)
        if roof_is_trussed(model, roof) and truss_fills(model, roof):
            continue
        boards.setdefault((ref, ceiling.storey, roof.tag), []).append(
            intersection(Polygon(ceiling.outline), capped[0]))
    return {key: [part for part, _ in _connected(faces, model.roofs)]
            for key, faces in boards.items()}


def flat_assembly_areas_m2(model: ResolvedModel) -> dict[str, float]:
    """``FollowRoof.flat_assembly`` -> plan area its fill covers."""
    areas: dict[str, float] = {}
    for (ref, _storey, _roof), parts in flat_pieces(model).items():
        areas[ref] = areas.get(ref, 0.0) + sum(part.area for part in parts)
    return areas


def slope_share(model: ResolvedModel, roof: ResolvedRoof) -> float:
    """How much of the heated plan under ``roof`` has the roof itself for its lid: 1.0 with no
    ``flat_assembly`` under it, 0.0 over a cold attic whose flat ceiling closes every room."""
    flats = [part for (_ref, storey, _roof), parts in flat_pieces(model).items()
             if storey == roof.storey for part in parts]
    heated = [Polygon(r.clear_face) for r in model.rooms
              if r.storey == roof.storey and r.conditioned and len(r.clear_face) >= 3]
    if not flats or not heated:
        return 1.0
    under = intersection(union_all(heated), Polygon(roof.footprint))
    if under.is_empty:
        return 1.0
    left = difference(under, union_all(flats).buffer(_EDGE_M, join_style=2)).area / under.area
    return left if left > _SLIVER else 0.0


def rafter_attic_area_m2(model: ResolvedModel, attic: RafterAttic, height_m: float) -> float:
    """Area with ``height_m`` from the attic's floor to the rafters' underside."""
    total, taken = 0.0, Polygon()
    for roof in (r for r in model.roofs if r.tag in attic.roofs):
        part = difference(intersection(attic.polygon, Polygon(roof.footprint)), taken)
        taken = union_all([taken, part])
        tall = roof_headroom_region(roof, attic.floor_z_m,
                                    height_m + (roof_underside_depth_m(model, roof) or 0.0))
        if not tall.is_empty:
            total += intersection(part, tall).area
    return total


def region_area_at_height_m2(model: ResolvedModel, region: AtticRegion,
                             height_m: float) -> float | None:
    """Area with ``height_m`` from the chord tops to the roof framing's underside.

    None when a roof over it has no bearing or framing to measure from. Each point counts
    under one roof: an overlap of two footprints is not two attics.
    """
    total, taken = 0.0, Polygon()
    for tag in region.roofs:
        roof = next(r for r in model.roofs if r.tag == tag)
        floor_z, depth = attic_floor_z(model, roof), roof_underside_depth_m(model, roof)
        if floor_z is None or depth is None:
            return None
        part = difference(intersection(region.polygon, Polygon(roof.footprint)), taken)
        taken = union_all([taken, part])
        tall = roof_headroom_region(roof, floor_z, height_m + depth)
        if not tall.is_empty:
            total += intersection(part, tall).area
    return total


def truss_fills(model: ResolvedModel, roof: ResolvedRoof) -> list[tuple[Any, float]]:
    """``(CavityFill, depth m)`` on the roof's truss layer: the loose fill on its chords."""
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    spec = roof_structure_framing(model, roof)
    layer = next((ly for ly in (assembly.layers if assembly else ())
                  if spec is not None and ly.framing is spec), None)
    if layer is None:
        return []
    return [(f, (f.thickness or layer.thickness).meters) for f in layer.cavity_fills]
