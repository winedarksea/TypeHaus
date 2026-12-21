"""``[stair_kits]``: a spiral stair bought whole, one row per stair, priced on ``product``.

Its treads, column, platform and rail carry the kit's name as geometry only
(``supplied_by``, ``billed_elsewhere``), so no stick, tread or railing foot bills twice.
"""

from __future__ import annotations

from typing import Any

#: The price key of a kit whose product nobody has named yet.
UNNAMED_KIT = "spiral-stair-kit"


def stair_kit_takeoff(model: Any) -> list[dict[str, Any]]:
    rows = []
    for stair in sorted(model.stairs, key=lambda item: item.tag):
        spiral = stair.spiral
        if spiral is None:
            continue
        rows.append({
            "stair": stair.tag, "item": "spiral stair kit",
            "product": spiral.product_ref or UNNAMED_KIT, "count": 1,
            "diameter_in": round(2 * spiral.radius_m / 0.0254, 2),
            "treads": spiral.tread_count, "risers": stair.riser_count,
            "rise_in": round((spiral.platform_z1_m - spiral.column_z0_m) / 0.0254, 2),
            "tags": [stair.tag]})
    return rows
