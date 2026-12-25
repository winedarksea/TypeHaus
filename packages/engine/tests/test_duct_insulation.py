"""``mep.duct_insulation`` on a house built for it: a heated room, an unheated one beside
it, and a ceiling with a deck over it. One run per row of MN 1322 Table R403.2.1.
"""

from __future__ import annotations

import dataclasses
from functools import cache

import pytest
from _box_plan import box_plan, box_shell, box_storey

from typehaus.checks.mep.duct_insulation import _Cells, _steps, duct_insulation
from typehaus.checks.mep.erv_static import _run_drop
from typehaus.checks import run_from_model
from typehaus.checks.registry import CheckContext, Tier
from typehaus.emit.draw.hvacplan import duct_label
from typehaus.findings import Result
from typehaus.model import (
    DuctInsulationRow,
    DuctRun,
    DuctStandard,
    FloorSystem,
    JoistSpec,
    Layer,
    LayerFunction,
    Occupancy,
    Room,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import DuctSystem
from typehaus.resolve import resolve
from typehaus.resolve.duct_standard import liner_words
from typehaus.takeoff.mep import duct_insulation_takeoff

_STANDARD = DuctStandard(
    uid="DS00000001", tag="DS-1", pressure_class_in_wg=1.0, seal_class="A",
    insulations=(
        DuctInsulationRow(spec="R3V", thickness=inch(1), r_value=3.3, vapour_retarder=True,
                          source="test"),
        DuctInsulationRow(spec="R8V", thickness=inch(2), r_value=8.0, vapour_retarder=True,
                          source="test"),
    ))


def _run(tag: str, system: DuctSystem, path, z=8.0, insulation=None) -> DuctRun:
    return DuctRun(uid=f"{tag:X<10}"[:10], tag=tag, system=system,
                   path=tuple(pt(ft(x), ft(y)) for x, y in path), diameter=inch(6),
                   elevations=(ft(z),) * len(path), insulation=insulation)


_SOUTH_WALL = ((5, 7), (5, -0.5))  # from mid-room into the south wall
_RUNS = (
    _run("DU-OA", DuctSystem.OUTDOOR_AIR, _SOUTH_WALL, insulation="R3V"),
    _run("DU-EA-BARE", DuctSystem.EXHAUST, ((8, 7), (8, -0.5))),
    _run("DU-SUP", DuctSystem.SUPPLY, ((10, 3), (15, 3))),
    _run("DU-OA-INDOORS", DuctSystem.OUTDOOR_AIR, ((10, 5), (15, 5)), insulation="R3V"),
    _run("DU-OUT", DuctSystem.SUPPLY, ((10, 7), (10, -4)), insulation="R8V"),
    _run("DU-GAR-OK", DuctSystem.SUPPLY, ((33, 4), (38, 4)), insulation="R8V"),
    _run("DU-GAR-THIN", DuctSystem.SUPPLY, ((33, 6), (38, 6)), insulation="R3V"),
    _run("DU-GAR-BARE", DuctSystem.SUPPLY, ((33, 8), (38, 8))),
    _run("DU-GAR-NOROW", DuctSystem.SUPPLY, ((33, 10), (38, 10)), insulation="R-SIX"),
    _run("DU-ATTIC", DuctSystem.RETURN, ((3, 10), (8, 10)), z=9.5),
)


@cache
def _house():
    room = Room(uid="RM00000001", tag="RM-1", seed=pt(ft(10), ft(7)),
                occupancy=Occupancy.LIVING)
    garage = Room(uid="RM00000002", tag="RM-G", seed=pt(ft(40), ft(7)),
                  occupancy=Occupancy.GARAGE, conditioned=False)
    gnodes, gwalls = box_shell(x=ft(30), key="G", prefix="G")
    plan = box_plan(*gnodes, *gwalls, room, garage, _STANDARD, *_RUNS)
    deck = FloorSystem(uid="FS00000001", tag="FS-U",
                       joists=JoistSpec(direction="y", bearing_refs=("W-1", "W-3")),
                       ceiling_below=(Layer(name="ceil", material_ref="wood",
                                            thickness=inch(0.5),
                                            function=LayerFunction.FINISH),))
    unodes, uwalls = box_shell(key="U", prefix="U")
    plan = plan.model_copy(update={"storeys": (*plan.storeys,
                                               box_storey("upper", elevation=ft(10)))})
    plan = plan.with_elements("upper", (*unodes, *uwalls, deck))
    model, findings = resolve(plan)
    errors = [f.message for f in findings if f.severity.value == "error"]
    assert len(errors) == 1 and "R-SIX" in errors[0], errors  # the run with no row, on purpose
    return plan, model


def _findings(model=None):
    plan, house = _house()
    ctx = CheckContext(plan=plan, model=model or house, preferences=None, profile=None)
    return duct_insulation(ctx)


@pytest.mark.parametrize(("tag", "result", "words"), [
    ("DU-OA", Result.PASS, "R-3.3 + V"),
    ("DU-EA-BARE", Result.FAIL, "has no wrap"),
    ("DU-OA-INDOORS", Result.UNKNOWN, "never reaches the envelope"),
    ("DU-OUT", Result.FAIL, "no weatherproof barrier"),
    ("DU-GAR-OK", Result.PASS, "in unconditioned space (R-8 + V)"),
    ("DU-GAR-THIN", Result.FAIL, "R-3.3 < R-8"),
    ("DU-GAR-BARE", Result.FAIL, "has no wrap"),
    ("DU-GAR-NOROW", Result.UNKNOWN, "no DuctStandard row"),
    ("DU-ATTIC", Result.UNKNOWN, "over a top ceiling"),
])
def test_each_run_against_its_row(tag, result, words) -> None:
    found = [f for f in _findings() if tag in f.element_tags and f.result is not
             Result.NOT_APPLICABLE]
    assert len(found) == 1, [f.message for f in _findings()]
    assert found[0].result is result and words in found[0].message, found[0].message


def test_an_indoor_run_beyond_the_envelope_is_not_applicable() -> None:
    skipped = [f for f in _findings() if f.result is Result.NOT_APPLICABLE]
    assert [f.element_tags for f in skipped] == [("DU-SUP",)]


def test_the_cold_run_is_insulated_only_within_three_feet_of_the_envelope() -> None:
    """Note a: 3 ft developed, measured from the wall the run goes through (~2" steps)."""
    message = next(f.message for f in _findings() if "DU-OA" in f.element_tags
                   and f.result is Result.PASS)
    assert 2.8 <= float(message.split("meets ")[1].split(" ft")[0]) <= 3.0, message


def test_a_house_with_no_duct_is_not_applicable() -> None:
    _plan, model = _house()
    found, = _findings(dataclasses.replace(model, ducts=()))
    assert found.result is Result.NOT_APPLICABLE


def test_a_room_above_a_ceiling_makes_its_cavity_conditioned_and_none_makes_it_an_attic(
) -> None:
    """A run over a room's flat ceiling is never silently conditioned: a Room above says so."""
    plan, model = _house()
    duct = next(d for d in model.ducts if d.tag == "DU-ATTIC")
    assert {c for *_, c in _steps(duct, _Cells(model))} == {"over_ceiling"}
    loft = dataclasses.replace(next(r for r in model.rooms if r.tag == "RM-1"), storey="upper",
                               tag="RM-LOFT")
    lofted = dataclasses.replace(model, rooms=(*model.rooms, loft))
    assert {c for *_, c in _steps(duct, _Cells(lofted))} == {"conditioned"}


@pytest.mark.catlin
def test_catlin_verdicts_match_the_hand_grades(catlin_model_ro) -> None:
    """``houses/catlin/notes/duct_insulation.md``'s hand grades."""
    found = [f for f in run_from_model(catlin_model_ro, [], tier=Tier.CODE,
                                       only="mep.duct_insulation").findings
             if f.check_id == "mep.duct_insulation"]
    by_result: dict[Result, set[str]] = {}
    for f in found:
        by_result.setdefault(f.result, set()).update(f.element_tags)
    assert by_result.get(Result.PASS) == {"DU-ERV-OA", "DU-ERV-EA"}, [f.message for f in found]
    assert Result.FAIL not in by_result and Result.UNKNOWN not in by_result
    assert {"DU-ERV-RISER-SUP", "DU-ERV-RISER-EXH"} <= by_result[Result.NOT_APPLICABLE]
    for f in found:
        if f.result is Result.PASS:  # note a: the 3 ft inside the north wall, ~2" steps
            assert "R-3.3 + V" in f.message
            length = float(f.message.split("meets ")[1].split(" ft")[0])
            assert 2.8 <= length <= 3.0, f.message


def test_a_liner_is_billed_by_the_foot_and_needs_free_area():
    _, model = _house()
    bare = next(d for d in model.ducts if d.tag == "DU-EA-BARE")
    lined = dataclasses.replace(model, ducts=[dataclasses.replace(bare, lining="R3V")])
    row, = duct_insulation_takeoff(lined)
    assert (row["spec"], row["tags"]) == ("R3V", ["DU-EA-BARE"])
    assert row["length_ft"] == pytest.approx(bare.length_m / 0.3048, abs=0.05)
    choked = _run("DU-CHOKED", DuctSystem.RETURN, ((10, 1), (15, 1))).model_copy(
        update={"lining": "R8V", "diameter": inch(4)})  # 2" each side of a 4" duct
    _, findings = resolve(box_plan(_STANDARD, choked))
    assert any("no free area" in f.message for f in findings)


def test_both_sheets_say_a_lined_duct_is_lined():
    plan, model = _house()
    bare = next(d for d in model.ducts if d.tag == "DU-EA-BARE")
    lined = dataclasses.replace(bare, lining="R3V")
    assert liner_words(plan, bare) is None and duct_label(bare) == '6" RD EXHAUST'
    words = liner_words(plan, lined)
    assert words == '1" LINED, 4" RD CLEAR'
    assert duct_label(lined, words) == '6" RD EXHAUST, 1" LINED, 4" RD CLEAR'


def test_the_erv_static_check_does_not_grade_a_lined_run():
    _, model = _house()
    bare = next(d for d in model.ducts if d.tag == "DU-EA-BARE")
    leg = _run_drop(None, dataclasses.replace(bare, lining="R3V"), 0)
    assert leg.drop_in_wg is None and leg.gap == "lined run: friction is not graded"
