# haus: editable
# The attic scuttle (R807.1): a hatch in RM-Upper-Hall's ceiling, between trusses 006 and
# 007 (x = 144" and 168" centres, 22 1/2" clear), its 30 1/2" side along the trusses.
# R402.2.4 asks the lid match the R-60 around it, so the R-80 version. The kit's 12" frame is
# the loose-fill dam; a 6" plywood collar on it clears the 17.3" of cellulose.
from typehaus import AtticAccess, Product, inch, pt

ATTIC_HATCH_PRODUCTS = [
    Product(tag="PR-EZ-HATCH-R80", brand="Battic Door", model="E-Z Hatch 22x30 R-80",
            name="E-Z Hatch R-80 attic access door",
            url="https://tamtech.com/product/ez-hatch-attic-access",
            source="tamtech.com/product/ez-hatch-attic-access (ex batticdoor.com), read 2026-12-19: fits a 22 1/2 x 30 1/2 in rough opening, R-50 or R-80, triple gaskets, 12 in tall wood frame acts as an insulation dam"),
]

ATTIC_ACCESS = [
    AtticAccess(uid="0EJAV1FYJQ", tag="AA-UPPER-HALL",
                outline=(pt(inch(144.75), inch(212.75)), pt(inch(167.25), inch(212.75)),
                         pt(inch(167.25), inch(243.25)), pt(inch(144.75), inch(243.25))),
                product_ref="PR-EZ-HATCH-R80", r_value=80.0, weatherstripped=True,
                dam_height=inch(18)),
]
