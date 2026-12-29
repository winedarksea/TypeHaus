"""Escape-well construction rows, cover, ladder and buck parts (decision #172).

``BLOCK_WELL_STANDARD`` is a ready-made covered block well with a ladder; ``CAST_WELL_ROW`` is
the sunken court poured with the basement (decision #191). Identity only: no prices.
Dimensions are the retail listings named in each ``source``; confirm the unit at purchase.
"""

from __future__ import annotations

from typehaus.library.assemblies.foundation import _BASEMENT_WALL_MIX, _FOOTING_MIX
from typehaus.library.assemblies.garage import SALTED_EXTERIOR_MIX
from typehaus.model import (
    CastWellSpec,
    Product,
    WellConstructionRow,
    WellCoverRow,
    WellLadderRow,
    WindowWellStandard,
)
from typehaus.quantities import inch

_PAVESTONE = ("Pavestone RockWall Small, Home Depot listings read 2026-12-20: 4 in. H x 11.75 in. "
              "W x 6.75 in. D, dry-stacked, rear lip sets the batter (setback not published; "
              "1/2 in. assumed, confirm on the install guide)")
_SHAPE = ("Shape Products galvanized egress wells, Home Depot listings read 2026-12-20: "
          "SPE4236-48MILL 42 x 36 x 48 in. and SPE5036-48MILL 50 x 36 x 48 in., 18 ga")

WINDOW_WELL_PRODUCTS = (
    Product(tag="PROD-WELL-BLOCK", brand="Pavestone", model="RockWall Small",
            name="Dry-stack garden-wall block, 4 x 11.75 x 6.75 in.", source=_PAVESTONE),
    Product(tag="PROD-WELL-CAP", brand="Pavestone", model="RockWall cap",
            name="Wall cap, 2 in., glued to the top course",
            source="Pavestone RockWall cap 2 x 4.25 x 9 in., Home Depot listing; adhesive-set"),
    Product(tag="PROD-WELL-STEEL", brand="Shape Products", model="SPE egress well (MILL)",
            name="Galvanized 18 ga corrugated egress window well", source=_SHAPE),
    Product(tag="PROD-WELL-ANCHOR", brand="(retail)", model="3/8 x 3 in. wedge anchor",
            name="Zinc wedge anchor through the well flange into the foundation",
            source="Maker's flange install: anchors through each flange into the concrete; "
                   "size CONFIRM"),
    Product(tag="PROD-WELL-COVER", brand="(retail)", model="sloped polycarbonate egress cover",
            name="Clear sloped polycarbonate well cover, releasable from inside",
            source="Retail egress-rated lean-to cover: clear polycarbonate on an aluminium frame, "
                   "hinged or lift-off without tools from inside (R310.4). Model CONFIRM"),
    Product(tag="PROD-WELL-LADDER", brand="(retail)", model="bolt-on egress ladder",
            name="Galvanized bolt-on well ladder",
            source="Retail egress ladder; rungs per R310.2.3.1. Model CONFIRM, and that its "
                   "install guide allows fixing the brackets to dry-stacked garden block"),
    Product(tag="PROD-STRINGER-STEEL-4", brand="Pylex", model="13904",
            name="Black steel stair stringer, 4 treads, 7-1/2 x 10-1/4 in.",
            source="Pylex 13901-07 guide (2024-02-07): 37-1/2 in. ideal rise, 41 in. long, 100 psf "
                   "allowable at 66 in. spacing or less, two 2x6 per tread. The guide lags the "
                   "top flange to a wood rim: CONFIRM the anchors into a concrete wall"),
    Product(tag="PROD-GATE-KIT", brand="Adjust-A-Gate", model="AG36-36",
            name="Adjustable steel gate frame, 30-60 in. opening, 34 in. high, with latch",
            source="Retail listing read 2026-12-23: hinges screw to a 4x4 post; no wood, no lock"),
    Product(tag="PROD-GATE-SHEET", brand="(retail)", model="16 ga A606-4 sheet, 36 x 48 in.",
            name="Weathering-steel gate skin", source="Metal-supply listing; size CONFIRM"),
    Product(tag="PROD-CONCRETE-SCREW", brand="(retail)", model="3/16 x 3-1/4 in. masonry screw",
            name="Masonry screw fixing a window buck to concrete",
            source="Tapcon-class screw, 1 in. min. embedment, 16 in. o.c. per buck piece"),
    Product(tag="PROD-TERMINATION-BAR", brand="(retail)", model="1 in. aluminium termination bar",
            name="Termination bar closing the cut dimple board over a window head",
            source="Pre-punched aluminium termination bar, sealant-capped"),
)

