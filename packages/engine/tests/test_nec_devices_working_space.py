"""Lane E of the 2026 NEC residue: device listing facts (230.67(E), 215.18(E), 406.9, 406.11(D),
408.6) and 110.26(D)/(E)(2). Paraphrase: docs/code-notes/nec-2026-paraphrase-404-408.md, -110-240-625.md."""

from __future__ import annotations

import pytest
from _box_plan import box_library, box_plan, resolved
from _nec_box import dtype, room, two_room_plan, wall_device

from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier
from typehaus.model import (
    Circuit,
    DeviceKind,
    ElectricalDevice,
    Fixture,
    FixtureType,
    LuminaireForm,
    LuminaireType,
    Mount,
    MountKind,
    deg,
    ft,
    inch,
    pt,
)


def _by_tag(model, check_id, tier=Tier.CODE):
    report = run_from_model(model, [], tier=tier, only=check_id)
    return {f.element_tags[0] if f.element_tags else "": f.result.value
            for f in report.findings if f.check_id == check_id}


@pytest.fixture(scope="module")
def serviced_box():
    """A panel with two SPD circuits and a service SPD beside it, a light, and a meter outdoors."""
    types = (dtype("T-PNL", height=inch(39.37)), dtype("T-MTR", height=inch(20), service_amps=200), dtype("T-L"),
             dtype("T-SPD", spd_class="2", spd_nominal_discharge_ka=10),
             dtype("T-SPD-UNPUBLISHED", spd_class="2"),
             dtype("T-RC", weather_resistant=True, in_use_cover=True))
    circuits = tuple(Circuit(uid=f"CKT000000{i}", tag=tag, panel_ref="PNL", breaker_amps=20,
                             poles=2, spd=True, spd_type_ref=spd)
                     for i, (tag, spd) in enumerate((("CKT-SPD", "T-SPD"),
                                                     ("CKT-SPD-2", "T-SPD-UNPUBLISHED"))))
    light = ElectricalDevice(uid="LT00000001", tag="LT", kind=DeviceKind.LIGHT,
                             position=pt(ft(10), ft(7)), type_ref="T-L")
    return resolved(box_plan(
        room("RM-1", 10, 7), light,
        wall_device("PNL", "W-1", 5, kind=DeviceKind.PANEL, type_ref="T-PNL", elevation=inch(30)),
        wall_device("SPD-SVC", "W-1", 11, kind=DeviceKind.SPD, type_ref="T-SPD-UNPUBLISHED",
                    elevation=inch(48)),
        wall_device("MTR", "W-1", 12, face="right", kind=DeviceKind.METER, type_ref="T-MTR",
                    elevation=inch(48)),
        wall_device("RC-OUT", "W-3", 5, face="right", type_ref="T-RC"),
        library=box_library(electrical_device_types=types, circuits=circuits)))


def test_device_facts(serviced_box):
    assert _by_tag(serviced_box, "electrical.spd_nominal_discharge") == {
        "CKT-SPD": "pass", "CKT-SPD-2": "unknown", "SPD-SVC": "unknown"}
    assert _by_tag(serviced_box, "electrical.outdoor_receptacle_wr") == {"RC-OUT": "pass"}
    assert _by_tag(serviced_box, "electrical.controlled_receptacle", Tier.ADVISORY) == {
        "": "not_applicable"}
    assert _by_tag(serviced_box, "electrical.panel_sccr") == {"PNL": "unknown"}


def test_working_space_lighting_and_outdoor_zone(serviced_box):
    assert _by_tag(serviced_box, "electrical.working_space_lighting") == {"PNL": "pass"}
    assert _by_tag(serviced_box, "electrical.outdoor_working_space") == {"MTR": "pass"}


@pytest.mark.catlin
def test_catlins_devices_and_working_spaces_hold_no_fail(catlin_model_ro):
    for check_id in ("spd_nominal_discharge", "outdoor_receptacle_wr", "panel_sccr",
                     "working_space_lighting", "outdoor_working_space"):
        found = _by_tag(catlin_model_ro, f"electrical.{check_id}")
        assert found and "fail" not in found.values(), (check_id, found)


@pytest.mark.parametrize(("x_ft", "result"), [(11.5, "pass"), (8.0, "fail")])
def test_a_hung_luminaire_in_the_tubs_room_fails_honestly(x_ft, result):
    """Behind the wall it is out of the zone; 3'-6" west, in the tub's room, a FAIL, never a
    held UNKNOWN."""
    tub_type = FixtureType(tag="FX-TUB", name="Tub", footprint=(inch(60), inch(30)),
                           height=inch(20), plan_symbol="tub")
    pendant = LuminaireType(tag="T-PEND", name="Pendant", footprint=(ft(2), inch(2)),
                            height=inch(6), form=LuminaireForm.PENDANT,
                            mount=Mount(kind=MountKind.CEILING))
    model = resolved(two_room_plan(
        room("RM-W", 5, 7), room("RM-E", 15, 7),
        Fixture(uid="FX00000001", tag="TUB", type_ref="FX-TUB", position=pt(ft(7.3), ft(7)),
                rotation=deg(90)),
        ElectricalDevice(uid="LT00000002", tag="PEND", kind=DeviceKind.LIGHT,
                         position=pt(ft(x_ft), ft(7)), type_ref="T-PEND",
                         mount=Mount(kind=MountKind.CEILING)),
        fixture_types=(tub_type,), electrical_device_types=(pendant,)))
    assert _by_tag(model, "electrical.bath_luminaire_zone", Tier.ADVISORY) == {"PEND": result}
