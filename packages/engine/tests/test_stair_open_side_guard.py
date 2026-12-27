"""``code.R312_1_1_stair_open_side`` — R312.1.1 at the open side of a flight.

The rule this file covers exists because catlin passed without it: ST-S2A climbed 30"-120"
out of RM-S-STUDY2 with its whole south side open and every check green, since
``code.R312_1_guard`` grades a floor *opening's* four edges and a flight's own side is not
one of them. So the tests below are as much about the three ways a side is legitimately
*not* open as they are about the deficiency: an over-eager version of this rule fails all
four of the house's stairs.
"""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest

from typehaus.checks.code.residential.stair_guards import stair_open_side_guard
from typehaus.findings import Result
from typehaus.quantities import inch


@pytest.fixture(scope="module")
def ctx(catlin_plan, catlin_model_ro):
    return SimpleNamespace(plan=catlin_plan, model=catlin_model_ro, preferences=None)


def _by_stair(findings):
    return {f.message.split(":")[0]: f for f in findings}


@pytest.mark.catlin
def test_every_catlin_flight_is_walled_guarded_or_inside_its_own_well(ctx):
    """Every stair but the spiral adjudicated, all PASS, and each for its own reason.

    ST-B2M and ST-M2S are switchbacks in a shaft: their outer sides are wall, and their inner
    sides face each other across the well partition. ST-B2M's is closed by W-M-WELL standing
    on its partition; ST-M2S's partition stops flush with the arrival deck, so its top four
    nosings are walled by W-S-WELL-KNEE, a 36" knee wall on its top. ST-G-SERVICE is five
    risers and never gets 30" up. ST-S2A's guard is its kit's (code.R311_7_10_1_spiral_stair).

    ST-SG-PORCH (2026-09-03) joins ST-G-SERVICE in the third category and for the same
    arithmetic: five risers off a pad, top tread 27.152" up, under the 30" trigger. Its two
    RL-SG-PSTAIR guards are there because R311.7.8 wants a handrail on a four-riser flight
    and because a 33.94" drop off a threshold is worth guarding, NOT because this rule asked —
    which is why it is in the "passes without crediting a guard" list below.
    """
    findings = [f for f in stair_open_side_guard(ctx) if f.result is not Result.NOT_APPLICABLE]
    by_stair = _by_stair(findings)
    assert set(by_stair) == {"ST-B2M", "ST-M2S", "ST-G-SERVICE", "ST-SG-PORCH",
                             "ST-BW-ENTRY", "ST-A-STEPS"}
    assert {f.result for f in findings} == {Result.PASS}, [f.message for f in findings]
    # The steps off ST-S2A's landing stand over the study below, and RL-A-STAIR closes them. The
    # others credit no guard: nothing but wall stands on their sides.
    assert [tag for tag, f in by_stair.items() if "guarded by" in f.message] == ["ST-A-STEPS"]


def test_a_house_with_no_stairs_is_unknown_never_a_silent_pass(ctx):
    findings = stair_open_side_guard(
        SimpleNamespace(plan=ctx.plan,
                        model=SimpleNamespace(stairs=(), floors=(), walls=(), rooms=(),
                                              canvas_objects=(), solids=()),
                        preferences=None))
    assert [f.result for f in findings] == [Result.UNKNOWN]


# --- the switchback's inner side, across the well partition ------------------------------

_KNEE = "W-S-WELL-KNEE"


def _knee(ctx, edit):
    """``ctx`` with the knee wall on ST-M2S's partition mapped — ``None`` drops it."""
    walls = [w for w in (edit(w) if w.tag == _KNEE else w for w in ctx.model.walls)
             if w is not None]
    model = SimpleNamespace(stairs=ctx.model.stairs, floors=ctx.model.floors, walls=walls)
    return SimpleNamespace(plan=ctx.plan, model=model, preferences=None)


def test_the_inner_side_over_a_flush_partition_is_an_open_side(ctx):
    """ST-M2S's well partition tops out flush with the arrival deck, so the upper flight's top
    four nosings stand 7 1/2"-30" under it with the lower lane a storey down beside them.
    ``code.R312_1_guard`` grades only the well's perimeter, so this rule is the only one
    that can see it — and it passed until 2026-09-25 by calling the lane "its own well".
    Three of the four sit under W-M-WELL's 108" top: across a partition, a wall that merely
    brackets a nosing does not close the side; it has to stand 34" over it."""
    finding = _by_stair(stair_open_side_guard(_knee(ctx, lambda w: None)))["ST-M2S"]
    assert finding.result is Result.FAIL
    assert "4 nosing end(s)" in finding.message
    assert "98\" fall" in finding.message


def test_a_short_knee_wall_on_the_partition_leaves_the_side_open(ctx):
    """The knee wall and the partition are one solid, and it closes the side only at 34" over
    the nosing: cut to 20" it falls short over the top nosings."""
    finding = _by_stair(stair_open_side_guard(_knee(
        ctx, lambda w: replace(w, z1_m=w.z0_m + inch(20).meters))))["ST-M2S"]
    assert finding.result is Result.FAIL
    assert "open side" in finding.message


def test_a_wall_standing_on_the_partition_continues_it(ctx):
    """ST-B2M's partition also stops flush with the floor it arrives at, and W-M-WELL — the
    main storey's full-height well partition — stands on it. The two are one solid, 108"
    tall, which is what closes ST-B2M's inner side. Without the wall, it is open."""
    assert _by_stair(stair_open_side_guard(ctx))["ST-B2M"].result is Result.PASS
    model = SimpleNamespace(
        stairs=ctx.model.stairs, floors=ctx.model.floors,
        walls=[w for w in ctx.model.walls if w.tag != "W-M-WELL"])
    finding = _by_stair(stair_open_side_guard(
        SimpleNamespace(plan=ctx.plan, model=model, preferences=None)))["ST-B2M"]
    assert finding.result is Result.FAIL


def test_a_wall_closes_a_flight_by_its_body_wherever_its_axis_runs(ctx):
    """A ``face("stud-ext")`` wall stands to one side of its axis. The same bodies with every
    axis moved out to the wall's face close the same flights."""
    def on_face(wall):
        (x0, y0), (x1, y1) = wall.axis
        run = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        dx, dy = (y1 - y0) / run * wall.thickness_m, (x0 - x1) / run * wall.thickness_m
        return replace(wall, axis=((x0 + dx, y0 + dy), (x1 + dx, y1 + dy)))

    model = SimpleNamespace(stairs=ctx.model.stairs, floors=ctx.model.floors,
                            walls=[on_face(w) for w in ctx.model.walls])
    moved = stair_open_side_guard(SimpleNamespace(plan=ctx.plan, model=model, preferences=None))
    assert [f.result for f in moved] == [f.result for f in stair_open_side_guard(ctx)]
