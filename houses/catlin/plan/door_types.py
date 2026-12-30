"""Catlin's chosen exterior door products (2026-10-25; catalog, not editable), and the
ESS closet's steel door.

House-local overrides merged by tag in plan/manifest.py. The three French pairs share
Therma-Tru Smooth-Star full-lite, composite frames and Endura hardware. Laminated triple
and the assembled pair's label remain dealer items; the CPD row is a provisional basis.
The opaque front entry, steel garage service door and sectional retain separate types.
"""

from __future__ import annotations

from typehaus import DoorCatalogDimensions, DoorHardwareItem, JambFraming, inch, DoorType, DoorwayProductSpec, DoorwayTreatment, OpeningSize, u_us, LiteRow
from typehaus.quantities import ft

from plan.opening_products import (
    SENSE_PRO, PASSAGE_LEVER, STRIKE_REINFORCEMENT, DOORSCOPE, DOOR_SCREWS,
    DOOR_HINGE, PANOLOCK, BE365, FLA_ASTRAGAL, SECURITY_STRIKE,
    THERMATRU_SMOOTHSTAR_FULLLITE, CLOPAY_CLASSIC_STEEL, MMI_STEEL_SIX_PANEL, THERMATRU_SMOOTHSTAR,
)

_FULLLITE = ("NFRC THC-M-5-04493-00001: full-lite E366/Argon/i89, U 0.21, SHGC 0.12, VT 0.27. "
             "https://search.nfrc.org/search/cpd/cpd_search_detail.aspx?cpdnum=THC-M-5-04493-00001. "
             "This row does not certify the requested laminated triple or assembled pair.")

# Source-backed research records, not approved shop sections. The selected door lines
# do not establish the ordered sill variant (notes/doorway_product_sections.md).
THERMATRU_SECTION = DoorwayProductSpec(
    product_ref=THERMATRU_SMOOTHSTAR.tag,
    variant="Composite adjustable inswing sill — design selection; installed section pending",
    role="sill", source_url="https://outdoorsandsecurity.widen.net/content/6ybzlyty7g/"
    "original/2026-Arch-Comp-BOOK---COMP-7-Sills.pdf",
    source_drawing="2026 Comp 7.3/7.10; supplier must identify depth, sweep and installed section",
    installation="Inswing single; positive-normal orientation and seat height unverified")
ENDURA_ZAI_SECTION = DoorwayProductSpec(
    product_ref=THERMATRU_SMOOTHSTAR_FULLLITE.tag,
    variant="Endura Z-Series Adjustable Inswing (ZAI) sill — installed section pending",
    role="sill", source_url="https://www.enduraproducts.com/adjustable-door-sills-2/",
    source_drawing="Endura Z-Series Sill Options p.5, ZAI4565FN: 4-9/16 x 1-3/8 inches; "
                   "exact installed section and Therma-Tru pair approval pending",
    installation="Inswing French pair; supplier to confirm sill variant, sweep, support and drainage")
THERMATRU_SILL = DoorwayTreatment(threshold=THERMATRU_SECTION)
ENDURA_ZAI_SILL = DoorwayTreatment(threshold=ENDURA_ZAI_SECTION)
MMI_OUTSWING_SILL = DoorwayTreatment(threshold=DoorwayProductSpec(
    product_ref=MMI_STEEL_SIX_PANEL.tag, variant="Included composite fixed outswing sill",
    role="sill", source_url=MMI_STEEL_SIX_PANEL.url,
    source_drawing="MMI Z0364688R complete prehung unit; retain factory sill and seals",
    installation="Full-width supported pan; moving leaf/sweep >=1 inch above deck"))

CLOPAY_BOTTOM = DoorwayTreatment(threshold=DoorwayProductSpec(
    product_ref=CLOPAY_CLASSIC_STEEL.tag, variant="UNKNOWN — bottom seal and aluminum retainer section",
    role="bottom_seal", source_url="https://www.clopaydoor.com/residential-garage-doors/modern-steel-collection",
    source_drawing="Classic Steel construction description; dimensioned installed seal section pending",
    installation="Leaf-mounted vinyl seal in aluminum retainer; no floor-spanning threshold"))


