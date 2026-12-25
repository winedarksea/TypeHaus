"""Vent paths of a vented rafter roof: net free area per foot and the space over each bay.

An insulated rafter bay is one path, soffit to ridge. IRC R806.3 keeps at least 1" of air
over the insulation at the vent; that space is the rafter depth less the cavity fills. The
soffit's net free area derives from its material's ``open_area_fraction`` over the panel
width, and the ridge's from the plan's ``RoofingStandard``; an authored ``EaveTrim`` rating
wins. A bay's intake is the soffit's share at the rafter spacing, capped by the baffle.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise

from shapely.geometry import Point, Polygon

from typehaus.model.enums import LayerFunction
from typehaus.model.roofing import FormedRoofTrim, RoofingStandard
from typehaus.model.trim import EaveSoffit
from typehaus.quantities import M_PER_FT, inch
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.framing.roof_gable import ROOF_TRUSS_CATEGORY
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.roof_edge_geometry import roof_edge_runs

#: IRC R806.3: at least 1" of air between the insulation and the deck at the vent.
VENT_SPACE_M = inch(1).meters
VENTED_SOFFIT = "eave-trim:vented-soffit"  # the connection roof_trim stamps on vented panels
_EDGE_REACH_M = inch(12).meters  # a soffit's path may run this far outside the footprint
_LEAST_BAY_M = inch(6).meters  # closer trusses are a pair, not a bay
_IN2_PER_SF = 144.0
_M_PER_IN = 0.0254


@dataclass(frozen=True)
class BayVent:
    space_m: float  # air over the fills, square to the deck
    spacing_m: float  # rafter spacing: one path per bay
    intake_in2: float | None  # the bay's effective intake, or None where unrated


def roofing_standard(plan) -> RoofingStandard | None:
    return plan.standard(RoofingStandard)


def formed_roof_trim(plan) -> FormedRoofTrim:
    standard = roofing_standard(plan)
    return standard.formed_trim if standard is not None else FormedRoofTrim()


def baffle_gap_m(plan) -> float:
    """Air the eave baffle keeps under the deck: the baffle's own channel, else R806.3's 1"."""
    standard = roofing_standard(plan)
    gap = None if standard is None else standard.baffle_air_gap
    return VENT_SPACE_M if gap is None else gap.meters


def attic_fill_depth_m(plan, roof) -> float | None:
    """The loose fill on a truss attic's ceiling, or ``None`` for no fill or no truss."""
    assembly = plan.library.resolve_assembly(roof.assembly) if roof.assembly else None
    fills = [fill for layer in getattr(assembly, "layers", ())
             if layer.function is LayerFunction.STRUCTURE and layer.framing is not None
             and layer.framing.roof_frame == "truss" for fill in layer.cavity_fills]
    return sum(f.thickness.meters for f in fills if f.thickness is not None) or None


def baffled_bays(model, roof) -> int:
    """Truss bays over a vented eave with fill to hold back, both eaves counted (R806.3)."""
    trim = getattr(model.plan.by_tag(roof.tag), "eave_trim", None)
    if trim is None or not trim.soffit_vented or attic_fill_depth_m(model.plan, roof) is None:
        return 0
    along = 0 if roof.ridge_direction == "x" else 1
    stations = sorted({round(m.p0[along], 3) for m in roof.members
                       if m.category == ROOF_TRUSS_CATEGORY and m.truss is not None})
    bays = sum(b - a > _LEAST_BAY_M for a, b in pairwise(stations))
    return bays * sum(run.is_eave for run in roof_edge_runs(roof))


def vented_soffits_by_roof(plan, model) -> dict[str | None, list[EaveSoffit]]:
    """Every free-standing vented ``EaveSoffit``, under the tag of the roof it ventilates.

    Its path runs along that roof's footprint, at the nearest eave height where two roofs
    overlap in plan. ``host_ref`` usually names a deck or a fascia, so it decides only where the
    path meets no roof; a soffit neither places is under ``None``.
    """
    found: dict[str | None, list[EaveSoffit]] = {}
    roofs = [roof for roof in model.roofs if roof.footprint]
    for soffit in plan.all_elements():
        if not isinstance(soffit, EaveSoffit) or not soffit.vented:
            continue
        points = [Point(p.xy_m) for p in soffit.path]
        along = [roof for roof in roofs
                 if all(Polygon(roof.footprint).distance(p) <= _EDGE_REACH_M for p in points)]
        z = soffit.top_elevation.meters
        nearest = min(along, key=lambda roof: abs(roof.eave_z_m - z), default=None)
        if nearest is None:
            nearest = next((roof for roof in roofs if roof.tag == soffit.host_ref), None)
        found.setdefault(nearest.tag if nearest else None, []).append(soffit)
    return found


def soffit_nfa_in2_per_ft(plan, roof, trim) -> float | None:
    """Authored rating, else the vented soffit material's open fraction over its width."""
    if trim.soffit_nfva_in2_per_ft is not None:
        return trim.soffit_nfva_in2_per_ft
    material = plan.library.material(trim.soffit_material) if trim.soffit_material else None
    fraction = getattr(material, "open_area_fraction", None)
    panels = [m for m in roof.members if m.connection == VENTED_SOFFIT]
    if fraction is None or not panels:
        return None
    width_in = min(cross_section(m.profile).width_m for m in panels) / _M_PER_IN
    return fraction * _IN2_PER_SF * width_in / 12.0


def ridge_nfa_in2_per_ft(plan, trim) -> float | None:
    if trim is not None and trim.ridge_vent_nfva_in2_per_ft is not None:
        return trim.ridge_vent_nfva_in2_per_ft
    standard = roofing_standard(plan)
    return None if standard is None else standard.ridge_vent_nfa_in2_per_ft


def bay_vent(model, roof, trim) -> BayVent | None:
    """The vent path through one rafter bay, or ``None`` for a roof with no filled rafter bays."""
    from typehaus.resolve.roof_lid import rafter_fill_share

    plan = model.plan
    assembly = plan.library.resolve_assembly(roof.assembly) if roof.assembly else None
    layer = next((lay for lay in getattr(assembly, "layers", ())
                  if lay.function is LayerFunction.STRUCTURE and lay.framing is not None), None)
    # A truss's fill lies on its bottom chord in an attic void, not in a rafter bay.
    if layer is None or not layer.cavity_fills or layer.framing.roof_frame == "truss":
        return None
    # Insulation on the flat ceiling below leaves the rafters an open attic.
    if rafter_fill_share(model, roof) <= 0.0:
        return None
    depth = layer.thickness.meters
    filled = sum((f.thickness or layer.thickness).meters for f in layer.cavity_fills)
    spacing = (layer.framing.spacing or DEFAULT_SPACING).meters
    soffit = soffit_nfa_in2_per_ft(plan, roof, trim) if trim is not None else None
    share = None if soffit is None else soffit * spacing / M_PER_FT
    standard = roofing_standard(plan)
    cap = None if standard is None else standard.baffle_nfa_in2_per_bay
    intake = share if cap is None or share is None else min(share, cap)
    return BayVent(max(depth - filled, 0.0), spacing, intake)
