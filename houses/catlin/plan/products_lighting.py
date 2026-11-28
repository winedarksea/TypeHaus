"""Catlin lighting products — the 2026-09-06 interior pass (→ plan/products_interior.py).

The 2026-10-28 product selections live in plan/products_lighting_selected.py.

Split off its parent for the 500-line rule, and the subject splits cleanly: everything here
is a luminaire, a tape or a driver, and every one of them answers to two house rules that no
plumbing fixture does.

** THE HOUSE STANDARD IS 3000 K. ** Each deliberate exception (the lounge's 4000 K layer,
BATH2's 5000 K day and 2700 K evening layers) is its own schedule row. A selectable (5CCT)
module is allowed (owner, 2026-10-31) when it is set once and its working CCT is the type's
``cct_k``; rating, CCT and lumen figures are suggestions, not gates. Dimming and tunable
white ride on the tape; most cans need neither.

** A DRIVER IS THE PART THAT DIES, NOT THE LED. ** Electrolytic capacitors are rated at 25 C
and halve their life per 10 C above it, so a 25,000-hour LED behind a captive driver in an
unventilated cavity is a 12-20 year fixture, not a lifetime one. Every choice below prefers a
replaceable lamp or an accessible, separately-purchasable driver over a sealed assembly, and
the illuminated-mirror exception and its controls are documented in plan/mirror_types.py.
"""

from __future__ import annotations

from plan.products_lighting_selected import SELECTED_LIGHTING_PRODUCTS
from plan.ikea_lighting_types import IKEA_LIGHTING_PRODUCTS
from typehaus.model import Product
from typehaus.quantities import inch

# --- Lighting -----------------------------------------------------------------------------
#
# The house standard is 3000 K everywhere it is not deliberately something else: see the
# module docstring.
WESTGATE_VAPORTIGHT = Product(
    tag="PROD-WESTGATE-LVTE-4FT", brand="Westgate", model="LVTE-4FT-30-46W-MCTP",
    name="4' vaportight linear LED, IP66, cold rated",
    source="Westgate specification sheet, read 2026-09-06. ** THE COLD RATING IS THE WHOLE "
           "STORY. ** Almost every consumer LED shop light is rated to -4 F and some to +14 "
           "F; it is the DRIVER, not the LEDs -- LEDs are happier cold, but electrolytic ESR "
           "climbs sharply below rating. Vaportight/cold-storage is the category that "
           "reliably publishes a cold rating, because it sells into freezer warehouses. IP66 "
           "keeps sawdust and cobwebs outside and the sealed lens wipes clean. HARDWIRE IT: "
           "plug-in linkable cords crack in cold and that is where the failures happen. Set "
           "4000 K, not 5000 K -- 5000 K makes airborne sawdust glare.",
)

