"""Equipment stands, for ``structural.lateral_racking``: a post that ``carries`` a unit is
excused from racking only where the plan shows the stand carries it."""

from __future__ import annotations

import math

from shapely.geometry import Point, Polygon

from typehaus.checks._authoring import structural_advisory
from typehaus.checks.registry import CheckContext
from typehaus.findings import Finding, Result
from typehaus.model.mep import Equipment
from typehaus.model.structure import Post


def stand_legs(ctx: CheckContext) -> dict[str, list[Post]]:
    """``equipment tag -> its stand legs``: the posts whose ``carries`` names it."""
    out: dict[str, list[Post]] = {}
    for e in ctx.plan.all_elements():
        if isinstance(e, Post) and e.carries and isinstance(ctx.plan.by_tag(e.carries), Equipment):
            out.setdefault(e.carries, []).append(e)
    return out


def _stand_reading(ctx: CheckContext, tag: str, legs: list[Post]) -> tuple[str, list[str]]:
    """``(what the stand is shown to carry, what is missing to show it)``."""
    placed = next((o for o in ctx.model.canvas_objects if o.tag == tag), None)
    tops = {s.tag: s.z1_m for s in ctx.model.solids if s.category == "column"}
    refs = {leg.product_ref for leg in legs}
    ref = refs.pop() if len(refs) == 1 else None
    product = ctx.plan.library.product(ref) if ref else None
    rated = product.rated_load_lb if product is not None else None
    kind = placed and next((t for t in ctx.plan.library.equipment_types
                            if t.tag == placed.type_ref), None)
    weight = getattr(kind, "weight_lb", None)
    missing = []
    footprint = Polygon(placed.footprint).buffer(0.001) if placed else None
    if footprint is None or any(not footprint.covers(Point(leg.position.xy_m)) for leg in legs):
        missing.append(f"every leg under {tag}'s footprint")
    elif placed.body_z0_m is None or any(
            tops.get(leg.tag, -math.inf) < placed.body_z0_m - 0.01 for leg in legs):
        missing.append(f"every leg reaching {tag}'s underside")
    if product is None:
        missing.append("one stand product on the legs (Post.product_ref)")
    elif rated is None:
        missing.append(f"{ref}'s rated_load_lb")
    if weight is None:
        missing.append(f"the weight_lb of {tag}'s type")
    if rated is not None and weight is not None and rated < weight:
        missing.append(f"a stand rated for {weight:g} lb, not {rated:g} lb")
    said = "" if missing else (
        f"{tag} on stand {ref}, rated {rated:g} lb for its {weight:g} lb, anchorage not graded")
    return said, missing


def grade_stands(ctx: CheckContext, check_id: str) -> tuple[list[str], list[Finding]]:
    """The stands shown to carry their equipment, and one UNKNOWN for each that is not."""
    shown, open_ = [], []
    for tag, legs in sorted(stand_legs(ctx).items()):
        said, missing = _stand_reading(ctx, tag, legs)
        if missing:
            names = tuple(sorted(leg.tag for leg in legs))
            open_.append(structural_advisory(
                check_id, f"{', '.join(names)}, the stand legs under {tag}: not shown to carry it, "
                      f"so they are not excused from racking. Missing: {'; '.join(missing)}",
                (tag, *names), Result.UNKNOWN,
                "state the stand's Product with its rated load, and the unit's weight"))
        else:
            shown.append(said)
    return shown, open_