# Therma-Tru 2026 Arch 1 dimensional data; the RO adds the 3/8" sill pan over the
# published 82-1/2" height. Clear figures: Arch 1.29-1.30, "Hinged Clear Opening".
_ARCH1 = ("https://outdoorsandsecurity.widen.net/content/lpxemo2dti/original/"
          "2026-Arch-Comp-BOOK---ARCH-1-Dimensional-Data.pdf")
_ENTRY_DIMENSIONS = DoorCatalogDimensions(
    unit_width=inch(37.625), unit_height=inch(82),
    clear_width_90=inch(33.3125), clear_height=inch(79.25),
    source_url=_ARCH1,
    source_drawing="2026 Arch 1, Single - Inswing, 3/0 x 6/8 composite frame; Arch 1.29-1.30 "
                   "hinged clear opening (33-5/16) and inswing composite clear height (79-1/4)")
_FRENCH_DIMENSIONS = DoorCatalogDimensions(
    unit_width=inch(62.5625), unit_height=inch(82),
    clear_width_90=inch(56.375), clear_height=inch(79.25),
    source_url=_ARCH1,
    source_drawing="2026 Arch 1.4 French inswing, 7/8 astragal, 5/0 x 6/8; Arch 1.29-1.30 "
                   "clear opening with both leaves at 90 (56-3/8); Endura assembly "
                   "dimension confirmation pending")
_PAIR_RO = OpeningSize(width=inch(63.3125), height=inch(82.875))

_JAMB = JambFraming(kings=2, jacks=2, blocking=True,
                    bay_fill_ref="closed-cell-spray-foam")
_SHIM = "Solid composite shims directly behind strike and every multipoint keep; "
_SCREWS = "3 inch hinge/strike screws into framing; approved gauge/head; low-expansion foam at frame gap."
_ENTRY_HARDWARE = (
    *(DoorHardwareItem(role="hinge", product_ref=DOOR_HINGE.tag, height=inch(height),
        installation="Coordination height; verify factory hinge locations. " + _SCREWS)
      for height in (10, 40, 70)),
    DoorHardwareItem(role="passage", product_ref=PASSAGE_LEVER.tag, height=inch(36),
        installation="Century / Latitude 622 passage lever; 2-3/8 inch backset."),
    DoorHardwareItem(role="deadbolt", product_ref=SENSE_PRO.tag, height=inch(41.5),
        installation=_SHIM + "Sense Pro BE889WB 622; double bore at 5-1/2 inch centres. " + _SCREWS),
    DoorHardwareItem(role="strike_reinforcement", product_ref=STRIKE_REINFORCEMENT.tag,
        height=inch(41.5), installation=_SHIM + "StrikeMaster II Pro; Door Armor alternate. "
        "Coordinate with composite frame and factory strike; no unapproved stacking. " + _SCREWS),
    DoorHardwareItem(role="strike_reinforcement", product_ref=SECURITY_STRIKE.tag,
        height=inch(41.5), installation="Dealer to confirm factory Security Strike Plate cost and "
        "compatibility with reinforcement and specified screws before ordering."),
    DoorHardwareItem(role="viewer", product_ref=DOORSCOPE.tag, height=inch(60),
        installation="DS2000: seal 2-3/8 inch bore through foam core; caulk exterior flange; "
        "confirm warranty for drilling 1-3/4 inch leaf."),
    DoorHardwareItem(role="fastener", product_ref=DOOR_SCREWS.tag, installation=_SCREWS),
)
_FRENCH_HARDWARE = (
    *(DoorHardwareItem(role="hinge", product_ref=DOOR_HINGE.tag, quantity=2,
        height=inch(height), installation="Two leaves; coordination height, verify shop drawings. "
        + _SCREWS) for height in (10, 40, 70)),
    DoorHardwareItem(role="passage", product_ref=PASSAGE_LEVER.tag, height=inch(36),
        installation="One passage set on active leaf; verify PanoLock+ compatibility."),
    DoorHardwareItem(role="deadbolt", product_ref=BE365.tag, height=inch(41.5),
        installation=_SHIM + "BE365 PLY (Plymouth trim) on active leaf; Endura 2026 Schlage compatibility list: adapter F. Confirm the passage adapter."),
    DoorHardwareItem(role="multipoint", product_ref=PANOLOCK.tag, height=inch(40),
        installation=_SHIM + "One set per pair; keep coordination at 10/40/70 inches, "
        "confirm factory positions before blocking. " + _SCREWS),
    DoorHardwareItem(role="astragal", product_ref=FLA_ASTRAGAL.tag,
        installation="Full-height passive-leaf FLA; top and bottom flush bolts."),
    DoorHardwareItem(role="fastener", product_ref=DOOR_SCREWS.tag, installation=_SCREWS),
)