DOLRIA_PC0008 = Product(
    tag="PROD-DOLRIA-PC0008", brand="dolria", model="PC0008-20T-G",
    name="20-light cascading cluster chandelier, gold with bubble-crystal globes",
    url="https://www.amazon.com/dp/B0B5G5PJDF",
    source="Amazon listing B0B5G5PJDF, read 2026-09-23; the owner's pick, 'very similar, "
           "perhaps the same' as Wayfair's Latitude Run W118039723. 23\" canopy, wires "
           "3.9\"-156\" each, 20 integrated LED, 100 W, AC 110-240 V, remote dimming and "
           "colour, 'Specification Met: UL'. ** THE LISTING SAYS UL; THE FIXTURE MUST. ** "
           "NEC 110.2/110.3(B) - find the UL/ETL mark on the canopy before it goes up. ** "
           "NOT REPLACEABLE, AND ACCEPTED (2026-09-23): ** the driver sits in a canopy 27' "
           "up, so its failure is a scaffold in the well. The Kuzco Samar it replaces had "
           "3 x E26 for exactly that reason, but 14\" of fixture could not fill a 27' void "
           "and 120\" of wire could not reach the hang. "
           "** INSTALL GATE (2026-10-28): ** the UL/ETL mark and 120 V must be on the "
           "NAMEPLATE before install, else return it.",
)
FLYACHILLES_DJ3616_2L = Product(
    tag="PROD-FLYACHILLES-DJ3616-2L", brand="Flyachilles", model="DJ3616-16 (2-light)",
    name='47.2" 2-light modern wave LED linear pendant, gold, dimmable',
    url="https://flyachilles.com/products/modern-wave-led-linear-pendant-light?variant=54059245109443",
    source="Flyachilles product page, read 2026-10-22; $348.99. 47.2\" long (the 2-light; the "
           "1-light is 39.4\" at 2,700 lm, and the page lists both under DJ3616-16). 5,400 lm, "
           "CRI >85, 3000 K to 6000 K stepless with remote (set 3000 K), dimmable by remote, "
           "110 V on the spec sheet, gold finish. ** NOT PUBLISHED: ** any UL/ETL/cETL mark, "
           "driver type or replaceability, wattage, strip count, and whether the gold is PVD or "
           "lacquered. ** BEFORE ORDERING: ** confirm the variant link is the 2-light, read the "
           "mark on the fixture, confirm 120 V, and budget a spare driver. "
           "** INSTALL GATE (2026-10-28): ** the UL/ETL mark and 120 V must be on the "
           "NAMEPLATE before install, else return it.",
)
MODERN_FORMS_BANTAM = Product(
    tag="PROD-MODERNFORMS-WS-38109", brand="Modern Forms", model="WS-38109-30-BK",
    name="Bantam LED wall sconce, 3000K, black",
    url="https://modernforms.com/product/bantam/",
    source="Modern Forms specification, read 2026-09-06. 393 lm, CRI 90, and ** ADA "
           "compliant at <=4\" projection, which genuinely matters on a stair ** -- a 6\" "
           "sconce there is both a shoulder hazard and a code problem. These three are not "
           "decoration: inverse-square means a 2,400 lm globe 12 ft up the stairwell "
           "delivers almost nothing to the treads, so the sconces are the stair's real light.",
)
MODERN_FORMS_JB0501 = Product(
    tag="PROD-MODERNFORMS-JB-0501", brand="Modern Forms", model="JB-0501",
    name="1 in. slim junction box, ships with the Bantam WS-38109",
    url="https://modernforms.com/images/products/INST_SHEET/WS-38109-30_INSSHT.pdf",
    source="WS-38109 installation sheet (Sep 2020) p.2, read 2026-11-28: 3 3/4 x 3 1/2 x "
           "1 1/8 in., 4 5/8 in. across its ears, recessed 1/8 in. under the wall face, held "
           "by two anchors or wood screws. No marked volume is published: read it off the box.",
)
CRAFTMADE_FORCE_XL = Product(
    tag="PROD-CRAFTMADE-FXL60DGT3", brand="Craftmade", model="FXL60DGT3",
    name='Force XL 60" wet-rated outdoor ceiling fan with 3000K LED',
    source="Craftmade specification, read 2026-09-06. The only current, in-stock, genuinely "
           "cETLus WET-rated 60\" fan with an integrated 3000 K light found. ** WET VERSUS "
           "DAMP IS NOT A TECHNICALITY IN MINNESOTA: ** the failure is not rain, it is a "
           "30 mph wind packing snow UP UNDER the porch roof into the motor housing, solar "
           "gain melting it onto the windings, then refreezing across 40-70 freeze-thaw "
           "cycles a season -- and damp-rated fans often use MDF-core blades that delaminate "
           "in one winter. Installing a damp-rated fixture subject to direct weather is an "
           "NEC 410.10 violation. ** The Modern Forms Woody 60\" is the most tempting wrong "
           "answer in this schedule: ** matte black and distressed koa is exactly this "
           "palette, and it is damp-only.",
)
ARMACOST_RIBBONFLEX_COB = Product(
    tag="PROD-ARMACOST-RIBBONFLEX-COB", brand="Armacost Lighting",
    model="RibbonFlex Pro 24V COB, 3000K",
    name="24V COB LED tape, 315 lm/ft, 3000K",
    source="Armacost published specifications, read 2026-09-06. ** COB, AND THAT RETIRES THE "
           "'DEEP FROSTED DIFFUSER' SPECIFICATION THIS HOUSE CARRIED. ** The dots are "
           "geometry: a diffuser only blends discrete emitters when the standoff is at least "
           "one LED pitch, which at 60 LED/m means a 16-25 mm deep channel -- and most "
           "'slim' channels are 8-9 mm, which is why people buy slim channel plus a frosted "
           "lens and still see dots. COB is a continuous phosphor strip with no discrete "
           "emitters: dot-free in a shallow channel with a light lens, and it does not pay "
           "the 15-30% (opal) or 40-60% (smoked) lumen tax a deep diffuser charges.",
)
# E3's tape: the same RibbonFlex Pro family in 2700 K, silicone-coated for a damp room.
ARMACOST_RIBBONFLEX_COB_2700 = ARMACOST_RIBBONFLEX_COB.model_copy(update={
    "tag": "PROD-ARMACOST-RIBBONFLEX-COB-2700", "model": "RibbonFlex Pro 24V COB, 2700K, damp",
    "name": "24V COB LED tape, 2700K, silicone-coated",
    "source": "Armacost RibbonFlex Pro family, 2700 K. CONFIRM the damp (silicone) SKU."})
