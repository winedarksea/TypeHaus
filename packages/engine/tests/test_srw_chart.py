"""``structural.srw_gravity_chart`` and the scope rule behind it, against
``houses/catlin/notes/raised_garden_srw.md`` §10 (the applicability sheet, by hand per leg).

AB Table 1.3 (12° AB Stones, level, clay 27°): 3'-6" exposed, cap included. Each leg's exposure
is its authored top less the nearest grade station: 40" south/west/east (-3'-4"), 36" west
return (-3'-0"), 37" east return (-3'-1"); every one is under 42". W-RG-EAST fitted when the
runnel was shortened onto its bracket and a river-rock splash pad took the landing ~1.9' off its
toe (owner, 2026-11-24).
"""

from __future__ import annotations

import pytest

from typehaus import SrwDrain, inch
from typehaus.checks.structural.srw_chart import graded_wall
from typehaus.engineering import EngineeringContext
from typehaus.engineering.segmental_wall import segmental_walls
from typehaus.engineering.srw_chart import applicability
from typehaus.engineering.srw_scope import on_chart_path
from typehaus.engineering.srw_tiers import lower_tiers
from typehaus.findings import Result

_CHART = {"W-RG-BLOCK": 40, "W-RG-WEST": 40, "W-RG-EAST": 40, "W-RG-WEST-BALCONY": 36,
          "W-RG-EAST-BALCONY": 37}


@pytest.fixture(scope="module")
def ctx(catlin_plan, catlin_model_ro):
    return EngineeringContext(plan=catlin_plan, model=catlin_model_ro, soil_class="GM")


def _sheet(ctx, wall):
    return {c.name: c for c in applicability(ctx, wall, lower_tiers(ctx, wall))}


def test_the_scope_rule_is_per_leg(ctx) -> None:
    on = {w.tag for w in segmental_walls(ctx) if on_chart_path(w)}
    assert on == set(_CHART)
    srw = ctx.plan.by_tag("W-RG-EAST").srw
    assert not on_chart_path(ctx.plan.by_tag("W-RG-EAST").model_copy(
        update={"srw": srw.model_copy(update={"chart": None})}))
    over = ctx.plan.by_tag("W-RG-BLOCK").model_copy(update={"unbalanced_fill": inch(49)})
    assert not on_chart_path(over)      # R404.4 limb 1: "in excess of 48 inches"


@pytest.mark.parametrize(("tag", "exposed_in"), sorted(_CHART.items()))
def test_every_chart_leg_passes_its_sheet(ctx, tag, exposed_in) -> None:
    wall = ctx.plan.by_tag(tag)
    sheet = _sheet(ctx, wall)
    assert all(c.ok for c in sheet.values()), {n: c.drawn for n, c in sheet.items() if not c.ok}
    assert f"{exposed_in:.1f}\"" in sheet["exposed height, cap included"].drawn
    # Six 8" courses and a 4" cap: the top stays on the court datum, the base is 4" down.
    assert "AB Capstone 4\" on 6.00 courses" in sheet["cap on the top course"].drawn
    assert (wall.top_elevation.meters - wall.bottom_elevation.meters) / 0.0254 == (
        pytest.approx(52.0))
    finding = graded_wall(ctx, wall)
    assert finding.result is Result.PASS and "12 deg AB Stones" in finding.message


@pytest.mark.parametrize(("provenance", "word"), [(None, "PRESUMED"), ("presumed", "PRESUMED"),
                                                  ("geotechnical", "stated")])
def test_soil_with_no_basis_on_file_reads_presumed(ctx, provenance, word) -> None:
    import dataclasses

    from typehaus.model.site import SoilBasis

    basis = provenance and SoilBasis(provenance=provenance, source="report", basis="class GM")
    stated = dataclasses.replace(ctx, soil_basis=basis)
    row = _sheet(stated, ctx.plan.by_tag("W-RG-BLOCK"))["soil friction"]
    assert row.drawn.endswith(word)


def test_the_east_return_carries_the_runnel_on_its_cap_and_still_fits(ctx) -> None:
    sheet = _sheet(ctx, ctx.plan.by_tag("W-RG-EAST-BALCONY"))
    assert "TR-SG-RUNNEL seated on the cap" in sheet["cap on the top course"].drawn
    assert sheet["water landed clear of the toe"].ok     # it lands south, on the retained side


def test_the_toe_is_graded_on_where_the_water_lands(ctx) -> None:
    """The runnel's lip is 1'-0" off W-RG-EAST's face; the water lands 0.9' (note §10)
    past it, 1.9' off the toe, on the river-rock pad: that passes (>= 1'-6" and protected). A
    lip 0'-4" off lands 1.3' out and FAILs; one 5'-0" off lands 5.9' out, past the pad, and
    FAILs for want of one."""
    import dataclasses

    from typehaus import ft, pt
    from typehaus.model.trim import Gutter

    class _Moved:
        def __init__(self, plan, x_ft):
            self._plan, self._x = plan, x_ft

        def __getattr__(self, name):
            return getattr(self._plan, name)

        def all_elements(self):
            for el in self._plan.all_elements():
                if isinstance(el, Gutter) and el.tag == "TR-SG-RUNNEL":
                    el = el.model_copy(update={"path": (*el.path[:-1], pt(ft(self._x), ft(-12)))})
                yield el

    east, face = ctx.plan.by_tag("W-RG-EAST"), 31.5        # W-RG-EAST's yard face, x ft
    name = "water landed clear of the toe"
    assert _sheet(ctx, east)[name].ok is True
    too_near = _sheet(dataclasses.replace(ctx, plan=_Moved(ctx.plan, face + 1.0 / 3.0)), east)
    assert too_near[name].ok is False and "1.3' off the toe" in too_near[name].drawn
    bare = _sheet(dataclasses.replace(ctx, plan=_Moved(ctx.plan, face + 5.0)), east)
    assert bare[name].ok is False and "on no splash pad" in bare[name].drawn
    assert graded_wall(dataclasses.replace(ctx, plan=_Moved(ctx.plan, face + 5.0)),
                       east).result is Result.FAIL