# D-G-SERVICE (owner, 2026-12-24). Hinges, sill and seals come with the MMI unit.
_SERVICE_HARDWARE = (
    DoorHardwareItem(role="passage", product_ref=PASSAGE_LEVER.tag, height=inch(36),
        installation="F10 LAT 622 Latitude passage lever, matte black. Keep within 2-1/2 inch "
        "projection; check the swing at the 87 degree stop."),
    DoorHardwareItem(role="deadbolt", product_ref=BE365.tag, height=inch(41.5),
        installation=_SHIM + "BE365 PLY keypad deadbolt, Plymouth trim, 622 matte black, 5-1/2 inches above the "
        "lever. Confirm the delivered leaf's bore and thickness with the supplier."),
    DoorHardwareItem(role="strike_reinforcement", product_ref=STRIKE_REINFORCEMENT.tag,
        height=inch(41.5), installation=_SHIM + "StrikeMaster II Pro on the composite jamb; "
        "screws into the jack and king studs."),
)

DOOR_TYPES = (
    DoorType(
        tag="DT-EXT-SWING36", width=ft(3), height=ft(6, 8), exterior=True, function="entry",
        hardware=_ENTRY_HARDWARE, jamb_framing=_JAMB,
        field_finish=("door-paint-exterior", "paint-enamel"),
        frame_material_ref="door-paint-exterior",
        u_factor=u_us(0.15), product_ref=THERMATRU_SMOOTHSTAR.tag, doorway=THERMATRU_SILL,
        catalog_dimensions=_ENTRY_DIMENSIONS,
        rough_opening=OpeningSize(width=inch(38.375), height=inch(82.875)),
        source="D-M-ENTRY, inswing single, opaque. Nominal 3/0 x 6/8; 37-5/8 x 82 unit; "
               "38-3/8 x 82-7/8 RO with the pan allowance. NFRC THC-M-5-03881-00001: flush, no lite, "
               "U 0.15. Single-point Encode Plus; field-painted outside (matched to the trim) / white inside."),
    DoorType(
        tag="DT-EXT-SWING32-G", width=inch(32), height=inch(80), exterior=True,
        function="entry", product_ref=MMI_STEEL_SIX_PANEL.tag, doorway=MMI_OUTSWING_SILL,
        frame_material_ref="door-paint-exterior", hardware=_SERVICE_HARDWARE,
        # The continuous jamb pack backs factory hinge/strike positions without
        # horizontal bay blocking at assumed hardware heights.
        jamb_framing=JambFraming(kings=2, jacks=1),
        rough_opening=OpeningSize(width=inch(34), height=inch(81.5)),
        catalog_dimensions=DoorCatalogDimensions(
            unit_width=inch(33.5), unit_height=inch(81),
            source_url=MMI_STEEL_SIX_PANEL.url,
            source_drawing="MMI Z0364688R product details: unit and suggested rough opening"),
        source="D-G-SERVICE: stock MMI Z0364688R six-panel insulated steel prehung, "
               "6-9/16 composite frame. West hinges, outswing, painted outside to match the trim/white inside. "
               "34x81.5 framed opening, nominal 32x80 purchased unit. "
               "HTT4 on the east face of the two full-height east king studs, on a cast-in "
               "SSTB16; one jack inboard. "
               "Retain factory sill; set support from delivered unit; see service-door note."),
    DoorType(
        tag="DT-EXT-FRENCH60", width=ft(5), height=ft(6, 8), exterior=True, function="entry",
        operation="double_swing", glazed=True, tempered=True,
        u_factor=u_us(0.21), shgc=0.12, vt=0.27, product_ref=THERMATRU_SMOOTHSTAR_FULLLITE.tag,
        doorway=ENDURA_ZAI_SILL, hardware=_FRENCH_HARDWARE, jamb_framing=_JAMB,
        frame_material_ref="door-paint-exterior",
        catalog_dimensions=_FRENCH_DIMENSIONS, rough_opening=_PAIR_RO,
        source="Catalog nominal 60x80 pair; 62-9/16x82 unit; 63-5/16x82-7/8 RO includes the "
               "3/8-inch pan allowance over the published 82-1/2-inch RO. These are Therma-Tru "
               "7/8-astragal dimensions, not confirmation of the FLA assembly. "
               f"Inswing French pair, composite frame and Endura hardware. {_FULLLITE} "
               "Pair NFRC/NAFS label under Therma-Tru system approval and laminated low-E triple "
               "CPD row are dealer items; impact full-lite fallback needs its own confirmed rating."),
    DoorType(
        tag="DT-EXT-OVERHEAD192", width=ft(16), height=ft(7), exterior=True,
        operation="overhead", function="overhead", product_ref=CLOPAY_CLASSIC_STEEL.tag,
        doorway=CLOPAY_BOTTOM, leaf_material_ref="clopay-classic-steel",
        # One Plain long window per panel, centred in the top 21" section of four (owner,
        # 2026-12-29). 40-1/2 x 12 frame published; 1" face and the centring are assumed.
        lite_row=LiteRow(count=4, width=inch(40.5), height=inch(12), frame_face=inch(1),
                         center_above_bottom=inch(73.5)),
        source="Clopay Classic Steel long panel, R-12.9, Charcoal, four top-section windows in "
               "clear insulated glass. R-12.9 is the solid section; no R or U value is published "
               "with windows. Black on this model is an open dealer question "
               "(\"available on select models\"). Insulated garage, occasional spot heat, not a heated room: no NFRC rating is needed or claimed."),
)

