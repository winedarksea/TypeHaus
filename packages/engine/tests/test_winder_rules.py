"""Every stair rule against a winder flight, each with the edit that must fail it.

Hand figures: ``docs/winder-stair-geometry.md``. A variant edits the authored plan or one
resolved record; the model is resolved once.
"""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest
from _helpers import check_context
from _winder_house import EAST_FACE, HEAD, RAILINGS, SOUTH_EDGE, WINDER_STAIR, winder_plan
from shapely.geometry import LineString

from typehaus.checks.code.mn_residential.fall_protection import guard_opening_limit
from typehaus.checks.code.mn_residential.illumination import stairway_illumination
from typehaus.checks.code.mn_residential.open_risers import open_risers, steps
from typehaus.checks.code.mn_residential.stair_arrival import stair_head_landing
from typehaus.checks.code.mn_residential.stair_guards import stair_open_side_guard
from typehaus.checks.code.mn_residential.stair_nosings import runs, tread_depth
from typehaus.checks.registry import run_checks
from typehaus.checks.structural.interference import member_interference
from typehaus.checks.structural.stair_stringers import (
    _flights,
    _grade,
    _run_in,
    _throat_in,
    stair_stringer,
)
from typehaus.findings import Result
from typehaus.quantities import inch, pt
from typehaus.resolve.framing.footprint import member_footprint

_IN = 0.0254
FLIGHT_GUARD = next(r for r in RAILINGS if r.tag == "RL-FLIGHT")


@pytest.fixture(scope="module")
def ctx():
    return check_context(plan=winder_plan())


@pytest.fixture(scope="module")
def stair(ctx):
    return ctx.model.stairs[0]


def _authored(ctx, **edits):
    """``ctx`` with the authored plan edited over the model already resolved."""
    return replace(ctx, plan=winder_plan(**edits))


def _with_stair(ctx, stair):
    return replace(ctx, model=replace(ctx.model, stairs=[stair]))


def test_no_stair_rule_fails_the_flight(ctx):
    """The whole register, so a new stair rule meets the winder layout the day it lands."""
    found = [f for f in run_checks(ctx).findings
             if "ST-W" in f.element_tags or f.message.startswith(("ST-W", "stair ST-W"))]
    assert {"code.R311_7_5_2_1_winder_treads", "code.R311_7_2_stair_headroom",
            "code.R311_7_1_stair_width", "code.R311_7_8_handrail",
            "code.R303_7_stairway_illumination", "electrical.stair_lighting_control",
            "structural.winder_box_support", "structural.stair_riser_uniformity",
            "structural.stair_tread_span"} <= {f.check_id for f in found}
    assert {f.result for f in found} == {Result.PASS, Result.NOT_APPLICABLE}, [
        f.message for f in found if f.result not in (Result.PASS, Result.NOT_APPLICABLE)]
    # No door stands at the head, and no kit is graded: the only two that do not apply.
    assert {f.check_id for f in found if f.result is Result.NOT_APPLICABLE} == {
        "code.R311_7_6_door_at_stair_head"}


def test_box_framing_and_carriages_are_joints_not_clashes(ctx, stair):
    assert not [f.message for f in member_interference(ctx)
                if any(t.split(":")[0] == stair.uid for t in f.element_tags)]


# ----------------------------------------------------------------- treads and nosings
def test_straight_treads_are_one_going_deep_to_the_head(stair):
    measured = runs(stair)
    depths = [d for run, _ in measured for d in run]
    noses = [p for _, run in measured for p in run]
    assert [d / _IN for d in depths] == pytest.approx([10.0] * 12, abs=1e-3)
    assert [p / _IN for p in noses] == pytest.approx([1.0] * 13, abs=1e-3)


def test_the_straight_flight_springs_from_the_fan_and_reaches_the_deck(stair):
    """The first riser line lies on the last fan line, and twelve goings on, the top board's
    back edge is the arrival deck's: no sliver at either end."""
    treads = sorted((m for m in stair.members if m.category == "tread"), key=lambda m: m.z1_m)
    fan, normal = stair.winder_turn.riser_lines[-1], stair.winder_turn.normals[-1]
    assert LineString(treads[0].riser_line).equals_exact(LineString(fan), 1e-9) or \
        LineString(treads[0].riser_line).equals_exact(LineString(fan[::-1]), 1e-9)
    (ox, oy), ring = fan[0], member_footprint(treads[-1])[0]
    reach = max((x - ox) * normal[0] + (y - oy) * normal[1] for x, y in ring)
    assert reach == pytest.approx(inch(120).meters, abs=1e-9)
    # The stock is the 1" stated, on the straight boards and the panels alike.
    assert {round((m.z1_m - m.z0_m) / _IN, 6) for m in stair.members
            if m.category in ("tread", "winder")} == {1.0}


