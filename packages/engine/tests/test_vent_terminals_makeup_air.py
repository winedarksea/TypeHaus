"""``mep.vent_termination_clearance`` and ``code.MN_1346_0501_makeup_air`` (decisions #165-166).

Stand-in plans over the real library rows: a terminal and an opening box placed by hand, so
each rule is read against one measured distance. Oracle: the IFGC 503.8 items, Table 503.8 and
MN Table 501.4.1 as summarised in ``docs/code-notes/mn-energy-mech-cape-paraphrase.md``.
"""

from __future__ import annotations

from types import SimpleNamespace as NS

import pytest
from shapely.geometry import box

from typehaus.checks.code.residential import makeup_air as mua
from typehaus.checks.mep import vent_terminals as vt
from typehaus.findings import Result
from typehaus.library.hvac_gas import (
    BROAN_BUEZ330SS,
    GOODMAN_GM9S96_40,
    PANASONIC_FV_0511VQ1,
    RHEEM_XG40T06PV40UO,
)
from typehaus.model.enums import EquipmentKind
from typehaus.quantities import ft

_IN = 0.0254


def _equipment(tag, kind, type_ref=None, **extra):
    return NS(element_kind="Equipment", tag=tag, uid=tag, kind=kind, type_ref=type_ref,
              vent_of_ref=extra.get("vent_of_ref"), vent_role=extra.get("vent_role"))


def _vent_ctx(monkeypatch, appliance_type, kind, at_in, opening_in, intake=None,
              makeup=None):
    """A heater and one exhaust terminal; ``at_in`` = (x, bottom z) of the terminal and
    ``opening_in`` = (x0, x1, z0, z1) of one operable window in the y=0 wall, inches."""
    heater = _equipment("EQ-HEATER", kind, appliance_type.tag)
    term = _equipment("EQ-VT", EquipmentKind.VENT_TERMINAL, vent_of_ref="EQ-HEATER",
                      vent_role="exhaust")
    x, z0 = at_in
    canvas = [NS(uid="EQ-VT", position=(x * _IN, 0.0), z_m=z0 * _IN, body_z0_m=z0 * _IN,
                 body_z1_m=z0 * _IN)]
    a, b, lo, hi = opening_in
    monkeypatch.setattr(vt, "operable_openings", lambda ctx: (
        [("WIN-1", box(a * _IN, -0.1, b * _IN, 0.1), lo * _IN, hi * _IN)], []))
    ducts = [] if intake is None else [NS(
        tag="DU-OA", system="outdoor_air", path=((intake[0] * _IN, 0.0),),
        z_m=(intake[1] * _IN,))]
    grille = NS(element_kind="Register", tag="REG-OA", type_ref="REG-T-OA", duct_ref="DU-OA")
    plan = NS(all_elements=lambda: [heater, term, grille],
              library=NS(equipment_types=(appliance_type,),
                         register_types=(NS(tag="REG-T-OA", makeup_air=makeup),)),
              project=NS(site=NS(grade=ft(0))))
    model = NS(canvas_objects=canvas, ducts=ducts, rooms=())
    return NS(plan=plan, model=model,
              preferences=NS(mep=NS(vent_terminal_above_grade_in=24.0)))


def _by_result(findings):
    return {f.result for f in findings}, " | ".join(f.message for f in findings)


@pytest.mark.parametrize(("at", "result", "words"), [
    ((60, 18), Result.FAIL, "item 2"),       # 2' beside a window it is level with
    ((90, 18), Result.PASS, "clears"),       # 5' beside it
    ((60, 86), Result.PASS, "clears"),       # 1'-2" over its 72" head
])
def test_power_vent_item_2(monkeypatch, at, result, words) -> None:
    ctx = _vent_ctx(monkeypatch, RHEEM_XG40T06PV40UO, EquipmentKind.WATER_HEATER, at,
                    (0, 36, 24, 72))
    results, text = _by_result(vt.vent_termination_clearance(ctx))
    assert result in results and words in text, text
    # 18" clears code's 12" but not the house's 24" snow line: an advisory, never ERROR.
    assert "snow line" in text or at[1] >= 24


