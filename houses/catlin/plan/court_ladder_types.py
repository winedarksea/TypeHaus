"""The court's escape route parts: a fixed ladder, its safety post and the porch floor hatch.

NOT editable (a type is never written back by a UI drag). The instances are `court_ladder.py`;
the framed hole is `params/court_escape.py`. Oracle: notes/court_escape_ladder.md.
"""
from typehaus import Product
from typehaus.model import (
    FurnitureType,
    HatchSpec,
    LadderSpec,
    Mount,
    MountKind,
    PlacementStrategy,
    ProductPart,
    inch,
)

COURT_LADDER_PRODUCTS = (
    Product(tag="PROD-ACUDOR-LAD-AL", brand="Acudor", model="LAD-AL (custom 108 in)",
            name="Aluminum wall mounted ladder, cut to 108 in, rails end at the top rung",
            url="https://www.accessdoorsandpanels.com/content/LAD-AL.pdf",
            source=("Read 2026-12-06 (submittal sheet, SKU LAD): 15/16 in square extruded "
                    "aluminum rungs on 12 in centers, 300 lb at midspan, 3/8 x 2-1/2 in "
                    "aluminum side members, 7 in stand-off brackets, mill finish, OSHA "
                    "29CFR-1910.27; stock 6-14 ft, 'Custom Sizes Available'. Drawing reads "
                    "18 in overall, 17 in between the side members, 8-1/4 in deep, brackets "
                    "36 in apart. Order 108 in so the rails stop under the closed lid.")),
    Product(tag="PROD-BILCO-LU-4", brand="Bilco", model="LU-4",
            name="LadderUP safety post, aluminum, mill finish",
            url="https://www.bilco.com/ProductDetail/LadderUP®-Safety-Post-48",
            source=("Read 2026-12-06 (search summary of Bilco and reseller sheets): LU-4 "
                    "aluminum, ~14 lb; extends 42 in, 5 ft-1 3/8 in retracted (the LU "
                    "stainless sheet). Clamps to two rungs at 12 in; confirm the 15/16 in "
                    "square rung on the LU-4 sheet before ordering.")),
    Product(tag="PROD-BILCO-J-AL-SPECIAL", brand="Bilco", model="Type J-AL (special size)",
            name="Aluminum floor door, 300 psf, channel frame, 23-1/2 x 36-1/4 in clear",
            url="https://www.bilco.com/ProductDetail/Type-J-AL-Channel-Frame-300-PSF-41",
            source=("Read 2026-12-06: J-AL single leaf, 300 psf aluminum, standard sizes "
                    "24x24 to 42x42 in, 'special sizes can be specified'. Order: clear "
                    "23-1/2 in N-S x 36-1/4 in E-W, frame outside 27-3/4 x 40-1/2 in (2-1/8 in "
                    "channel assumed: confirm on the shop drawing), compression-spring assist, "
                    "automatic hold-open arm, slam latch with inside release handle, hinged "
                    "west, recessed for the composite plank if offered. Halliday S1R or equal.")),
)

# Overall envelope: 18" wide, 8 1/4" deep (7" stand-off + half the 2 1/2" side member).
COURT_LADDER_TYPE = FurnitureType(
    tag="FT-COURT-LADDER-LAD-AL", name="Court escape ladder (Acudor LAD-AL, 108 in)",
    footprint=(inch(18), inch(8.25)), height=inch(108.5),
    placement=PlacementStrategy.WALL_ATTACHED, plan_symbol="fixed-ladder-flush",
    product_ref="PROD-ACUDOR-LAD-AL",
    mount=Mount(kind=MountKind.WALL, elevation=inch(0)),
    # The hand hold at the exit is the LU-4 post on the top two rungs: 42" over the plank,
    # which stands 2 3/8" over the top rung.
    parts=(ProductPart(role="rail", product_ref="PROD-BILCO-LU-4"),),
    ladder=LadderSpec(rung_inside_width=inch(17), rung_projection=inch(7),
                      rung_spacing=inch(12), rung_count=9, first_rung_height=inch(12),
                      exit="hatch", rail_extension=inch(44.375), rated_load_lb=300),
    source="IRC 2018 R310.3.2.1 rung rules; Acudor LAD-AL (PROD-ACUDOR-LAD-AL)")

# Frame outside 40 1/2" E-W x 27 3/4" N-S, flush with the plank (1/4" drawn lid).
COURT_HATCH_TYPE = FurnitureType(
    tag="FT-COURT-HATCH-J-AL", name="Porch floor hatch (Bilco J-AL special size)",
    footprint=(inch(40.5), inch(27.75)), height=inch(0.25),
    placement=PlacementStrategy.FREE_PLACED, plan_symbol="floor-hatch",
    product_ref="PROD-BILCO-J-AL-SPECIAL",
    mount=Mount(kind=MountKind.FLOOR, elevation=inch(0)),
    hatch=HatchSpec(clear_width=inch(36.25), clear_depth=inch(23.5), inside_release=True,
                    assist="spring", hold_open=True, rated_load_psf=300),
    source="IRC 2018 R310.4 (inside release); Bilco J-AL (PROD-BILCO-J-AL-SPECIAL)")

COURT_LADDER_TYPES = (COURT_LADDER_TYPE, COURT_HATCH_TYPE)
