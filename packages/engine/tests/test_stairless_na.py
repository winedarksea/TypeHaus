"""A house without a stair earns N/A on the stair rules only from positive evidence."""

from __future__ import annotations

from dataclasses import replace

from _box_house import box_house
from _helpers import check_context

from typehaus.checks.code.mn_residential.fall_protection import stairwell_guard
from typehaus.checks.code.mn_residential.stairs import stair_geometry
from typehaus.findings import Result
from typehaus.quantities import ft, inch
from typehaus.source import load_plan
from typehaus.source.fmt import fmt_house


def test_only_a_house_proved_to_be_on_one_level_is_not_applicable(tmp_path):
    house = box_house(tmp_path / "box")
    main = house / "plan/storeys/main.py"
    text = main.read_text()
    slab = ("ROOMS = [Slab(tag='SL-1', assembly='SLAB_4_POLY10_STONE4', thickness=inch(4), "
            "top_elevation=inch(0), outline=(pt(ft(0), ft(0)), pt(ft(24), ft(0)), "
            "pt(ft(24), ft(20)), pt(ft(0), ft(20)))),")
    main.write_text(text.replace("typehaus import (", "typehaus import (Slab, ", 1)
                    .replace("ROOMS = [", slab))
    fmt_house(house)
    ctx = check_context(load_plan(house).plan)
    plan, project = ctx.plan, ctx.plan.project

    def verdicts(grade, storeys=plan.storeys, walls=ctx.model.walls):
        site = project.site.model_copy(update={"grade": grade})
        made = plan.model_copy(update={
            "storeys": storeys, "project": project.model_copy(update={"site": site})})
        at = replace(ctx, plan=made, model=replace(ctx.model, plan=made, walls=walls))
        return {f.result for rule in (stair_geometry, stairwell_guard) for f in rule(at)}

    assert verdicts(inch(-8)) == {Result.NOT_APPLICABLE}
    assert verdicts(None) == {Result.UNKNOWN}      # nothing says where the ground is
    assert verdicts(ft(-3)) == {Result.UNKNOWN}    # a flight of steps nobody drew
    upper = plan.storeys[0].model_copy(update={"tag": "upper", "elevation": ft(10)})
    assert verdicts(inch(-8), (*plan.storeys, upper)) == {Result.UNKNOWN}   # and no way up

    # Frost walls on a storey of their own add no level; a wall a basement could stand behind does.
    footing = plan.storeys[0].model_copy(update={"tag": "footing", "elevation": ft(-4)})
    for bottom, expected in ((-1.2, Result.NOT_APPLICABLE), (-2.5, Result.UNKNOWN)):
        frost = replace(ctx.model.walls[0], storey="footing", is_foundation=True,
                        z0_m=bottom, z1_m=0.0)
        assert verdicts(inch(-8), (footing, *plan.storeys),
                        [*ctx.model.walls, frost]) == {expected}
