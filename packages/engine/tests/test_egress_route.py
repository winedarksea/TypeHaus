"""R310.1 follows an escape door to the floor it opens on (code.R310_1_storey_egress)."""

from dataclasses import replace

from typehaus.checks.code.mn_residential.egress_storey import basement_storey_egress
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


def test_catlin_ladder_meets_the_rung_rules(catlin_plan):
    spec = next(t.ladder for t in catlin_plan.library.furniture_types
                if t.tag == "FT-COURT-LADDER-WLA6SS")
    assert spec.rung_inside_width.inches >= 12 and spec.rung_projection.inches >= 3
    assert spec.rung_spacing.inches <= 18 and spec.first_rung_height.inches <= 18
    # Court floor to W-SG-E2's top 109 7/16": the top rung stands 1 7/16" under it.
    assert abs(109.4375 - spec.top_rung_height.inches - 1.4375) < 0.01


def test_the_exterior_stair_exemption_needs_the_doors_wall(monkeypatch):
    from types import SimpleNamespace

    from typehaus.checks.code.mn_residential import egress_interior_step as step

    monkeypatch.setattr(step, "_flight_to_threshold", lambda *_: "ST-1")
    door = SimpleNamespace(host_wall="gone", swing_clearance=((0, 0), (1, 0), (0, 1)))
    ctx = SimpleNamespace(model=SimpleNamespace(wall=lambda _tag: None))
    assert step.exterior_stair_exemption(ctx, door, None) is None
