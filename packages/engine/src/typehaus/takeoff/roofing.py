"""Asphalt-shingle accessories off the house's ``RoofingStandard`` (``[roofing]``).

The shingle and underlayment fields bill in ``envelope_layers``, and drip edge and ridge cap
in ``edge_trim``; this adds what no layer carries: the eave ice barrier (R905.1.2), starter
strip, ridge vent and roofing nails, and the valley lining, its ice band, step flashing
and aprons at a dormer's junctions (``resolve/roof_flashing.py``). One row per (roof, item);
``unit`` says SF, LF or EA.
"""

from __future__ import annotations

import math

from typehaus.model.enums import LayerFunction
from typehaus.model.spatial import Roof
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_edge_geometry import roof_edge_runs, roof_ridge_run
from typehaus.resolve.roof_flashing import roof_flashings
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
        exposure = spec.exposure.meters if spec.exposure is not None else None
        _flashing_rows(model, standard, resolved.tag, exposure, row)
    return rows


def _flashing_rows(model, standard, tag, exposure, row) -> None:
    """Valley lining and its ice band, step flashing and aprons at the roof's junctions."""
    found = [f for f in roof_flashings(model, exposure) if f.roof == tag]
    valley = sum(f.length_m for f in found if f.kind == "valley")
    if valley and standard.valley_lining_material:
        row("valley_lining", standard.valley_lining_material, round(valley / _FT, 1), "LF",
            "every valley, along the slope (R905.2.8.2)")
    band = standard.valley_ice_band_width
    if valley and band is not None and standard.ice_barrier_material:
        row("valley_ice_band", standard.ice_barrier_material,
            round(valley * band.meters / _SF, 1), "SF",
            f"{valley / _FT:.1f} LF of valley x {band.meters / 0.0254:.0f}\" band")
    steps = sum(f.count for f in found if f.kind == "step")
    if steps and standard.flashing_material:
        row("step_flashing", standard.flashing_material, steps, "EA",
            "one per shingle course up each sidewall (R905.2.8.3)")
    apron = sum(f.length_m for f in found if f.kind == "apron")
    if apron and standard.flashing_material:
        row("apron_flashing", standard.flashing_material, round(apron / _FT, 1), "LF",
            "each front wall (R905.2.8.4)")
    kickouts = sum(f.count for f in found if f.kind == "kickout")
    if kickouts and standard.flashing_material:
        row("kickout_flashing", standard.flashing_material, kickouts, "EA",
            "each eave that ends on a sidewall (R903.2.1)")
