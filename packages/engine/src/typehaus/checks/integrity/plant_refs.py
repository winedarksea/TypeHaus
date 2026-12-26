"""Every plant, bed, accent, pocket and habit names something that exists."""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result, Severity
from typehaus.model.floors import Slab
from typehaus.model.landscape import Plant, PlantingBed, Trellis
from typehaus.resolve.plant_habits import HABIT_BUILDERS


def _error(msg: str, tag: str) -> Finding:
    return Finding(severity=Severity.ERROR, check_id="integrity.plant_type_ref", message=msg,
                   element_tags=(tag,), result=Result.FAIL)


def _keep_clear_problems(bed: PlantingBed) -> list[str]:
    """Why a ``keep_clear`` ring would do nothing: no grid to skip, no area, or off the bed."""
    if bed.keep_clear and bed.grid is None:
        return ["has a keep_clear ring but no grid; pockets are planted wherever the slab is "
                "open, so close the opening instead"]
    out: list[str] = []
    outline = Polygon([p.xy_m for p in bed.outline]) if len(bed.outline) >= 3 else None
    for n, points in enumerate(bed.keep_clear, start=1):
        ring = Polygon([p.xy_m for p in points]) if len(points) >= 3 else None
        if ring is None or not ring.is_valid or ring.area <= 0.0:
            out.append(f"keep_clear ring {n} encloses no area: give three or more points, in "
                       f"order round the edge")
        elif outline is not None and outline.is_valid and not ring.intersects(outline):
            out.append(f"keep_clear ring {n} lies off the bed, so it clears nothing")
    return out


@check(Tier.INTEGRITY, "integrity.plant_type_ref")
def plant_type_ref(ctx: CheckContext) -> list[Finding]:
    plan = ctx.plan
    types = {t.tag for t in plan.library.plant_types}
    materials = {m.tag for m in plan.library.materials}
    out: list[Finding] = []
    for ptype in plan.library.plant_types:
        if ptype.habit and ptype.habit not in HABIT_BUILDERS:
            out.append(_error(f"plant type {ptype.tag} names habit {ptype.habit!r}, which "
                              f"resolve/plant_habits does not draw", ptype.tag))
        for role in ("foliage", "bloom", "stem", "fruit"):
            ref = getattr(ptype, f"{role}_material")
            if ref and ref not in materials:
                out.append(_error(f"plant type {ptype.tag} names {role} material {ref!r}, "
                                  f"which the library lacks", ptype.tag))
    for element in plan.all_elements():
        if isinstance(element, Plant):
            refs = [element.type_ref]
            if element.trellis_ref and not isinstance(plan.by_tag(element.trellis_ref), Trellis):
                out.append(_error(f"{element.tag} is trained on {element.trellis_ref!r}, "
                                  f"which is not a Trellis", element.tag))
        elif isinstance(element, PlantingBed):
            refs = [element.type_ref]
            if element.accents is not None:
                refs.extend(element.accents.type_refs)
            if (element.grid is None) == (element.pockets is None):
                out.append(_error(f"bed {element.tag} needs exactly one of grid or pockets",
                                  element.tag))
            if (element.soil_depth or element.fill_depth) and len(element.outline) < 3:
                out.append(_error(f"bed {element.tag} builds soil or fill but has no "
                                  f"outline to build it over", element.tag))
            out.extend(_error(f"bed {element.tag} {problem}", element.tag)
                       for problem in _keep_clear_problems(element))
            if element.grid is not None:
                refs.extend(element.grid.type_refs)
            if element.pockets is not None:
                refs.extend(element.pockets.type_refs)
                for slab in element.pockets.slab_refs:
                    if not isinstance(plan.by_tag(slab), Slab):
                        out.append(_error(f"bed {element.tag} plants pockets in {slab!r}, "
                                          f"which is not a Slab", element.tag))
        else:
            continue
        for ref in refs:
            if ref not in types:
                out.append(_error(f"{element.tag} names plant type {ref!r}, which the "
                                  f"library does not carry", element.tag))
    return out
