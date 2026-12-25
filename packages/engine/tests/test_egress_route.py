"""R310.1 follows an escape door to the floor it opens on (code.R310_1_storey_egress)."""

from dataclasses import replace

from typehaus.checks.code.residential.egress_storey import basement_storey_egress
from typehaus.findings import Result


def test_sunken_door_escapes_by_the_ladder_onto_the_terrace(catlin_ctx):
    (finding,) = basement_storey_egress(catlin_ctx)
    assert finding.result is Result.PASS
    assert "LAD-SG-ESCAPE" in finding.message and "PB-TER-E" in finding.message


def test_deep_court_with_no_ladder_fails(catlin_ctx):
    model = replace(catlin_ctx.model, canvas_objects=[
        o for o in catlin_ctx.model.canvas_objects if o.tag != "LAD-SG-ESCAPE"])
    (finding,) = basement_storey_egress(replace(catlin_ctx, model=model))
    assert finding.result is Result.FAIL
    assert "no stair or ladder" in finding.message


def test_catlin_ladder_steps_off_below_its_hand_hold_rung(catlin_ctx, catlin_plan):
    spec = next(t.ladder for t in catlin_plan.library.furniture_types
                if t.tag == "FT-COURT-LADDER-WLA6SS")
    assert spec.rung_inside_width.inches >= 12 and spec.rung_projection.inches >= 3
    assert spec.rung_spacing.inches <= 18 and spec.first_rung_height.inches <= 18
    # Court floor to W-SG-E2's top 109 7/16": the tenth rung, 120", is over it.
    assert spec.exit == "side_step" and spec.top_rung_height.inches == 120
    (finding,) = basement_storey_egress(catlin_ctx)
    assert "steps off to the south" in finding.message
    assert '1.4" above the rung stepped from' in finding.message


def test_a_side_step_blocked_on_both_sides_fails(catlin_ctx):
    ladder = next(o for o in catlin_ctx.model.canvas_objects if o.tag == "LAD-SG-ESCAPE")
    x, y = ladder.position
    # A 10 ft crate over the ladder's court face, standing across both strips.
    crate = replace(ladder, uid="CRATE", tag="EQ-CRATE", kind="Equipment", type_ref="none",
                    body_z0_m=0.0, body_z1_m=1.0,
                    footprint=((x - 1, y - 1.5), (x + 1, y - 1.5), (x + 1, y + 1.5),
                               (x - 1, y + 1.5)))
    model = replace(catlin_ctx.model, canvas_objects=[*catlin_ctx.model.canvas_objects, crate])
    (finding,) = basement_storey_egress(replace(catlin_ctx, model=model))
    assert finding.result is Result.FAIL
    assert "no clear side step" in finding.message and "EQ-CRATE" in finding.message


def test_the_exterior_stair_exemption_needs_the_doors_wall(monkeypatch):
    from types import SimpleNamespace

    from typehaus.checks.code.residential import egress_interior_step as step

    monkeypatch.setattr(step, "_flight_to_threshold", lambda *_: "ST-1")
    door = SimpleNamespace(host_wall="gone", swing_clearance=((0, 0), (1, 0), (0, 1)))
    ctx = SimpleNamespace(model=SimpleNamespace(wall=lambda _tag: None))
    assert step.exterior_stair_exemption(ctx, door, None) is None