DIODE_VALENT_X = Product(
    tag="PROD-DIODE-VALENT-X", brand="Diode LED", model="VALENT X, 3000K, 95+ CRI",
    name="24V high-output COB LED task tape, 3000K, CRI 95+ / R9 90+",
    source="Diode LED specification, read 2026-09-06. ** THE BEST-VALUE SPLURGE IN THE WHOLE "
           "SCHEDULE. ** This is the light food and white oak are seen under, so it is the "
           "one run where R9 -- the deep-red component every '90 CRI' number hides -- "
           "actually earns money, and the kitchen run is only ~16 ft, so the upgrade costs "
           "about eighty dollars. Also the pantry's jamb channels, at 1.9 W/ft. Mount tape "
           "at the FRONT edge of the cabinet: back-mounted lights the backsplash and leaves "
           "the counter dark.",
)
DIODE_OMNIDRIVE_X = Product(
    tag="PROD-DIODE-OMNIDRIVE-X", brand="Diode LED", model="OMNIDRIVE X (60 W: DI-ODX-24V60W-J)",
    name="24V constant-voltage LED driver, ELV/TRIAC/0-10V, no minimum load",
    source="Diode LED specification, read 2026-09-06. ELV + TRIAC + 0-10 V in one part, "
           "0.1% dim-to-dark, and ** NO MINIMUM LOAD -- that last spec is the one that "
           "matters. ** Cheap ELV drivers carry a 10-15 W minimum and a short cove run then "
           "shimmers or will not strike. Load every driver to <=80% of nameplate, never "
           "exceed the published maximum run (~30 ft at 3.3 W/ft, ~16-20 ft at 5 W/ft; "
           "centre-feed doubles it), and ** put drivers somewhere accessible and ventilated "
           "** -- they are the part that fails and a plastered-in driver is a demolition "
           "job. ** The wall control is a reverse-phase ELV dimmer -- the Lutron Diva "
           "DVELV-300P (plan/device_types.py), NOT an LED+ forward-phase dimmer: ** "
           "mis-pairing an LED+ dimmer with an ELV tape driver is one of the most common "
           "field causes of tape flicker.",
)

LEDSUPPLY_SAUNA_STRIP = Product(
    tag="PROD-LEDSUPPLY-SAUNA-STRIP", brand="LEDsupply",
    model="Sauna LED Strip, fixed white 2700K",
    name="24V sauna-rated LED tape, silicone-jacketed IP68, 3 W/ft",
    source="LEDsupply published specifications (ledsupply.com/sauna-led-strip-lights), read "
           "2026-09-13. ** THE TEMPERATURE RATING IS THE WHOLE REASON THIS AND NOT THE "
           "ARMACOST TAPE. ** Published -30 C to +90 C; ordinary LED tape is a 60 C part and "
           "a sauna is not. 24V DC, 3 W/ft, up to 320 lm/ft, CRI 90, 120 LED/m, five fixed "
           "CCTs 2700-6500K (2700K taken), IP68 silicone jacket, 32.8 ft maximum continuous "
           "run. ** 90 C IS A CEILING NUMBER AND THIS TAPE GOES UNDER A BENCH LIP: ** a "
           "sauna is stratified, the 194 F löyly peak is at the ceiling, and the air at an "
           "18\" foot bench runs 40-60 F below it. Do not carry this rating up a wall. IP68 "
           "and not merely IP65 because the room is washed down; the silicone jacket is also "
           "what makes it survivable at humidity that condenses on every cooling surface. "
           "** CUT ONLY ON THE MARKED PITCH AND RE-SEAL THE CUT END ** -- an unsealed "
           "silicone jacket is an open conductor in a wet room. Driver is the shared "
           "OMNIDRIVE X 60 W above, OUTSIDE the hot room.",
)