def test_direct_vent_takes_the_makers_12_inches_over_table_9(monkeypatch) -> None:
    ctx = _vent_ctx(monkeypatch, GOODMAN_GM9S96_40, EquipmentKind.FURNACE, (46, 30),
                    (0, 36, 0, 72))
    results, text = _by_result(vt.vent_termination_clearance(ctx))
    assert Result.FAIL in results and '10" from WIN-1' in text and '12"' in text, text


def test_forced_air_inlet_within_10_ft_wants_3_ft_rise(monkeypatch) -> None:
    ctx = _vent_ctx(monkeypatch, GOODMAN_GM9S96_40, EquipmentKind.FURNACE, (200, 30),
                    (0, 36, 0, 72), intake=(260, 20))
    results, text = _by_result(vt.vent_termination_clearance(ctx))
    assert Result.FAIL in results and "forced-air inlet DU-OA" in text, text


def test_an_unpowered_makeup_opening_is_a_gravity_inlet_not_a_forced_one(monkeypatch) -> None:
    # 2' beside it: item 2's 4' for a gravity inlet, not item 1's rise over a forced one.
    ctx = _vent_ctx(monkeypatch, RHEEM_XG40T06PV40UO, EquipmentKind.WATER_HEATER, (200, 30),
                    (0, 36, 0, 72), intake=(224, 30), makeup="passive")
    results, text = _by_result(vt.vent_termination_clearance(ctx))
    assert Result.FAIL in results and "DU-OA" in text and "forced-air" not in text, text


def _mua_ctx(monkeypatch, cfa_sf, hood_cfm=None, bath_cfm=80.0, atmospheric=False):
    monkeypatch.setattr("typehaus.resolve.conditioned_area.conditioned_floor_area",
                        lambda model: NS(area_m2=cfa_sf / 10.76391041671))
    hood = BROAN_BUEZ330SS if hood_cfm is None else BROAN_BUEZ330SS.model_copy(
        update={"exhaust_cfm": hood_cfm})
    burner = RHEEM_XG40T06PV40UO.model_copy(
        update={"venting": "natural_draft" if atmospheric else "power_vent"})
    elements = [NS(element_kind="Appliance", tag="AP-HOOD", type_ref=hood.tag),
                NS(element_kind="Register", tag="REG-BATH", type_ref=PANASONIC_FV_0511VQ1.tag,
                   design_cfm=bath_cfm),
                NS(element_kind="Equipment", tag="EQ-WH", type_ref=burner.tag)]
    library = NS(appliance_types=(hood,), register_types=(PANASONIC_FV_0511VQ1,),
                 equipment_types=(burner,))
    return NS(plan=NS(all_elements=lambda: elements, library=library, storeys=()),
              model=NS(rooms=()))


def test_makeup_air_column_a_none_at_2490_sf(monkeypatch) -> None:
    # 135 + 0.8 x 260 = 343 cfm against 0.15 x 2,490 = 373.5: none (decision #166).
    (finding,) = mua.makeup_air(_mua_ctx(monkeypatch, 2490))
    assert finding.result is Result.PASS and "none required" in finding.message
    assert "AP-HOOD" in finding.element_tags


def test_makeup_air_300_cfm_hood_flips_at_2490_sf(monkeypatch) -> None:
    # 135 + 240 = 375 against 373.5: +1 cfm, a 3" passive opening (decision #166).
    (finding,) = mua.makeup_air(_mua_ctx(monkeypatch, 2490, hood_cfm=300))
    assert finding.result is Result.FAIL and '3" passive' in finding.message, finding.message


def test_makeup_air_column_c_counts_two_exhausts(monkeypatch) -> None:
    # 135 + 0.8 x 260 + 0.8 x 80 = 407 against 0.06 x 2,490 = 149.4.
    (finding,) = mua.makeup_air(_mua_ctx(monkeypatch, 2490, atmospheric=True))
    assert finding.result is Result.FAIL and "column C" in finding.message
    assert "+258 cfm" in finding.message, finding.message
