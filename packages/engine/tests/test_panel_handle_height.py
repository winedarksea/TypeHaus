"""NEC 240.24(A) / 404.10(A)(2): no panel handle above 6'-7" (body top, conservatively)."""

from __future__ import annotations

import pytest
from _box_plan import box_library, box_plan, resolved
from _nec_box import dtype, wall_device

from typehaus.checks import run_from_model
from typehaus.model import DeviceKind, inch

_CID = "electrical.panel_handle_height"


@pytest.mark.parametrize(("elevation_in", "result"), [(30, "pass"), (60, "fail")])
def test_a_panel_top_over_79_inches_fails(elevation_in, result):
    panel = wall_device("PNL", "W-1", 5, kind=DeviceKind.PANEL, type_ref="T-PNL",
                        elevation=inch(elevation_in))  # 60" + a 39.37" can = 99.4"
    model = resolved(box_plan(panel, library=box_library(
        electrical_device_types=(dtype("T-PNL", height=inch(39.37)),))))
    findings = run_from_model(model, [], only=[_CID]).findings
    assert [f.result.value for f in findings if f.check_id == _CID] == [result]
