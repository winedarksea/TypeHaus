"""``[appliance_vents]``: one row per burner pipe, its hangers the thing priced (#179).

The pipe bills by the foot in ``[pipe_runs]`` and its elbows each in ``[pipe_fittings]``;
this row adds what neither sees: the supports the maker's spacing asks for on level legs.
"""

from __future__ import annotations

from typing import Any

from typehaus.quantities import FT_PER_M
from typehaus.resolve.appliance_vents import equivalent_elbows, support_count

_M_PER_IN = 0.0254


def appliance_vent_takeoff(model: Any) -> list[dict[str, Any]]:
    types = {t.tag: t for t in model.plan.library.equipment_types}
    kinds = {e.tag: types.get(getattr(e, "type_ref", "") or "")
             for e in model.plan.all_elements() if e.element_kind == "Equipment"}
    rows = []
    for vent in sorted(getattr(model, "appliance_vents", ()),
                       key=lambda v: (v.appliance_tag, v.system)):
        piping = getattr(kinds.get(vent.appliance_tag), "vent_piping", None)
        spacing = piping.support_spacing.meters if piping and piping.support_spacing else None
        rows.append({
            "appliance": vent.appliance_tag, "system": vent.system,
            "runs": list(vent.runs),
            "diameter_in": round(vent.diameter_m / _M_PER_IN, 3),
            "developed_ft": round(vent.developed_m * FT_PER_M, 1),
            "elbows": equivalent_elbows(vent, getattr(piping, "pair_of_45s_is_one_90", None)),
            "outdoor_ft": round(vent.outdoor_m * FT_PER_M, 1),
            "supports": support_count(vent, spacing),  # None: spacing unread
        })
    return rows
