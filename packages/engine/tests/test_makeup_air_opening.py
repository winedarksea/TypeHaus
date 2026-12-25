"""A makeup-air opening drawn on a small house: the bungalow with a ducted hood.

Oracle, by hand from Minn. R. 1346.0501 Tables 501.4.1 and 501.4.2 (column A): 1,125 sf x 0.15
= 169 cfm in, 135 + 0.8 x 260 = 343 cfm out, so 174 cfm wants a 7 in. passive opening.
"""

from __future__ import annotations

import pytest
from _helpers import BUNGALOW, check_context

from typehaus import Appliance
from typehaus.checks.code.residential.makeup_air import makeup_air
from typehaus.checks.integrity.catalog_tags import register_duct_ref
from typehaus.checks.mep.erv_terminals import erv_outdoor_terminals
from typehaus.findings import Result
from typehaus.library.hvac_gas import BROAN_BUEZ330SS
from typehaus.model.enums import DuctSystem, Service
from typehaus.model.mep import DuctRun, Register
from typehaus.model.types import RegisterType
from typehaus.quantities import inch, pt
from typehaus.source import load_plan


def _add(plan, *elements):
    return plan.with_elements("main", [*plan.storey_elements("main"), *elements])


@pytest.fixture(scope="module")
def bungalow():
    plan = load_plan(BUNGALOW).plan
    hood = Appliance(uid="MUATESTHD1", tag="AP-HOOD", type_ref=BROAN_BUEZ330SS.tag,
                     room="RM-Living", position=pt(inch(214), inch(318)))
    return _add(plan, hood)


def _with_opening(plan, dia=7.0, kind="passive", *, room="RM-Living", hood_cfm=260, reach=60,
                  height=60, system=DuctSystem.OUTDOOR_AIR, start=346, **register):
    opening = RegisterType(tag="REG-T-MUA", name="Makeup-air opening",
                           footprint=(inch(10), inch(10)), height=inch(2),
                           kind=DuctSystem.OUTDOOR_AIR, makeup_air=kind,
                           needs=frozenset({Service.OUTDOOR_AIR}), plan_symbol="register")
    library = plan.library.model_copy(update={
        "register_types": (opening,),
        "appliance_types": (*plan.library.appliance_types,
                            BROAN_BUEZ330SS.model_copy(update={"exhaust_cfm": hood_cfm}))})
    return _add(
        plan.model_copy(update={"library": library}),
        DuctRun(uid="MUATESTDU1", tag="DU-MUA", system=system, diameter=inch(dia),
                path=(pt(inch(40), inch(start)), pt(inch(40), inch(336 - reach))),
                start_elevation=inch(height), end_elevation=inch(height), material="galv"),
        Register(uid="MUATESTRG1", tag="REG-MUA", kind=DuctSystem.OUTDOOR_AIR, type_ref="REG-T-MUA",
                 room=room, position=pt(inch(40), inch(336 - reach)),
                 **{"duct_ref": "DU-MUA", **register}))


def _verdict(plan):
    (finding,) = makeup_air(check_context(plan))
    return finding.result, finding.message


def test_an_opening_of_the_tables_size_answers(bungalow) -> None:
    result, message = _verdict(_with_opening(bungalow))
    assert result is Result.PASS and "REG-MUA is one" in message, message
    result, message = _verdict(_with_opening(bungalow, dia=6))
    assert result is Result.FAIL and 'is 6" and needs 7"' in message, message


def test_what_the_table_assumes_is_graded(bungalow) -> None:
    # Footnote E: 100 - 40 for the hood = 60 ft of straight duct. 501.4.2.3 names the rooms from
    # 175 cfm: a 280 cfm hood wants 190.
    result, message = _verdict(_with_opening(bungalow, reach=800))
    assert result is Result.FAIL and "allows 60'" in message, message
    result, message = _verdict(_with_opening(bungalow, room="RM-Bedroom-1", hood_cfm=280))
    assert result is Result.UNKNOWN and "opens into RM-Bedroom-1" in message, message


def test_a_dampered_and_a_powered_opening_name_their_exhaust(bungalow) -> None:
    # A 450 cfm hood: 135 + 360 - 169 = 326 cfm, past the 317 of an 8 in. passive opening.
    big = {"dia": 9, "hood_cfm": 450}
    assert _verdict(_with_opening(bungalow, **big))[0] is Result.FAIL
    assert "not interlocked" in _verdict(_with_opening(bungalow, kind="damper", **big))[1]
    assert _verdict(_with_opening(bungalow, kind="damper", makeup_for="AP-HOOD", **big))[
        0] is Result.PASS
    # Matched, a powered opening drops the hood: 135 - 169 is below nothing. Short of it, no.
    for cfm, result in ((450, Result.PASS), (300, Result.FAIL)):
        assert _verdict(_with_opening(bungalow, kind="powered", makeup_for="AP-HOOD",
                                      design_cfm=cfm, **big))[0] is result


def test_only_an_outdoor_air_run_from_outdoors_counts(bungalow) -> None:
    powered = {"kind": "powered", "makeup_for": "AP-HOOD", "design_cfm": 260}
    for fields in ({}, powered):
        for wrong, words in (({"system": DuctSystem.SUPPLY}, "not an outdoor-air one"),
                             ({"start": 330}, "starts inside the house"),
                             ({"duct_ref": None}, "ends no DuctRun")):
            result, message = _verdict(_with_opening(bungalow, **fields, **wrong))
            assert result is Result.FAIL and words in message, message
    assert _verdict(_with_opening(bungalow, **powered))[0] is Result.PASS


def test_its_hood_is_graded_as_an_intake_and_not_as_an_ervs(bungalow) -> None:
    low = erv_outdoor_terminals(check_context(_with_opening(bungalow, height=6)))
    assert any("DU-MUA" in f.message and "stops the makeup air" in f.message for f in low), [
        f.message for f in low]


def test_a_misspelled_exhaust_is_an_error(bungalow) -> None:
    findings = register_duct_ref(check_context(_with_opening(bungalow, makeup_for="AP-HOOOD")))
    assert any(f.result is Result.FAIL and "AP-HOOOD" in f.message for f in findings)
