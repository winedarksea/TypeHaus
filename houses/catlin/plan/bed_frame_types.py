"""RM-M-BED's bed: a Nectar japanese-joinery bamboo platform frame, King, natural.

Replaces the king at FURN-M-BED (plan/placeables.py). Identity and dimensions only; the price
lives in prices.toml.
"""

from __future__ import annotations

from typehaus.library.placeables._zones import front_zone, side_zone
from typehaus.library.placeables.furniture import FULL_BED, TWIN_BED
from typehaus.model import FurnitureType, Product, inch

NECTAR_JAPANESE_BAMBOO_KING_NATURAL = Product(
    tag="PROD-NECTAR-JAPANESE-BAMBOO-KING-NATURAL", brand="Nectar",
    model="Japanese Joinery Bamboo Bed Frame, King, Natural",
    name="Japanese Joinery Bamboo Bed Frame, King, Natural",
    url="https://www.nectarsleep.com/bed-frames/japanese-joinery-bamboo-bed/size-king+color-natural",
    source=("Nectar product page, read 2026-10-14: 79.9\" W x 84.3\" L x 12.3\" H frame; 39.3\" H "
            "with bamboo headboard; no box spring needed. Add to Cart $898 with Natural selected. "
            "Headboard inclusion not stated on the page; the bamboo headboard adds $349."),
)

# Same side and foot access the library's beds take (library/placeables/furniture.py).
_WIDTH, _DEPTH = inch(79.9), inch(84.3)
_NIGHTSTAND_TAGS = ("FURN-NIGHTSTAND-24", "FURN-NIGHTSTAND-16")

NECTAR_JAPANESE_BAMBOO_KING = FurnitureType(
    tag="FURN-BED-JAPANESE-KING", name="Nectar Japanese joinery bamboo bed, King, natural",
    footprint=(_WIDTH, _DEPTH), height=inch(39.3), plan_symbol="bed",
    product_ref=NECTAR_JAPANESE_BAMBOO_KING_NATURAL.tag,
    clearances=(
        side_zone(_WIDTH, _DEPTH, inch(18), "bed side access", sign=1,
                  head_inset=inch(30), occupant_types=_NIGHTSTAND_TAGS),
        side_zone(_WIDTH, _DEPTH, inch(18), "bed side access", sign=-1,
                  head_inset=inch(30), occupant_types=_NIGHTSTAND_TAGS),
        front_zone(_WIDTH, _DEPTH, inch(18), "bed foot access"),
    ),
    source=("Nectar Japanese joinery bamboo platform bed, King, natural; 79.9 x 84.3 x 12.3 in. "
            "frame, 39.3 in. with bamboo headboard. Simplified planning model, footprint as listed."),
)

BED_FRAME_PRODUCTS = (NECTAR_JAPANESE_BAMBOO_KING_NATURAL,)
# RM-S-BED1's twin: the library twin with a headboard at most 36" over the carpet (design
# review §4, 2026-11-19). WIN-S-BED1's inward turn sash starts 37.36" above the carpet and
# swings over the head, so 36" leaves ~1 3/8" under it (notes/egress_window_review.md).
TWIN_BED_LOW_HEADBOARD = TWIN_BED.model_copy(update={
    "tag": "FURN-BED-TWIN-36", "name": "Twin bed, headboard 36\" max", "height": inch(36),
    "source": ("Library twin footprint and access zones; overall height capped at 36 in. so the "
               "headboard stays under WIN-S-BED1's inward-turning sash (37.36 in. AFF).")})

# RM-S-BED3's full, capped the same way: a 40" headboard stopped WIN-S-BED3's turn sash at
# about 25 degrees, and that window is the room's escape.
FULL_BED_LOW_HEADBOARD = FULL_BED.model_copy(update={
    "tag": "FURN-BED-FULL-36", "name": "Full bed, headboard 36\" max", "height": inch(36),
    "source": ("Library full footprint and access zones; overall height capped at 36 in. so the "
               "headboard stays under WIN-S-BED3's inward-turning sash.")})

BED_FRAME_TYPES = (NECTAR_JAPANESE_BAMBOO_KING, TWIN_BED_LOW_HEADBOARD, FULL_BED_LOW_HEADBOARD)
