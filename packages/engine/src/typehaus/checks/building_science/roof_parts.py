"""The parts of the lid the block load charges: a roof's own slope, or the flat under it."""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.checks.building_science.energy_scope import _M2_TO_FT2, _polygon_scope_fraction
from typehaus.resolve.attic_regions import flat_pieces
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_lid import slope_share
from typehaus.resolve.roof_planes import own_plan_fraction


@dataclass(frozen=True)
class RoofPart:
    roof: ResolvedRoof
    assembly: str  # what separates the rooms from outdoors here
    area_ft2: float


def roof_parts(model: ResolvedModel, roofs: list[ResolvedRoof],
               scope: dict[str, object] | None) -> list[RoofPart]:
    """Each roof's surface less the share a flat insulated ceiling closes, then those flats."""
    out = []
    for roof in roofs:
        # a dormer's part over its host's deck is already the host's roof
        share = (_polygon_scope_fraction(roof.footprint, roof.storey, scope)
                 * own_plan_fraction(model, roof))
        area = roof.surface_area_m2 * _M2_TO_FT2 * share
        if area > 0.0 and (sloped := slope_share(model, roof)) > 0.0:
            out.append(RoofPart(roof, roof.assembly, area * sloped))
    by_tag = {roof.tag: roof for roof in roofs}
    for (ref, storey, tag), pieces in flat_pieces(model).items():
        area = sum(piece.area * _polygon_scope_fraction(piece.exterior.coords, storey, scope)
                   for piece in pieces)
        if tag in by_tag and area > 0.0:
            out.append(RoofPart(by_tag[tag], ref, area * _M2_TO_FT2))
    return out
