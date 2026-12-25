"""The starter's rims (2" foam, then an R-13 batt) and its eave vent baffles."""

from __future__ import annotations

import pytest

from typehaus.checks.run import build_context
from typehaus.emit.draw.detail_derive import derive_detail_slices
from typehaus.emit.draw.details import build_detail
from typehaus.emit.draw.place import drawn_place
from typehaus.emit.draw.schedules.certificate_rim import rim_edges
from typehaus.quantities import inch
from typehaus.resolve.roof_vent_paths import baffle_gap_m
from typehaus.source.loader import load_plan
from typehaus.takeoff.roofing import roofing_rows


@pytest.fixture(scope="module")
def model(starter_dir):
    return build_context(load_plan(starter_dir).plan, starter_dir)[0].model


def _scene(model, key):
    return build_detail(model, next(d for d in derive_detail_slices(model) if d.key == key))[0]


def test_both_rims_are_credited_and_the_batt_is_drawn_inboard_of_the_foam(model):
    envelope = drawn_place(model).climate
    assert {(e.storey, e.r, e.enough(envelope)) for e in rim_edges(model)} == {
        ("main", "R-25+3", True), ("upper", "R-25+3", True)}
    nodes = _scene(model, "storey_stack:rim:HOUSE_WALL_2X6_ISS_VINYL_S").nodes  # outside is low

    def span(tag):
        (ring,) = [n.points for n in nodes
                   if getattr(n, "tag", None) == f"detail-component:{tag}" and hasattr(n, "points")]
        return min(u for u, _z in ring), max(u for u, _z in ring)

    foam, batt = span("rim-cavity-foam"), span("rim-cavity-batt")
    assert foam[1] - foam[0] == pytest.approx(2.0) and batt[1] - batt[0] == pytest.approx(3.5)
    assert batt[0] == pytest.approx(foam[1])


def test_the_chosen_baffle_is_billed_a_bay_and_named_on_the_eave(model):
    """36 ft of trusses at 24" is 18 bays an eave; the unfilled garage attic takes none."""
    rows = [r for r in roofing_rows(model) if r["item"] == "vent_baffle"]
    assert [(r["roof"], r["quantity"], r["unit"]) for r in rows] == [("RF-MAIN", 36, "EA")]
    assert baffle_gap_m(model.plan) == pytest.approx(inch(1.5).meters)
    nodes = _scene(model, "wall_roof:HOUSE_ROOF_TRUSS_VENTED|HOUSE_WALL_2X6_ISS_VINYL").nodes
    said = " ".join(" ".join(getattr(n, "text", None) or getattr(n, "content", None) or ""
                             for n in nodes).split())
    assert "AccuVent" in said and "one in each truss bay" in said and "not chosen" not in said
