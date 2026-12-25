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


@pytest.fixture
def heated(monkeypatch) -> None:
    """The box and the porch enclose nothing: read their roofs as over heated space."""
    from typehaus.resolve import roof_snow

    monkeypatch.setattr(roof_snow, "roof_snow_thermal_factor", lambda model, roof: 1.0)


@pytest.mark.parametrize(("ground", "limit_ft", "result", "said"), [
    (25.0, 14.1, Result.PASS, "Pg = 50 psf, read for the site's 25 psf"),
    (25.0, 7.0, Result.UNKNOWN, "a lighter one allows more"),
    (50.0, 7.0, Result.FAIL, "exceeds"),
    (60.0, 14.1, Result.UNKNOWN, "past the 50 psf column"),
])
def test_a_rafter_reads_the_next_heavier_column(
        monkeypatch, heated, ground, limit_ft, result, said):
    monkeypatch.setitem(snow._RAFTER_SPAN_FT, ("2x10", 16.0), limit_ft)
    plan, _model = _rafter_house(16, ground, 1.0)
    (finding,) = snow.rafter_span(check_context(plan, profile=None))
    assert finding.result is result
    assert said in finding.message and "7.2'" in finding.message
    assert "missing" not in finding.message


@pytest.mark.parametrize(("ground", "axial_lb", "symbol"), [(25.0, 953, "L_r"), (60.0, 1503, "S")])
def test_a_ridge_post_carries_the_sites_snow(monkeypatch, heated, ground, axial_lb, symbol) -> None:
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
def test_a_header_carries_the_sites_snow(heated, ground, variable_plf) -> None:
    plan, model = _rafter_house(16, ground, 1.0)
    index, wall = LoadIndex.of(plan, model), model.wall("W-1")
    load = header_line_load(SimpleNamespace(plan=plan, model=model), index, wall,
                            index.condition(wall, 2.0, 3.0))
    assert (load.dead_plf, load.snow_plf) == pytest.approx((105.0, variable_plf))


@pytest.mark.parametrize(("ground", "result", "said", "snow_plf", "total_psf"), [
    (25.0, Result.PASS, "read for the site's 25 psf (30 psf over unheated space)", 147.0, 36.0),
    (45.0, Result.UNKNOWN, "past the 50 psf column", 264.6, 52.8),
    (50.0, Result.PASS, "Pg = 50 psf", 245.0, 50.0),        # still C_t 1.0 there (#228)
    (60.0, Result.UNKNOWN, "past the 50 psf column", 352.8, 65.4),
])
def test_an_unheated_roof_carries_its_own_thermal_factor(
        monkeypatch, ground, result, said, snow_plf, total_psf) -> None:
    """The box is open, C_t 1.2."""
    from typehaus.checks.structural.header_prescriptive import _wide_header_demand_psf

    monkeypatch.setitem(snow._RAFTER_SPAN_FT, ("2x10", 16.0), 14.1)
    plan, model = _rafter_house(16, ground, 1.0)
    ctx = check_context(plan, profile=None)
    index, wall = LoadIndex.of(plan, model), model.wall("W-1")
    (rafter,) = snow.rafter_span(ctx)
    assert rafter.result is result and said in rafter.message
    header = header_line_load(ctx, index, wall, index.condition(wall, 2.0, 3.0))
    assert header.snow_plf == pytest.approx(snow_plf)
    # That read cannot tell the roof and takes the plan's worst, or a floor's 50 psf.
    assert _wide_header_demand_psf(ctx) == pytest.approx(max(total_psf, 50.0))


def _joist_house(monkeypatch, ground, load_psf):
    """The box's 7.2 ft rafters read off a maker's row of a given span, at ``ground``."""
    from typehaus.model import ft
    from typehaus.model.refs import PublishedSpan

    monkeypatch.setattr(snow, "_RAFTER_SPAN_FT", {})
    plan, _model = _rafter_house(16, ground, 1.0)

    def grade(span_ft):
        monkeypatch.setattr(snow, "_authored_row", lambda ctx, tag: PublishedSpan(
            source="maker", table="span table", member="2x10", span=ft(span_ft),
            condition="test row", load_psf=load_psf))
        (finding,) = snow.rafter_span(check_context(plan, profile=None))
        return finding
    return grade


@pytest.mark.parametrize(("ground", "result"), [
    (50.0, Result.PASS), (30.0, Result.UNKNOWN), (90.0, Result.UNKNOWN)])
def test_a_roof_row_that_states_no_load_is_believed_only_at_50_psf(
        monkeypatch, heated, ground, result) -> None:
    finding = _joist_house(monkeypatch, ground, None)(20)
    assert finding.result is result
    if result is Result.UNKNOWN:
        assert "does not say what load it is for" in finding.message
        assert "load_psf" in finding.fix_hint


@pytest.mark.parametrize(("load_psf", "result"), [(55.0, Result.UNKNOWN), (35.0, Result.FAIL)])
def test_a_miss_on_a_heavier_roof_row_is_not_a_failure(
        monkeypatch, heated, load_psf, result) -> None:
    """At 25 psf ground snow the roof carries 35: a 55 psf row leaves a longer span open."""
    finding = _joist_house(monkeypatch, 25.0, load_psf)(7)
    assert finding.result is result
    assert ("may allow more at that load" in finding.message) is (result is Result.UNKNOWN)