def test_the_throw_is_the_channels_speed_over_its_fall(ctx) -> None:
    """§10: 17 gpm in a 4" x 3" channel at 1/4 in/ft runs 0.645" deep at 2.11 ft/s; 38" of fall."""
    from typehaus.engineering.srw_chart import _pads, channel_velocity_fps, throw_ft

    assert channel_velocity_fps(17.0, 4.0, 3.0, 0.25) == pytest.approx(2.11, abs=0.005)
    runnel, pads = ctx.plan.by_tag("TR-SG-RUNNEL"), _pads(ctx)
    assert throw_ft(ctx, runnel, pads) == pytest.approx(0.94, abs=0.005)
    silent = runnel.model_copy(update={"design_flow_gpm": None})
    assert throw_ft(ctx, silent, pads) is None


def test_a_free_gutter_near_the_toe_with_no_stated_throw_is_unknown(ctx) -> None:
    import dataclasses

    class _Silent:
        def __init__(self, plan):
            self._plan = plan

        def __getattr__(self, name):
            return getattr(self._plan, name)

        def all_elements(self):
            for el in self._plan.all_elements():
                yield (el.model_copy(update={"design_flow_gpm": None, "fall_in_per_ft": None})
                       if el.tag == "TR-SG-RUNNEL" else el)

    condition = _sheet(dataclasses.replace(ctx, plan=_Silent(ctx.plan)),
                       ctx.plan.by_tag("W-RG-EAST"))["water landed clear of the toe"]
    assert condition.ok is None
    assert "TR-SG-RUNNEL states no design_flow_gpm or fall_in_per_ft" in condition.drawn


def test_water_near_the_toe_needs_the_houses_own_clearance(ctx) -> None:
    wall = ctx.plan.by_tag("W-RG-EAST")
    chart = wall.srw.chart.model_copy(update={"toe_clearance": None})
    unstated = wall.model_copy(update={"srw": wall.srw.model_copy(update={"chart": chart})})
    condition = _sheet(ctx, unstated)["water landed clear of the toe"]
    assert condition.ok is None and "toe_clearance" in condition.drawn


def test_a_wall_with_no_chart_row_is_unknown_not_silent(ctx) -> None:
    from typehaus.checks.structural.srw_chart import _unclaimed

    east = ctx.plan.by_tag("W-RG-EAST")
    bare = east.model_copy(update={"srw": east.srw.model_copy(update={"chart": None})})
    assert _unclaimed(bare).result is Result.UNKNOWN
    tall = east.model_copy(update={"unbalanced_fill": inch(60)})
    finding = _unclaimed(tall)
    assert finding.result is Result.UNKNOWN and "R404.4 is engaged" in finding.message


def test_a_drifted_condition_fails(ctx) -> None:
    wall = ctx.plan.by_tag("W-RG-BLOCK")
    srw = wall.srw
    drifts = {
        "exposed height, cap included": {"unbalanced_fill": inch(40),
                                         "top_elevation": wall.top_elevation + inch(6)},
        "cap on the top course": {"srw": srw.model_copy(update={"cap": None})},
        "wall rock": {"srw": srw.model_copy(update={"drainage_zone": None})},
        "drain pipe and outlet": {"srw": srw.model_copy(update={
            "chart": srw.chart.model_copy(update={"drain": None})})},
        "unit and setback": {"srw": srw.model_copy(update={"batter_deg": 6.0})},
        "buried base course": {"bottom_elevation": wall.bottom_elevation + inch(8)},
        "founding fill": {"srw": srw.model_copy(update={"chart": srw.chart.model_copy(
            update={"founding_compaction_pct": 90.0})})},
    }
    for name, update in drifts.items():
        moved = wall.model_copy(update=update)
        sheet = _sheet(ctx, moved)
        assert sheet[name].ok is False, (name, sheet[name].drawn)
        assert graded_wall(ctx, moved).result is Result.FAIL, name
    wrong = srw.chart.model_copy(update={"drain": SrwDrain(pipe="p", outlet_ref="FB-SG-W1")})
    assert _sheet(ctx, wall.model_copy(update={"srw": srw.model_copy(update={"chart": wrong})})
                  )["drain pipe and outlet"].ok is False    # W1 retains nothing: no column


def test_soil_below_the_rows_floor_fails(ctx) -> None:
    wall = ctx.plan.by_tag("W-RG-BLOCK")
    hard = wall.srw.chart.model_copy(update={"soil_phi_deg": 33.0})
    sheet = _sheet(ctx, wall.model_copy(update={"srw": wall.srw.model_copy(
        update={"chart": hard})}))
    assert sheet["soil friction"].ok is False


def test_tiered_retaining_is_retired() -> None:
    from typehaus.engineering.registry import registered_kinds

    assert "tiered_retaining" not in registered_kinds()
