"""Escape-well construction rows, cover, ladder and buck parts (decision #172).

Identity only: no prices. Dimensions are the retail listings named in each ``source``;
confirm the unit at purchase.
"""

from __future__ import annotations

from typehaus.model import Product, WellConstructionRow, WellCoverRow, WellLadderRow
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
    Product(tag="PROD-CONCRETE-SCREW", brand="(retail)", model="3/16 x 3-1/4 in. masonry screw",
            name="Masonry screw fixing a window buck to concrete",
            source="Tapcon-class screw, 1 in. min. embedment, 16 in. o.c. per buck piece"),
    Product(tag="PROD-TERMINATION-BAR", brand="(retail)", model="1 in. aluminium termination bar",
            name="Termination bar closing the cut dimple board over a window head",
            source="Pre-punched aluminium termination bar, sealant-capped"),
)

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
