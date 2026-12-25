"""Refuse a floor whose shape the joist solver would square off (``resolve/floors.py``).

One ``FloorSystem`` is framed, decked and billed as one rectangle, bearing line to bearing line
by its extent across them. A notch would be filled with joists and subfloor.
"""

from __future__ import annotations

from shapely.geometry import LineString, Polygon, box

from typehaus.findings import Finding, Result, Severity
from typehaus.resolve.construction_assemblies import is_brick_facing
from typehaus.resolve.floor_bearing_refs import _bearing_axis
from typehaus.resolve.overlay import difference, union_all

_SQ_FT = 0.3048 ** 2
_JOIN_M = 0.01  # closes the hairline between two walls' layers at a corner
_BESIDE_M = 0.6  # more than any wall's thickness: a bearing line this near a loop bounds it


def storey_points(plan, walls, storey: str | None) -> list[tuple[float, float]]:
    """The ends of every wall that bounds ``storey``'s deck: what a floor with no ``outline``
    fills. A brick veneer stands outside the frame and is left out."""
    return [p for wall in walls if wall.storey == storey
            and not is_brick_facing(plan, plan.library.resolve_assembly(wall.assembly))
            for p in wall.axis]


def shape_findings(model, system, storey: str, along_x: bool, bearings: tuple[float, float],
                   across: tuple[float, float]) -> list[Finding]:
    """``integrity.floor_outline`` where the framed rectangle runs over a notch."""
    if system.outline:
        drawn = Polygon([p.xy_m for p in system.outline])
        extra = drawn.envelope.area - drawn.area
        shape = "its outline leaves"
    else:
        plan = (bearings, across) if along_x else (across, bearings)
        framed = box(plan[0][0], plan[1][0], plan[0][1], plan[1][1])
        inside = _enclosed(model, storey, system.joists.bearing_refs)
        if inside is None:
            return []
        extra = difference(framed, inside).area
        shape = "the walls around it leave"
    if extra <= _SQ_FT:
        return []
    return [Finding(
        severity=Severity.ERROR, check_id="integrity.floor_outline",
        message=f"floor {system.tag} is framed as one rectangle, but {shape} "
                f"{extra / _SQ_FT:.0f} sf of that rectangle outside: joists and subfloor would "
                "be drawn and counted there. Draw one FloorSystem per rectangle, each with its "
                "own rectangular outline and bearing_refs",
        element_tags=(system.tag,), result=Result.FAIL)]


def _enclosed(model, storey: str, bearing_refs):
    """Plan inside the closed wall loops of ``storey`` or of its bearing walls; None where they
    do not run round the floor (a side open on a beam and posts, a closet the only loop)."""
    below = {wall.storey for wall in model.walls if wall.tag in bearing_refs}
    filled, rooms = [], []
    for tag in sorted({storey, *below}):
        bands = union_all([Polygon(layer.polygon).buffer(_JOIN_M) for wall in model.walls
                           if wall.storey == tag for layer in wall.layers
                           if len(layer.polygon) >= 3])
        loops = [part for part in getattr(bands, "geoms", [bands])
                 if part.geom_type == "Polygon" and part.interiors]
        filled += [Polygon(part.exterior) for part in loops]
        rooms += [Polygon(ring) for part in loops for ring in part.interiors]
    if not rooms:
        return None
    beside = union_all(rooms).buffer(_BESIDE_M)
    lines = [axis for tag in bearing_refs if (axis := _bearing_axis(model, tag)) is not None]
    return union_all(filled) if all(beside.covers(LineString(line)) for line in lines) else None
