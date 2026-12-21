"""A truss attic, read as the ceilings under it (decision #173).

A truss roof's bottom chord is a ceiling only where a room hangs one: an open garage under the
same trusses has no attic at all. So an attic is the storey's flat ceilings (closed across the
interior walls between them) inside the trussed roofs' footprints, split into connected
regions; each region is its own attic and needs its own way in.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shapely.geometry import Polygon

from typehaus.resolve.framing.profiles import truss_chord_depth_m
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.overlay import difference, intersection, union_all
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


def _parts(geometry: Any) -> list[Any]:
    if geometry.is_empty:
        return []
    if isinstance(geometry, Polygon):
        return [geometry]
    return [g for g in getattr(geometry, "geoms", ()) if isinstance(g, Polygon)]


def attic_regions(model: ResolvedModel, storey: str) -> list[AtticRegion]:
    """Each connected attic over ``storey``'s ceilings, with the trussed roofs over it."""
    roofs = trussed_roofs(model, storey)
    boards = [Polygon(c.outline) for c in model.ceilings
              if c.storey == storey and c.z0_m is not None and len(c.outline) >= 3]
    if not roofs or not boards:
        return []
    closed = union_all([b.buffer(_BRIDGE_M, join_style=2) for b in boards]) \
        .buffer(-_BRIDGE_M, join_style=2)
    under = intersection(closed, union_all([Polygon(r.footprint) for r in roofs]))
    out = []
    for part in _parts(under):
        if part.area < _MIN_REGION_M2:
            continue
        over = tuple(r.tag for r in roofs
                     if intersection(part, Polygon(r.footprint)).area >= _MIN_REGION_M2)
        out.append(AtticRegion(part, over))
    return out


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
