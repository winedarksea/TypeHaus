"""When "no stair" is a fact about the building and not a hole in the model.

An empty stair list alone is UNKNOWN: a second storey with no stair is a stair nobody drew.
:func:`one_level_reason` answers only from positive evidence, and every clause can refuse.
"""

from __future__ import annotations

from typehaus.checks.code.residential._common import (
    MAX_STAIR_RISER,
    _na,
    _rooms_by_storey,
    _unknown,
)
from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding
from typehaus.model.enums import FloorOpeningPurpose
from typehaus.quantities import inch

#: One riser (MN R311.7.5.1). Any larger change in level is a stair somebody has to build.
_ONE_RISER_M = MAX_STAIR_RISER.meters + 1e-6


def one_level_reason(ctx: CheckContext) -> str | None:
    """Why this building has no stair, or None where the model does not prove it."""
    if ctx.model.stairs or _more_than_one_level(ctx) is not None:
        return None
    return ("the building is one storey on one level: no stair, railing or floor opening is "
            'drawn, and the ground at every exterior door is within 15 1/2" of the floor')


def _more_than_one_level(ctx: CheckContext) -> str | None:
    """What keeps the building from being one storey on one level; None where nothing does."""
    from typehaus.resolve.foundation_storeys import foundation_only_storeys

    if ctx.plan.project.site.grade is None:
        return "Site.grade is not stated, so nothing says how far the floor is above the ground"
    # A slab house's frost walls may stand on a storey of their own: nobody climbs to it.
    buried = foundation_only_storeys(ctx.model)
    storeys = [s for s in ctx.plan.storeys if s.tag not in buried]
    if not storeys:
        return "no storey holds more than a foundation"
    for e in ctx.plan.all_elements():
        if e.element_kind in ("Stair", "Railing") or (
                e.element_kind == "FloorOpening" and e.purpose is not FloorOpeningPurpose.PLANTING):
            return f"{e.tag} ({e.element_kind}) is drawn"
    datum = storeys[0].elevation.meters
    for storey in storeys[1:]:
        # A storey drawn with another (`level`) is a second building or wing beside it.
        if (storey.level or storey.tag) != (storeys[0].level or storeys[0].tag):
            return f"storey {storey.tag} is a level of its own beside {storeys[0].tag}"
        if abs(storey.elevation.meters - datum) > _ONE_RISER_M:
            return f"storey {storey.tag} is more than one riser off storey {storeys[0].tag}"
    from typehaus.checks.code.residential.egress import _landing_surfaces

    surfaces = _landing_surfaces(ctx)
    if not surfaces:
        return "no slab or floor is drawn to walk on"
    inside = _enclosed(ctx)
    for name, poly, top in surfaces:
        if abs(top - datum) > _ONE_RISER_M and not _on_open_ground(ctx, poly, top, datum, inside):
            return (f"{name} is {abs(top - datum) / inch(1).meters:.1f} in. "
                    f"{'below' if top < datum else 'above'} the floor of storey "
                    f"{storeys[0].tag}, more than one riser")
    return _door_off_grade(ctx, datum)


def _enclosed(ctx: CheckContext):
    """The plan area the walls and rooms take in, a courtyard counted as inside."""
    from shapely.geometry import Polygon

    from typehaus.resolve.overlay import union_all
    from typehaus.resolve.soffits import wall_footprint

    body = union_all([*(wall_footprint(w) for w in ctx.model.walls),
                      *(Polygon(r.clear_face) for r in ctx.model.rooms if len(r.clear_face) >= 3)])
    return union_all([Polygon(part.exterior) for part in getattr(body, "geoms", [body])
                      if part.geom_type == "Polygon" and not part.is_empty])


def _on_open_ground(ctx: CheckContext, poly, top: float, datum: float, inside) -> bool:
    """A slab outdoors on the ground the doors open to (an equipment pad, a patio): it is
    reached over that ground, so its top makes no level a stair must climb."""
    from typehaus.resolve.site_earth import local_grade_elevation_m

    if poly.intersection(inside).area > 1e-6:
        return False
    ground, _tag = local_grade_elevation_m(ctx.model, list(poly.exterior.coords)[:-1])
    return abs(top - ground) <= _ONE_RISER_M and abs(datum - ground) <= 2 * _ONE_RISER_M


def _door_off_grade(ctx: CheckContext, datum: float) -> str | None:
    """The first walked exterior door whose outside ground is over a landing and a step down.

    The landing itself is ``code.R311_3_exterior_landing``'s to grade, door by door.
    """
    from typehaus.checks.code.residential.egress import _landing_patch
    from typehaus.resolve.site_earth import local_grade_elevation_m

    types = {t.tag: t for t in ctx.plan.library.door_types}
    rooms = _rooms_by_storey(ctx)
    walked = 0
    for opening in ctx.model.openings:
        kind = types.get(opening.type_ref) if opening.is_door else None
        if opening.is_door and kind is None:
            return f"door {opening.tag} has no type to say whether it leads outdoors"
        if kind is None or not kind.exterior or kind.operation.value == "overhead":
            continue
        wall = ctx.model.wall(opening.host_wall)
        patch = _landing_patch(ctx, wall, opening, rooms) if wall is not None else None
        if patch is None:
            return f"no outdoor side is found at exterior door {opening.tag}"
        ground, _tag = local_grade_elevation_m(ctx.model, list(patch.exterior.coords)[:-1])
        if abs(datum - ground) > 2 * _ONE_RISER_M:
            return (f"the ground outside door {opening.tag} is "
                    f"{abs(datum - ground) / inch(1).meters:.1f} in. "
                    f"{'below' if ground < datum else 'above'} the floor, more than a landing "
                    "and one step")
        walked += 1
    return None if walked else "no exterior door is drawn, so nothing shows how it is entered"


def no_stairs(ctx: CheckContext, cid: str, code: str,
              gap: str = "no resolved stairs") -> Finding:
    """A stair rule's answer where there is no stair: N/A when proved, else UNKNOWN naming the
    ``gap`` and what kept the house from being proved to be on one level."""
    reason = one_level_reason(ctx)
    if reason:
        return _na(cid, reason, (), code)
    return _unknown(cid, unproved(ctx, gap), (), code)


def unproved(ctx: CheckContext, gap: str) -> str:
    obstacle = None if ctx.model.stairs else _more_than_one_level(ctx)
    return f"{gap}, and the house may need one: {obstacle}" if obstacle else gap
