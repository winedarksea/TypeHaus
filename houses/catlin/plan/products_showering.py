"""Catlin showering products — valve, trims, heads, the BATH2 base (→ plan/products_interior.py).

Split out of ``products_interior.py`` for the 500-line rule in ``AGENTS.md`` on 2026-10-12,
when BATH2 went thermostatic. Same contract: identity only, never a price; the argument lives
in ``plan/fixture_types_wc.py`` and ``notes/bath2_shower.md``.

** HOUSE STANDARD: EVERY SHOWERHEAD IS ≤ 1.75 GPM ** (2026-10-12). The engine has no flow
field and nothing would read one, so the rating lives here, on each head's record.
"""

from __future__ import annotations

from plan.bath_finish import themed
from typehaus.model import Product

DELTA_MULTICHOICE_ROUGH = Product(
    tag="PROD-DELTA-R10000-UNWS", brand="Delta", model="R10000-UNWS",
    name="MultiChoice universal shower rough-in valve body, integral screwdriver stops",
    source="Delta Faucet product page, read 2026-09-06. ** THE DECIDING FACT IS ON DELTA'S "
           "OWN PAGE: ** the body 'accepts single, dual, or dual thermostatic cartridge' -- "
           "the cartridge lives in the TRIM, not the rough. One rough-in part in all five "
           "wet walls, and the pressure-balance-vs-thermostatic choice stays reversible from "
           "OUTSIDE the tile in 2041. Moen makes you pick Posi-Temp vs Moentrol vs ExactTemp "
           "as three different bodies at rough-in; Kohler's Rite-Temp is pressure-balance "
           "only. ASSE 1016 -- see notes/interior_selections.md for why that listing is "
           "not negotiable and why this part is not the one to import. 2026-10-12: the "
           "reversal was used once -- RM-M-BATH2 takes a 17T thermostatic trim on this same "
           "rough (PROD-DELTA-T17T). 2026-12-26: UNWS, the same body with a stop in each inlet, "
           "so a cartridge change does not shut off the house. The stops are reached with a "
           "screwdriver behind the trim plate.",
)
DELTA_T14459_TRIM = Product(
    tag="PROD-DELTA-T14459-SS", brand="Delta", model="T14459-SS",
    name="Modern Monitor 14 tub-and-shower trim with H2Okinetic head and spout, Stainless",
    source="Delta Faucet product page, read 2026-09-06. A COMPLETE trim -- valve trim, "
           "showerhead and tub spout in one box -- which removes the spout-matching problem "
           "and means the two 60\" combos need no separately specified head -- until "
           "2026-10-12, when PROD-DELTA-52535-SS (1.75 gpm) replaced the boxed head. Pressure "
           "balance (ASSE 1016), not thermostatic: every shower here is single-outlet, and a "
           "PB spool is nearly inert where a thermostatic element drifts and fails. Delta "
           "prices -SS at parity with chrome across most of the line, so the brushed-nickel "
           "premium being budgeted largely does not exist inside Delta. ** CONFIRM STOCK IN "
           "STAINLESS BEFORE THE PLUMBER ORDERS: ** Delta's stainless SHOWERING line is being "
           "thinned hard and several sibling SKUs came back discontinued.",
)
DELTA_T14459_TRIM_CHROME = DELTA_T14459_TRIM.model_copy(update={
    "tag": "PROD-DELTA-T14459", "model": "T14459",
    "name": "Modern Monitor 14 tub-and-shower trim with H2Okinetic head and spout, Chrome",
    "url": "https://www.deltafaucet.com/bathroom/product/T14459-SS.html",
    "source": "Delta product page, read 2026-12-26: the chrome of PROD-DELTA-T14459-SS, the same "
              "complete trim. Delta sells it in chrome, stainless and polished nickel, not brushed "
              "nickel. Delta's own shop showed it out of stock; retailers list it.",
})
SPEAKMAN_HOTEL_HEAD = Product(
    tag="PROD-SPEAKMAN-S-2005-H", brand="Speakman", model="S-2005-H-1",
    name="Hotel Anystream showerhead, 2.5 gpm, Brushed Nickel",
    source="Speakman product page, read 2026-09-06. The only mechanism on the market that "
           "cleans INSIDE the orifice -- the Anystream plungers self-descale, where every "
           "other head is soft-nub-and-thumb or unscrew-and-soak. Nobody sells a consumer "
           "head with a user-removable faceplate. 2.5 gpm is the 2018 UPC Table 403.1 limit "
           "and Minnesota adds no flow amendment (4714.0408 is entirely receptor lining and "
           "pitch), so this is legal here and is NOT a CA/WA 1.8 gpm SKU. It looks "
           "utilitarian rather than designed; that is the trade. ** SUPERSEDED 2026-10-12: ** "
           "no fixture uses it -- BATH2 took a 1.75 gpm combo head (PROD-MOEN-26008) and "
           "every head in the house is now <= 1.75 gpm. Kept for the revert.",
)
MOEN_ENGAGE_MAGNETIX = Product(
    tag="PROD-MOEN-26010SRN", brand="Moen", model="26010SRN",
    name="Engage Magnetix two-in-one showerhead/handshower, Spot Resist Brushed Nickel",
    source="Moen product page, read 2026-09-06. ** ONE OUTLET, WHICH IS THE ENTIRE POINT. ** "
           "A fixed head plus a separate handshower is TWO outlets and needs a diverter and "
           "a second riser -- and that is true whether the handshower hangs on a slide bar "
           "or on a wall elbow with a hook. Swapping the bar for a hook saves the blocking, "
           "not the valve. This is a magnetic combo: no diverter, no second riser, no "
           "blocking, and you still get a handheld for cleaning. Spending ~$500 of valve and "
           "trim to put a handshower in a basement sauna rinse is bad value. 1.75 gpm max "
           "(Moen page, re-read 2026-10-12), so it meets the house's 1.75 gpm standard.",
)
MOEN_ATTRACT_MAGNETIX = Product(
    tag="PROD-MOEN-26008", brand="Moen", model="26008",
    name="Attract Magnetix six-function rainshower combo, Chrome",
    source="Moen product page and 26008 spec sheet, read 2026-10-12. RM-M-BATH2's one "
           "outlet: a 6 3/4\" rainshower with a magnetically docked handshower on a 60\" "
           "metal hose. 1.75 gpm at 80 psi for units made after 3/1/2018 (2.0 before), "
           "WaterSense."
           " Chrome or 26008SRN by finish.bath_theme; no Spot Resist Stainless was found.",
)
MOEN_ATTRACT_MAGNETIX_NICKEL = MOEN_ATTRACT_MAGNETIX.model_copy(update={
    "tag": "PROD-MOEN-26008SRN", "model": "26008SRN",
    "name": "Attract Magnetix six-function rainshower combo, Spot Resist Brushed Nickel",
    "url": "https://moen.com/products/26008SRN",
    "source": "The brushed nickel of PROD-MOEN-26008, the same combo. Finish variant confirmed in retail listings, searched 2026-12-28.",
})
DELTA_17T_THERMO_TRIM = Product(
    tag="PROD-DELTA-T17T", brand="Delta", model="T17T059",
    name="Trinsic TempAssure 17T Series valve-only thermostatic trim, Chrome",
    source="Delta Trinsic 17T listings, read 2026-10-22: T17T059 is the Trinsic valve-only "
           "17T trim (T17T259 shower-only, T17T459 tub/shower); trim only, on the existing "
           "PROD-DELTA-R10000-UNWS rough. Thermostatic cartridge in the TRIM; separate "
           "temperature and volume levers; no diverter, which one outlet does not need. "
           "Trinsic (owner 2026-10-22), retained with the room's Moen Align T393 filler. "
           "Chrome, with the 26008 head. The cartridge "
           "carries the ASSE 1016 mark the rough-in argument in fixture_types_wc.py requires.",
)
# Delta makes no brushed nickel: stainless stands in, as on the suite's tub trim.
DELTA_17T_THERMO_TRIM_STAINLESS = DELTA_17T_THERMO_TRIM.model_copy(update={
    "tag": "PROD-DELTA-T17T-SS", "model": "T17T059-SS",
    "name": "Trinsic TempAssure 17T Series valve-only thermostatic trim, Stainless",
    "url": "https://www.deltafaucet.com/bathroom/product/T17T059-SS.html",
    "source": "The stainless of PROD-DELTA-T17T, the same trim and rough. Finish variant confirmed in retail listings, searched 2026-12-28.",
})
DELTA_UNIVERSAL_HEAD = Product(
    tag="PROD-DELTA-52535-SS", brand="Delta", model="52535-SS",
    name="Universal Showering 5-setting showerhead, Stainless",
    source="Delta 52535 spec sheet (DSP-B-52535), read 2026-10-12. 1.75 gpm max at 80 psi, "
           "WaterSense, ASME A112.18.1, 1/2\"-14 NPT, Touch-Clean nozzles. Replaces the head "
           "bundled in the T14459-SS box on RM-S-BATH1 and RM-S-SUITEBATH, which keeps the "
           "trim and spout; street ~$64-73. ABS body, not metal.",
)
DELTA_UNIVERSAL_HEAD_CHROME = DELTA_UNIVERSAL_HEAD.model_copy(update={
    "tag": "PROD-DELTA-52535", "model": "52535",
    "name": "Universal Showering 5-setting showerhead, Chrome",
    "url": "https://www.deltafaucet.com/bathroom/product/52535.html",
    "source": "Delta product page, read 2026-12-26: the chrome of PROD-DELTA-52535-SS, 1.75 gpm.",
})
SOLID_SURFACE_SHOWER = Product(
    tag="PROD-SOLID-SURFACE-SHOWER", brand="Swan",
    model="Swanstone SS-3636 + MSMK-9636-1 Modern Subway panels",
    name="Swanstone 36x36 single-threshold solid-surface shower pan and Modern Subway wall panels, White (.010)",
    url="https://swanstone.com/product/msmk-9636-1-36-x-96-swanstone-modern-subway-tile-glue-up-bathtub-and-shower-single-wall-panel/sw005003/sw005003-ms-010",
    source="Owner selection 2026-10-22 (family 2026-10-12); colour and panel style "
           "2026-10-29. SS-3636 product page, read 2026-10-22: 36 x 36 x 5 1/2 in., 4 1/2 "
           "in. threshold, ~32 x 33 1/2 in. interior, CENTRE molded-in Fit-Flo drain, 3 in. "
           "drain hole, 36 in. max door. Base and panels in White (.010), the closest match "
           "to the Corian Glacier White deck (Tahiti White .011 is the warmer alternative); "
           "panels are MSMK-9636-1 Modern Subway glue-up, 36 x 96 in., 6 x 24 in. simulated "
           "tile relief, 1/4 in., two for the two 3 ft walls. Confirm the chip under 5000 K "
           "and 2700 K. Confirm before ordering: the flange and threshold sides against the "
           "W threshold. The 96 in. panels stand on the 5 1/2 in. base and stop 5 1/4 in. "
           "under the ceiling: SWAN_TRIM_KIT caps them, painted board above.",
)
# The surround's top cap (review I2-002, owner 2026-11-01): Swan's own colour-matched trim.
SWAN_TRIM_KIT = Product(
    tag="PROD-SWAN-TK-105", brand="Swan", model="TK00105.010 (TK-105)",
    name="Swanstone wall panel trim kit for 96 in. panels, White (.010)",
    url="https://homedepot.com/p/Swan-105-in-Solid-Surface-Easy-Up-Adhesive-Shower-Wall-Trim-Kit-and-Corner-Molding-in-White-TK00105-010/100417999",
    source="Retailer listings (Home Depot TK00105-010, Ferguson STK105WH, First Supply "
           "SWATK105), read 2026-11-01: two 3 7/8 x 105 in. and two 3 7/8 x 74 in. "
           "solid-surface trim strips, 1/4 in., two 1 1/4 x 1/2 x 96 in. corner mouldings, "
           "adhesive and colour-matched silicone. One 74 in. strip cut in two caps both "
           "36 in. panels' top edges; the rest is spare. Carbide blade. Confirm the White "
           "(.010) kit, its contents and the price with the dealer.",
)

