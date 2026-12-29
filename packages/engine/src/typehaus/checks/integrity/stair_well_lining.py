"""A finished stair well closes its joist band.

A wall's board stops at its plate, so between the ceiling below and the deck above a well shows
raw joist ends, trimmers and beams unless ``FloorOpening.lining`` boards them. A floor with a
finished ceiling therefore lines every STAIR opening; an edge may opt out
(``unlined_edges``) only where another deck or a stair really stands against it.
"""

from __future__ import annotations

from shapely.geometry import LineString, Polygon

from typehaus.checks._authoring import defect, not_applicable, passed
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.enums import FloorOpeningPurpose
from typehaus.model.floors import FloorOpening, FloorSystem
from typehaus.quantities import M_PER_IN
from typehaus.resolve.opening_lining import filled_decks
from typehaus.resolve.overlay import union_all

_CHECK_ID = "integrity.stair_well_lining"
_NEAR_M = 1.0 * M_PER_IN  # a deck or stair this near an edge stands against it
_BARE_M = 2.0 * M_PER_IN  # a shorter bare run is a joint, not a gap


@check(Tier.INTEGRITY, _CHECK_ID)
def stair_well_lining(ctx: CheckContext) -> list[Finding]:
    out: list[Finding] = []
    for storey in ctx.plan.storeys:
        for system in ctx.plan.storey_elements(storey.tag):
            if not isinstance(system, FloorSystem) or not system.ceiling_below:
                continue
            for opening in map(ctx.plan.by_tag, system.openings):
                if isinstance(opening, FloorOpening) \
                        and opening.purpose is FloorOpeningPurpose.STAIR:
                    out.append(_grade(ctx, storey, system, opening))
    return out or [not_applicable(_CHECK_ID, "no floor with a finished ceiling has a stair well")]


def _grade(ctx: CheckContext, storey, system: FloorSystem, opening: FloorOpening) -> Finding:
    tags = (opening.tag, system.tag)
    if not opening.lining:
        return defect(_CHECK_ID, f"{opening.tag} leaves {system.tag}'s joist band bare between "
                      "the ceiling below and the deck: author its lining (the ceiling's own "
                      "board), with the outline on the finished wall faces", tags)
    bare = [edge for edge in opening.unlined_edges if _bare_run_m(ctx, storey, system, opening,
                                                                  edge) > _BARE_M]
    if bare:
        return defect(_CHECK_ID, f"{opening.tag} skips its lining on the {', '.join(bare)} edge, "
                      "and no deck or stair fills the whole of it", tags)
    return passed(_CHECK_ID, f"{opening.tag}'s joist band is boarded", tags)


def _bare_run_m(ctx: CheckContext, storey, system, opening, edge: str) -> float:
    xs, ys = zip(*(p.xy_m for p in opening.outline), strict=True)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    line = LineString({"south": ((x0, y0), (x1, y0)), "north": ((x0, y1), (x1, y1)),
                       "west": ((x0, y0), (x0, y1)), "east": ((x1, y0), (x1, y1))}[edge])
    stairs = [Polygon(stair.outline) for stair in ctx.model.stairs if len(stair.outline) >= 3
              and _reaches(ctx, stair.tag, storey.tag)]
    fills = [*filled_decks(ctx.plan, system, storey), *stairs]
    return line.difference(union_all(fills).buffer(_NEAR_M)).length if fills else line.length


def _reaches(ctx: CheckContext, tag: str, storey: str) -> bool:
    return getattr(ctx.plan.by_tag(tag), "to_storey", None) == storey
