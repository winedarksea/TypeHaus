"""Catlin product catalog — brand and model number, as structured data (→ model/product.py).

Every product here was already chosen; it was chosen in *prose*. ``APPL-LG-WASHTOWER``'s
``name`` says "LG WashTower WKHC252HBA" and its ``source`` says it again in a paragraph, and
neither is something the sidebar, the schedules or the estimate can read — a reader chasing
"what did we actually buy" had to parse an English sentence. That is the "disconnected
document" problem in miniature, and this file is the fix: one record per chosen product,
referenced by ``product_ref`` from the type or material that is it.

**Identity only, never a price** (``plans/01-decisions.md`` #28). Not a dollar figure, not a
vendor, not availability — those belong to ``prices.toml`` and ``costs.toml``, which are the
house's own documents and stay outside the model. ``library/hardware/`` has shipped
manufacturer + model since the connector catalog landed; this is the same split, written down.

NOT ``# haus: editable``: like ``appliance_types.py`` and ``lighting_types.py`` this is a
catalog of definitions, not placed instances. Nothing here is draggable in the UI.

**The prose stays.** Each type's ``name=`` and ``source=`` are unchanged — this record carries
the identity, the ``source`` keeps the reasoning (why Frigidaire and not LG, why no water is
connected, what the datasheet said and when it was read), and rewriting the names to avoid
saying a model number twice would churn every schedule and its tests for no gain.
"""

from __future__ import annotations

from plan.bath_finish import themed
from plan.bath1_storage_types import BATH1_STORAGE_PRODUCTS
from plan.products_air import AIR_PRODUCTS
from plan.products_trim_stock import TRIM_STOCK_PRODUCTS
from plan.bath2_vanity_types import BATH2_VANITY_PRODUCTS
from plan.bed_desk_types import BED_DESK_PRODUCTS
from plan.bed_reading_corner_types import BED_READING_CORNER_PRODUCTS
from plan.bedroom_wardrobe_types import BEDROOM_WARDROBE_PRODUCTS
from plan.closet_types import CLOSET_PRODUCTS
from plan.decking_selection import TREX_TIDE_POOL_PRODUCT
from plan.electrical_floor_types import FLOOR_BOX_PRODUCT
from plan.air_handler_installation_types import AIR_HANDLER_INSTALLATION_PRODUCTS
from plan.equipment_hanger_products import EQUIPMENT_HANGER_PRODUCTS
from plan.kitchen_sink_types import DEARBORN_KITCHEN_TRAP, KRAUS_BOLDEN, KRAUS_KHU100_32
from plan.living_east_run_types import LIVING_EAST_RUN_PRODUCTS
from plan.plant_liner_selection import EXTRUTECH_P1600
from plan.plant_room_types import PLANT_ROOM_PRODUCTS
from plan.products_basement_carpet import BASEMENT_CARPET_PRODUCTS
from plan.products_bedroom_carpet import BEDROOM_CARPET_PRODUCTS
from plan.doorway_transitions import TRANSITION_PRODUCTS
from plan.products_floor_tiles import FLOOR_TILE_PRODUCTS
from plan.flooring_selection import COTTON_OAK_PRODUCT, RED_OAK_STRIP_PRODUCT
from plan.products_entry_screen import ENTRY_SCREEN_PRODUCTS
from plan.products_ikea import IKEA_PRODUCTS
from plan.products_interior import INTERIOR_PRODUCTS
from plan.products_laundry import LAUNDRY_PRODUCTS
from plan.study_bookcase_types import STUDY_BOOKCASE_PRODUCTS
from plan.ikea_shared_products import IKEA_SHARED_PRODUCTS
from plan.titanium_types import TITANIUM_PRODUCTS
from typehaus.library.electrical_leviton import R1450
from typehaus.library.placeables import OPT_IN_FURNITURE_PRODUCTS, STARTER_FURNITURE_PRODUCTS
from typehaus.model import Product

WY_INFINITY = Product(
    tag="PROD-WY-INFINITY-TW10", brand="WarmlyYours", model="TW-F10BS-HP",
    name="Infinity 10-bar towel warmer, brushed stainless, plug-in or hardwired",
    url="https://www.warmlyyours.com/en-US/publications/INFINITY-DUAL-CONNECTION-TOWEL-WARMER-SELL-SHEET-B.pdf",
    source="Maker's manual and sell sheet, read 2026-12-29: 150 W, 120 V, cETLus, $415.",
)