def test_a_head_riser_in_front_of_its_framing_fails(ctx, stair):
    """The board stands 3/4" toward the flight, and the last tread comes out 9 1/4"."""
    head = max((m for m in stair.members if m.category == "riser"), key=lambda m: m.z1_m)
    dx, dy = (-c * 0.75 * _IN for c in head.orient)

    def moved(p):
        return p[0] + dx, p[1] + dy

    shifted = replace(head, p0=moved(head.p0), p1=moved(head.p1))
    parts = tuple(replace(p, outline=tuple(map(moved, p.outline)))
                  if p.key == "stairhead:nosing" else p for p in stair.finish_parts)
    broken = replace(stair, finish_parts=parts, members=tuple(
        shifted if m is head else m for m in stair.members))
    [finding] = tread_depth(_with_stair(ctx, broken))
    assert finding.result is Result.FAIL and "9.250" in finding.message


# ----------------------------------------------------------------- the head landing
def test_a_wall_in_the_head_landing_fails(ctx):
    """A wall 30" past the top nosing is inside R311.7.6's 36"."""
    x0 = (HEAD - 30) * _IN
    ring = [(x0, 60 * _IN), (x0 - 4 * _IN, 60 * _IN), (x0 - 4 * _IN, 110 * _IN),
            (x0, 110 * _IN)]
    wall = SimpleNamespace(tag="W-TEST", z0_m=240 * _IN, z1_m=336 * _IN,
                           layers=[SimpleNamespace(polygon=ring)])
    model = replace(ctx.model, walls=[*ctx.model.walls, wall])
    [finding] = stair_head_landing(replace(ctx, model=model))
    assert finding.result is Result.FAIL and "W-TEST" in finding.message