HUNTER_GALLEGOS = Product(
    tag="PROD-HUNTER-51583", brand="Hunter", model="Gallegos 51583",
    name='Gallegos 52" low-profile ceiling fan, matte black, no light kit',
    url="https://image.hunterfan.com/51583_specification_sheet.pdf",
    source="Hunter spec sheet and retailer listings, read 2026-10-22: 52 in., 3 blades, "
           "AC reversible motor (WhisperWind; spec sheet re-read 2026-10-30: flush 9.64 in. "
           "ceiling to fan bottom, 7.97 in. to blade bottom), wall control included, "
           "~10 9/16 in. overall flush-mounted per retailers, "
           "5,174 cfm high, ~43 W, ETL damp. Owner 2026-10-22: no light; blade span is "
           "flexible, the <= 11 in. height is not.",
)
# The sunken-garden flood (ED-M-PORCH-FLOOD): a small knuckle-mount surface flood whose
# knuckle plate fastens up to the guard-post blocking (a junction box beside it), the head tilted
# 66 deg below horizontal. The recessed Alcon 14119 trim (2026-10-22) could not aim there.
ALCON_11414_KN_GARDEN_FLOOD = Product(
    tag="PROD-ALCON-11414-KN", brand="Alcon Lighting",
    model="11414-KN-SM-BK",
    name="Small knuckle-mount LED flood, black, selectable 10/20/30 W and 3000/4000/5000 K",
    url="https://www.alconlighting.com/11414-kn.html",
    source="Alcon 11414 spec sheet (Rev 5/8/26), read 2026-11-02. ** WET LISTED: ** UL and "
           "cUL for wet locations, DLC Premium. Die-cast aluminum, powder coat; BK = black "
           "gloss (Cardinal BK08). Small (SM) head switches 10/20/30 W, set to 20 W; CCT "
           "switches 30/40/50K, set to 3000 K. 120-277 VAC, 0-10 V dimming, CRI 80+, "
           "-40 to 104 F, 50,000 h, 5 yr. Built-in photocell has an on/off switch: set OFF, "
           "the porch switch controls it. KN-SM line drawing: head 7.625 in. wide x 5 in. "
           "tall x 2.75 in. deep, 8.7 in. overall with the knuckle. Options WG wire guard, "
           "VSH vandal shield. ** NOT PUBLISHED: ** beam angle (no 60 deg optic code), a "
           "glare visor (VSH is a guard, not a cutoff), the knuckle thread size, and lumens "
           "below 30 W (4,796 lm at 30 W / 4000 K). ** ALLOWANCE (owner, 2026-11-02): ** 60 deg "
           "beam and 20 W / 1,800 lm are assumed, not read; CONFIRM at order by asking Alcon "
           "for the IES file. Built to order, 3-7 business days per the product page.",
)

DIODE_S45_CHANNEL = Product(
    tag="PROD-DIODE-S45-CHANNEL", brand="Diode LED", model="S45 Channel bundle, 96 in., aluminum",
    sku="DI-CHB-S45-96AL", name="45-degree aluminum tape channel, Classic Frosted lens",
    url="https://www.diodeled.com/s45-channel.html", stock_length=inch(96),
    source="Diode LED S45 product page, read 2026-10-30: corner or surface mount, 48/96 in. "
           "bundles in aluminum, black or white, frosted lens. One 96 in. bundle per pantry "
           "jamb, cut to 72 in.; the bundle carries its end caps and mounting clips.",
)

LIGHTING_PRODUCTS = (
    ARMACOST_RIBBONFLEX_COB_2700,
    HUNTER_GALLEGOS,
    *IKEA_LIGHTING_PRODUCTS,
    *SELECTED_LIGHTING_PRODUCTS, WESTGATE_VAPORTIGHT, DOLRIA_PC0008,
    MODERN_FORMS_BANTAM, MODERN_FORMS_JB0501, CRAFTMADE_FORCE_XL,
    ARMACOST_RIBBONFLEX_COB, DIODE_VALENT_X, DIODE_OMNIDRIVE_X, DIODE_S45_CHANNEL,
    LEDSUPPLY_SAUNA_STRIP, ALCON_11414_KN_GARDEN_FLOOD, FLYACHILLES_DJ3616_2L,
)
