"""Receivers around an opening in a hung lap siding (``TrimCondition.OPENING_*``/``DOOR_*``).

Vinyl has no casing: the kit's J-channel takes the siding ends at each jamb and over the
head, and its undersill trim holds the cut course under a window sill (CertainTeed CTS205);
a lineal kit frames the opening in a flat casing whose channel does both.
A door's receivers stand off its brickmould. The head's flashing stays the opening
flashing's own (``resolve/opening_flashing.py``); the J laps over it. Every receiver nails
to the WRB (``hem_depth``). A profiled-metal wall keeps its window-first kit
(``openings.py``, ``doors.py``); a rainscreen's head keeps its drip (``opening_head_drip``).
"""

from __future__ import annotations

from dataclasses import replace

from typehaus.library.trim.catalog import trim_profiles
from typehaus.model.cladding_trim import TrimCondition
from typehaus.resolve.cladding_trim.openings import is_profiled_metal_wall
from typehaus.resolve.cladding_trim.runs import (
    add_horizontal_run,
    add_vertical_run,
    hem_depth,
    kit_faces,
)
from typehaus.resolve.rainscreen_closures import rainscreen_band

_CONDITIONS = {
    "window": (TrimCondition.OPENING_HEAD, TrimCondition.OPENING_JAMB,
               TrimCondition.OPENING_SILL),
    "door": (TrimCondition.DOOR_HEAD, TrimCondition.DOOR_JAMB, None),
}


def _kit(model, wall, condition):
    if condition is None:
        return None
    return next((key for face, key in kit_faces(model, condition) if face.wall.tag == wall.tag),
                None)


def kit_trims_openings(model, wall) -> bool:
    """Whether this wall's openings take the siding kit's receivers (no casing, no drip)."""
    return (_kit(model, wall, TrimCondition.OPENING_JAMB) is not None
            and not is_profiled_metal_wall(model, wall)
            and rainscreen_band(wall.layers) is None)


def resolve_kit_opening_trim(model) -> None:
    """Lay the kit's jamb, head and sill receivers round every window and door it trims."""
    trimmed: set[str] = set()
    for face, _key in list(kit_faces(model, TrimCondition.OPENING_JAMB)):
        wall = face.wall
        if not kit_trims_openings(model, wall):
            continue
        depth = hem_depth(face)
        for opening, lo, hi in face.openings(model):
            keys = [_kit(model, wall, c) for c in _CONDITIONS.get(opening.kind, ())]
            if not keys or keys[1] is None:
                continue
            head_key, jamb_key, sill_key = keys
            placement = opening.doorway.exterior_placement if opening.doorway else None
            casing = placement.specification.casing_width.meters if placement else 0.0
            sill = wall.base_ref_z_m + opening.sill_m
            head = sill + opening.height_m + casing
            lo, hi = lo - casing, hi + casing
            jamb = trim_profiles(model.plan)[jamb_key]
            jamb_width = (jamb.face_in or jamb.section_in[2][0]) * 0.0254
            bottom = max(sill, face.z0)
            for side, station, inward in (("LEFT", lo, -1.0), ("RIGHT", hi, 1.0)):
                add_vertical_run(model, face, trim_profiles(model.plan)[jamb_key], jamb_key,
                                 f"{opening.tag}-TRIM-JAMB-{side}", station, bottom,
                                 min(head, face.z1), inward, depth=depth, host_ref=opening.tag)
            if head_key and head < face.z1:
                add_horizontal_run(model, face, trim_profiles(model.plan)[head_key], head_key,
                                   f"{opening.tag}-TRIM-HEAD", lo - jamb_width,
                                   hi + jamb_width, head, depth=depth, host_ref=opening.tag)
            if sill_key and sill > face.z0:
                # A casing frame (sill = jamb profile) hangs mirrored and runs past both jambs.
                frame = sill_key == jamb_key
                reach = jamb_width if frame else 0.0
                section = (tuple((x, -y) for x, y in trim_profiles(model.plan)[sill_key].section_in)
                           if frame else None)
                add_horizontal_run(model, face, trim_profiles(model.plan)[sill_key], sill_key,
                                   f"{opening.tag}-TRIM-SILL", lo - reach, hi + reach, sill,
                                   depth=depth, host_ref=opening.tag, section_in=section)
            trimmed.add(opening.uid)
    if trimmed:
        model.openings = [replace(o, kit_trimmed=True) if o.uid in trimmed else o
                          for o in model.openings]
