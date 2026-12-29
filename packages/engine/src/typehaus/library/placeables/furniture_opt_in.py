"""Furniture a house opts into: named products, a fitted pair, gym gear and sauna benches.

``STARTER_FURNITURE_TYPES`` is general stock and holds none of these. A house that places one
adds ``OPT_IN_FURNITURE_TYPES`` (or the one row) to its ``furniture_types`` and
``OPT_IN_FURNITURE_PRODUCTS`` to its ``products``.
"""

from __future__ import annotations

from typehaus.library.placeables._zones import front_zone, surround_zone
from typehaus.library.placeables.cantilever_chair import CANTILEVER_CHAIR_TAG
from typehaus.library.placeables.furniture import DINING_CHAIR_TAG, SOFA_84_SEAT_BAND
from typehaus.model import FurnitureType, Product, ft, inch

# --- Living room and porch -------------------------------------------------------------------

PUZZLE_COFFEE_TABLE_WIDTH = inch(44.5)
PUZZLE_COFFEE_TABLE_DEPTH = inch(23.8)
SOFA_TO_COFFEE_TABLE_GAP = inch(18)
SOFA_SEAT_BAND_INSET = 0.72

PUZZLE_COFFEE_TABLE_PRODUCT = Product(
    tag="PROD-LIFT-TOP-PUZZLE-COFFEE-TABLE", brand="Breakwater Bay",
    sku="W120117949", name="Lift-top coffee table with removable puzzle tray, brown",
    url="https://www.wayfair.com/furniture/pdp/breakwater-bay-lift-top-coffee-table-with-removable-puzzle-tray-modern-wood-center-table-with-hidden-storage-power-strip-for-living-room-brown-w120117949.html",
    source="Product reference listings, read 2026-10-05. Also sold as GOUUN, Amazon "
           "ASIN B0HFJ5VTC3: https://www.amazon.com/Coffee-Table-Storage-Puzzle-Tray/dp/B0HFJ5VTC3?th=1",
)

PUZZLE_COFFEE_TABLE = FurnitureType(
    tag="FT-LIVING-PUZZLE-COFFEE-TABLE",
    name='Lift-top puzzle coffee table, 44.5" x 23.8", brown',
    footprint=(PUZZLE_COFFEE_TABLE_WIDTH, PUZZLE_COFFEE_TABLE_DEPTH),
    height=inch(18.3), storage=True, plan_symbol="coffee-table",
    product_ref=PUZZLE_COFFEE_TABLE_PRODUCT.tag,
    source="Wayfair W120117949 / Amazon B0HFJ5VTC3, read 2026-10-05: brown engineered "
           "wood, lift top with removable felt-lined puzzle tray stowed underneath, "
           "concealed divided storage and built-in power strip. Closed dimensions "
           "44.5 W x 23.8 D x 18.3 H in.; lifted height 23.6 in. per owner. Geometry "
           "shows the closed table; horizontal lift travel is not specified.",
)

# This gap serves seated access to the table; circulation goes around the sitting group.
# Keep the shared 30-inch walk-lane type intact for sofas without a coffee table.
SOFA_WITH_PUZZLE_COFFEE_TABLE = SOFA_84_SEAT_BAND.model_copy(update={
    "tag": "FT-LIVING-SOFA-84-TABLE-GAP",
    "name": "Standard sofa (puzzle-table seating gap)",
    "source": "18-inch seated access gap to the puzzle "
              "coffee table across the approximately 60 1/2-inch seat span.",
    "clearances": (front_zone(
        *SOFA_84_SEAT_BAND.footprint, SOFA_TO_COFFEE_TABLE_GAP,
        "seated access in front of sofa", inset=SOFA_SEAT_BAND_INSET,
    ),),
})

