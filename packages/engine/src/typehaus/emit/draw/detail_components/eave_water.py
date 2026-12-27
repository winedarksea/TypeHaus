"""The Image II eave's leader text: each piece by catalog name and part number, the water
paths, the sealing the 2026 guide requires, and every provisional item marked as one.

Anchors come from ``eave_anchors``; a piece the cut misses gets no leader. Part numbers are
read from the library profiles, so a catalog change re-letters the sheet.
"""

from __future__ import annotations

from typehaus.emit.draw.detail_components.eave_anchors import EaveCut
from typehaus.emit.draw.typography import inches_fraction
from typehaus.library.trim import metal_sales
from typehaus.library.trim._image_ii import IMAGE_II_EXTENDED_EAVE
from typehaus.library.trim.image_ii_eave_sealing import IMAGE_II_EAVE_SEALING
from typehaus.library.trim.kstyle import KSTYLE_GUTTERS
from typehaus.model.trim_profile import TrimProfile
from typehaus.quantities import M_PER_IN
from typehaus.resolve.roof_image_ii_eave import eave_strip_width_m
from typehaus.resolve.roof_vent_paths import roofing_standard

#: Where along the pan and the eave leg the water-path leaders land, inches inboard of the
#: cladding face: up the slope from the piece leaders so the two never share a point.
_HANGER_SHORT = "PROVISIONAL gutter hanger: bracket and sealed fastener pending"
_PAN_FIELD_IN = -3.5
_LEG_FIELD_IN = -2.0
#: Clear of the water-path leader on the same leg.
_TAPE_FIELD_IN = -0.75
_SEALANT = IMAGE_II_EAVE_SEALING.sealant.part
_HEM_BEAD = f"continuous {_SEALANT} bead in the hem"
_TAPE = f"{IMAGE_II_EAVE_SEALING.tape_part} double-bead tape on the strip-in, under the pan"


def catalog_name(profile: TrimProfile) -> str:
    parts = sorted({number for *_rest, number in profile.part_numbers})
    return f"{profile.name} {'/'.join(parts)}"


def _gutter_profile(product: str | None) -> TrimProfile | None:
    profile = getattr(metal_sales, product, None) if product else None
    return profile if isinstance(profile, TrimProfile) else None


def _nearest_out(pieces: EaveCut, points, target_in: float):
    """The top point of ``points`` nearest ``target_in`` out from the face."""
    if not points:
        return None
    best = min(abs(pieces.out(p) - target_in) for p in points)
    close = [p for p in points if abs(pieces.out(p) - target_in) <= best + 0.1]
    return max(close, key=lambda p: p[1])


def strip_words(model, flanged: bool = True) -> str:
    """The strip-in's width: plain where the house confirms it, else marked provisional."""
    over = "over both flanges" if flanged else "over the eave leg"
    standard = roofing_standard(model.plan)
    said = inches_fraction(eave_strip_width_m(model.plan) / M_PER_IN)
    if standard is not None and standard.eave_strip_width is not None:
        return f"strip-in {over}, {said} wide"
    return f"strip-in {over}, {said} PROVISIONAL (width: open)"


def eave_piece_labels(model, pieces: EaveCut, compact: bool = False,
                      printed: bool = False) -> list:
    """``(anchor, text)`` for every eave piece and water path the cut passes through.

    ``compact`` (a small-scale sheet, where the lip and the face line are each one point)
    names the hook with the pan hem round it and the gutter back with the face over it, and
    hangs water paths 1 and 3 on those two leaders, where each path ends.
    """
    eave = catalog_name(IMAGE_II_EXTENDED_EAVE)
    part = IMAGE_II_EXTENDED_EAVE.part_numbers[0][-1]
    gutter = _gutter_profile(pieces.gutter_product)
    gutter_name = catalog_name(gutter) if gutter is not None else "box gutter"
    # A stock K-style run has no roof flange: it hangs below the eave, lapped by an apron.
    flanged = pieces.gutter_product not in KSTYLE_GUTTERS
    strip = (pieces.strip_in(), strip_words(model, flanged))
    flange = (pieces.gutter_flange(), f"{gutter_name}: flange UNDER the eave leg" if flanged
              else "6 in K-style gutter: below the roof line, its back under the apron")
    over_back = ("face OVER the gutter back" if flanged
                 else "face over the wall head, gutter apron behind it")
    back = pieces.gutter_back() if flanged else pieces.eave_face()
    water_1, water_2, water_3 = _water_paths(pieces, printed, flanged)
    if compact:
        return [
            (pieces.pan_hem(), f"Image II pan hemmed around the {part} hook (1-1/2\" "
                               f"doubled lip), {_HEM_BEAD}, crimped. {water_1[1]}"),
            (strip[0], f"{strip[1]}; {_TAPE}"),
            (back, f"{eave}, 24 ga: {over_back}. {water_3[1]}"),
            flange,
            water_2,
        ]
    return [
        (pieces.pan_hem(), f"Image II pan hemmed around hook, {_HEM_BEAD}, crimped"),
        (pieces.eave_hook(), f"{part} hook: 1-1/2\" doubled lip"),
        strip,
        (pieces.strip_top_at(_TAPE_FIELD_IN), _TAPE),
        (pieces.eave_face(), f"{eave}, 24 ga"),
        flange,
        (back, "gutter back BEHIND the eave face" if flanged
         else "gutter apron behind the eave face, down inside the gutter back"),
        water_1, water_2, water_3,
    ]


def _water_paths(pieces: EaveCut, printed: bool, flanged: bool = True) -> list:
    path = ("pan, then lip hem, then trough, then its outlet" if printed else
            "pan -> lip hem -> trough -> outlet")
    return [
        (_nearest_out(pieces, pieces.pan_end, _PAN_FIELD_IN),
         f"WATER 1: {path}"),
        (_nearest_out(pieces, pieces.eave, _LEG_FIELD_IN),
         "WATER 2, secondary: held on membrane and strip-in; eave sealed per guide, "
         "no outlet"),
        (pieces.wall_head(),
         "WATER 3, wall head: gutter flange + eave leg; face over gutter back" if flanged
         else "WATER 3, wall head: eave leg and face, then apron into the gutter"),
    ]


def rib_plug_label(pieces: EaveCut) -> list:
    """The plug's leader, only where the cut actually passes along a seam."""
    end = pieces.rib_end()
    if end is None:
        return []
    depth = IMAGE_II_EAVE_SEALING.plug_fill_depth_in.value
    return [(end, f"Rib end notched 1-1/2\", filled with {_SEALANT}: {depth:g}\" fill is an "
                  "ALLOWANCE, the guide gives no depth")]


def provisional_hanger(support_labels, compact: bool = False) -> list:
    """The support leaders, an unchosen gutter hanger's marked PROVISIONAL.

    ``compact`` shortens the hanger's note to the hanger itself; the enlarged sheet keeps its
    measured fixing.
    """
    out = []
    for target, text in support_labels:
        if "hanger" in text.lower():
            chosen = "pending" not in text
            if compact:
                text = text.partition(";")[0] if chosen else _HANGER_SHORT
            elif not chosen and "provisional" not in text.lower():
                text = f"PROVISIONAL {text}"
        out.append((target, text))
    return out