_FLEX_FRONT_CHROME = Product(
    tag="PROD-DREAMLINE-FLEX-3272", brand="DreamLine", model="SHDR-22327200-01",
    name="Flex 32-36 x 72 in. pivot shower door, clear glass, chrome",
    url="https://dreamline.com/product/dreamline-flex-32-36-inch-w-x-72-inch-h-semi-frameless-pivot-shower-door/shdr-22327200/shdr-22327200-01",
    source="Owner selection 2026-10-22: stock FRONT ONLY, not the enclosure/base kit. "
           "DreamLine Flex manual: 32-36 in. finished opening, 72 in. above threshold; "
           "minimum 1 3/8 in. FLAT threshold, finished solid jambs. Supplied top/bottom "
           "rails, pivot hardware and seals. Finish with the room's plumbing. North "
           "jamb is a preliminary supported post on the Corian deck, not a bare glass "
           "edge; confirm the hybrid mounting with DreamLine. The stock 32 x 80 north "
           "panel and post are separately budgeted. See notes/bath2_shower.md §3.",
)
BATH2_FLEX_FRONT = themed(_FLEX_FRONT_CHROME, _FLEX_FRONT_CHROME.model_copy(update={
    "model": "SHDR-22327200-04",
    "name": "Flex 32-36 x 72 in. pivot shower door, clear glass, brushed nickel",
    "url": "https://www.homedepot.com/p/307669731",
}))

