"""The basement's owner-built steps (decision #191). NOT ``# haus: editable``: type rows.

A loose unit, not a stair: nothing requires it (the sill is 42", under R310.2.2's 44"), it is
not fastened to the house, and it slides away. Hand check: ``notes/starter_basis.md`` 18.
"""

from __future__ import annotations

from typehaus import FurnitureType, Product, ProductPart, inch

STEP_UNIT = FurnitureType(
    tag="FURN-STEP-UNIT-36",
    name="Loose window steps, three treads, open below",
    footprint=(inch(36), inch(33)), height=inch(30), plan_symbol="step-unit",
    parts=(ProductPart(role="grab_bar", product_ref="PROD-GRAB-BAR-12"),),
    source="Owner-built: 2x12 treads with nonslip strips at 10, 20 and 30 in., 3/4 in. plywood sides, "
           "1x4 under each nose, rubber feet; screwed and glued, not fastened to the house")

GRAB_BAR = Product(
    tag="PROD-GRAB-BAR-12", brand="By owner", name="12 in. grab bar beside the escape window",
    source="Any screw-mounted bar; anchor through the wall insulation into the concrete")
