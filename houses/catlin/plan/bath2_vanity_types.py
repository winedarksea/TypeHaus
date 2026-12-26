"""RM-M-BATH2's vanity: SEKTION wall cabinets hung as a floating box, AXSTAD matte white
fronts (the bed desk's), under a Corian Glacier White (or HI-MACS/Staron equal) top with a bonded
bowl from the deck's fabricator and lot (owner, 2026-10-22; notes/bath2_tub_deck_finish.md).

NOT ``# haus: editable``: ``FixtureType.needs`` is a ``frozenset``. The instance is
``FX-M-BATH2-SINK`` in plan/fixtures.py. Prices live in prices/.
"""

from __future__ import annotations

from library.placeables import front_zone
from plan.bath_finish import THEME_FAUCET_PART, THEME_MATERIAL_REFS
from plan.ikea_shared_products import FORBATTRA_MATTE_WHITE_30
from plan.lav_ports import lav_ports

from typehaus.library.placeables import sektion_ikea as stock
from typehaus.model import (
    FixtureType,
    Footprint2D,
    FurnitureType,
    ModelRepresentation,
    Product,
    ProductPart,
    Service,
    inch,
    pt,
)

# IKEA parts, all read on IKEA US 2026-12-26.
SEKTION_WALL_36_CAB = Product(
    tag="PROD-IKEA-SEKTION-WALL-36-2AXSTAD", brand="IKEA",
    model="SEKTION 36x15x30 wall, 2 AXSTAD matte white doors",
    name='SEKTION white wall cabinet, 36 x 14 3/4 x 30", two AXSTAD matte white doors',
    url="https://www.ikea.com/us/en/p/sektion-wall-cabinet-with-2-doors-white-axstad-matte-white-s89454945/",
    sku="894.549.45",
    source="IKEA US listing, read 2026-12-26: $338. Suspension rail sold separately; "
           "hinges and shelves included.",
)
SEKTION_WALL_15_CAB = Product(
    tag="PROD-IKEA-SEKTION-WALL-15-AXSTAD", brand="IKEA",
    model="SEKTION 15x15x30 wall, AXSTAD matte white door",
    name='SEKTION white wall cabinet, 15 x 14 3/4 x 30", AXSTAD matte white door',
    sku="594.670.63",
    url="https://www.ikea.com/us/en/p/sektion-wall-cabinet-white-axstad-matte-white-s59467063/",
    source="IKEA US listing, read 2026-12-26: $162; AXSTAD door 304.260.49 on frame "
           "902.654.54, hinges and shelves included. Suspension rail separate.",
)
SEKTION_SUSPENSION_RAIL = stock.SUSPENSION_RAIL.model_copy(update={
    "source": ("IKEA US listing, read 2026-10-22: $20; cut to the 51\" run.")})
SOLID_SURFACE_LAV_BOWL = Product(
    tag="PROD-SS-LAV-16X13", brand="Generic", model="solid-surface undermount lavatory, 16 3/8 x 13 x 5",
    name="Solid-surface undermount lavatory bowl, 16 3/8 x 13 x 5 in., integral front overflow, seam-bonded to the top",
    source=("Basic generic shape (owner, 2026-10-22): any maker's solid-surface bowl in this envelope. "
            "Drawn to the Corian 810P sheet, Jan 2026 revision: 16 3/8 x 13 x 5 in. bowl "
            "(415 x 329 x 127 mm), integral front overflow; the Nov 2018 sheet reads "
            "16 1/2 x 13 1/8 x 5 1/2. Fits the 17 1/4 x 13 in. envelope the Caxton held. "
            "Bonded by the deck's fabricator in the same white lot. "
            "https://www.tools.corian.com/IMG/pdf/corian_lav_810p_new.pdf"),
)
BATH2_VANITY_PRODUCTS = (SEKTION_WALL_36_CAB, SEKTION_WALL_15_CAB, SEKTION_SUSPENSION_RAIL,
                         SOLID_SURFACE_LAV_BOWL)

