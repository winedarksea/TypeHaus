"""The sloped sill pan under a flashed window or door: membrane, tapered shim, back and end dams."""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.resolve.door_sill_pan import sill_pan_across_ro
from typehaus.resolve.exterior_door_sill import pan_rise_profile
from typehaus.resolve.flashing_config import FlashingConfig
from typehaus.resolve.geometry_ir import GMesh
from typehaus.resolve.sheet_geometry import combine_sheets

if TYPE_CHECKING:
    from typehaus.resolve.opening_flashing import OpeningFlashingFrame


def sill_pan(frame: OpeningFlashingFrame, outlet: float, lo: float, width: float,
             seat: float, cfg: FlashingConfig, *, end_dam_stop: float | None = None,
             outlet_lip: float = 0.0, drip=None,
             ro_face: float | None = None) -> list[tuple[str, str, str, GMesh]]:
    """A sloped pan on a tapered shim, its back dam turned up a rigid strip.

    A window pan behind metal trim discharges at the mount plane, behind the cladding; a
    door's, and a cased or trimless window's, runs past the cladding to a drip. ``drip`` is an
    outie window's ``(bottom z, extra legs)``: the down leg coats the sill course to its bottom.
    ``ro_face`` (a ``pan_across_ro`` door) stops the slope there; the pan runs level beyond.
    """
    dam = frame.back + cfg.back_dam_strip_m
    profile = pan_rise_profile(dam, outlet, ro_face, cfg.drainage_slope)
    if len(profile) == 3:
        return sill_pan_across_ro(frame, outlet, lo, width, seat, cfg, profile,
                                  end_dam_stop, outlet_lip, drip)
    fall = (outlet - dam) * cfg.drainage_slope
    # The shim stands on what is there: the buck's front edge, or the sheathing face.
    support = min(outlet, frame.mount)
    rise = (outlet - support) * cfg.drainage_slope
    shim = ((dam, seat), (support, seat),
            *(((support, seat + rise),) if rise > 1e-9 else ()), (dam, seat + fall))
    support_meshes = [
        frame.section(lo, ((frame.back, seat), (dam, seat), (dam, seat + cfg.back_dam_m),
                           (frame.back, seat + cfg.back_dam_m)), width, 1.0),
        frame.section(lo, shim, width, 1.0),
    ]
    pan_meshes = [frame.leg(lo, width, a, b, cfg.sill_membrane_m)
                  for a, b in (
                      ((dam, seat + cfg.back_dam_m), (dam, seat + fall)),
                      ((dam, seat + fall), (outlet, seat)),
                      ((outlet, seat), (outlet, drip[0] if drip else seat - cfg.pan_drop_m)))]
    pan_meshes += drip[1] if drip else []
    for station, sign in ((lo, 1.0), (lo + width, -1.0)):
        if end_dam_stop is None:
            profile = ((dam, seat + fall), (outlet, seat),
                       (outlet, seat + cfg.end_dam_m), (dam, seat + cfg.end_dam_m))
        else:
            # Full-height upstands are buried behind the returns. Beyond them a low
            # edge lip stays below the walking plate; a six-inch fin at the drip is exposed.
            lip_top = seat + (outlet - end_dam_stop) * cfg.drainage_slope + outlet_lip
            stop_bottom = seat + (outlet - end_dam_stop) * cfg.drainage_slope
            pan_meshes.append(frame.section(station, (
                (end_dam_stop, stop_bottom), (outlet, seat),
                (outlet, seat + outlet_lip), (end_dam_stop, lip_top)),
                cfg.sill_membrane_m, sign))
            profile = ((dam, seat + fall), (end_dam_stop, stop_bottom),
                       (end_dam_stop, seat + cfg.end_dam_m), (dam, seat + cfg.end_dam_m))
        pan_meshes.append(frame.section(station, profile, cfg.sill_membrane_m, sign))
    return [("sill", "opening_sill_pan", cfg.membrane_material, combine_sheets(pan_meshes)),
            ("sill-support", "opening_sill_pan", cfg.sill_shim_material,
             combine_sheets(support_meshes))]