# A named outdoor lounge chair specified to the manufacturer's dimensions, not a plan average.
PORCH_LOUNGE_27 = FurnitureType(
    tag="FT-PORCH-LOUNGE-27", name="Porch lounge chair (Loll Lollygagger)",
    footprint=(inch(27), inch(29.5)), height=inch(29.5), plan_symbol="armchair",
    source=("Loll Designs Lollygagger Lounge Chair, LL-LC-LL-CG; manufacturer cutsheet "
            "27\" W x 29 1/2\" D x 29 1/2\" H, seat 21 1/2\" x 17\" at 11 3/4\", "
            "arm 18 1/2\", 37 lbs, recycled HDPE with aluminium inserts and 304 stainless "
            "bolts, rated to stay outdoors year-round. lolldesigns.com/products/"
            "lollygagger-outdoor-lounge-chair"),
)

# --- Games ---------------------------------------------------------------------------------

CHESS_TABLE_315 = FurnitureType(
    tag="FURN-CHESS-TABLE-315", name="Chessboard side table with piece-storage drawer",
    footprint=(inch(31.5), inch(27.75)), height=inch(27.5),
    plan_symbol="chess-table", storage=True,
    source=("Owner-specified: 31 1/2 x 27 3/4 in. top, 2 1/4 in. thick, "
            "27 1/2 in. overall height; side table with one drawer for chess pieces "
            "and an 8 x 8 chessboard pattern on top. Board size and joinery are illustrative."),
    clearances=(surround_zone(inch(31.5), inch(27.75), ft(3), "chess chair and drawer access",
                              occupant_types=(DINING_CHAIR_TAG, CANTILEVER_CHAIR_TAG)),),
)

# --- Gym -------------------------------------------------------------------------------------

FOLDING_TREADMILL = FurnitureType(
    tag="FURN-GYM-TREADMILL", name="Folding treadmill",
    footprint=(inch(34), inch(72)), height=inch(55), plan_symbol="treadmill",
    source="Generic envelope; not product-specific.")

# --- Sauna -----------------------------------------------------------------------------------
#
# Site-built joinery scribed to the room, of the wall liner's low-conductivity stock
# (``sauna-shiplap``); catalogued because it is placed and counted like any free-standing piece.
#
# Heights are the Law of Löyly, not an ergonomic average: the upper bench at 36" sits level
# with the top of the heater stones, and the foot bench at 18" is the step to it. The
# ``sauna-bench-tiered`` symbol derives the lower tier at half the declared height.
#
# No ``clearances``: the opposite bench and the heater are meant to be within arm's reach.


def _tiered(inches: int, words: str) -> FurnitureType:
    return FurnitureType(
        tag=f"FURN-SAUNA-BENCH-2T-{inches}", name=f"Two-tier sauna bench, {words}",
        footprint=(inch(inches), ft(3, 6)), height=ft(3), plan_symbol="sauna-bench-tiered",
        source="Law of Löyly two-tier bench: upper 36\", lower 18\"")


def _foot(inches: int, words: str) -> FurnitureType:
    return FurnitureType(
        tag=f"FURN-SAUNA-BENCH-{inches}", name=f"Sauna foot bench, {words}",
        footprint=(inch(inches), ft(1, 8)), height=ft(1, 6), plan_symbol="sauna-bench",
        source="Law of Löyly lower bench, 18\"")


SAUNA_BENCH_TIERED_102 = _tiered(102, "8'-6\"")
SAUNA_BENCH_TIERED_60 = _tiered(60, "5'-0\"")
SAUNA_BENCH_TIERED_48 = _tiered(48, "4'-0\"")
SAUNA_BENCH_54 = _foot(54, "4'-6\"")
SAUNA_BENCH_48 = _foot(48, "4'-0\"")
SAUNA_BENCH_36 = _foot(36, "3'-0\"")

OPT_IN_FURNITURE_TYPES = (
    PUZZLE_COFFEE_TABLE, SOFA_WITH_PUZZLE_COFFEE_TABLE, PORCH_LOUNGE_27, CHESS_TABLE_315,
    SAUNA_BENCH_TIERED_102, SAUNA_BENCH_TIERED_60, SAUNA_BENCH_TIERED_48,
    SAUNA_BENCH_54, SAUNA_BENCH_48, SAUNA_BENCH_36, FOLDING_TREADMILL,
)
OPT_IN_FURNITURE_PRODUCTS = (PUZZLE_COFFEE_TABLE_PRODUCT,)
