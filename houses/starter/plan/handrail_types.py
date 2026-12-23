"""The two stairs' wall handrails: a stock aluminium round rail on wall brackets."""

from __future__ import annotations

from typehaus import RailingType, ft, inch
from typehaus.model import Product, WallMountSpec

_MANUAL = ("EZ Round Handrail manual, Madden Mfg., images.homedepot-static.com/catalog/pdfImages/"
           "09/09daeb7d-0204-4503-b348-8a0d887be0ec.pdf (read 2026-12-23)")

HANDRAIL_PRODUCT = Product(
    tag="PROD-EZ-ROUND-HANDRAIL", brand="EZ Handrail (Madden Manufacturing)",
    model="EZA100 round rail",
    name="EZ Round Handrail, 1.9 in. OD aluminum rail and wall brackets",
    source=_MANUAL + " p.4-5: 1.9 in. OD Schedule 40 pipe and its fittings.")

WALL_HANDRAIL = RailingType(
    tag="RAILING-WALL-HANDRAIL", name="1.9 in. round aluminum wall handrail",
    rail_diameter=inch(1.9),
    bracket_spacing_max=ft(6),
    product_ref=HANDRAIL_PRODUCT.tag,
    wall_mount=WallMountSpec(
        bracket_product="EZ Handrail EZA200", return_product="EZ Handrail EZA575",
        end_plate_product="EZ Handrail EZA400", splice_product="EZ Handrail EZA650", source=_MANUAL + " p.4-5. Bracket projection is not published."),
    source=_MANUAL + " p.8 step 15: brackets every 4 to 6 ft into solid studs. The house "
           "sets one every third stud, 4 ft on plan. The manual prints no load rating.")

RAILING_TYPES = (WALL_HANDRAIL,)
HANDRAIL_PRODUCTS = (HANDRAIL_PRODUCT,)