def test_a_guard_post_in_the_head_landing_fails(ctx):
    x0, x1, y0, y1 = (v * _IN for v in (HEAD - 1.5, HEAD + 1.5, SOUTH_EDGE, SOUTH_EDGE + 3))
    post = SimpleNamespace(tag="RL-TEST-POST1", category="railing", z0_m=240 * _IN,
                           z1_m=282 * _IN, outline=[(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    model = replace(ctx.model, solids=[*ctx.model.solids, post])
    [finding] = stair_head_landing(replace(ctx, model=model))
    assert finding.result is Result.FAIL and "RL-TEST-POST1" in finding.message


# ----------------------------------------------------------------- closed risers
def test_every_step_carries_its_riser_and_an_open_flight_fails(ctx, stair):
    """16 risers at 7 1/2" less the 1" tread: 6 1/2" openings. The top one's upper edge is
    119" up, and twelve of them stand over 30"."""
    boards = [m for m in stair.members if m.category == "riser"]
    assert len(boards) == 16
    assert {round((m.z1_m - m.z0_m) / _IN, 3) for m in boards} == {6.5}
    assert {m.material for m in boards} == {"riser-oak"}
    bare = replace(stair, members=tuple(m for m in stair.members if m.category != "riser"))
    flight = steps(bare)
    assert len(flight) == 16 and not any(closed for *_, closed in flight)
    assert max(top - lo for lo, top, _, _ in flight) / _IN == pytest.approx(6.5, abs=0.01)
    assert max(above for *_, above, _ in flight) / _IN == pytest.approx(119.0, abs=0.1)
    assert sum(above > 30 * _IN for *_, above, _ in flight) == 12
    [finding] = open_risers(_with_stair(ctx, bare))
    assert finding.result is Result.FAIL


# ----------------------------------------------------------------- stringers
def _restring(stair, profile):
    return replace(stair, members=tuple(
        replace(m, profile=profile) if m.category == "stringer" else m for m in stair.members))


def _graded(stair, authored=WINDER_STAIR):
    [(flight, members)] = _flights(stair).items()
    return _grade(stair, authored, flight, members)


def test_the_straight_flight_spans_from_the_departing_rim(ctx, stair):
    """Twelve 10" goings: a 10'-0" run under the row's 11'-8". Throat: 11 7/8" less the
    7 1/2 x 10 notch's 6" depth square to the rake (75 / 12.5) = 5 7/8"."""
    [members] = _flights(stair).values()
    assert len(members) == 3
    assert max(_run_in(m) for m in members) == pytest.approx(120.0, abs=0.01)
    assert _throat_in(stair, members[0].profile) == pytest.approx(5.875, abs=0.01)
    [finding] = stair_stringer(ctx)
    assert finding.result is Result.PASS and "10.00' <= 11.67'" in finding.message


def test_sawn_2x12_over_the_same_run_fails(stair):
    finding = _graded(_restring(stair, "2x12"))
    assert finding.result is Result.FAIL
    assert "10.00' horizontally, past 6'-0\"" in finding.message


@pytest.mark.parametrize(("update", "reason"), [
    ({"stringer_spacing": None}, "o.c. spacing"), ({"width": None}, "carried span")])
def test_the_published_row_refuses_a_drifted_flight(stair, update, reason):
    finding = _graded(stair, WINDER_STAIR.model_copy(update=update))
    assert finding.result is Result.UNKNOWN and reason in finding.message


def test_the_published_row_refuses_a_retype_and_a_deeper_notch(stair):
    assert _graded(_restring(stair, "1.75x9.5 LSL")).result is Result.UNKNOWN
    row = WINDER_STAIR.published_stringer_span.model_copy(update={"min_throat_in": 6.0})
    finding = _graded(stair, WINDER_STAIR.model_copy(update={"published_stringer_span": row}))
    assert finding.result is Result.UNKNOWN and "throat" in finding.message


# ----------------------------------------------------------------- guards and handrail
def test_the_open_side_is_guarded_by_the_rails_that_stand_on_it(ctx):
    [finding] = stair_open_side_guard(ctx)
    assert finding.result is Result.PASS and "RL-FLIGHT" in finding.message
    assert {f.result for f in guard_opening_limit(ctx)} == {Result.PASS}


def test_without_its_flight_guard_the_side_is_open(ctx):
    """The straight nosings stand 30", 37 1/2", 45", 52 1/2", 60"... over the study. The first
    is at the 30" trigger, not past it, and RL-SKIRT and RL-DECK still close the side from
    67 1/2" up; four are left, the worst at 60"."""
    [finding] = stair_open_side_guard(_authored(ctx, drop=("RL-FLIGHT",)))
    assert finding.result is Result.FAIL
    assert "4 nosing end(s)" in finding.message and "60\" fall" in finding.message


def test_a_shortened_flight_guard_exposes_the_upper_nosings(ctx):
    """The deck-edge guard above the flight cannot replace the missing upper guard run."""
    a, b = FLIGHT_GUARD.path
    halfway = pt(inch((a.x.inches + b.x.inches) / 2), a.y)
    [finding] = stair_open_side_guard(_authored(ctx, replace=(
        FLIGHT_GUARD.model_copy(update={"path": (a, halfway)}),)))
    assert finding.result is Result.FAIL and "open side with no guard" in finding.message


@pytest.mark.parametrize(("height", "result"), [(30, Result.FAIL), (34, Result.PASS)])
def test_a_stair_guard_owes_34_inches_not_36(ctx, height, result):
    """R312.1.2 exception 1. A short guard is a height deficiency naming the element, not an
    absent guard."""
    [finding] = stair_open_side_guard(_authored(ctx, replace=(
        FLIGHT_GUARD.model_copy(update={"height": inch(height)}),)))
    assert finding.result is result
    if result is Result.FAIL:
        assert finding.code_ref == "R312.1.2"
        assert "RL-FLIGHT" in finding.message and "34\"" in finding.message


def test_a_partition_standing_above_the_flight_does_not_close_its_side(ctx):
    wall = next(w for w in ctx.model.walls if w.tag == "W-S-upper")
    assert wall.z0_m == pytest.approx(240 * _IN, abs=0.01)
    over = replace(wall, tag="W-OVER", axis=((HEAD * _IN, SOUTH_EDGE * _IN),
                                             (EAST_FACE * _IN, SOUTH_EDGE * _IN)))
    variant = replace(_authored(ctx, drop=("RL-FLIGHT",)),
                      model=replace(ctx.model, walls=[*ctx.model.walls, over]))
    [finding] = stair_open_side_guard(variant)
    assert finding.result is Result.FAIL


def test_the_flight_without_its_wall_rail_fails(ctx):
    from typehaus.checks.code.mn_residential.stairs import stair_handrail

    found = stair_handrail(_authored(ctx, replace=(next(
        r for r in RAILINGS if r.tag == "RL-HAND").model_copy(
            update={"serves_stair": None}),)))
    assert {f.result for f in found} == {Result.FAIL}


# ----------------------------------------------------------------- light
def test_a_sconce_under_its_own_tread_stops_counting(ctx):
    """A luminaire is over a stair in three dimensions: 66" down, the sconce hangs under the
    tread it stood over."""
    [finding] = stairway_illumination(ctx)
    assert "ED-SCONCE" in finding.message.split(" and switched")[0]
    lowered = replace(ctx, model=replace(ctx.model, canvas_objects=[
        replace(o, z_m=o.z_m - 66 * _IN) if o.tag == "ED-SCONCE" else o
        for o in ctx.model.canvas_objects]))
    [finding] = stairway_illumination(lowered)
    assert finding.result is Result.FAIL
    assert "ED-SCONCE sits" in finding.message and "below the nosing line" in finding.message


def test_the_fan_and_the_flight_share_their_stock_and_move_no_riser(stair):
    """``tread_thickness`` on a turned flight: the boards thin, the walking faces do not."""
    stated = [m for m in stair.members if m.category in {"tread", "winder", "landing"}]
    assert {m.category for m in stated} >= {"tread", "winder"}
    assert {round(m.z1_m - m.z0_m, 6) for m in stated} == {round(inch(1).meters, 6)}
    faces = sorted({round(m.z1_m + stair.finish_thickness_m, 6) for m in stated})
    rise = stair.riser_height_m
    assert faces == pytest.approx([stair.base_elevation_m + rise * n
                                   for n in range(1, len(faces) + 1)], abs=1e-5)
    assert faces[-1] == pytest.approx(stair.arrival_elevation_m - rise, abs=1e-5)
