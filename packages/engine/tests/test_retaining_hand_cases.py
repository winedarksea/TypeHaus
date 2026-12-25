"""The retaining terms Catlin's court does not use, against hand cases.

Oracle: ``houses/catlin/notes/sunken_garden_retaining_screening.md`` §4A.
"""

from __future__ import annotations

import pytest
from _yard_wall import yard_context

from typehaus.engineering import EngineeringResults
from typehaus.engineering.item import Status
from typehaus.engineering.retaining_basis import _Geometry, analyse
from typehaus.engineering.retaining_system_body import Body, Prism
from typehaus.engineering.soil import contact_width_ft, presumptive
from typehaus.model import BarSpec, ReinforcementSpec, ft, inch

#: #5 at 8" top and bottom, so the footing strip is not what the sliding cases turn on.
MAT = {"reinforcement": ReinforcementSpec(bars=tuple(
    BarSpec(role=role, bar=5, spacing=inch(8)) for role in ("bottom-x", "top-x")))}


def _wall(stem_ft: float, footing_ft: float, depth_ft: float, **fields) -> _Geometry:
    each_side = (footing_ft - 8 / 12) / 2
    return _Geometry(**{
        "tag": "W", "stem_thickness_ft": 8 / 12, "stem_height_ft": stem_ft,
        "footing_width_ft": footing_ft, "footing_depth_ft": depth_ft, "toe_ft": each_side,
        "heel_ft": each_side, "retained_height_ft": stem_ft + depth_ft, **fields})


def _record(**fields):
    ctx, _ = yard_context(**fields)
    return EngineeringResults(ctx)["retaining_wall/W-RW"]


def _state(record, name):
    return next(s for s in record.limit_states if s.name == name)


@pytest.mark.parametrize(("geometry", "resistance", "fs"), [
    (_wall(5.0, 10.0, 1.0), 1300.0, 1.605),       # case A: 130 psf x 10'
    (_wall(2.0, 4.0, 8 / 12), 483.3, 3.02),       # case B: half of 966.7 plf
])
def test_silt_slides_on_cohesion_up_to_half_the_dead_load(geometry, resistance, fs) -> None:
    case = analyse(geometry, presumptive("ML"), soil_pcf=110.0)
    assert case.resistance_plf == pytest.approx(resistance, abs=0.1)
    assert case.fs_sliding == pytest.approx(fs, abs=0.005)


def test_only_the_footing_still_in_contact_has_cohesion() -> None:
    assert contact_width_ft(6.0, 1.0) == 6.0
    assert contact_width_ft(6.0, -1.5) == pytest.approx(4.5)
    assert contact_width_ft(6.0, 3.5) == 0.0


@pytest.mark.parametrize(("area_sf", "resistance"), [(500.0, 50_000.0), (300.0, 39_000.0)])
def test_a_whole_body_on_clay_slides_on_the_same_rule(area_sf, resistance) -> None:
    prism = Prism("soil", area_sf, 0.0, 100_000.0 / area_sf / 100.0, 100.0)
    body = Body("deep plane", 0.0, 0.0, (prism,), (), 110.0,
                cohesion_psf=130.0, contact_sf=area_sf)
    assert body.resistance() == pytest.approx(resistance)


def test_a_yard_wall_on_silt_can_pass_sliding() -> None:
    """Case A through the register: FS 0.00 until 2026-12-25, whatever the footing."""
    record = _record(soil_class="ML", width=ft(10), bottom_elevation=ft(-5), footing=MAT)
    assert record.status is Status.OK, record.summary
    assert _state(record, "sliding").capacity == pytest.approx(1.605, abs=0.005)
    assert record.value("cohesion") == 130.0
    sand = _record(soil_class="GM", width=ft(10), bottom_elevation=ft(-5), footing=MAT)
    assert "cohesion" not in {q.name for q in sand.inputs}


def test_only_the_retained_soil_stands_on_the_heel() -> None:
    """§4A.2: a stem 1' taller than its soil adds concrete, not soil."""
    case = analyse(_wall(6.0, 10.0, 1.0, retained_height_ft=6.0), presumptive("ML"),
                   soil_pcf=110.0)
    assert case.terms["heel"] == pytest.approx(2566.7, abs=0.1)
