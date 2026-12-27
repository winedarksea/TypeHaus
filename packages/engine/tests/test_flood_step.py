"""The sunken garden's curb, graded instead of asserted.

``test_catlin_invariants.py`` pins the 7 1/4" flood threshold from the *door* side and from
above — R311.3.1 allows a non-required door one riser of step DOWN, and the curb spends all
but half an inch of it. Nothing bounded it from below: the curb could shrink, or the court
floor rise, and the only thing that would have noticed is a comment. ``Wall.min_threshold_
step`` states the premise the engine cannot derive (this court holds water) and
``building_science.flood_step_threshold`` grades the arithmetic that follows from it.

Both curbs are pinned, not just the one with a door in it: W-B-S2 carries the sauna and
W-B-S3 the gym, and a sauna's bottom plate drowns exactly as well.
"""

from __future__ import annotations

import dataclasses

import pytest
from _helpers import HOUSES

from typehaus.findings import Result

INCH = 0.0254
CURBS = ("W-B-S2", "W-B-S3")
COURT_FLOOR = "SL-SG-FLOOR"
FLOOD_STEP_IN = 7.25


@pytest.fixture(scope="module")
def ctx(catlin_model, catlin_resolve_findings):
    from typehaus.checks.run import build_context_from_model

    return build_context_from_model(catlin_model, list(catlin_resolve_findings))


def _set_wall_top(ctx, tag: str, z1_m: float):
    """Lower one resolved wall's top, through both the list and the tag index."""
    index = next(i for i, w in enumerate(ctx.model.walls) if w.tag == tag)
    original = ctx.model.walls[index]
    moved = dataclasses.replace(original, z1_m=z1_m)
    ctx.model.walls[index] = moved
    if ctx.model._tag_index:
        ctx.model._tag_index[tag] = moved
    return original


def _restore_wall(ctx, wall):
    index = next(i for i, w in enumerate(ctx.model.walls) if w.tag == wall.tag)
    ctx.model.walls[index] = wall
    if ctx.model._tag_index:
        ctx.model._tag_index[wall.tag] = wall


def test_both_garden_curbs_declare_the_flood_step(catlin_plan):
    """The premise is authored, and on BOTH walls — that is what makes the rule apply."""
    # ``element_kind`` is "FoundationWall" here — the field is on ``Wall``, which every
    # foundation wall is one of, so the census is by attribute rather than by class name.
    walls = {e.tag: e for e in catlin_plan.all_elements()
             if getattr(e, "min_threshold_step", None) is not None}
    for tag in CURBS:
        declared = walls[tag].min_threshold_step
        assert declared is not None, f"{tag} declares no flood step"
        expected = 5.5 if tag == "W-B-S3" else FLOOD_STEP_IN
        assert declared.meters == pytest.approx(expected * INCH, abs=1e-9), tag


def test_the_curbs_stand_their_declared_step_over_the_court(ctx):
    """7 1/4" exactly — one 2x8 on edge — measured against the court floor, not the landing.

    The court is one plane flush with the basement slab since 2026-09-05, so this curb is
    the whole dam and the check names the surface it measured to.
    """
    from typehaus.checks.building_science.flood_step import flood_step_threshold

    findings = flood_step_threshold(ctx)
    by_tag = {tag: next(f for f in findings if f.message.startswith(tag)) for tag in CURBS}
    for tag in CURBS:
        finding = by_tag[tag]
        assert finding.result is Result.PASS, finding.message
        assert COURT_FLOOR in finding.message, finding.message
        expected = 5.5 if tag == "W-B-S3" else FLOOD_STEP_IN
        assert f'{expected:.2f}" above' in finding.message, finding.message


def test_a_shortened_curb_fails(ctx):
    """The direction nothing bounded before: lower the curb and the dam is reported gone."""
    from typehaus.checks.building_science.flood_step import flood_step_threshold

    original = _set_wall_top(ctx, "W-B-S3", ctx.model.wall("W-B-S3").z1_m - 4 * INCH)
    try:
        finding = next(f for f in flood_step_threshold(ctx)
                       if f.message.startswith("W-B-S3"))
    finally:
        _restore_wall(ctx, original)
    assert finding.result is Result.FAIL, finding.message
    assert '3.25" above' in finding.message, finding.message
    # WARN severity, not ERROR: a house rule with no code article behind it reports as a
    # failure without bricking the permit gate, which keys off ERROR alone.
    assert finding.severity.value == "warn", finding.severity


def test_a_plan_that_declares_no_ponding_surface_is_not_applicable():
    """N/A is earned here: no wall states the premise, so the rule governs nothing.

    Not a PASS — a pass would be claiming the house has no court that ponds, which is a
    fact about its drainage nobody has stated.
    """
    from typehaus.checks import build_context
    from typehaus.checks.building_science.flood_step import flood_step_threshold
    from typehaus.source import load_plan

    plan = load_plan(HOUSES / "empty").plan
    context, _ = build_context(plan)
    findings = flood_step_threshold(context)
    assert len(findings) == 1
    assert findings[0].result is Result.NOT_APPLICABLE, findings[0].message


def test_only_a_pour_falling_away_from_the_wall_is_read_at_its_low_edge():
    """Falling toward the wall (or along it) keeps the highest point: water stands there."""
    from types import SimpleNamespace

    from shapely.geometry import box

    from typehaus.checks.building_science.flood_step import _falling_away

    # A wall along x with its outside at -y; a plane's gradient points uphill, z1 is at the
    # authored low_edge (y = -4). "away" stops at y = -1, short of it; "past" runs beyond it
    # but is voided back to y = -1; "on" reaches beyond it.
    wall = SimpleNamespace(axis=((0.0, 0.0), (3.0, 0.0)))

    def pour(tag, gradient, south, voids=()):
        gx, gy = gradient
        return SimpleNamespace(
            tag=tag, top_plane=SimpleNamespace(gradient=gradient), z1_m=0.0, voids=voids,
            outline=((0.0, 0.0), (3.0, 0.0), (3.0, south), (0.0, south)),
            top_at=lambda x, y: gx * x + gy * (y + 4.0))

    hole = (((0.0, -1.0), (3.0, -1.0), (3.0, -6.0), (0.0, -6.0)),)
    pours = [pour("away", (0.0, 0.01), -1.0), pour("past", (0.0, 0.01), -6.0, hole),
             pour("on", (0.0, 0.01), -6.0), pour("toward", (0.0, -0.01), -1.0),
             pour("along", (0.01, 0.0), -1.0)]
    ctx = SimpleNamespace(model=SimpleNamespace(solids=pours))
    assert _falling_away(ctx, wall, box(0.0, -1.0, 3.0, 0.0)) == {
        "away": pytest.approx(0.03), "past": pytest.approx(0.03), "on": 0.0}
