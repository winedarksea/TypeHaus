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

from typehaus.quantities import M_PER_FT, SF_PER_M2

_CY = 1.30795062
_SCREW_PITCH_M = 16 * 0.0254


def _row(item: str, quantity: float, unit: str, product: str | None, tags: list[str],
         basis: str = "") -> dict[str, Any]:
    return {"item": item, "product": product, "quantity": round(quantity, 2), "unit": unit,
            "basis": basis, "tags": sorted(tags)}


#: The rows the concrete crew bids; the stone and the dig stay the excavator's.
CAST_CONCRETE_ITEMS = ("court wall concrete", "court footing concrete", "court slab concrete",
                       "court wall forms", "court vertical bar", "court horizontal bar",
                       "window opening bar")


def _cast_rows(w: Any, tag: list[str]) -> list[dict[str, Any]]:
    """A cast court (#191): pours by the yard, forms by the SF of face, bar by the LF."""
    c = w.cast
    rows = [
        _row("court wall concrete", c.wall_m3 * _CY, "cy", None, tag,
             "one pour with the basement walls"),
        _row("court footing concrete", c.footing_m3 * _CY, "cy", None, tag,
             "one pour with the basement footings"),
        _row("court wall forms", c.form_m2 * SF_PER_M2, "SF", None, tag, "both faces"),
        _row("court vertical bar", c.vertical_bar_m / M_PER_FT, "LF", f"#{c.vertical_bar}", tag,
             f'{c.vertical_spacing_m / 0.0254:g}" o.c., near the soil face'),
        _row("court horizontal bar", c.horizontal_bar_m / M_PER_FT, "LF",
             f"#{c.horizontal_bar}", tag,
             f"{c.horizontal_rows} rows, with corner laps and legs into the house wall"),
        *(_row("window opening bar", metres / M_PER_FT, "LF", f"#{bars[1]}", tag, where)
          for bars, metres, where in (
              (c.lintel_bars, c.lintel_bar_m, "over the window, in the basement wall"),
              (c.jamb_bars, c.jamb_bar_m, "each side of the window, full height")) if bars),
        _row("well bed stone", w.bed_m3 * _CY, "cy", None, tag,
             "washed, footing top to slab, and in the slab's openings"),
    ]
    if w.drain_column_m3:
        rows.append(_row("well drain-column stone", w.drain_column_m3 * _CY, "cy", None, tag,
                         "trench beside the house footing, down to its drain tile"))
    if c.slab_m3:
        rows.insert(2, _row("court slab concrete", c.slab_m3 * _CY, "cy", None, tag,
                            f'{c.slab_thickness_m / 0.0254:g}" tight to the walls'))
    if w.over_dig_m3:
        rows.append(_row("well over-dig", w.over_dig_m3 * _CY, "cy", None, tag, "bank"))
    return rows


def window_well_takeoff(model: Any) -> list[dict[str, Any]]:
    from typehaus.resolve.window_wells import window_well_standard

    rows: list[dict[str, Any]] = []
    standard = window_well_standard(model.plan)
    for w in sorted(getattr(model, "window_wells", ()), key=lambda r: r.uid):
        tag = [w.tag]
        if w.cast is not None:
            rows += _cast_rows(w, tag)
            continue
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
            rows.append(_row("well filter fabric", w.fabric_m2 * SF_PER_M2, "SF",
                             standard.fabric_material_ref, tag, "soil sides only"))
        if w.cover_product_ref:
            rows.append(_row("well cover", 1, "ea", w.cover_product_ref, tag,
                             f"{w.cover_area_m2 * SF_PER_M2:.1f} sf"))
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
        rows.append(_row("window buck", length / M_PER_FT, "LF", bucks[0].material, hosts,
                         "treated 2x, cast in"))
        rows.append(_row("buck masonry screw", screws, "ea", bucks[0].product, hosts))
    bars = [s for s in model.solids if s.category == "opening_termination_bar"]
    if bars:
        rows.append(_row("head termination bar",
                         sum(s.trim_length_m or 0.0 for s in bars) / M_PER_FT, "LF",
                         bars[0].product, sorted({s.host_ref for s in bars if s.host_ref})))
    return rows