# ** 51 x 18 IS FIXED BY THE ROOM. ** The run grows north only, toward the water closet's 24" of
# clear floor (UPC 402.5), which starts 52 15/16" from the south wall. 51" of cabinet, the 1/2" end
# panel and 1/2" of counter past it make 52". The 18" depth holds the shower aisle. The cabinets
# stand 2 1/4" off W-M-W3 on a ledger chase (trap and supplies behind the box), so the 14 3/4"
# carcass plus 3/4" front lands at 17 3/4", under the 18" footprint.
#
# 15" storage cabinet at the SOUTH end, 36" sink cabinet at the NORTH end.
#
# The bowl hole, in the type's local frame (x along the run, -x south, +y toward the wall):
# the bowl's 16 3/8 x 13 CENTRED on the cabinets (x=0), where FX-M-BATH2-SINK's drain sits. It lies
# inside the 36" sink cabinet (x -10 1/2..+25 1/2), clear of its south side by 2 5/16", with 3"
# behind it for the faucet.
#
# Overall height includes the Genta raised-handle envelope above the 36 in. deck.
BATH2_VANITY_51 = FixtureType(
    tag="FX-VANITY-51-SEKTION",
    name='Vanity, 51" floating SEKTION, single basin, 15" storage + 36" sink cabinet',
    footprint=(inch(51), inch(18)),
    height=inch(36 + 8.4375),
    plan_symbol="vanity",
    model_representation=ModelRepresentation(symbol="solid-surface-vanity", material_refs=THEME_MATERIAL_REFS),
    basin=True,
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    clearances=(front_zone(inch(51), inch(18), inch(21), "lavatory front clearance"),),
    countertop_cutout=Footprint2D(points=(
        pt(inch(-8.1875), inch(-7.625)), pt(inch(8.1875), inch(-7.625)),
        pt(inch(8.1875), inch(5.375)), pt(inch(-8.1875), inch(5.375)),
    )),
    product_ref=SEKTION_WALL_36_CAB.tag,
    ports=lav_ports(18),
    parts=(THEME_FAUCET_PART, ProductPart(role="trap", product_ref="PROD-DEARBORN-707BN-1"),
           ProductPart(role="basin", product_ref="PROD-SS-LAV-16X13"),
           ProductPart(role="top", product_ref="PROD-CORIAN-GLACIER-WHITE"),
           ProductPart(role="frame", product_ref=SEKTION_WALL_15_CAB.tag),
           ProductPart(role="rail", product_ref=SEKTION_SUSPENSION_RAIL.tag, length=inch(51))),
    source="RM-M-BATH2 vanity, owner selection 2026-10-22, widened 2026-12-26: SEKTION 36x15x30 "
           "sink cabinet with two AXSTAD matte white doors (894.549.45) at the north end and a "
           "15x15x30 storage cabinet with an AXSTAD matte white door at the south end, both on a "
           "suspension rail (602.615.27) over a 2 1/4 in. ledger chase on W-M-W3, bottoms 5 1/2 in. "
           "AFF; both carry AXSTAD matte white shelving (door-and-shelf storage, no drawers). "
           "Corian Glacier White (or HI-MACS/Staron equal) top CT-M-BATH2-VANITY with a bonded "
           "16 3/8 x 13 in. solid-surface bowl (PROD-SS-LAV-16X13), centred on the cabinets; its south "
           "edge is about 1 9/16 in. off the cabinet side, so check the mounting flange. "
           "Bath2 faucet: Moen Genta LX 6702 (theme finish); single hole. Rejected: US HAVBACK (21 in. deep), Swanstone one-piece tops "
           "(22 in. deep, centred bowl).",
)

# The exposed north end. Cut from the 25x30 sheet to reach the wall, so it also closes the 2 1/4"
# chase; the cut edge goes to the wall and the front edge lines up with the doors.
BATH2_VANITY_END_PANEL = FurnitureType(
    tag="FT-M-BATH2-VANITY-END-30", name='FÖRBÄTTRA matte white end panel, 1/2 x 17 3/4 x 30"',
    footprint=(inch(0.5), inch(17.75)), height=inch(30), plan_symbol="sektion-cover-panel",
    product_ref=FORBATTRA_MATTE_WHITE_30.tag,
    source="North end of FX-M-BATH2-SINK, screwed from inside the sink cabinet. IKEA has no AXSTAD "
           "matte white cover panel (read 2026-12-26): compare the sheen side by side.",
)
