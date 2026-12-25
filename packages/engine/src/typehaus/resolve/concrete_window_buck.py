"""A window in a bare concrete wall: cast-in buck, sill pan, wrap and head bar (decision #172).

A foundation wall has no cladding, so ``opening_flashing_frame`` finds no face and the unit
had no seat. Here a treated 2x buck is cast into the formed opening (its inner face IS the
rough opening, so the unit keeps its size), a sloped pan with a back dam seats the unit, a
self-adhered membrane wraps the buck face onto the waterproofing, and a termination bar
closes the dimple board where it is cut over the head. The parts draw through
``flashing_solid`` and bill in ``[window_wells]``.
"""

from __future__ import annotations

from dataclasses import replace

from typehaus.quantities import inch
from typehaus.resolve.assembly_material import is_concrete
from typehaus.resolve.flashing_config import FLASHING, FlashingConfig
from typehaus.resolve.flashing_solids import flashing_solid
from typehaus.resolve.model import ResolvedModel, ResolvedOpening, ResolvedSolid, ResolvedWall

BUCK_M = inch(1.5).meters  # a 2x on the flat
BUCK_MATERIAL = "pt-syp"
MEMBRANE_MATERIAL = "self-adhered-flashing"
BAR_MATERIAL = "aluminum-extrusion"
BAR_PRODUCT, SCREW_PRODUCT = "PROD-TERMINATION-BAR", "PROD-CONCRETE-SCREW"
_BAR_H, _BAR_T, _BAR_LAP = inch(1).meters, inch(0.125).meters, inch(2).meters


def concrete_window_frame(model: ResolvedModel, wall: ResolvedWall, opening):
    """The seat frame of a window in an unclad concrete wall, or None."""
    from typehaus.resolve.opening_flashing import OpeningFlashingFrame, frame_axes

    if opening is None or opening.kind != "window":
        return None
    layers = [layer for layer in wall.depth_layers() if layer.polygon]
    if not layers or any(layer.function == "cladding" for layer in layers):
        return None
    concrete = [layer for layer in layers if layer.function == "structure"
                and is_concrete(model.plan, layer.material_ref)]
    if not concrete:
        return None
    _o, _a, _w, probe = frame_axes(wall, 1.0)
    sign = 1.0 if sum(probe(layers[-1])) / len(layers[-1].polygon) \
        >= sum(probe(layers[0])) / len(layers[0].polygon) else -1.0
    origin, along, outward, extent = frame_axes(wall, sign)
    back, mount = min(extent(concrete[-1])), max(extent(concrete[-1]))
    wet = [layer for layer in layers if "water" in (layer.control or ())]
    if not wet:  # an interior concrete wall has no weather face to flash
        return None
    return OpeningFlashingFrame(origin, along, outward, back, max(extent(wet[-1])), mount,
                                max(extent(layers[-1])), False)


def fallback_frame(model: ResolvedModel, wall: ResolvedWall, opening):
    """``(frame, mount)`` for a window ``opening_flashing_frame`` cannot seat."""
    from typehaus.resolve.veneer_window_frame import veneer_backed_frame

    frame = veneer_backed_frame(model, wall, opening)
    if frame is not None:
        return frame, "veneer"
    return concrete_window_frame(model, wall, opening), None


def _box(frame, s0: float, s1: float) -> list[tuple[float, float]]:
    return [frame.point(s, d, 0.0)[:2] for s, d in ((s0, frame.back), (s1, frame.back),
                                                    (s1, frame.mount), (s0, frame.mount))]


def concrete_buck_solids(model: ResolvedModel, wall: ResolvedWall, opening: ResolvedOpening,
                         cfg: FlashingConfig = FLASHING) -> list[ResolvedSolid]:
    from typehaus.resolve.opening_flashing import opening_flashing_meshes

    frame = concrete_window_frame(model, wall, opening)
    if frame is None:
        return []
    cfg = replace(cfg, membrane_material=MEMBRANE_MATERIAL)
    out = []
    for key, category, material, mesh in opening_flashing_meshes(wall, opening, frame, cfg,
                                                                 model=model):
        if key == "head":  # no metal drip on a bare wall: the termination bar below
            continue
        out.append(flashing_solid(
            uid=f"{opening.uid}-flashing-{key}", tag=f"{opening.tag}-FLASH-{key.upper()}",
            storey=wall.storey, category=category, mesh=mesh, material=material,
            host_ref=opening.tag))
    lo = opening.center_along_m - opening.width_m / 2
    hi = lo + opening.width_m
    sill = wall.base_ref_z_m + opening.sill_m
    head = sill + opening.height_m
    pieces = (("sill", lo - BUCK_M, hi + BUCK_M, sill - BUCK_M, sill),
              ("head", lo - BUCK_M, hi + BUCK_M, head, head + BUCK_M),
              ("jamb-l", lo - BUCK_M, lo, sill, head), ("jamb-r", hi, hi + BUCK_M, sill, head))
    for key, s0, s1, z0, z1 in pieces:
        length = (s1 - s0) if key in ("sill", "head") else (z1 - z0)
        out.append(ResolvedSolid(
            uid=f"{opening.uid}-buck-{key}", tag=f"{opening.tag}-BUCK-{key.upper()}",
            storey=wall.storey, category="opening_buck", outline=_box(frame, s0, s1),
            z0_m=z0, z1_m=z1, material=BUCK_MATERIAL, product=SCREW_PRODUCT, derived=True,
            host_ref=opening.tag, trim_length_m=length))
    if any(w.cast is not None and w.opening_tag == opening.tag for w in model.window_wells):
        return out  # no drainage board over the head inside a cast court (#191)
    s0, s1 = lo - _BAR_LAP, hi + _BAR_LAP
    bar = [frame.point(s, d, 0.0)[:2] for s, d in ((s0, frame.clad), (s1, frame.clad),
                                                   (s1, frame.clad + _BAR_T),
                                                   (s0, frame.clad + _BAR_T))]
    z0 = head + BUCK_M + _BAR_LAP
    out.append(ResolvedSolid(
        uid=f"{opening.uid}-termination-bar", tag=f"{opening.tag}-TERM-BAR", storey=wall.storey,
        category="opening_termination_bar", outline=bar, z0_m=z0, z1_m=z0 + _BAR_H,
        material=BAR_MATERIAL, product=BAR_PRODUCT, derived=True, host_ref=opening.tag,
        trim_length_m=s1 - s0))
    return out
