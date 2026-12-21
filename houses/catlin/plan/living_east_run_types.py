"""The east-wall SEKTION line: products and house types (2026-10-02).

The living-room bases are the library's 24"-deep SEKTION frames (`SEKT-B*`, since
2026-10-20), the two carousel corners are `SEKT-CORNER-B38`, both shared catalog. What is
here is what the house orders round them: the carousel corner as a product, the peninsula's
floor anchoring frame and connector rails, the FÖRBÄTTRA-faced end panels and seating face,
and the elm slat partition. NOT editable, in the `ikea_shared_products.py` idiom. Prices
live in prices.toml.
"""

from __future__ import annotations

from typehaus.model import FurnitureCut, FurnitureType, Product, ProductPart, inch

SEKTION_FLOOR_ANCHOR = Product(
    tag="PROD-IKEA-SEKTION-FLOOR-ANCHOR", brand="IKEA", model="SEKTION floor anchoring frame",
    name='SEKTION floor anchoring frame, 82 5/8"', sku="105.570.36",
    source=("Holds the peninsula's 84\" of free-standing bases (B36 + B24 + B24) to the "
            "subfloor, inset ~11/16\" at each end."),
)
SEKTION_CONNECTOR_RAIL = Product(
    tag="PROD-IKEA-SEKTION-CONNECTOR-RAIL", brand="IKEA", model="SEKTION connector rail",
    name='SEKTION connector rail, 34 1/4", 2-pack', sku="005.570.32",
    source="Hangs the FÖRBÄTTRA panels on the peninsula's seating face.",
)
SEKTION_BASE24_FRAME = Product(
    tag="PROD-IKEA-SEKTION-BASE24-30", brand="IKEA", model="SEKTION base frame 24x24x30",
    name='SEKTION 24x24x30" base frame', sku="902.653.88",
    url="https://www.ikea.com/us/en/p/sektion-base-cabinet-white-90265388/",
)
SEKTION_WALL12_FRAME = Product(
    tag="PROD-IKEA-SEKTION-WALL12-30", brand="IKEA", model="SEKTION wall frame 12x15x30",
    name='SEKTION 12x14 3/4x30" wall frame', sku="102.654.72",
    url="https://www.ikea.com/us/en/p/sektion-wall-cabinet-white-10265472/",
)
SEKTION_CORNER_WALL_FRAME = Product(
    tag="PROD-IKEA-SEKTION-CORNER-W26-30", brand="IKEA", model="SEKTION corner wall frame",
    name='SEKTION 26x26x30" corner wall frame', sku="102.655.04",
    url="https://www.ikea.com/us/en/p/sektion-corner-wall-cabinet-white-10265504/",
    source='Stock diagonal front with a 15-inch AXSTAD matte-white door; hinges included, rail separate.',
)
LIVING_EAST_RUN_PRODUCTS = (SEKTION_FLOOR_ANCHOR, SEKTION_CONNECTOR_RAIL,
                          SEKTION_BASE24_FRAME, SEKTION_WALL12_FRAME, SEKTION_CORNER_WALL_FRAME)

# FÖRBÄTTRA matte white, site-cut from the 25x80 panel (ikea_shared_products.py's product).
_PANEL = "PROD-IKEA-FORBATTRA-MATTE-25-80"

LIVING_END_PANEL = FurnitureType(
    tag="FT-LIV-E-END-PANEL", name='FÖRBÄTTRA end panel, 1/2 x 24 x 35 1/2"',
    footprint=(inch(0.5), inch(24)), height=inch(35.5), plan_symbol="sektion-cover-panel",
    product_ref=_PANEL,
    source=("Closes the north run against the slat partition, floor to slab; seen through "
            "the slats. Cut from one 25x80 panel."),
)
PENINSULA_END_PANEL = FurnitureType(
    tag="FT-KIT-PEN-END-PANEL", name='FÖRBÄTTRA end panel, 1/2 x 24 x 34 3/4"',
    footprint=(inch(0.5), inch(24)), height=inch(34.75), plan_symbol="sektion-cover-panel",
    product_ref=_PANEL,
    # K1 stack: 4 legs + 30 frame + 3/4 sub-top = 34 3/4; 1/16 setting to the stone.
    source="The peninsula's west end, floor to slab, under the quartz.",
)
PENINSULA_BACK_PANEL = FurnitureType(
    tag="FT-KIT-PEN-BACK-PANEL", name='FÖRBÄTTRA seating face, 73 1/2 x 1/2 x 34 3/4"',
    footprint=(inch(73.5), inch(0.5)), height=inch(34.75), plan_symbol="sektion-cover-panel",
    # Two panels, not one, so parts rather than a product_ref; the peninsula's IKEA
    # fittings ride here because no one base owns them.
    parts=(ProductPart(role="cover_panel", product_ref=_PANEL, quantity=2),
           ProductPart(role="fitting", product_ref=SEKTION_CONNECTOR_RAIL.tag),
           ProductPart(role="fitting", product_ref=SEKTION_FLOOR_ANCHOR.tag)),
    source=("Three 24 1/2-inch strips stood vertically, cut from two 25x80 panels; "
            "actual cover thickness 1/2 inch. Connector rails keep the north face at the "
            "cabinet backs. The remaining 25 inches are painted and edge-banded without "
            "projecting into the pantry door sweep."),
)


