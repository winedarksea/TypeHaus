"""Loose outdoor furniture bought as a named product."""

from __future__ import annotations

from typehaus.model import FurnitureType, Product, inch

NAMMARO_CHAISE_PRODUCT = Product(
    tag="PROD-IKEA-NAMMARO-CHAISE", brand="IKEA", sku="495.760.29",
    name="NÄMMARÖ chaise, outdoor, light brown stained / KUDDARNA light grey-beige",
    url="https://www.ikea.com/us/en/p/naemmaroe-chaise-outdoor-light-brown-stained-"
        "kuddarna-light-grey-beige-s49576029/",
    source="IKEA US product page, read 2026-12-24.",
)

CHAISE_NAMMARO = FurnitureType(
    tag="FT-CHAISE-NAMMARO", name="Outdoor chaise (IKEA NÄMMARÖ)",
    footprint=(inch(26.375), inch(76)), height=inch(30.75), plan_symbol="chaise-lounge",
    product_ref=NAMMARO_CHAISE_PRODUCT.tag,
    source=("IKEA 495.760.29: 76\" long x 26 3/8\" wide, max height 30 3/4\", seat 45 1/4\" x "
            "23 5/8\" at 14 5/8\" with cushion, back 29 7/8\", tested to 243 lb. Solid "
            "acacia, wheels, no arms; KUDDARNA cushion 74 3/4\" x 23 5/8\" included."),
)
