# haus: editable
# The garage attic's scuttle (R807.1, decision #173): a hatch in RM-GARAGE's ceiling between
# RF-GARAGE trusses 002 and 003 (y = 566 5/8" and 590 5/8" centres, 22 1/2" clear), its
# 30 1/2" side along the chords, centred on the ridge line between the two parking bays:
# south of the opener and the door's panel zone, clear of the workbench and the lights.
# An insulated garage, occasional spot heat, not a heated room: R402.2.4 does not reach the lid; the kit's 12" frame and a 6"
# plywood collar dam the 14 1/2" of blown fiberglass.
from typehaus import AtticAccess, Product, inch, pt

ATTIC_HATCH_PRODUCTS = [
    Product(tag="PR-EZ-HATCH-R50", brand="Battic Door", model="E-Z Hatch 22x30 R-50",
            name="E-Z Hatch R-50 attic access door",
            url="https://tamtech.com/product/ez-hatch-attic-access",
            source="tamtech.com/product/ez-hatch-attic-access (ex batticdoor.com), read 2026-12-19: fits a 22 1/2 x 30 1/2 in rough opening, R-50 or R-80, triple gaskets, 12 in tall wood frame acts as an insulation dam"),
]

ATTIC_ACCESS = [
    AtticAccess(uid="CND1P588V2", tag="AA-GARAGE",
                outline=(pt(inch(200.75), inch(567.375)), pt(inch(231.25), inch(567.375)),
                         pt(inch(231.25), inch(589.875)), pt(inch(200.75), inch(589.875))),
                product_ref="PR-EZ-HATCH-R50", r_value=50.0, weatherstripped=True,
                dam_height=inch(18)),
]