# Vertical American elm slats: 6/4 rough (sawn ~1 5/8" green) dresses to a 1" face, leaving
# ~1/2" to take out bow over the 104" length; the 2 1/2" depth is ripped. Keep 22 slats
# on the existing 2 3/4" pitch (1 3/4" clear gaps). Visible top and bottom plates use the
# same stock. Heights allow 1/4" for scribing below the
# resolved ceiling underside, measured from the finished floor: gypsum at 107" over the
# datum, LVP at +1.026", so 105.97" clear (2026-11-27; 106 5/16" was off older planes).
_SLAT_FINISHED_THICKNESS_IN = 1.0
_SLAT_DEPTH_IN = 2.5
_PLATE_FINISHED_THICKNESS_IN = 1.0
_SLAT_SOURCE = (
    "Owner-built from American elm 6/4 rough, dressed to 1 inch and ripped to 2 1/2 inches, "
    "hardwax oil. The ceiling cleat screws "
    "to 2x blocking set between FS-S-EAST's joists at 144\" and 160\" before the board goes "
    "up: y=13'-0\" falls between them and nothing else bills that blocking. The floor cleat "
    "sits over the flush LVP/coated-concrete movement joint at y=13'-0\" and fixes to the "
    "subfloor on the LVP (south) side only, never across the joint; the LVP stays floating "
    "with its expansion gap round the cleat.")


def _slats(tag: str, name: str, width_in: float, height_in: float, slats: int,
           where: str) -> FurnitureType:
    return FurnitureType(
        tag=tag, name=name, footprint=(inch(width_in), inch(_SLAT_DEPTH_IN)),
        height=inch(height_in),
        plan_symbol="slat-partition", wood_material_ref="elm-slat-6q",
        cut_list=(
            FurnitureCut(part="slat", count=slats, thickness=inch(_SLAT_FINISHED_THICKNESS_IN),
                         width=inch(_SLAT_DEPTH_IN),
                         length=inch(height_in - 2 * _PLATE_FINISHED_THICKNESS_IN)),
            FurnitureCut(part="cleat", count=2, thickness=inch(_PLATE_FINISHED_THICKNESS_IN),
                         width=inch(_SLAT_DEPTH_IN),
                         length=inch(width_in)),
        ),
        source=f"{where} {_SLAT_SOURCE}",
    )


LIVING_SLATS_FULL = _slats(
    "FT-LIV-SLAT-ELM-FULL", 'Elm slat partition, 60 1/2 x 2 1/2 x 105 11/16", floor to ceiling',
    60.5, 105.6875, 22, "One piece, gwb to its west end, south of the north run's end panel.")
# The seating cantilever's hidden support (notes/kitchen_stock_cabinet_details.md K6). The
# section is the published hidden flat bar's: Original Granite Bracket and Iron Supports both
# rate 1/2 x 2 1/2 steel at ~325 lb a bracket; a 1/4 x 3 bar yields near 95 lb on a 12" arm.
PENINSULA_BAR_BRACKET = FurnitureType(
    tag="FT-KIT-CT-BRACKET-24", name='Hidden countertop flat bar, 1/2 x 2 1/2 x 24", steel',
    footprint=(inch(2.5), inch(24)), height=inch(0.5), plan_symbol="countertop-bracket",
    source=("A36 hidden flat bar, the Original Granite Bracket / Iron Supports section "
            "(325 lb each, spaced 16-20\", ending 3\" short of the edge). 12\" bears on "
            "the peninsula's 3/4 ply sub-top, routed flush; 12\" carries the stone."),
)
LIVING_EAST_RUN_TYPES = (LIVING_END_PANEL, PENINSULA_END_PANEL, PENINSULA_BACK_PANEL,
                         PENINSULA_BAR_BRACKET, LIVING_SLATS_FULL)
