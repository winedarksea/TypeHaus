"""R311.7.6 at a spiral's foot, on ``test_spiral_stair``'s kit (centre 206, 72; 60" across).

Eleven 30-degree treads put the first nosing at 150 degrees, so the climber comes in from the
west: the drawn mouth is 30 - 1.5 - 1.75 = 26.75".
"""

from __future__ import annotations

import dataclasses
import math

import pytest
from _helpers import check_context
from test_spiral_stair import CX, CY, RULE, _floor, _found, _plan

from typehaus.findings import Result
from typehaus.model import Post
from typehaus.quantities import ft, inch, pt

IN = 0.0254


def _ctx(*posts, floor=True, band=(0, 96)):
    """The kit with 4x4 posts at ``posts``, standing ``band`` inches over its floor."""
    ctx = check_context(plan=_plan(
        main=(*((_floor(),) if floor else ()), *(
            Post(uid=f"PSFOOT000{i}", tag=f"P-{i}", position=pt(inch(x), inch(y)), size="4x4",
                 height=ft(8)) for i, (x, y) in enumerate(posts))),
        base_elevation=inch(0.75), top_elevation=ft(9)))
    base = ctx.model.stairs[0].base_elevation_m
    ctx.model.solids[:] = [
        dataclasses.replace(s, z0_m=base + band[0] * IN, z1_m=base + band[1] * IN)
        if s.category == "column" else s for s in ctx.model.solids]
    return ctx


def _foot(ctx):
    (finding,) = [f for f in _found(ctx, RULE) if "'s foot keeps" in f.message]
    return finding


def _at(radius, degrees):
    a = math.radians(degrees)
    return CX + radius * math.cos(a), CY + radius * math.sin(a)


def test_an_open_foot_is_as_wide_as_the_kit():
    finding = _foot(_ctx())
    assert finding.result is Result.PASS, finding.message
    assert 'a way 26.7' in finding.message and "min 531" in finding.message


@pytest.mark.parametrize(("posts", "result"), [
    ((_at(20, 180),), Result.FAIL),                 # in the landing itself
    ((_at(34, 175), _at(34, 222)), Result.FAIL),    # off the landing, across each way in
    ((_at(34, 175),), Result.PASS),                 # the way round it from the south is open
    ((_at(50, 0),), Result.PASS)])                  # behind the stair
def test_posts_at_the_foot(posts, result):
    finding = _foot(_ctx(*posts))
    assert finding.result is result, finding.message
    named = {f"P-{i}" for i in range(len(posts))} if result is Result.FAIL else set()
    assert set(finding.element_tags) - {"ST-1"} == named


@pytest.mark.parametrize(("band", "result"), [
    ((79, 90), Result.PASS), ((77, 90), Result.FAIL)])
def test_only_what_hangs_under_the_headroom_is_in_the_way(band, result):
    assert _foot(_ctx(_at(20, 180), band=band)).result is result


def test_no_floor_modelled_at_the_foot_is_unknown():
    assert _foot(_ctx(floor=False)).result is Result.UNKNOWN