#: Minn. R. 1309.0404 Table R404.1.1(5): 8" walls free at the top. #4 @ 40" is its heaviest
#: bar for a 5' wall holding 4' or 5', so any listed soil passes. A bigger bar does not fit:
#: 2" of soil-side cover puts a #6's centre at 2 3/8", an 1/8" inside note c's 2 1/2".
CAST_WELL_ROW = WellConstructionRow(
    kind="cast_concrete", material_ref="concrete", wall_thickness=inch(8),
    source="Minn. R. 1309.0404 Table R404.1.1(5), 8 in. wall, 5 ft tall, 4 ft of backfill",
    cast=CastWellSpec(
        concrete=_BASEMENT_WALL_MIX, footing_concrete=_FOOTING_MIX,
        slab_concrete=SALTED_EXTERIOR_MIX, vertical_bar=4, vertical_spacing=inch(40),
        bar_centre_from_soil=inch(2.25), lintel_bars=(2, 4), jamb_bars=(1, 6),
        bar_lap=inch(24), lintel_cover=inch(2)))

#: The same court with 10" walls, Table R404.1.1(6): up to 6' of wall holding 5' or 6', for a
#: floor set lower under its window. #5 @ 48" is the table's clay cell, so any listed soil passes.
CAST_WELL_ROW_10 = CAST_WELL_ROW.model_copy(update={
    "wall_thickness": inch(10),
    "cast": CAST_WELL_ROW.cast.model_copy(update={
        "vertical_bar": 5, "vertical_spacing": inch(48), "bar_centre_from_soil": inch(2.3125)}),
    "source": "Minn. R. 1309.0404 Table R404.1.1(6), 10 in. wall, 6 ft tall, 5 ft of backfill"})

WINDOW_WELL_ROWS = (
    WellConstructionRow(kind="segmental_block", material_ref="retaining-block",
                        product_ref="PROD-WELL-BLOCK", source=_PAVESTONE,
                        wall_thickness=inch(6.75), unit_height=inch(4), unit_length=inch(11.75),
                        setback_per_course=inch(0.5), cap_product_ref="PROD-WELL-CAP",
                        cap_height=inch(2), base_depth=inch(4)),
    WellConstructionRow(kind="corrugated_steel", material_ref="galvanized-steel",
                        product_ref="PROD-WELL-STEEL", source=_SHAPE, wall_thickness=inch(2),
                        catalog_sizes=((inch(42), inch(36), inch(48)),
                                       (inch(50), inch(36), inch(48))),
                        flange_anchor_ref="PROD-WELL-ANCHOR", anchors_per_flange=3),
)

WINDOW_WELL_COVER = WellCoverRow(product_ref="PROD-WELL-COVER", slope=0.25,
                                 releasable_from_inside=True,
                                 source="R310.4: releasable or removable from inside without "
                                        "a key, tool or special knowledge")

WINDOW_WELL_LADDER = WellLadderRow(product_ref="PROD-WELL-LADDER",
                                   source="R310.2.3.1: rungs 12 in. wide min., 18 in. o.c. max., "
                                          "3 in. off the wall min., 6 in. encroachment max.")

#: The starter's first escape well, whole: set it on a plan in place of the cast court.
BLOCK_WELL_STANDARD = WindowWellStandard(
    uid="F9F0V6VFHD", tag="WINDOW-WELL-STANDARD", rows=WINDOW_WELL_ROWS, default="segmental_block",
    rim_above_grade=inch(2), floor_below_sill=inch(4), bed_depth=inch(12),
    side_clearance=inch(6),
    cover=WINDOW_WELL_COVER.model_copy(update={"slope": 0.1}), ladder=WINDOW_WELL_LADDER,
    fabric_material_ref="geotextile-separation",
    source="IRC R310.2.3 (9 sf, 36 in.), R310.2.3.1 (ladder over 44 in.), R310.2.3.2 "
           "(drainage), R310.4 (cover)")
