"""What digs near a buried utility: trellis posts, tree holes and bioretention basins.

The first check of its kind — ``params/raised_garden.py`` notes none existed. Horizontal
only: a locate mark is good to the tolerance the place's one-call law states
(``JurisdictionProfile.locate``), and inside that band the
excavation is hand-dug whatever the depth, so depth does not excuse a conflict.
"""

from __future__ import annotations

from shapely.geometry import LineString, Point, Polygon, box

from typehaus.checks._authoring import advisory, defect, not_applicable
from typehaus.checks._authoring import passed as _pass
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result
from typehaus.model.landscape import Plant, RainGarden, Trellis
from typehaus.resolve.geometry import nominal_actual_m
from typehaus.resolve.landscape import trellis_post_stations

#: An assumed 36-in planting hole for a tree (1.5x a 24-in dwarf root ball). A shrub is not a
#: digger: a container hole is ~10 in deep.
PLANTING_HOLE_RADIUS_M = 18 * 0.0254


def _diggers(ctx: CheckContext):
    """``(tag, plan geometry)`` for everything that excavates."""
    types = {t.tag: t for t in ctx.model.plan.library.plant_types}
    for element in ctx.model.plan.all_elements():
        if isinstance(element, Trellis):
            half = nominal_actual_m(element.post) / 2.0
            for k, (x, y) in enumerate(trellis_post_stations(element)):
                yield f"{element.tag}-P{k + 1}", box(x - half, y - half, x + half, y + half)
        elif isinstance(element, Plant):
            ptype = types.get(element.type_ref)
            if ptype is not None and ptype.form == "tree":
                yield element.tag, Point(element.position.xy_m).buffer(PLANTING_HOLE_RADIUS_M)
        elif isinstance(element, RainGarden):
            yield element.tag, Polygon([p.xy_m for p in element.outline])


@check(Tier.ADVISORY, "site.utility_clearance")
def utility_clearance(ctx: CheckContext) -> list[Finding]:
    cid = "site.utility_clearance"
    lines = [u for u in ctx.model.plan.project.site.utilities if len(u.path) >= 2]
    diggers = list(_diggers(ctx))
    if not diggers:
        return [not_applicable(cid, "nothing on the site digs: no trellis, tree or basin")]
    rule = ctx.profile.locate
    if not lines or rule is None:
        what = ("the site authors no utility lines to clear" if not lines else
                "this place states no tolerance zone for a locate mark")
        return [advisory(cid, f"UNKNOWN — {what}", (), Result.UNKNOWN,
                         code=rule.law if rule is not None else None)]
    zone_in = rule.tolerance_ft * 12.0
    out: list[Finding] = []
    for tag, shape in diggers:
        gap, kind = min((LineString([p.xy_m for p in u.path]).distance(shape), u.kind.value)
                        for u in lines)
        if gap < zone_in * 0.0254:
            out.append(defect(
                cid, f"{tag} digs {gap / 0.0254:.0f}\" from the {kind} line, inside the "
                     f"{zone_in:.0f}\" locate tolerance zone — move it or hand-dig after a locate",
                (tag,), code=rule.law))
    if not out:
        out.append(_pass(cid, f"{len(diggers)} excavations clear every utility line by the "
                              f"{zone_in:.0f}\" tolerance zone", code=rule.law))
    return out
