"""Entry screen and service-door products."""
from typehaus import Product, inch

ENTRY_SCREEN_PRODUCTS = (
    Product(tag="PROD-BW-MDO", brand="Roseburg", model="DuraGard Premium MDO, 3/4in",
            url="https://www.roseburg.com/resources/duragard-mdo-premium-flyer/",
            source="Exterior-grade MDO; white exterior primer/topcoats on both faces and edges. "
                   "Confirm local 3/4in stock and coating system before purchase."),
    Product(tag="PROD-G-SERVICE-LEVER", brand="Schlage", model="F51A LAT 622",
            url="https://www.schlage.com/en/home/products/F51ALATFFF.html",
            source="Matte black Latitude keyed entry, 2-3/8in backset; use a conservative "
                   "2-1/2in face projection budget and 4-1/8in hingeward lever envelope; "
                   "verify actual assembly/operated lever. Existing entry allowance pays lockset."),
    # The east piers' reveal ring (east_posts.EAST_PIER_TOP): a 1 x 1/2in half-round bent
    # round a 13 1/2in groove floor, bedded in polyurethane. Exterior rating to confirm.
    Product(tag="PROD-BW-PIER-BEAD", brand="Ekena Millwork", model="MLDFHR100X144",
            name="Flexible half-round moulding, 1in x 1/2in x 144in, resin, primed",
            url="https://homedepot.com/p/Ekena-Millwork-1-in-x-144-in-x-1-2-in-Resin-Half-Round-Flexible-Moulding-MLDFHR100X144/313340265",
            stock_length=inch(144),
            source="Home Depot listing (search, 2026-12-03): 1in x 1/2in, flexible for curved "
                   "walls. Exterior use and paint system NOT stated: confirm with Ekena before "
                   "ordering; equal: Flex Trim polyurethane half-round (listed interior/exterior, "
                   "paint for exterior)."),
    Product(tag="PROD-BW-PIER-BEAD-SEALANT", brand="Sika", model="Sikaflex-1a, white",
            name="Polyurethane sealant, 10.1 oz cartridge",
            source="The bead's bed in the cast groove: bonds concrete and primed resin, "
                   "paintable. Generic exterior urethane; any equal."),
)
