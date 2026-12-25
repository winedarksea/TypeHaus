"""An I-joist roof's end line: the gable wall's raked plate, or a joist where there is none."""

from __future__ import annotations

import pytest
from _box_plan import resolved
from _girt_shell_house import INT, girt_shell_plan
from _helpers import failed_findings

from typehaus.checks.structural.girt_block_backing import girt_block_backing
from typehaus.checks.structural.interference import member_interference
from typehaus.hardware.catalog import ROLE_GABLE_PLATE_TIE
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.joints.gable import gable_end_ties
from typehaus.model import ft, inch
from typehaus.quantities import M_PER_IN
from typehaus.resolve.roof_geometry import roof_height_at

_EAST_M = ft(20).meters


def _roof_of(plan, **changes):
    """The shell under an 11 7/8" I-joist roof with no overhang."""
    layer = INT.layers[0]
    joists = INT.model_copy(update={"tag": "RAFTERS", "layers": (layer.model_copy(update={
        "thickness": inch(11.875),
        "framing": layer.framing.model_copy(update={"member": "11.875 TJI 230"})}),)})
    library = plan.library.model_copy(update={
        "assemblies": (*plan.library.assemblies, joists)})
    plan = plan.model_copy(update={"library": library})
    changes = {"assembly": "RAFTERS", "overhang": ft(0), **changes}
    return plan.with_elements("upper", tuple(
        e.model_copy(update=changes) if e.tag == "RF" else e for e in plan.elements["upper"]))


@pytest.fixture(scope="module")
def flush():
    return resolved(_roof_of(girt_shell_plan()))


def _stations(model):
    roof = model.roofs[0]
    return roof, sorted({m.p0[0] / M_PER_IN for m in roof.members if m.category == "rafter"})


def test_a_gable_with_plates_to_the_deck_takes_the_end_joists_place(flush) -> None:
    roof, stations = _stations(flush)
    walls = [w for w in flush.walls if w.tag.startswith(("W-U-2", "W-U-4"))]
    faces = [p[0] / M_PER_IN for w in walls for layer in w.layers
             if layer.function == "structure" for p in layer.polygon]
    inner = (max(x for x in faces if x < 120), min(x for x in faces if x > 120))
    spacing = stations[1] - stations[0]
    # No joist in either wall, and each end bay is no wider than the rest.
    assert inner[0] < stations[0] - 1.15 and stations[0] - inner[0] <= spacing
    assert inner[1] > stations[-1] + 1.15 and inner[1] - stations[-1] <= spacing

    for x in (0.0, _EAST_M):  # raked plate on the deck plane, eave face to eave face
        plates = sorted((sorted((m.p0[1], m.p1[1])), m) for w in walls for m in w.members
                        if abs(w.axis[0][0] - x) < 1e-6 and m.child_key == "plate-raked-0")
        joist = next(m for m in roof.members if m.category == "rafter")
        assert plates[0][0][0] <= joist.p0[1] + 1e-6
        assert plates[0][0][1] == pytest.approx(plates[1][0][0])
        for _run, plate in plates:
            assert plate.z1_m == pytest.approx(roof_height_at(roof, plate.p0), abs=1e-3)
            assert plate.z1_end_m == pytest.approx(roof_height_at(roof, plate.p1), abs=1e-3)
    assert not [f for f in failed_findings(member_interference(_ctx(flush)))
                if "RF" in f.element_tags]
    assert not failed_findings(girt_block_backing(_ctx(flush)))


def test_its_ties_reach_the_raked_plate_from_a_stud(flush) -> None:
    ends = gable_end_ties(flush, DEFAULT_HARDWARE_TAKEOFF_CONFIG.gable_end_ties)
    assert {end.wall_tag for end in ends} == {"W-U-2a", "W-U-2b", "W-U-4a", "W-U-4b"}
    for end in ends:
        assert end.role == ROLE_GABLE_PLATE_TIE and len(end.stations_m) >= 2
        wall = flush.wall(end.wall_tag)
        studs = [((m.p0[1] - wall.axis[0][1]) * (1 if wall.axis[1][1] > wall.axis[0][1] else -1))
                 for m in wall.members if m.p0 == m.p1 and m.category in ("stud", "corner", "king")]
        for station in end.stations_m:
            assert min(abs(abs(station - s) - inch(0.75).meters) for s in studs) < 1e-6


@pytest.mark.parametrize("change", ["rake overhang", "no gable wall"])
def test_without_such_a_gable_the_end_joist_stays(change) -> None:
    plan = girt_shell_plan()
    if change == "rake overhang":
        plan = _roof_of(plan, edge_overhangs=(("east", ft(1)), ("west", ft(1))))
    else:  # gable walls that stop level at the plate
        plan = _roof_of(plan)
        plan = plan.with_elements("upper", tuple(
            e.model_copy(update={"top": ft(8)}) if e.tag.startswith(("W-U-2", "W-U-4")) else e
            for e in plan.elements["upper"]))
    _roof, stations = _stations(resolved(plan))
    half = inch(2.3125 / 2).inches
    assert stations[0] == pytest.approx(half, abs=0.01)
    assert stations[-1] == pytest.approx(240 - half, abs=0.01)


def _ctx(model):
    from types import SimpleNamespace

    prefs = SimpleNamespace(framing=SimpleNamespace(interference_tolerance_in=0.25))
    return SimpleNamespace(model=model, plan=model.plan, preferences=prefs)
