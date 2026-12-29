"""Selected bathroom accessories; prices stay in the house price book."""

from plan.bath_finish import themed

from typehaus import FurnitureType, Product, inch

MOEN_ALIGN_PAPER_HOLDER = Product(
    tag="PROD-MOEN-YB0408BN", brand="Moen", model="YB0408BN",
    name="Align pivoting toilet-paper holder, brushed nickel",
    url="https://shop.moen.com/products/yb0408ch?variant=49905631363382",
    source="Moen YB0408 technical specification, read 2026-10-22: 8.11 x 3.34 x 1.34 in. "
           "Post centres 6.77 in.; screw holes follow the supplied mounting template. "
           "https://assets.moen.com/shared/docs/product-specifications/yb0408sp.pdf",
)

PAPER_HOLDER = FurnitureType(
    tag="FT-MOEN-ALIGN-TP", name="Moen Align YB0408BN pivoting paper holder",
    footprint=(inch(8.11), inch(3.34)), height=inch(1.34),
    product_ref=MOEN_ALIGN_PAPER_HOLDER.tag, plan_symbol="pivoting-paper-holder",
    wall_fixing_points=((inch(-3.385), inch(0.67)), (inch(3.385), inch(0.67))),
    source="Bare hardware, not the roll. Bar centre 0.67 in. above base. "
           "Reserve 8.11 x 6 x 5.5 in. loaded space, bar at 26 in. AFF; "
           "pivot rises 6.77 in. plus post radius. Template controls final drilling.",
)

CABINET_BACKING_PAD = FurnitureType(
    tag="FT-TP-CABINET-BACKING-12", name='TP holder internal plywood backing pad, 12 x 5 1/2 in.',
    footprint=(inch(12), inch(0.75)), height=inch(5.5),
    plan_symbol="closet-board", wood_material_ref="cabinet-plywood",
    source="3/4 in. cabinet plywood inside the vanity side, covering both holder posts. "
           "Through-fasten both factory mounting plates with stainless machine screws "
           "sized to their holes, washers and locking nuts; trim length clear of storage. "
           "Check the supplied template against hinge pockets, shelf positions and trap. "
           "Do not rely on screw withdrawal from the cabinet side or treat as grab support.",
)

MOEN_ALIGN_PAPER_HOLDER_CHROME = MOEN_ALIGN_PAPER_HOLDER.model_copy(update={
    "tag": "PROD-MOEN-YB0408CH", "model": "YB0408CH",
    "name": "Align pivoting toilet-paper holder, chrome",
    "url": "https://shop.moen.com/products/yb0408ch",
})
PAPER_HOLDER_CHROME = PAPER_HOLDER.model_copy(update={
    "tag": "FT-MOEN-ALIGN-TP-CH", "name": "Moen Align YB0408CH pivoting paper holder",
    "product_ref": MOEN_ALIGN_PAPER_HOLDER_CHROME.tag, "plan_symbol": "pivoting-paper-holder-chrome",
})
PAPER_HOLDER_THEME = themed(PAPER_HOLDER_CHROME, PAPER_HOLDER).model_copy(update={
    "tag": PAPER_HOLDER.tag + "-THEME", "name": "Moen Align pivoting paper holder, bath theme finish",
})

# BATH2's shared WC/tub-head bar (2026-12-06), Align to match the TP holder.
MOEN_ALIGN_GRAB_24_CHROME = Product(
    tag="PROD-MOEN-YG0424CH", brand="Moen", model="YG0424CH",
    name='Align 24" designer grab bar, chrome',
    url="https://shop.moen.com/products/yg0424ch",
    source="Moen product page (2026-12-06): 1.25 in. bar, 27.24 in. overall, ADA, 500 lb pull "
           "into studs or blocking. Retail listings (build.com, First Supply): 24 in. mounting "
           "centres, 3 in. projection, flange 3 1/4 in. Moen names bars by centres (Iso sheet "
           "spc14389: 24 nominal = 24 in. centres, 27 1/4 in. overall).",
)

MOEN_ALIGN_GRAB_24_NICKEL = MOEN_ALIGN_GRAB_24_CHROME.model_copy(update={
    "tag": "PROD-MOEN-YG0424BN", "model": "YG0424BN",
    "name": 'Align 24" designer grab bar, brushed nickel',
    "url": "https://www.moen.com/products/YG0424BN",
})

GRAB_24_VERTICAL_CHROME = FurnitureType(
    tag="FT-GRAB-24-V-CH", name='Moen Align YG0424CH 24" grab bar, vertical',
    footprint=(inch(3.25), inch(3)), height=inch(27.25),
    product_ref=MOEN_ALIGN_GRAB_24_CHROME.tag,
    plan_symbol="grab-bar-vertical-chrome",
    wall_fixing_points=((inch(0), inch(1.625)), (inch(0), inch(25.625))),
    source="Hung vertical: flange centres 1 5/8 in. and 25 5/8 in. above the base (24 in. "
           "apart), 3 1/4 in. flanges, 3 in. off the finish face.",
)
GRAB_24_VERTICAL_THEME = GRAB_24_VERTICAL_CHROME.model_copy(update={
    "tag": "FT-GRAB-24-V-THEME", "name": 'Moen Align 24" grab bar, vertical, bath theme finish',
    "product_ref": themed(MOEN_ALIGN_GRAB_24_CHROME, MOEN_ALIGN_GRAB_24_NICKEL).tag,
    "plan_symbol": themed("grab-bar-vertical-chrome", "grab-bar-vertical"),
})