PEET_ORIGINAL_M97 = Product(
    tag="PROD-PEET-ORIGINAL-M97", brand="PEET", model="M97",
    name="Original boot and shoe dryer, one pair, convection",
    url="https://www.farmandhomesupply.com/peet-original-boot-shoe-dryer-m97.html",
    source="Retailer page read 2026-12-29: 36 W, 9.5 x 9.5 x 22 in., about $60.",
)


SEVERIN_WK3422 = Product(
    tag="PROD-SEVERIN-WK3422", brand="SEVERIN", model="WK 3422",
    name="Professional tea maker with automatic lift function, UK plug",
    url="https://severin.com/en-en/nutrition-preparation/coffee-breakfast/"
        "kettles-tea-makers/wk-3422-professional-tea-maker-with-automatic-lift-function/",
    source="Manufacturer dimensions and 3000 W rating, read 2026-10-25. UK plug and "
           "no-true-neutral requirement confirmed by owner; see APPL-SEVERIN-WK3422.",
)

DELONGHI_RIVELIA = Product(
    tag="PROD-DELONGHI-EXAM44055W", brand="De’Longhi", model="EXAM44055W",
    name="Rivelia fully automatic espresso machine, Arctic White",
    url="https://www.delonghi.com/en-us/p/"
        "rivelia-rivelia-fully-automatic-espresso-machine--arctic-white/"
        "EXAM44055W.html?pid=0132250087",
    source="De’Longhi US product specifications, read 2026-10-25: "
           "9.75 W x 17 D x 14.75 H inches, matte Arctic White, 120 V, 1450 W. "
           "Assembled envelope; internal symbol proportions approximate product photographs.",
)

# --- the LG kitchen and laundry ---------------------------------------------------------
#
# The owner's LG choice, three machines (plan/appliance_types.py). The model number IS the
# order — LG sells the WashTower in two finishes (WKHC252HBA black steel, WKHC252HWA white),
# so the letter that ends the model is a real distinction and not a suffix to trim.
LG_WASHTOWER = Product(
    tag="PROD-LG-WKHC252HBA", brand="LG", model="WKHC252HBA",
    name="WashTower (washer + heat-pump dryer)",
    source="LG USA spec sheet, read 2026-08-24 — see APPL-LG-WASHTOWER for the dimensions "
           "and the electrical requirement this identity was chosen against.",
)
LG_INDUCTION_RANGE = Product(
    tag="PROD-LG-LSIL6336FE", brand="LG", model="LSIL6336FE",
    name="InstaView 30\" induction slide-in range",
    source="LG Pro Builder spec sheet, read 2026-08-24. The LG STUDIO LSIS6338F is the same "
           "chassis in Studio trim; several retailers show it discontinued.",
)
# The two kitchen appliances LG does not make (owner 2026-10-22; plan/appliance_types.py).
ISE_BADGER_5 = Product(
    tag="PROD-ISE-BADGER5", brand="InSinkErator", model="Badger 5",
    name="Badger 5 1/2 HP continuous-feed food waste disposer",
    url="https://www.insinkerator.com/documents/badger-5-specifications-en-us-121004.pdf",
    source="InSinkErator Badger 5 specification sheet, read 2026-10-22: 1/2 HP Dura-Drive "
           "induction motor, 11 1/2 in. overall height, 6 5/16 in. body, 1 1/2 in. slip-joint "
           "outlet. UPGRADE PICK: Evolution Excel (1 HP, multi-stage grind, quietest), same "
           "Quick Lock sink mount, if the price is acceptable. Rechecked 2026-10-24: "
           "current US sheet drawing says 12 5/8 in. overall but table says 11 1/2; "
           "outlet is 6 in. below sink bottom plus 1/2 in. for stainless. Retain the "
           "existing model envelope pending delivered-unit dry-fit; see "
           "notes/kitchen_sink_installation.md section 5.",
)
BROAN_BWP1304SS = Product(
    tag="PROD-BROAN-BWP1304SS", brand="Broan", model="BWP1304SS + ARKBWP",
    name='30" pyramidal wall-chimney hood, 450 CFM, stainless, with the non-duct kit',
    source="Retailer listings, read 2026-10-22: 30 in. convertible wall chimney, 450 CFM "
           "internal blower, 3 speeds, LED, HVI. Ductless with Broan's ARKBWP non-duct kit "
           "(plenum, charcoal filters); replacement charcoal FILTERBWPTS. Confirm ARKBWP "
           "against the hood's install guide. Chimney, not under-cabinet: nothing hangs over "
           "the range. A recirculating hood traps grease and some odour, but not heat, "
           "moisture or most fine particles; the operable windows by the range do that.",
)
LG_DISHWASHER = Product(
    tag="PROD-LG-LDTS5552S", brand="LG", model="LDTS5552S",
    name="QuadWash 24\" dishwasher with TrueSteam and 3rd rack",
    source="LG USA listing and owner's manual, read 2026-08-24.",
)

