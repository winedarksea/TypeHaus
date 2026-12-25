"""Asphalt-shingle accessories off the house's ``RoofingStandard`` (``[roofing]``).

The shingle and underlayment fields bill in ``envelope_layers``, and drip edge and ridge cap
in ``edge_trim``; this adds what no layer carries: the eave ice barrier (R905.1.2), starter
strip, ridge vent and roofing nails, and the valley lining, its ice band, step flashing and
aprons at a dormer's junctions (``resolve/roof_flashing.py``). The eave vent baffles bill for
any roofing. One row per (roof, item); ``unit`` says SF, LF or EA.
"""

from __future__ import annotations

import math

from typehaus.model.enums import LayerFunction
from typehaus.model.spatial import Roof
from typehaus.quantities import M_PER_FT
from typehaus.resolve.ice_barrier import ice_barrier_reach_m
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_edge_geometry import roof_edge_runs
from typehaus.resolve.roof_flashing import roof_flashings
from typehaus.resolve.roof_shingle_ridge import shingle_ridge_layout
from typehaus.resolve.roof_vent_paths import baffled_bays, roofing_standard

_SF = M_PER_FT * M_PER_FT


def shingled_roofs(model: ResolvedModel) -> list[tuple]:
    """``(resolved roof, authored roof, shingle material)`` for every roof laid in shingles."""
    found = []
    for resolved in model.roofs:
        roof = model.plan.by_tag(resolved.tag)
        material = _shingle(model.plan.library, roof) if isinstance(roof, Roof) else None
        if material is not None:
            found.append((resolved, roof, material))
    return found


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
    if standard is None:  # ``takeoff/unmodeled`` says so
        return rows
    for resolved, roof, material in shingled_roofs(model):
        eave_m = sum(math.dist(run.p0, run.p1) for run in roof_edge_runs(resolved)
                     if run.is_eave)

        def row(item, product, quantity, unit, basis, tag=roof.tag):
            rows.append({"roof": tag, "item": item, "material": product,
                         "quantity": quantity, "unit": unit, "basis": basis})

        if standard.ice_barrier_required and standard.ice_barrier_material:
            reach = ice_barrier_reach_m(standard, roof, resolved)
            row("ice_barrier", standard.ice_barrier_material,
                round(eave_m * reach / _SF, 1), "SF",
                f"{eave_m / M_PER_FT:.1f} LF of eave x {reach / 0.0254:.0f}\" up the slope "
                "(R905.1.2)")
        if standard.starter_strip_material:
            row("starter_strip", standard.starter_strip_material, round(eave_m / M_PER_FT, 1), "LF",
                "every eave")
        _ridge_rows(model, standard, resolved, row)
        spec = material.shingle
        area = resolved.surface_area_m2
        if (standard.nail_material and spec.nails_per_shingle and spec.exposure is not None
                and spec.width is not None):
            shingles = math.ceil(area / (spec.exposure.meters * spec.width.meters))
            row("roofing_nails", standard.nail_material, shingles * spec.nails_per_shingle, "EA",
                f"{shingles} shingles x {spec.nails_per_shingle} nails (R905.2.6)")
        exposure = spec.exposure.meters if spec.exposure is not None else None
        _flashing_rows(model, standard, resolved.tag, exposure, row)
    return rows + _baffle_rows(model, standard)


def _baffle_rows(model, standard) -> list[dict[str, object]]:
    """The eave baffles of every filled truss attic, whatever its roofing."""
    bays = {roof.tag: baffled_bays(model, roof) for roof in model.roofs
            if standard.baffle_material}
    return [{"roof": tag, "item": "vent_baffle", "material": standard.baffle_material,
             "quantity": n * standard.baffles_per_bay, "unit": "EA",
             "basis": f"{n} truss bays at the vented eaves x {standard.baffles_per_bay} (R806.3)"}
            for tag, n in bays.items() if n]


def _ridge_rows(model, standard, resolved, row) -> None:
    """The vent over its own run, its sticks, and the hip-and-ridge caps end to end."""
    layout = shingle_ridge_layout(model, resolved)
    if layout is None:
        return
    vent = layout.vent
    if vent is not None:
        length = vent[1] - vent[0]
        row("ridge_vent", standard.ridge_vent_material, round(length / M_PER_FT, 1), "LF",
            f"the vent's run, over {(layout.slot[1] - layout.slot[0]) / M_PER_FT:.1f} LF of slot; "
            "stops short of a roof the ridge dies into")
        if standard.ridge_vent_stick_length is not None:
            sticks = math.ceil(length / standard.ridge_vent_stick_length.meters - 1e-9)
            row("ridge_vent_sticks", standard.ridge_vent_material, sticks, "EA",
                f"{standard.ridge_vent_stick_length.meters / 0.0254:.0f} in. sticks, the last torn "
                "to length (3 in. ring shank nails come in the box)")
    if not standard.ridge_cap_material:
        return
    cap_m = layout.length_m
    row("ridge_cap", standard.ridge_cap_material, round(cap_m / M_PER_FT, 1), "LF",
        "the whole ridge, end to end, over the vent")
    if standard.ridge_cap_lf_per_bundle:
        row("ridge_cap_bundles", standard.ridge_cap_material,
            math.ceil(cap_m / M_PER_FT / standard.ridge_cap_lf_per_bundle - 1e-9), "EA",
            f"bundles of {standard.ridge_cap_lf_per_bundle:g} LF (maker's coverage)")
    nail = standard.ridge_nail_material if vent is not None else standard.nail_material
    if nail and standard.ridge_cap_exposure is not None and standard.ridge_cap_nails_per_piece:
        pieces = math.ceil(cap_m / standard.ridge_cap_exposure.meters - 1e-9)
        row("ridge_cap_nails", nail, pieces * standard.ridge_cap_nails_per_piece, "EA",
            f"{pieces} pieces x {standard.ridge_cap_nails_per_piece} (a nail each side)")


def _flashing_rows(model, standard, tag, exposure, row) -> None:
    """Valley lining and its ice band, step flashing and aprons at the roof's junctions."""
    found = [f for f in roof_flashings(model, exposure) if f.roof == tag]
    valley = sum(f.length_m for f in found if f.kind == "valley")
    if valley and standard.valley_lining_material:
        row("valley_lining", standard.valley_lining_material, round(valley / M_PER_FT, 1), "LF",
            "every valley, along the slope (R905.2.8.2)")
    band = standard.valley_ice_band_width
    if valley and band is not None and standard.ice_barrier_material:
        row("valley_ice_band", standard.ice_barrier_material,
            round(valley * band.meters / _SF, 1), "SF",
            f"{valley / M_PER_FT:.1f} LF of valley x {band.meters / 0.0254:.0f}\" band")
    steps = sum(f.count for f in found if f.kind == "step")
    if steps and standard.flashing_material:
        row("step_flashing", standard.flashing_material, steps, "EA",
            "one per shingle course up each sidewall (R905.2.8.3)")
    apron = sum(f.length_m for f in found if f.kind == "apron")
    if apron and standard.flashing_material:
        row("apron_flashing", standard.flashing_material, round(apron / M_PER_FT, 1), "LF",
            "each front wall (R905.2.8.4)")
    kickouts = sum(f.count for f in found if f.kind == "kickout")
    if kickouts and standard.flashing_material:
        row("kickout_flashing", standard.flashing_material, kickouts, "EA",
            "each eave that ends on a sidewall (R903.2.1)")
