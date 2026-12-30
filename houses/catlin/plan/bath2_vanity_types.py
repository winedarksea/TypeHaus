"""RM-M-BATH2's vanity: 15"-deep SEKTION base cabinets on legs (hung until 2026-12-29),
AXSTAD matte white fronts (the bed desk's), under a Corian Glacier White (or HI-MACS/Staron equal) top with a bonded
bowl from the deck's fabricator and lot (owner, 2026-10-22; notes/bath2_tub_deck_finish.md).

NOT ``# haus: editable``. The vanity's own type is FX-VANITY-60-SEKTION; the instance is
``FX-M-BATH2-SINK`` in plan/fixtures.py. Prices live in prices/.
"""

from __future__ import annotations

from plan.ikea_shared_products import FORBATTRA_MATTE_WHITE_80

from typehaus.library.placeables import sektion_ikea as stock
from typehaus.model import FurnitureType, Product, inch

# IKEA parts, read on IKEA US 2026-12-26 and (the base cabinets) 2026-12-29.
SEKTION_BASE_30_CAB = Product(
    tag="PROD-IKEA-SEKTION-BASE-30-15-AXSTAD", brand="IKEA",
    model="SEKTION 30x15x30 base, AXSTAD matte white doors",
    name='SEKTION white base cabinet, 30 x 15 x 30", two AXSTAD matte white doors',
    sku="694.669.30",
    url="https://www.ikea.com/us/en/p/sektion-base-cabinet-with-shelves-2-doors-white-axstad-matte-white-s69466930/",
    source="IKEA US listing, read 2026-12-29: $298; two AXSTAD doors 304.260.49 on frame "
           "502.653.90, UTRUSTA damped hinges 805.248.82 and shelves included. 15 3/8 in. deep. "
           "Legs, toe kick and suspension rail separate.",
)
SEKTION_BASE_15_CAB = Product(
    tag="PROD-IKEA-SEKTION-BASE-15-15-AXSTAD", brand="IKEA",
    model="SEKTION 15x15x30 base, AXSTAD matte white door",
    name='SEKTION white base cabinet, 15 x 15 x 30", AXSTAD matte white door',
    sku="294.550.33",
    url="https://www.ikea.com/us/en/p/sektion-base-cabinet-with-shelves-white-axstad-matte-white-s29455033/",
    source="IKEA US listing, read 2026-12-29: $165; AXSTAD door 304.260.49 on frame "
           "302.653.91, UTRUSTA damped hinges 805.248.82 and shelves included. "
           "Legs, toe kick and suspension rail separate.",
)
SEKTION_SUSPENSION_RAIL = stock.SUSPENSION_RAIL.model_copy(update={
    "source": ("IKEA US listing, read 2026-10-22: $20; cut to the 60\" run.")})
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
BATH2_VANITY_PRODUCTS = (SEKTION_BASE_30_CAB, SEKTION_BASE_15_CAB, SEKTION_SUSPENSION_RAIL,
                         SOLID_SURFACE_LAV_BOWL)

# The exposed end, floor to box top. One 25x80 sheet cuts both baths' panels; each reaches
# the wall, so it also closes the 2 1/4" chase; the cut edge goes to the wall and the front edge lines up with the doors.
BATH2_VANITY_END_PANEL = FurnitureType(
    tag="FT-M-BATH2-VANITY-END-34", name='FÖRBÄTTRA matte white end panel, 1/2 x 17 3/4 x 34 1/2"',
    footprint=(inch(0.5), inch(17.75)), height=inch(34.5), plan_symbol="sektion-cover-panel",
    product_ref=FORBATTRA_MATTE_WHITE_80.tag,
    source="North end of FX-M-BATH2-SINK, screwed from inside the north cabinet. IKEA has no AXSTAD "
           "matte white cover panel (read 2026-12-26): compare the sheen side by side.",
)