# The factory-backer entry bar for RM-S-BATH1's Sterling tub-shower, a part of its type.
STERLING_GRAB_18_NICKEL = Product(
    tag="PROD-STERLING-80001018N", brand="Sterling", model="80001018-N",
    name='18" straight grab bar, nickel',
    url="https://techcomm.kohler.com/techcomm/pdf/80001018_spec_US-CA_Sterling_en.pdf",
    source="Sterling spec sheet 80001018 (7-16-2026) p.1-2: anodized aluminium, ASTM F446, "
           "18 1/4 in. long, adjustable brackets 12 to 15 1/2 in. centres, 2 7/8 in. "
           "projection; no load rating published. Recommended on wall set 71374106; mount at "
           "its backerboard locations only (notes/wall_backing.md §4a).",
)

# The suite tub's entry bar: Sterling sells its own bar in nickel and matte silver only, so the
# themed one is Moen's. 12 in. centres sit in the 18 1/2 in. backer strip (wall_backing.md 4a).
MOEN_ALIGN_GRAB_12_CHROME = Product(
    tag="PROD-MOEN-YG0412CH", brand="Moen", model="YG0412CH",
    name='Align 12" designer grab bar, chrome',
    url="https://shop.moen.com/products/yg0412ch",
    source="Moen product page and distributor listings, read 2026-12-26: 1 1/4 in. bar, 15 1/4 "
           "in. overall, 2.95 in. projection. 12 in. centres follow Moen's naming (YG0424CH); "
           "check the template against the strip before drilling the wall set.",
)
MOEN_ALIGN_GRAB_12_NICKEL = MOEN_ALIGN_GRAB_12_CHROME.model_copy(update={
    "tag": "PROD-MOEN-YG0412BN", "model": "YG0412BN",
    "name": 'Align 12" designer grab bar, brushed nickel',
    "url": "https://www.moen.com/products/YG0412BN",
})

# RM-S-SUITEBATH's WC has no wall or cabinet side in reach of the bowl's front (2026-12-26).
# Moen's Sage stand is no longer found in chrome; this one is sold in both finishes.
KINGSTON_FLOOR_PAPER_HOLDER_CHROME = Product(
    tag="PROD-KINGSTON-CC2101", brand="Kingston Brass", model="CC2101",
    name="Georgian freestanding toilet-paper holder, chrome",
    url="https://www.zoro.com/kingston-brass-georgian-freestanding-toilet-paper-holder-chrome-cc2101/i/G3748745/",
    source="Retailer listings, read 2026-12-26: 21 1/2 in. high, 7 1/2 in. wide and across the "
           "base. No maker's sheet found; confirm on delivery.",
)
KINGSTON_FLOOR_PAPER_HOLDER_NICKEL = KINGSTON_FLOOR_PAPER_HOLDER_CHROME.model_copy(update={
    "tag": "PROD-KINGSTON-CC2108", "model": "CC2108",
    "name": "Georgian freestanding toilet-paper holder, brushed nickel",
    "url": "https://www.walmart.com/ip/25884308",
})
FLOOR_PAPER_HOLDER = FurnitureType(
    tag="FT-TP-FLOOR-THEME", name="Kingston Brass Georgian freestanding paper holder",
    footprint=(inch(7.5), inch(7.5)), height=inch(21.5), hand_movable=True,
    plan_symbol=themed("floor-paper-stand-chrome", "floor-paper-stand"),
    product_ref=themed(KINGSTON_FLOOR_PAPER_HOLDER_CHROME, KINGSTON_FLOOR_PAPER_HOLDER_NICKEL).tag,
    source="Loose on the floor; no blocking and no holes in the finish. Finish: bath_finish.py.",
)

BATH_ACCESSORY_PRODUCTS = (KINGSTON_FLOOR_PAPER_HOLDER_CHROME, KINGSTON_FLOOR_PAPER_HOLDER_NICKEL,
                           MOEN_ALIGN_PAPER_HOLDER, MOEN_ALIGN_PAPER_HOLDER_CHROME,
                           MOEN_ALIGN_GRAB_24_CHROME, MOEN_ALIGN_GRAB_24_NICKEL,
                           STERLING_GRAB_18_NICKEL,
                           MOEN_ALIGN_GRAB_12_CHROME, MOEN_ALIGN_GRAB_12_NICKEL)
BATH_ACCESSORY_TYPES = (FLOOR_PAPER_HOLDER, PAPER_HOLDER, PAPER_HOLDER_CHROME, CABINET_BACKING_PAD,
                        GRAB_24_VERTICAL_CHROME, PAPER_HOLDER_THEME, GRAB_24_VERTICAL_THEME)