# --- the Frigidaire cold-storage pair ----------------------------------------------------
#
# Not LG, and the reason is the bay rather than the badge — ``plan/appliance_types.py``'s
# note carries it in full. Two products, one order: they stand against each other, which is
# what TWINSPAIRKIT is for.
FRIGIDAIRE_ALL_REFRIGERATOR = Product(
    tag="PROD-FRIGIDAIRE-FPRU19F8WF", brand="Frigidaire", model="FPRU19F8WF",
    name="Professional 19 cu ft all-refrigerator column",
    source="Frigidaire spec sheet rev 10/21 and the shared Use & Care manual, read 2026-08-24.",
)
FRIGIDAIRE_ALL_FREEZER = Product(
    tag="PROD-FRIGIDAIRE-FPFU19F8WF", brand="Frigidaire", model="FPFU19F8WF",
    name="Professional 19 cu ft all-freezer column",
    source="Frigidaire spec sheet rev 10/21 and the shared Use & Care manual, read 2026-08-24.",
)

# --- mechanical and the backup microgrid -------------------------------------------------
#
# The 120 V plug-in ProTerra since 2026-10-31 (was the 240 V PROPH80 T2 RH400-30). Model
# variant 700951 is Rheem's own number for it; no retail SKU is recorded.
RHEEM_PROTERRA_80 = Product(
    tag="PROD-RHEEM-PROPH80", brand="Rheem", model="PROPH80 T0 RH120-M",
    name="ProTerra Plug-in heat-pump water heater with HydroBoost, 80 gal, 120 V",
    source="Rheem spec sheet RH-PIHP-SC-NO-SO-SS Rev. 1 (04/26) and the plug-in Use & Care "
           "(shared circuit); ENERGY STAR PD 3555363. See EQ-T-WATER-HEATER for ratings.",
)
# "12kPV" is the PV *input*, not the output — the naming trap EQ-T-EG4-12KPV's note exists to
# defuse. Carried as the model because it is what EG4 prints on the box and what an order
# names; the 8 kW that matters to the autonomy calc stays on the EquipmentType, where a
# number belongs.
EG4_12KPV = Product(
    tag="PROD-EG4-12KPV", brand="EG4", model="12kPV",
    name="12kPV hybrid inverter",
    source="EG4 spec sheet, read 2026-08-02. HA: RS-485 Modbus via an Ethernet adapter, EG4 "
           "web monitor in local mode (one client per link; firmware support to verify). "
           "Built-in APsmart rapid-shutdown transmitter (module-level receivers pair to it). "
           "notes/smart_home.md.",
)
EG4_POWERPRO_WALLMOUNT = Product(
    tag="PROD-EG4-POWERPRO-WM", brand="EG4", model="WallMount Indoor 280Ah",
    name="WallMount Indoor 280Ah 14.3 kWh LFP battery",
    source="EG4 product literature — UL 9540 listing declared on EQ-T-ESS-BATT, which is "
           "where a check reads it.",
)
# The ventilator. It is the one machine in this house whose *identity* changed a number the
# checks read: the placeholder it replaced carried SRE 0.75 with a `# TODO verify datasheet`
# against it, and the real unit's certified figure at this site's -15 F design temperature
# is 0.65. Picking the product moved the block load, which is the whole argument for
# recording what was actually bought.
BROAN_B210E75RT = Product(
    tag="PROD-BROAN-B210E75RT", brand="Broan", model="B210E75RT",
    name="B210E75RT energy recovery ventilator, 206 CFM at 0.4\" w.g. (HVI 2004940)",
    source="Broan published specifications, read 2026-08-25 — see EQ-T-BROAN-B210E75RT "
           "(plan/mep_erv_types.py) for the airflow, the port size and the two SRE figures, and "
           "for why the -13 F one is the one authored.",
)

