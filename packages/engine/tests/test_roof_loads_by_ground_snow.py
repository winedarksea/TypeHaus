"""One roof load at the site's ground snow, against ``notes/roof_loads_by_ground_snow.md``."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest
from _helpers import check_context
from test_rim_header import _rafter_house
from test_wood_roof_post_calcs import _porch

from typehaus.checks.structural import snow
from typehaus.findings import Result
from typehaus.resolve.header_line_load import header_line_load
from typehaus.resolve.header_loads import LoadIndex


@pytest.mark.parametrize(("ground", "limit_ft", "result", "said"), [
    (25.0, 14.1, Result.PASS, "Pg = 50 psf, read for the site's 25 psf"),
    (25.0, 7.0, Result.UNKNOWN, "a lighter one allows more"),
    (50.0, 7.0, Result.FAIL, "exceeds"),
    (60.0, 14.1, Result.UNKNOWN, "past the 50 psf column"),
])
def test_a_rafter_reads_the_next_heavier_column(monkeypatch, ground, limit_ft, result, said):
    monkeypatch.setitem(snow._RAFTER_SPAN_FT, ("2x10", 16.0), limit_ft)
    plan, _model = _rafter_house(16, ground, 1.0)
    (finding,) = snow.rafter_span(check_context(plan, profile=None))
    assert finding.result is result
    assert said in finding.message and "8.0'" in finding.message
    assert "missing" not in finding.message


@pytest.mark.parametrize(("ground", "axial_lb", "symbol"), [(25.0, 953, "L_r"), (60.0, 1503, "S")])
def test_a_ridge_post_carries_the_sites_snow(monkeypatch, ground, axial_lb, symbol) -> None:
    from typehaus.engineering import post_readings, ridge_post

    for reader in (post_readings, ridge_post):
        monkeypatch.setattr(reader, "ridge_beams", lambda ctx: [
            (ctx.model.roofs[0], ctx.plan.by_tag("BM-S"))])
    ctx = _porch(SW={"assembly": "FIR"}, SE={"assembly": "FIR"})
    site = ctx.plan.project.site.model_copy(update={"ground_snow_load_psf": ground})
    ctx = replace(ctx, plan=ctx.plan.model_copy(update={
        "project": ctx.plan.project.model_copy(update={"site": site})}))
    state = ridge_post.compute(ctx)[0].limit_states[1]
    assert state.demand == pytest.approx(axial_lb, abs=1.0)
    assert state.combination.endswith(f"D + {symbol}")


@pytest.mark.parametrize(("ground", "variable_plf"), [(25.0, 140.0), (60.0, 294.0)])
def test_a_header_carries_the_sites_snow(ground, variable_plf) -> None:
    plan, model = _rafter_house(16, ground, 1.0)
    index, wall = LoadIndex.of(plan, model), model.wall("W-1")
    load = header_line_load(SimpleNamespace(plan=plan, model=model), index, wall,
                            index.condition(wall, 2.0, 3.0))
    assert (load.dead_plf, load.snow_plf) == pytest.approx((105.0, variable_plf))
