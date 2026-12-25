"""When "no stair" is a fact about the building and not a hole in the model.

An empty stair list alone is UNKNOWN: a second storey with no stair is a stair nobody drew.
:func:`one_level_reason` answers only from positive evidence, and every clause can refuse.
"""

from __future__ import annotations

from typehaus.checks.code.mn_residential._common import _na, _rooms_by_storey, _unknown
from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding
from typehaus.model.enums import FloorOpeningPurpose
from typehaus.quantities import inch

#: One riser (MN R311.7.5.1). Any larger change in level is a stair somebody has to build.
_ONE_RISER_M = inch(7.75).meters + 1e-6


def one_level_reason(ctx: CheckContext) -> str | None:
    """Why this building has no stair, or None where the model does not prove it."""
    from typehaus.resolve.foundation_storeys import foundation_only_storeys

    storeys = getattr(getattr(ctx, "plan", None), "storeys", ())
    if ctx.model.stairs or not storeys or ctx.plan.project.site.grade is None:
        return None
    # A slab house's frost walls may stand on a storey of their own: nobody climbs to it.
    buried = foundation_only_storeys(ctx.model)
    storeys = [s for s in storeys if s.tag not in buried]
    if not storeys:
        return None
    if any(e.element_kind in ("Stair", "Railing") or
           (e.element_kind == "FloorOpening" and e.purpose is not FloorOpeningPurpose.PLANTING)
           for e in ctx.plan.all_elements()):
        return None
    # A storey drawn with another (`level`) is a second building or wing beside it.
    if len({s.level or s.tag for s in storeys}) != 1:
        return None
    datum = storeys[0].elevation.meters
    if any(abs(s.elevation.meters - datum) > _ONE_RISER_M for s in storeys):
        return None
    from typehaus.checks.code.mn_residential.egress import _landing_surfaces

    surfaces = _landing_surfaces(ctx)
    if not surfaces or any(abs(top - datum) > _ONE_RISER_M for _name, _poly, top in surfaces):
        return None
    if not _doors_near_grade(ctx, datum):
        return None
    return ("the building is one storey on one level: no stair, railing or floor opening is "
            'drawn, and the ground at every exterior door is within 15 1/2" of the floor')


def _doors_near_grade(ctx: CheckContext, datum: float) -> bool:
    """The ground outside every walked exterior door is at most a landing and one step down.

    The landing itself is ``code.R311_3_exterior_landing``'s to grade, door by door.
    """
    from typehaus.checks.code.mn_residential.egress import _landing_patch
    from typehaus.resolve.site_earth import local_grade_elevation_m

    types = {t.tag: t for t in ctx.plan.library.door_types}
    rooms = _rooms_by_storey(ctx)
    walked = 0
    for opening in ctx.model.openings:
        kind = types.get(opening.type_ref) if opening.is_door else None
        if opening.is_door and kind is None:
            return False
        if kind is None or not kind.exterior or kind.operation.value == "overhead":
            continue
        wall = ctx.model.wall(opening.host_wall)
        patch = _landing_patch(ctx, wall, opening, rooms) if wall is not None else None
        if patch is None:
            return False
        ground, _tag = local_grade_elevation_m(ctx.model, list(patch.exterior.coords)[:-1])
        if abs(datum - ground) > 2 * _ONE_RISER_M:
            return False
        walked += 1
    return walked > 0


def no_stairs(ctx: CheckContext, cid: str, code: str,
              gap: str = "no resolved stairs") -> Finding:
    """A stair rule's answer where there is no stair: N/A when proved, else UNKNOWN (``gap``)."""
    reason = one_level_reason(ctx)
    return _na(cid, reason, (), code) if reason else _unknown(cid, gap, (), code)