# ============================ THE ERV'S STANDARD PARTS ================================
#
# NEW 2026-09-12 (the buildability study BLD-08). The distribution used to be a proprietary
# 160 mm/75 mm radial system with three US sellers and no Minnesota dealer, and the owner's
# decision is not to buy one. What replaced it is a class of part rather than a SKU, which is
# exactly what a `Product` row is for: these name no brand, because the point of the decision
# is that any supply house has them. ** `brand=""` IS THE POINT, NOT AN OMISSION: ** the
# field's own comment says an empty `model` is "a real and honest state" where a brand has
# been chosen and a model has not, and this is the same claim one field further left. A brand
# here would be a false precision — the opposite of the Broan row above, where the identity
# moved a number a check reads.
ERV_PLENUM_FABRICATED = Product(
    tag="PROD-ERV-PLENUM-FAB", brand="", model="",
    name="Fabricated galvanized air plenum, 8\" inlet collar, N x 4\" dampered ports",
    source="Sheet-metal shop fabrication to the spec on EQ-T-ERV-MANIFOLD-6/-6-EXH/-10: "
           "26 ga galvanized box, one 8 in. inlet collar, N 4 in. start collars each with an "
           "integral butterfly balancing damper, seams sealed with mastic. The same thing "
           "this house already buys for EQ-T-ERV-MIXING-BOX. No brand: every shop builds it.",
)
ERV_START_COLLAR_DAMPERED = Product(
    tag="PROD-ERV-COLLAR-4-DAMPER", brand="", model="",
    name="4\" start collar with integral butterfly damper",
    source="Commodity bath-fan part, on the attic plenum. Branches off tees take an in-line "
           "damper (PROD-AIR-DAMPER-4-MANUAL). notes/erv_static_budget.md §8 is explicit "
           "that a terminal is never balanced at its grille face. Priced inside the plenum "
           "rows in prices.toml, not separately: fitting a collar is part of making the box.",
)
ERV_VOLUME_DAMPER_4 = Product(
    tag="PROD-ERV-DAMPER-4", brand="", model="",
    name="4\" in-line volume damper",
    source="The in-line alternative to a start-collar damper, for a run a plenum cannot be "
           "reached at. The runs' own dampers bill as PROD-AIR-DAMPER-4-MANUAL "
           "(plan/ducts.py); this row is unused.",
)
# The sauna's two closeable vents. Wood, not plastic: a sauna vent sits in 80-100 C air (the
# supply is over the heater) and the trade makes them in aspen/alder/cedar for that. One
# part for both ends, US-sold (owner, 2026-10-29; the UK Finnmark 713H was the stand-in).
PROSAUNAS_VENT_HATCH_ASPEN = Product(
    tag="PROD-PROSAUNAS-VENT-HATCH-ASPEN", brand="ProSaunas",
    model="Aspen Air Hatch, SA-VNT-HTCH-ASP",
    name="Adjustable sauna vent hatch, aspen, sliding panel, 11 x 5.2 x 0.5 in",
    url="https://saunamarketplace.com/product/prosaunas-adjustable-sauna-vent-hatch-in-aspen/",
    source="Sauna Marketplace product page, read 2026-10-29: natural aspen, 11 in. W x 5.2 in. "
           "H x 0.5 in. D (282 x 133 x 12 mm), 'slide the wooden panel to adjust the "
           "opening', vent cover only; US$73.10, US shipping US$22.95 (free over US$200). "
           "Cutout and free area are not published: ask (844) 565-1113 before cutting. "
           "Thermo-aspen version same size (~US$88). DIY: this is two slotted aspen boards with "
           "one sliding in a rebate, an easy shop build from offcuts if the part is unavailable.",
)

# Purchased study door. Geometry and clearances are structured on DT-INT-BOOKCASE30;
# this record is the order identity only. A custom 32 in. RO (owner, 2026-11-01).
MURPHY_BOOKCASE_30 = Product(
    tag="PROD-MURPHY-BOOKCASE-30", brand="Murphy Door", model="Flush Mount Bookcase Door",
    name="Flush-mount bookcase door, 30 x 80 nominal (custom width), west-hinged in-swing",
    source="Custom width; scaled from the 36 in. chart; confirm with Murphy. Ordered by "
           "rough opening, 32 x 82 in.; factory body 28 3/4 x 78 1/2 x 8 1/4 in.; "
           "36 1/2 in. casing envelope; 24 1/4 in. passage; 1 1/2 in. hinge-side wall "
           "clearance. 36 in. chart (Murphy Door instruction manuals and measurement charts, "
           "read 2026-09-19): body 34 3/4 in., RO 38 x 82, casing 42 1/2, passage 30 1/4. "
           "Verify threshold anchorage, jamb fasteners and delivered-unit connection "
           "details before installation.",
)

