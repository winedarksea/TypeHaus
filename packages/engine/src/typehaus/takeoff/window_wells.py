"""``[window_wells]``: escape wells and concrete-wall window bucks (decision #172).

Off the ``ResolvedWindowWell`` records: block units and caps (or the liner and its anchors),
the base pad, bed and drain-column stone by the yard, soil-side fabric by the SF, the cover,
the ladder, and any dig outside a house Excavation. A window cast into concrete adds its
buck by the LF, screws each (16" o.c. per piece, two minimum) and the head termination bar.
Priced keyed on ``item``; ``unit`` says what ``quantity`` counts.
"""

from __future__ import annotations

import math
from typing import Any

_CY = 1.30795062
_SF = 10.7639104
_FT = 0.3048
_SCREW_PITCH_M = 16 * 0.0254


def _row(item: str, quantity: float, unit: str, product: str | None, tags: list[str],
         basis: str = "") -> dict[str, Any]:
    return {"item": item, "product": product, "quantity": round(quantity, 2), "unit": unit,
            "basis": basis, "tags": sorted(tags)}


def window_well_takeoff(model: Any) -> list[dict[str, Any]]:
    from typehaus.resolve.window_wells import window_well_standard

    rows: list[dict[str, Any]] = []
    standard = window_well_standard(model.plan)
    for w in sorted(getattr(model, "window_wells", ()), key=lambda r: r.uid):
        tag = [w.tag]
        if w.construction == "segmental_block":
            rows.append(_row("well block", w.units, "ea", w.product_ref, tag,
                             f"{w.courses} courses"))
            if w.caps:
                rows.append(_row("well cap", w.caps, "ea", w.cap_product_ref, tag))
            rows.append(_row("well base stone", w.base_m3 * _CY, "cy", None, tag,
                             "compacted levelling pad"))
        else:
            size = "x".join(f"{v / 0.0254:.0f}" for v in w.steel_size_m or ())
            rows.append(_row("well liner", 1, "ea", w.product_ref, tag, f"{size} in."))
            if w.anchors:
                rows.append(_row("well flange anchor", w.anchors, "ea", w.anchor_ref, tag))
        rows.append(_row("well bed stone", w.bed_m3 * _CY, "cy", None, tag,
                         "washed, under the floor"))
        if w.drain_column_m3:
            rows.append(_row("well drain-column stone", w.drain_column_m3 * _CY, "cy", None, tag,
                             "down the wall face to the footing"))
        if standard is not None and standard.fabric_material_ref and w.fabric_m2:
            rows.append(_row("well filter fabric", w.fabric_m2 * _SF, "SF",
                             standard.fabric_material_ref, tag, "soil sides only"))
        if w.cover_product_ref:
            rows.append(_row("well cover", 1, "ea", w.cover_product_ref, tag,
                             f"{w.cover_area_m2 * _SF:.1f} sf"))
        if w.ladder_rungs:
            rows.append(_row("well ladder", 1, "ea", w.ladder_product_ref, tag,
                             f"{w.ladder_rungs} rungs"))
        if w.over_dig_m3:
            rows.append(_row("well over-dig", w.over_dig_m3 * _CY, "cy", None, tag, "bank"))
    bucks = [s for s in model.solids if s.category == "opening_buck"]
    if bucks:
        hosts = sorted({s.host_ref for s in bucks if s.host_ref})
        length = sum(s.trim_length_m or 0.0 for s in bucks)
        screws = sum(max(2, math.ceil((s.trim_length_m or 0.0) / _SCREW_PITCH_M)) for s in bucks)
        rows.append(_row("window buck", length / _FT, "LF", bucks[0].material, hosts,
                         "treated 2x, cast in"))
        rows.append(_row("buck masonry screw", screws, "ea", bucks[0].product, hosts))
    bars = [s for s in model.solids if s.category == "opening_termination_bar"]
    if bars:
        rows.append(_row("head termination bar", sum(s.trim_length_m or 0.0 for s in bars) / _FT,
                         "LF", bars[0].product, sorted({s.host_ref for s in bars if s.host_ref})))
    return rows
