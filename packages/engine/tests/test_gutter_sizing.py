"""The house gutter, against ``houses/catlin/notes/box_gutter_sizing.md``.

The note is the oracle: every number here is one it prints. The first layer checks the PGI
formulas on their own; the second reads the house's gutter, roof and leader from the model.
"""

from __future__ import annotations

import pytest
from _helpers import catlin_params

from typehaus.library.trim.kstyle import (
    KSTYLE_6_BOTTOM_IN,
    KSTYLE_6_FRONT_IN,
    kstyle_6_section,
)
from typehaus.quantities import M_PER_IN
from typehaus.resolve.gutter_sizing import leader_served_area_sf, pgi_required_width_in
from typehaus.resolve.metal_skin_profiles import SHEET_24_GA_M
from typehaus.resolve.roof_catchment import roof_catchments
from typehaus.resolve.roof_image_ii_eave import eave_stack

_SF_PER_M2 = 1 / 0.3048**2
RUN_FT = 37.125  # note §2: one leader's gutter run, the full eave
PLAN_SF = 690.68  # note §2: one half of RF-HOUSE, horizontal projection
SLOPED_SF = 772.2  # note §2: plan x sqrt(1 + (6/12)^2)
DESIGN_IN_HR = 7.536  # note §1: St Paul 10-yr 5-min, 0.628 in x 12
RATIO = KSTYLE_6_FRONT_IN / KSTYLE_6_BOTTOM_IN  # note §3: the rectangle inside the K
LEADER_3X4_SQ_IN = 12.0


def test_pgi_worked_example_reads_between_5_and_6_in() -> None:
    """PGI-16's own example: L 40, M 0.75, IA 7200 reads 5.31 in."""
    assert pgi_required_width_in(6.0, 1200.0, 40.0, 0.75) == pytest.approx(5.31, abs=0.01)


@pytest.mark.parametrize(
    ("intensity", "area", "expected"),
    [
        (DESIGN_IN_HR, SLOPED_SF, 3.80),  # 10-yr 5-min, sloped: the design case
        (DESIGN_IN_HR, PLAN_SF, 3.66),
        (3.55, SLOPED_SF, 2.91),  # 100-yr 1-hr
        (9.18, SLOPED_SF, 4.08),  # 25-yr 5-min: over 3.875
        (11.88, PLAN_SF, 4.30),  # 100-yr 5-min: over
    ],
)
def test_6in_k_style_demand_matches_the_note(intensity, area, expected) -> None:
    got = pgi_required_width_in(intensity, area, RUN_FT, RATIO)
    assert got == pytest.approx(expected, abs=0.01)


def test_3x4_leader_capacity_matches_the_note() -> None:
    assert leader_served_area_sf(LEADER_3X4_SQ_IN, DESIGN_IN_HR) == pytest.approx(1911.0, abs=1.0)


def test_design_intensity_is_the_noaa_10_year_5_minute_depth() -> None:
    roof_trim = catlin_params("roof_trim")
    assert pytest.approx(DESIGN_IN_HR, abs=1e-9) == roof_trim._DESIGN_INTENSITY_IN_HR


def test_house_gutters_clear_the_design_area_below_the_roof_line(catlin_model_ro) -> None:
    catchment = roof_catchments(catlin_model_ro)
    roof = next(r for r in catlin_model_ro.roofs if r.tag == "RF-HOUSE")
    stack = eave_stack(catlin_model_ro, roof)
    lip_u, lip_v = kstyle_6_section()[-2]  # (out, up) from the back top
    for side in ("W", "E"):
        sf = catchment.by_leader[f"TR-RF-LEADER-{side}"] * _SF_PER_M2
        assert sf == pytest.approx(PLAN_SF, abs=0.2)
        assert pgi_required_width_in(DESIGN_IN_HR, SLOPED_SF, RUN_FT, RATIO) < KSTYLE_6_BOTTOM_IN
        gutter = catlin_model_ro.plan.by_tag(f"TR-RF-GUTTER-{side}")
        assert gutter.product == "KSTYLE_6"
        points = [p.xy_m for p in gutter.path]
        assert abs(points[-1][1] - points[0][1]) / 0.3048 == pytest.approx(RUN_FT, abs=0.01)
        # Note §5: 1/2 in under the field pan's plane carried out to the lip.
        u = (stack.gutter_origin()[0] / M_PER_IN + lip_u) * M_PER_IN
        line = stack.z_at(stack.membrane_top_w + SHEET_24_GA_M, u)
        lip = gutter.top_elevation.meters - roof.eave_z_m + lip_v * M_PER_IN
        assert (line - lip) / M_PER_IN == pytest.approx(0.5, abs=1e-6)
        leader = catlin_model_ro.plan.by_tag(f"TR-RF-LEADER-{side}")
        assert leader.flow_area_sq_in() == pytest.approx(LEADER_3X4_SQ_IN)
        # PGI-15: a downspout no wider than the gutter's bottom.
        assert leader.section[0].inches <= KSTYLE_6_BOTTOM_IN


def test_stock_k_style_bills_by_the_foot_under_drainage(catlin_model_ro) -> None:
    from typehaus.takeoff.drainage import drainage_takeoff

    rows = {row["category"]: row for row in drainage_takeoff(catlin_model_ro)
            if row["product"] == "metal-dark-kstyle-6"}
    assert rows["gutter"]["length_ft"] == pytest.approx(2 * RUN_FT, abs=0.1)
    assert rows["downspout"]["count"] == 2