# Retained library option; the BATH2 installation was removed 2026-11-02.
# The stall-drying fan (notes/bath2_shower.md §7). A CLASS record: the WhisperLine
# FV-10NLF1E the hand calc read was DISCONTINUED 2024-04-02.
INLINE_FAN_4 = Product(
    tag="PROD-INLINE-FAN-4", brand="Panasonic / Fantech / Broan (class)",
    model="4\" insulated inline fan, ~120 cfm free air",
    name='4" remote-mount inline fan, insulated housing, ~1 sone',
    source="Read against the Panasonic WhisperLine FV-10NLF1E (120 cfm free air, ~1 sone, "
           "insulated housing, 4\" collars), discontinued 2024-04-02 per Panasonic "
           "distributors. CONFIRM a current 4\" equal (Fantech, Broan, Panasonic) with a "
           "published curve of >= 95 cfm at 0.3-0.4 in. w.g. and a moisture-rated housing.",
)

# The bedroom-side intake filter for the BATH2 stall-drying fan. This 10x10x1 nominal
# filter sits behind the modeled 12x12 grille face; its face velocity stays well below
# the published 300 fpm rating point at the fan's 95 cfm design flow.
BATH2_STALL_FAN_FILTER = Product(
    tag="PROD-AAF-PERFECTPLEAT-HC-M8-10X10", brand="AAF Flanders",
    model="PerfectPleat HC M8, 10 x 10 x 1",
    name="MERV 8 high-capacity pleated panel filter",
    url="https://aafterms.aafintl.com/-/media/files/aaf/commercial-and-industrial/us-products/pleated-filters/perfectpleat-hc-m8/perfectpleat-hc-m8_prod_mark_sht_afp-1-210.pdf",
    source="AAF PerfectPleat HC M8 product data sheet, read 2026-10-22: ASHRAE 52.2 "
           "MERV 8; nominal 10 x 10 x 1 in., actual 9 1/2 x 9 1/2 x 3/4 in.; rated "
           "airflow 200 cfm at 300 fpm and 350 cfm at 500 fpm. Published initial "
           "resistance for the 1 in. filter is 0.23 in. w.g. at 300 fpm. The BATH2 "
           "fan's 95 cfm across the actual filter area is about 152 fpm; ~0.06 in. "
           "w.g. at that point is a square-law estimate, not a published rating. "
           "Maintenance recommendation for this intermittent fan: inspect monthly at first "
           "and replace every 3 months or sooner if visibly loaded.",
)

SHOWERING_PRODUCTS = (
    INLINE_FAN_4, BATH2_STALL_FAN_FILTER, BATH2_FLEX_FRONT,
    DELTA_MULTICHOICE_ROUGH, DELTA_T14459_TRIM, DELTA_T14459_TRIM_CHROME,
    DELTA_UNIVERSAL_HEAD_CHROME, SPEAKMAN_HOTEL_HEAD, MOEN_ENGAGE_MAGNETIX,
    MOEN_ATTRACT_MAGNETIX, DELTA_17T_THERMO_TRIM, DELTA_UNIVERSAL_HEAD, SOLID_SURFACE_SHOWER,
    SWAN_TRIM_KIT, MOEN_ATTRACT_MAGNETIX_NICKEL, DELTA_17T_THERMO_TRIM_STAINLESS,
)
