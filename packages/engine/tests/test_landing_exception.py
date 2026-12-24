"""MN R311.3.2 / R311.7.6: a door whose steps climb straight to it needs no landing, unless
it swings over them. D-108 swings in, away from the garage steps."""

from __future__ import annotations

from dataclasses import replace

from typehaus.checks.code.mn_residential.egress import exterior_door_landing
from typehaus.checks.run import build_context
from typehaus.emit.draw.detail_derive import derive_detail_slices
from typehaus.emit.draw.detail_station import door_flatwork_note
from typehaus.findings import Result
from typehaus.source.loader import load_plan


def _verdict(ctx):
    [finding] = [f for f in exterior_door_landing(ctx) if f.message.find("D-108") >= 0]
    return finding


def test_garage_steps_need_no_landing_until_the_door_swings_over_them(starter_dir):
    ctx = build_context(load_plan(starter_dir).plan, starter_dir)[0]
    passed = _verdict(ctx)
    assert passed.result is Result.PASS and "ST-STOOP-E rises" in passed.message

    stair = next(s for s in ctx.model.stairs if s.tag == "ST-STOOP-E")
    ctx.model.openings[:] = [replace(o, swing_clearance=stair.outline) if o.tag == "D-108" else o
                             for o in ctx.model.openings]
    assert _verdict(ctx).result is Result.FAIL


def test_the_front_door_detail_says_its_stoop_stands_on_stone(starter_dir):
    model = build_context(load_plan(starter_dir).plan, starter_dir)[0].model
    door = {d.key: d for d in derive_detail_slices(model)}[
        "opening_perimeter:door:HOUSE_WALL_2X6_ISS_VINYL_S"]
    assert any(line.startswith('Under all 3 concrete tiers outside: 4" of')
               for line in door_flatwork_note(model, door))