# D-B-ESS (owner 2026-12-28): a stock steel entry door, NOT a rated fire door. The Type X box
# is the containment; the door closes itself and lets someone look in with it shut.
ESS_STEEL_DOOR = DoorType(
    tag="DT-INT-STEEL32-HALFLITE", width=inch(32), height=inch(80), function="passage",
    # `glazed` so R308.4.1 grades the lite; the engine has no partial-lite leaf, so the
    # viewer draws it all glass and it takes no leaf_material_ref.
    glazed=True, tempered=True, self_closing=True, leaf_thickness=inch(1.75),
    frame_material_ref="paint-enamel", product_ref="PROD-MASTERCRAFT-HALF-LITE-STEEL-32",
    rough_opening=OpeningSize(width=inch(34.25), height=inch(82)),
    source="Stock 32x80 primed steel half-lite prehung, left inswing, 22x36 insulated glass, "
           "4-9/16 wood frame (3/16 shy of the 4-3/4 wall: shim or trim). Swap its hinges for "
           "spring hinges. No fire_rating_minutes: unrated by choice. RO is the Mastercraft "
           "36 in. unit's less 4 in.; confirm it and the tempered label at order.")
DOOR_TYPES = (*DOOR_TYPES, ESS_STEEL_DOOR)

# D-B-SUNKEN and D-S-BALCONY; D-M-PORCH keeps DT-EXT-FRENCH60 for its own hardware and
# installation review (the door-sizing study, decision 10). Same product, same sizes.
DOOR_TYPES = (*DOOR_TYPES, DOOR_TYPES[2].model_copy(update={
    "tag": "DT-EXT-FRENCH60-CATALOG"}))
