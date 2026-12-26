"""The starter's windows: Aluplast Ideal 4000, double pane (NOT ``# haus: editable``: a catalog).

Polish uPVC, custom sizes, inward tilt-turns plus fixed units; each tag replaces the library
preset of the same name. Width and height are the ROUGH OPENING (27 1/2" fits jack to jack over
one broken stud); the unit follows the flashed opening. Sources, arithmetic and what the
supplier must confirm: ``notes/starter_basis.md`` 2, ``notes/sources_makers.md``.
"""

from __future__ import annotations

from typehaus import Product, WindowType, ft, inch, u_us
from typehaus.quantities import mm

IDEAL_4000 = Product(
    tag="PROD-ALUPLAST-IDEAL-4000", brand="Aluplast", model="Ideal 4000",
    name="Ideal 4000 uPVC window, double pane, white",
    url="https://ekookna.us/ekous/products/ideal-4000",
    source="Frame 140001 (70 mm deep, 65 mm face), sash 140020 (77 mm), 24 mm low-E argon glass. "
           "Built to order in Poland, e.g. by Eko-Okna. Blinds mount on the sash; insect screens "
           "mount outside and release from inside with no key or tool. Order only with an NFRC "
           "label, a NAFS label, 16 CFR 1201 marks on the tempered units and, for every escape "
           "window, a written clear opening at least 20 in. wide when turned.")

# Prime Portal quote WEB/25/0827539 (2025-05-24): a 610 x 1220 mm unit leaves 458 x 1090 mm
# with the sash turned to 90 degrees.
_CLEAR_OFF_W, _CLEAR_OFF_H = mm(152), mm(130)
_FRAME, _SASH = mm(65), mm(49.5)   # the quote's 114.5 mm from frame edge to glass
_SASH_BOTTOM = mm(37)              # the 70 mm frame's 42 mm (data sheet 07/2022), less 5 mm
_TT = ("NFRC EKO-K-7-00001-00001 (IDEAL 4000 Inswing Casement, 4/16Ar/4 low-E): U 0.28, "
       "SHGC 0.33, VT 0.42. Clear opening when turned: unit less 152 mm wide, 130 mm high. "
       "Supplier to confirm both on the order.")
_FIX = ("NFRC EKO-K-6-00001-00001 (IDEAL 4000 Fixed, 4/16Ar/4 low-E): U 0.27, SHGC 0.50, "
        "VT 0.66. Supplier to confirm on the order.")


def _tilt_turn(tag, width, height, *, tempered=False) -> WindowType:
    return WindowType(
        tag=tag, width=width, height=height, operation="tilt_turn", tempered=tempered,
        u_factor=u_us(0.28), shgc=0.33, vt=0.42, frame_depth=mm(70),
        frame_face_width=_FRAME, sash_face_width=_SASH, inward_sash_bottom_height=_SASH_BOTTOM,
        net_clear_width_deduction=_CLEAR_OFF_W, net_clear_height_deduction=_CLEAR_OFF_H,
        product_ref=IDEAL_4000.tag, source=_TT)


def _fixed(tag, width, height, *, tempered=False) -> WindowType:
    return WindowType(
        tag=tag, width=width, height=height, operation="fixed", tempered=tempered,
        u_factor=u_us(0.27), shgc=0.50, vt=0.66, frame_depth=mm(70),
        frame_face_width=_FRAME, sash_face_width=inch(0),
        product_ref=IDEAL_4000.tag, source=_FIX)


WINDOW_TYPES = (
    _tilt_turn("WT-2748", inch(27.5), ft(4)),
    _tilt_turn("WT-3048", inch(30), ft(4)),              # the west gable's upper pair
    _tilt_turn("WT-2036-T", inch(20), ft(3), tempered=True),
    _tilt_turn("WT-3642-TT-T", ft(3), ft(3, 6), tempered=True),  # the basement escape window
    _fixed("WT-2748-FIX-T", inch(27.5), ft(4), tempered=True),
    _fixed("WT-2736-FIX-T", inch(27.5), ft(3), tempered=True),
    _fixed("WT-2024-FIX", inch(20), ft(2)),              # the attic dormer
)
WINDOW_PRODUCTS = (IDEAL_4000,)
