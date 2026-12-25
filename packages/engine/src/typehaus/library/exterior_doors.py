"""Exterior door sill parts, opt-in: ``ExteriorDoorCatalogInstallation(**SILL_PARTS_..., ...)``.

Names the products and where each was read; no dimension, no price.
"""

from __future__ import annotations

#: SureSill pan and head flashing, an AridDek approach board, Tremco silicone end transitions
#: and the Endura astragal's bolt receiver. The pan pack is cut for an opening up to 80 inches.
SILL_PARTS_SURESILL_ENDURA: dict[str, str] = dict(
    pan_product="SureSill 4-9/16 inch sloped sill pan, 80 inch complete pack",
    pan_source_url="https://www.suresill.com/faq",
    approach_source_url="https://wahoobuildingproducts.com/ariddek-installation-guide/",
    head_source_url="https://www.suresill.com/product/headflash",
    transition_source_url=(
        "https://www.tremcosealants.com/resource/download/Proglaze_ETA_System_1_AI.pdf"),
    receiver_source=("Endura Flip-Lever astragal field instructions #211159-FL-I-FP, "
                     "step 1d (Z-adjustable cap sill): 5/8 in hole at least 1-3/8 in deep"),
)
