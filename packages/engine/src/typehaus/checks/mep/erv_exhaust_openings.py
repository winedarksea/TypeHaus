"""IMC 501.3.1 item 3: an environmental-air exhaust outlet stands 3 ft from operable openings.

Paraphrase (UpCodes, see ``erv_terminals``): item 3 puts environmental-air exhaust 3 ft from
property lines and operable openings into buildings, and 10 ft from mechanical intakes.
Operable openings here: a window whose type is not fixed, in an envelope wall, and an
exterior door (every ``DoorOperation`` opens). Distance is 3D, from the outlet to the
opening's rectangle cut into the wall's own footprint, so the wall's depth is not credited.
A louver or other vent opening is not modeled as an opening and is not read.
"""

from __future__ import annotations

import math

from typehaus.checks._authoring import failed, passed, unknown
from typehaus.findings import Finding

CID, CODE = "mep.erv_outdoor_terminals", "IMC 501.3.1"
#: IMC 501.3.1 item 3: exhaust outlet to an operable opening into a building.
EXHAUST_TO_OPENING_FT = 3.0
_FT = 0.3048


def _rect_gap_m(point, wall, opening, z0: float, z1: float) -> float | None:
    """3D metres from ``point`` to the opening's box through the wall, or None if unseated."""
    from shapely.geometry import Point, Polygon

    from typehaus.resolve.geometry import opening_center, wall_frame
    from typehaus.resolve.overlay import union_all

    centre = opening_center(wall, opening)
    bodies = [Polygon(layer.polygon) for layer in wall.body_layers() if len(layer.polygon) >= 3]
    if centre is None or not bodies:
        return None
    _o, t, n, _len = wall_frame(wall)
    h = opening.width_m / 2.0
    box = Polygon([(centre[0] + t[0] * s * h + n[0] * k * 2.0,
                    centre[1] + t[1] * s * h + n[1] * k * 2.0)
                   for s, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    cut = union_all(bodies).intersection(box)
    if cut.is_empty:
        return None
    return math.hypot(Point(point[:2]).distance(cut), max(z0 - point[2], 0.0, point[2] - z1))


def exhaust_opening_clearances(ctx, discharges, end_of) -> list[Finding]:
    """Each outdoor exhaust outlet against every operable opening, nearest first."""
    from typehaus.resolve.room_openings import rooms_by_storey, wall_is_exterior

    plan, model = ctx.plan, ctx.model
    windows = {t.tag: t for t in plan.library.window_types}
    doors = {t.tag: t for t in plan.library.door_types}
    storeys = {s.tag: s for s in plan.storeys}
    index = rooms_by_storey(model)
    out: list[Finding] = []
    for duct in discharges:
        end = end_of(duct)
        if end is None:
            continue
        best: tuple[float, str] | None = None
        skipped: list[str] = []
        for op in model.openings:
            wall = model.wall(op.host_wall)
            if wall is None or op.type_ref is None:
                continue
            if op.is_door:
                door = doors.get(op.type_ref)
                if door is None:
                    skipped.append(op.tag)
                    continue
                if not door.exterior:
                    continue
            else:
                win = windows.get(op.type_ref)
                if win is None or getattr(win, "operation", None) is None:
                    skipped.append(op.tag)
                    continue
                if getattr(win.operation, "value", win.operation) == "fixed" \
                        or not wall_is_exterior(model, wall, index):
                    continue
            z0 = storeys[wall.storey].elevation.meters + op.sill_m
            gap = _rect_gap_m(end, wall, op, z0, z0 + op.height_m)
            if gap is None:
                skipped.append(op.tag)
            elif best is None or gap < best[0]:
                best = (gap, op.tag)
        if skipped:
            out.append(unknown(CID, f"{duct.tag}'s outlet cannot be measured to "
                                    f"{', '.join(sorted(skipped))} (type or wall unresolved), "
                                    "so IMC 501.3.1's operable-opening distance is not proven",
                               (duct.tag, *skipped), code=CODE))
        if best is None:
            continue
        feet = best[0] / _FT
        if feet < EXHAUST_TO_OPENING_FT - 1e-6:
            out.append(failed(
                CID, f"{duct.tag}'s exhaust outlet stands {feet:.1f}' from operable opening "
                     f"{best[1]}; IMC 501.3.1 item 3 wants {EXHAUST_TO_OPENING_FT:.0f}'",
                (duct.tag, best[1]), code=CODE,
                fix="re-site the hood 3' clear of every window that opens and every door"))
        else:
            out.append(passed(
                CID, f"{duct.tag}'s exhaust outlet stands {feet:.1f}' from the nearest operable "
                     f"opening, {best[1]} (>= {EXHAUST_TO_OPENING_FT:.0f}')", (), code=CODE))
    return out
