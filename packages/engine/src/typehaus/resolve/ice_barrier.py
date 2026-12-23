"""How far a shingle roof's ice barrier reaches (IRC R905.1.2): the check, the bill and the
drawings read it here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.resolve.roof_geometry import roof_slope_factor
from typehaus.resolve.roof_vent_paths import roofing_standard

if TYPE_CHECKING:
    from typehaus.model.roofing import RoofingStandard
    from typehaus.model.spatial import Roof
    from typehaus.resolve.model import ResolvedModel, ResolvedRoof


def ice_barrier_reach_m(standard: RoofingStandard, roof: Roof, resolved: ResolvedRoof) -> float:
    """Metres up the slope from the eave edge."""
    overhang = roof.overhang.meters if roof.overhang is not None else 0.0
    return max(standard.ice_barrier_up_slope.meters,
               (overhang + standard.ice_barrier_inside_wall.meters) * roof_slope_factor(resolved))


def ice_barrier_of(model: ResolvedModel, resolved: ResolvedRoof) -> float | None:
    """The reach on ``resolved``, or None where the roof is not shingled or takes no barrier."""
    standard, roof = roofing_standard(model.plan), model.plan.by_tag(resolved.tag)
    if standard is None or not standard.ice_barrier_required or not standard.ice_barrier_material:
        return None
    library = model.plan.library
    assembly = library.resolve_assembly(roof.assembly) if getattr(roof, "assembly", None) else None
    if not any(getattr(library.material(layer.material_ref), "shingle", None)
               for layer in getattr(assembly, "layers", ())):
        return None
    return ice_barrier_reach_m(standard, roof, resolved)


def ice_barrier_run(model: ResolvedModel, resolved: ResolvedRoof, across: int,
                    out_sign: float) -> tuple[float, float, float] | None:
    """``(roof edge, wall line, upper end)`` of the barrier on the eave facing ``out_sign``
    along plan axis ``across``, metres; None at a rake or where the roof takes none."""
    reach = ice_barrier_of(model, resolved)
    if reach is None or (resolved.form != "hip"
                         and resolved.ridge_direction == ("x", "y")[across]):
        return None
    roof = model.plan.by_tag(resolved.tag)
    at = [p[across] for p in resolved.footprint]
    edge = max(at) if out_sign > 0 else min(at)
    overhang = roof.overhang.meters if roof.overhang is not None else 0.0
    return edge, edge - out_sign * overhang, edge - out_sign * reach / roof_slope_factor(resolved)