# --- RM-M-BATH2's drop-in bath (2026-08-29; K-1130-W1 since 2026-10-22) -----------------
#
# The owner's selection. It earns a Product record because the SKU decides the plan:
#
#   * it is a DROP-IN, so it needs a framed deck (TUBDECK_INT_2X3);
#   * "-W1" IS the Bask heated surface: a dedicated 120 V / 15 A Class A GFCI circuit
#     (CKT-BATH2-TUB) with the outlet behind the bath, near the heater-end power supply;
#   * "-0" is White.
#
# Replaced the oval 59 11/16" x 35 3/4" K-5713-W1 on a reviewer's prompt. Not for legroom
# (the oval's bottom is 43" x 25 5/8", this one's 42" x 23 1/2"): for a deck 3 3/4" narrower,
# a published cutout, a 34-degree backrest and 17 1/8" of water.
KOHLER_UNDERSCORE_1130_W1 = Product(
    tag="PROD-KOHLER-1130-W1-0", brand="Kohler", model="K-1130-W1-0",
    name="Underscore 60\" x 32\" drop-in bath with Bask heated surface, White",
    url="https://techcomm.kohler.com/techcomm/pdf/K-1130-W1_spec_US-CA_Kohler_en.pdf",
    source="Kohler specification sheet K-1130-W1, US-CA 10-14-2026, read 2026-10-22. "
           "60 x 32 x 21 in., acrylic, 81 lb, 81 gal, 17 1/8 in. water depth, basin top "
           "55 1/8 x 27 1/8, bottom 42 x 23 1/2, min. floor load 59 lb/ft2. Drop-in cutout "
           "59 1/2 x 31 1/2. Reversible end drain 12 9/16 in. from the end; heater pad at the "
           "lumbar (34 deg) end; access panel 20 in. L x 15 in. H minimum there. Heated "
           "surface 120 V / 0.5 A / 65 W on one 120 V 15 A Class A GFCI circuit. Requires "
           "K-7271 or K-7272 Clearflo. Hot supply >= 70% of capacity: 57 gal against the "
           "80-gal EQ-B-WH.",
)
# The waste-and-overflow the bath requires, sold separately - PVC rather than the K-7271
# brass because PR-B-TUB2-DRAIN is PVC to the stack and the tee is buried in a knee-wall
# box behind a 14x14 panel where nobody will ever see it. This is what sets the branch at
# 1 1/2": the spec sheet's drawing labels a 1 1/2 in. bath drain, and the run was authored
# at 2" against the FX-TUB-60 allowance.
_CLEARFLO_CHROME = Product(
    tag="PROD-KOHLER-7272", brand="Kohler", model="K-7272-CP",
    name="Clearflo slotted overflow bath drain, PVC with polished chrome trim",
    source="Kohler specification sheet K-7272_spec_US-CA, read 2026-08-29 - 1 1/2 in. PVC "
           "tee with 18 in. supply pipes cut to fit. Listed by K-1130-W1's spec sheet as a "
           "required product (K-7271 brass is the alternate), with no change to its "
           "drawn measurements. "
           "Bath2 chrome trim K-7272-CP selected 2026-10-22, -BN by finish.bath_theme; PVC "
           "body remains. "
           "https://www.kohler.com/en/products/bathtubs/shop-bathtubs-shower-drains/"
           "clearflo-slotted-overflow-bath-drain-7272?skuId=7272-CP",
)
KOHLER_CLEARFLO_7272 = themed(_CLEARFLO_CHROME, _CLEARFLO_CHROME.model_copy(update={
    "model": "K-7272-BN",
    "name": "Clearflo slotted overflow bath drain, PVC with brushed nickel trim",
}))


