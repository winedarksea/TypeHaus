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
from typehaus.quantities import M_PER_FT as _FT

CID, CODE = "mep.erv_outdoor_terminals", "IMC 501.3.1"
#: IMC 501.3.1 item 3: exhaust outlet to an operable opening into a building.
EXHAUST_TO_OPENING_FT = 3.0


def _opening_box(wall, opening):
    """The opening's rectangle cut into the wall's own footprint (plan), or None."""
    from shapely.geometry import Polygon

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
    return None if cut.is_empty else cut


def box_gap_m(point, box, z0: float, z1: float) -> float:
    """3D metres from ``point`` to a plan box standing from ``z0`` to ``z1``."""
    from shapely.geometry import Point

    return math.hypot(Point(point[:2]).distance(box), max(z0 - point[2], 0.0, point[2] - z1))


def operable_openings(ctx) -> tuple[list[tuple[str, object, float, float]], list[str]]:
    """``([(tag, plan box, z0, z1)], unresolved tags)`` for every opening into the house
    that opens: an exterior door, or a non-fixed window in an exterior wall."""
    from typehaus.resolve.room_openings import rooms_by_storey, wall_is_exterior

    plan, model = ctx.plan, ctx.model
    windows = {t.tag: t for t in plan.library.window_types}
    doors = {t.tag: t for t in plan.library.door_types}
    storeys = {s.tag: s for s in plan.storeys}
    index = rooms_by_storey(model)
    authored = {el.tag: el for el in plan.all_elements() if el.element_kind == "RoughOpening"}
    found: list[tuple[str, object, float, float]] = []
    skipped: list[str] = []
    for op in model.openings:
        wall = model.wall(op.host_wall)
        if wall is None or op.type_ref is None:
            # An untyped hole in an exterior wall is unproven, unless it is blind (``depth``)
            # or a sealed penetration for named runs: neither lets air in.
            source = authored.get(op.tag)
            sealed = source is not None and (getattr(source, "depth", None) is not None
                                             or getattr(source, "penetration_for", ()))
            if wall is None or (not sealed and wall_is_exterior(model, wall, index)):
                skipped.append(op.tag)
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
        box = _opening_box(wall, op)
        if box is None:
            skipped.append(op.tag)
            continue
        z0 = storeys[wall.storey].elevation.meters + op.sill_m
        found.append((op.tag, box, z0, z0 + op.height_m))
    return found, skipped


def exhaust_opening_clearances(ctx, discharges, end_of) -> list[Finding]:
    """Each outdoor exhaust outlet against every operable opening, nearest first."""
    openings, skipped = operable_openings(ctx)
    out: list[Finding] = []
    for duct in discharges:
        end = end_of(duct)
        if end is None:
            continue
        best: tuple[float, str] | None = None
        for tag, box, z0, z1 in openings:
            gap = box_gap_m(end, box, z0, z1)
            if best is None or gap < best[0]:
                best = (gap, tag)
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
