"""The ColorGard wedge integral against its hand oracle.

``houses/catlin/notes/s5_snow_retention_review.md`` "Final clamp check" works the drift
triangle over the 45-degree wedge in closed form: 10,061.96 lb vertical, 3,181.87 lbf drag.
"""

from types import SimpleNamespace

import pytest
from test_snow_retention import roof_run

from typehaus.checks.structural import snow_retention
from typehaus.checks.structural.snow_retention import DriftTriangle, SnowWedge, wedge_drag_lbf
from typehaus.findings import Result
from typehaus.preferences import Preferences, StructuralPreferences


def test_catlin_canopy_wedge_drag_matches_the_hand_integral():
    rail_low = 37 + 10.25 / 12
    wedge = SnowWedge(rail_low=rail_low, rail_high=rail_low + 62.375 / 12,
                      run_low=37.21875, run_high=68.55208, upslope_ft=13.0, slope=4 / 12)
    drift = DriftTriangle(balanced_psf=42.0, surcharge_psf=50.3, width_ft=9.8,
                          sign=1.0, origin_ft=37.21875)
    drag, vertical = wedge_drag_lbf(wedge, drift)
    assert vertical == pytest.approx(10061.96, abs=0.01)
    assert drag == pytest.approx(3181.87, abs=0.01)
    assert drag / (4 * 863.0) == pytest.approx(0.922, abs=5e-4)


def test_a_roof_no_drift_reaches_is_graded_on_its_balanced_snow(monkeypatch):
    """The note's "Level wedge": 9.4104 sf at 42 psf is 395.24 lb, 250.65 lbf of drag."""
    monkeypatch.setattr(snow_retention, "_panel_gauge", lambda _ctx, _roof: 24)
    model, connector = roof_run()
    model.plan.project = SimpleNamespace(site=None)
    model.plan.all_elements = lambda: (connector,)

    def graded(**authored):
        ctx = SimpleNamespace(model=model, plan=model.plan, preferences=Preferences(
            structural=StructuralPreferences(**authored)))
        (finding,) = snow_retention.snow_retention_capacity(ctx)
        return finding

    finding = graded(roof_beam_balanced_snow_psf=42.0)
    assert finding.result is Result.PASS
    assert "carries 395 lb (42 psf balanced, no drift)" in finding.message
    assert "drag 251 lbf" in finding.message
    missing = graded()
    assert missing.result is Result.UNKNOWN
    assert "roof_beam_balanced_snow_psf not authored" in missing.message
    # A drift over the roof still wants its surcharge and width.
    monkeypatch.setattr(snow_retention, "drifts_on", lambda _model, _tag: (object(),))
    assert graded(roof_beam_balanced_snow_psf=42.0).result is Result.UNKNOWN
