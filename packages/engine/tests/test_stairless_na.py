"""A house without a stair earns N/A on the stair rules only from positive evidence."""

from __future__ import annotations

from dataclasses import replace

from _box_house import box_house
from _helpers import check_context
from shapely.geometry import Polygon, box

from typehaus.checks.code.residential.fall_protection import stairwell_guard
from typehaus.checks.code.residential.stairs import stair_geometry
from typehaus.checks.structural.slab_floors import slab_floors_reason
from typehaus.findings import Result
from typehaus.quantities import ft, inch
from typehaus.source import load_plan
from typehaus.source.fmt import fmt_house


def _slab_house(tmp_path):
    house = box_house(tmp_path / "box")
    main = house / "plan/storeys/main.py"
    text = main.read_text()
    slab = ("ROOMS = [Slab(tag='SL-1', assembly='SLAB_4_POLY10_STONE4', thickness=inch(4), "
            "top_elevation=inch(0), outline=(pt(ft(0), ft(0)), pt(ft(24), ft(0)), "
            "pt(ft(24), ft(20)), pt(ft(0), ft(20)))),")
    main.write_text(text.replace("typehaus import (", "typehaus import (Slab, ", 1)
                    .replace("ROOMS = [", slab))
    fmt_house(house)
    return check_context(load_plan(house).plan)


def test_only_a_house_proved_to_be_on_one_level_is_not_applicable(tmp_path):
    ctx = _slab_house(tmp_path)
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


def test_an_equipment_pad_outdoors_is_no_level_and_a_refusal_names_what_refused(tmp_path):
    ctx = _slab_house(tmp_path)
    site = ctx.plan.project.site.model_copy(update={"grade": ft(-1)})
    plan = ctx.plan.model_copy(update={
        "project": ctx.plan.project.model_copy(update={"site": site})})
    slab = next(s for s in ctx.model.solids if s.tag == "SL-1")

    def geometry(x, top):
        ring = tuple((ft(x + dx).meters, ft(8 + dy).meters)
                     for dx, dy in ((0, 0), (4, 0), (4, 3), (0, 3)))
        pad = replace(slab, tag="SL-PAD", outline=ring, z0_m=inch(top - 4).meters,
                      z1_m=inch(top).meters)
        model = replace(ctx.model, plan=plan, solids=[*ctx.model.solids, pad])
        return stair_geometry(replace(ctx, plan=plan, model=model))[0]

    assert geometry(30, -8).result is Result.NOT_APPLICABLE  # on the ground, outside
    for x, top in ((30, 24), (10, -8)):                      # a raised terrace; a sunken floor
        refused = geometry(x, top)
        assert refused.result is Result.UNKNOWN and "SL-PAD is" in refused.message


def test_a_room_running_out_over_its_frost_wall_still_stands_on_concrete(tmp_path):
    ctx = _slab_house(tmp_path)
    room = Polygon(ctx.model.rooms[0].clear_face)
    short = room.buffer(-inch(9).meters, join_style=2)
    slab = next(s for s in ctx.model.solids if s.tag == "SL-1")
    solids = [s for s in ctx.model.solids if s is not slab]
    solids.append(replace(slab, outline=tuple(short.exterior.coords)[:-1]))
    x0, y0, x1, y1 = room.bounds
    d, wall = inch(9).meters, ctx.model.walls[0]
    strips = [box(x0, y0, x1, y0 + d), box(x0, y1 - d, x1, y1),
              box(x0, y0, x0 + d, y1), box(x1 - d, y0, x1, y1)]
    frost = [replace(wall, tag=f"FW-{i}", is_foundation=True, z0_m=-1.2, z1_m=0.0, layers=(
        replace(wall.layers[0], polygon=tuple(s.exterior.coords)[:-1]),))
        for i, s in enumerate(strips)]

    def reason(walls):
        return slab_floors_reason(
            replace(ctx, model=replace(ctx.model, solids=solids, walls=walls)))

    assert reason(ctx.model.walls) is None
    assert reason([*ctx.model.walls, *frost]) is not None