# --- the 14-50R ----------------------------------------------------------------------------
# The EVSE is hardwired since 2026-10-30 (ED-G-EV-1450 is a junction box), so the garage no
# longer uses a 14-50R. This is the range receptacle's product (1450R, copper-only terminals).
# The shared catalog's `ED-T-EV-1450` cannot name a house `Product` (a library entry that does
# is an `integrity.unknown_product_ref` ERROR in houses/starter).
LEVITON_EV_RECEPTACLE_1450R = R1450.model_copy(update={
    "source": ("Leviton product page and specification sheet for catalog 1450R, read 2026-09-20 "
           "- 50 A, 125/250 VAC, 3-pole 4-wire, flush mount, black, high-impact nylon face on "
           "a galvanized steel strap, cULus listed (UL 498). Terminals torque to 75 in-lb and "
           "accept #4, #6 or #8 AWG COPPER only (#10 solid permitted for the ground); no "
           "aluminium or copper-clad.")})

# The below-grade membrane (Minn. R. 1309.0406 subp. 2 item 5). Applied to the library's
# `waterproofing` material in plan/manifest.py by `with_product_refs`.
GCP_BITUTHENE_3000 = Product(
    tag="PROD-GCP-BITUTHENE-3000", brand="GCP Applied Technologies", model="Bituthene 3000",
    name="60-mil self-adhered rubberised-asphalt waterproofing membrane",
    source="GCP Bituthene 3000 data sheet: 0.05 perm, 300% elongation, 200 ft hydrostatic "
           "head, crack-cycled -25 F. Basis of design; Polyguard 650 and Carlisle MiraDRI 860 "
           "are equals. Below 40 F spec Bituthene Low Temperature with Primer B2 LVC.",
)


# The machines above, then the 2026-09-06 interior-selection pass (plan/products_interior.py).
# One catalog to every ``product_ref`` and to the manifest; two files only because of the
# 500-line rule.
PRODUCTS = (
    WY_INFINITY, PEET_ORIGINAL_M97, SEVERIN_WK3422, DELONGHI_RIVELIA,
    TREX_TIDE_POOL_PRODUCT, EXTRUTECH_P1600, GCP_BITUTHENE_3000,
    LG_WASHTOWER, LG_INDUCTION_RANGE, LG_DISHWASHER, ISE_BADGER_5, BROAN_BWP1304SS,
    KRAUS_KHU100_32, KRAUS_BOLDEN, DEARBORN_KITCHEN_TRAP,
    FRIGIDAIRE_ALL_REFRIGERATOR, FRIGIDAIRE_ALL_FREEZER,
    RHEEM_PROTERRA_80, EG4_12KPV, EG4_POWERPRO_WALLMOUNT,
    BROAN_B210E75RT, MURPHY_BOOKCASE_30,
    ERV_PLENUM_FABRICATED, ERV_START_COLLAR_DAMPERED, ERV_VOLUME_DAMPER_4,
    PROSAUNAS_VENT_HATCH_ASPEN, *AIR_PRODUCTS,
    KOHLER_UNDERSCORE_1130_W1, KOHLER_CLEARFLO_7272,
    LEVITON_EV_RECEPTACLE_1450R,
    FLOOR_BOX_PRODUCT,
    *ENTRY_SCREEN_PRODUCTS, COTTON_OAK_PRODUCT, RED_OAK_STRIP_PRODUCT,
    *INTERIOR_PRODUCTS, *IKEA_PRODUCTS, *LAUNDRY_PRODUCTS, *FLOOR_TILE_PRODUCTS, *BEDROOM_CARPET_PRODUCTS, *BASEMENT_CARPET_PRODUCTS, *TRANSITION_PRODUCTS, *CLOSET_PRODUCTS,
    *BEDROOM_WARDROBE_PRODUCTS, *BATH1_STORAGE_PRODUCTS,
    *IKEA_SHARED_PRODUCTS, *STUDY_BOOKCASE_PRODUCTS,
    *BED_READING_CORNER_PRODUCTS, *BED_DESK_PRODUCTS,
    *BATH2_VANITY_PRODUCTS, *LIVING_EAST_RUN_PRODUCTS,
    *PLANT_ROOM_PRODUCTS, *OPT_IN_FURNITURE_PRODUCTS, *STARTER_FURNITURE_PRODUCTS, *TITANIUM_PRODUCTS,
    *TRIM_STOCK_PRODUCTS, *EQUIPMENT_HANGER_PRODUCTS, *AIR_HANDLER_INSTALLATION_PRODUCTS,
)
