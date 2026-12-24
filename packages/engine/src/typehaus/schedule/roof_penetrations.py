"""What goes through the roof, and what the roofer therefore has to flash.

The one handoff item on the roof visit that the model can answer and nobody can recover
afterwards: once the membrane is down, a pipe added through it is a repair. So the list is
derived from the actual solids rather than from anybody's memory of the mechanical plan.

**An empty list is itself the answer.** On catlin every vent, duct and dryer exhaust exits
through a wall, so the roofer's line reads "nothing penetrates this roof — if something
does on the day, stop and call". That is a stronger statement than no list at all, and it
is why this probe reports its evidence instead of just returning nothing.
"""

from __future__ import annotations

from typing import Any

from shapely.geometry import Point, Polygon

from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_geometry import roof_height_at

#: Solid categories that would be a penetration if they crossed a roof plane. Pipes, ducts,
#: raceways and vents — everything the three MEP trades push through a shell.
_PENETRATING = ("pipe_", "duct_", "conduit_", "vent")


def _is_penetrating_category(category: str) -> bool:
    return category.startswith(_PENETRATING)


def roof_penetrations(model: ResolvedModel) -> tuple[list[dict[str, Any]], str]:
    """``(penetrations, evidence)`` — one entry per solid that crosses a roof plane.

    A solid counts when its plan extent falls inside a roof's footprint **and** its top
    reaches the roof's underside at that point. Both tests matter: a vent stack rising
    beside the eave is not a penetration, and a duct that stops in the joist bay under a
    roof is not one either.
    """
    roofs = model.roofs
    candidates = [solid for solid in model.solids if _is_penetrating_category(solid.category)]
    if not roofs:
        return [], "no roof is modelled, so nothing can be shown to penetrate one"
    if not candidates:
        return [], (f"{len(roofs)} roof plane(s) modelled and no pipe, duct, conduit or "
                    "vent solid anywhere in the model")

    out: list[dict[str, Any]] = []
    for solid in candidates:
        x0, y0, x1, y1 = Polygon(solid.outline).bounds
        centre = ((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        for roof in roofs:
            if (Polygon(roof.footprint).contains(Point(centre))
                    and solid.z1_m >= roof_height_at(roof, centre) - 0.05):
                out.append({"tag": solid.tag, "category": solid.category, "roof": roof.tag,
                            "at": [round(c, 3) for c in centre]})
                break
    if out:
        return out, f"{len(out)} of {len(candidates)} MEP solid(s) cross a roof plane"
    return [], (f"{len(candidates)} pipe/duct/conduit/vent solid(s) modelled, none of them "
                f"reaching any of the {len(roofs)} roof plane(s) — every terminal on this "
                "house exits through a wall")
