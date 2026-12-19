"""Asphalt-shingle accessories off the house's ``RoofingStandard`` (``[roofing]``).

The shingle and underlayment fields bill in ``envelope_layers``, and drip edge and ridge cap
in ``edge_trim``; this adds what no layer carries: the eave ice barrier (R905.1.2), starter
strip, ridge vent and roofing nails. One row per (roof, item); ``unit`` says SF, LF or EA.
"""

from __future__ import annotations

import math

from typehaus.model.enums import LayerFunction
from typehaus.model.spatial import Roof
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_edge_geometry import roof_edge_runs, roof_ridge_run
from typehaus.resolve.roof_geometry import roof_slope_factor
from typehaus.resolve.roof_vent_paths import roofing_standard

_FT = 0.3048
_SF = _FT * _FT


def _shingle(library, roof: Roof):
    layers = getattr(library.resolve_assembly(roof.assembly), "layers", ())
    for layer in layers:
        material = library.material(layer.material_ref)
        if layer.function is LayerFunction.CLADDING and getattr(material, "shingle", None):
            return material
    return None


def roofing_rows(model: ResolvedModel) -> list[dict[str, object]]:
    plan = model.plan
    standard = roofing_standard(plan)
    rows: list[dict[str, object]] = []
    for resolved in model.roofs:
        roof = plan.by_tag(resolved.tag)
        material = _shingle(plan.library, roof) if isinstance(roof, Roof) else None
        if material is None or standard is None:
            continue
        eave_m = sum(math.dist(run.p0, run.p1) for run in roof_edge_runs(resolved)
                     if run.is_eave)

        def row(item, product, quantity, unit, basis, tag=roof.tag):
            rows.append({"roof": tag, "item": item, "material": product,
                         "quantity": quantity, "unit": unit, "basis": basis})

        if standard.ice_barrier_required and standard.ice_barrier_material:
            overhang = roof.overhang.meters if roof.overhang is not None else 0.0
            reach = max(standard.ice_barrier_up_slope.meters,
                        (overhang + standard.ice_barrier_inside_wall.meters)
                        * roof_slope_factor(resolved))
            row("ice_barrier", standard.ice_barrier_material,
                round(eave_m * reach / _SF, 1), "SF",
                f"{eave_m / _FT:.1f} LF of eave x {reach / 0.0254:.0f}\" up the slope (R905.1.2)")
        if standard.starter_strip_material:
            row("starter_strip", standard.starter_strip_material, round(eave_m / _FT, 1), "LF",
                "every eave")
        ridge = roof_ridge_run(resolved)
        if ridge is not None and standard.ridge_vent_material:
            length = math.dist(ridge.p0, ridge.p1)
            row("ridge_vent", standard.ridge_vent_material, round(length / _FT, 1), "LF",
                "the ridge run")
        spec = material.shingle
        area = resolved.surface_area_m2
        if (standard.nail_material and spec.nails_per_shingle and spec.exposure is not None
                and spec.width is not None):
            shingles = math.ceil(area / (spec.exposure.meters * spec.width.meters))
            row("roofing_nails", standard.nail_material, shingles * spec.nails_per_shingle, "EA",
                f"{shingles} shingles x {spec.nails_per_shingle} nails (R905.2.6)")
    return rows
