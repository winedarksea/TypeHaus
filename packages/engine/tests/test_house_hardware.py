"""A hanger and a trim profile a house defines for itself (``Library.hardware``,
``Library.trim_profiles``): used where the plan names them, and nowhere else."""

from __future__ import annotations

import ast
from dataclasses import replace
from pathlib import Path

import pytest
from _helpers import check_context
from _ledger_fixture import plan as deck_plan
from test_cladding_kit_by_material import _plan as clad_plan

import typehaus
from typehaus.authoring import (
    AllowableLoads,
    HangerDimensions,
    StructuralHardware,
    TrimProfile,
)
from typehaus.checks.structural.hanger_seat_fit import hanger_seat_fit
from typehaus.findings import Result
from typehaus.hardware.catalog import ROLE_FACE_MOUNT_JOIST_HANGER, hardware_by_model
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG
from typehaus.joints.authored import authored_hanger_item
from typehaus.joints.derive import derived_joints
from typehaus.library.trim.catalog import PROFILES
from typehaus.model import ft, inch
from typehaus.model.cladding_trim import TrimCondition
from typehaus.model.plan import Library
from typehaus.resolve import resolve
from typehaus.takeoff.cladding_trim import cladding_trim_takeoff
from typehaus.takeoff.hardware import hardware_takeoff

HANGER = StructuralHardware(
    tag="house-forged-hanger", name="Forged 2x12 hanger", role=ROLE_FACE_MOUNT_JOIST_HANGER,
    manufacturer="Smith & Daughter", model="FORGED-212", source="the smith's own drawing",
    exposure="treated", hanger=HangerDimensions(1.5625, 8.0, 2.0, 14, 1.0))
RATED = replace(HANGER, allowable=AllowableLoads(download_lb=1500.0, citation="the smith's test"))


def _deck(*hardware, picked=True):
    plan = deck_plan()
    return plan.model_copy(update={"library": plan.library.model_copy(update={
        "hardware": hardware,
        "hardware_roles": {HANGER.role: (HANGER.tag,)} if picked else {}})})


def _hung(model):
    return {j.part for j in derived_joints(model, CONFIG) if j.role == HANGER.role}


def test_a_picked_house_hanger_is_hung_billed_and_unknown_until_it_is_rated() -> None:
    ctx = check_context(_deck(HANGER))
    assert _hung(ctx.model) == {"FORGED-212"}
    rows = [r for r in hardware_takeoff(ctx.model, CONFIG) if r["part_number"] == "FORGED-212"]
    assert sum(r["count"] for r in rows) == 22
    drawn = [s for s in ctx.model.solids if s.product == "FORGED-212"]
    assert drawn and all(s.body_mesh is not None for s in drawn)
    seat, load = hanger_seat_fit(ctx)
    assert seat.result is Result.PASS, seat.message
    assert load.result is Result.UNKNOWN and "FORGED-212" in load.message

    assert [f.result for f in hanger_seat_fit(check_context(_deck(RATED)))] == [Result.PASS]


def test_a_house_part_with_no_envelope_keeps_its_own_model_and_load() -> None:
    """Only a shared family is sized: "JH28" on a 2x8 is not "JH2828"."""
    own = replace(RATED, model="JH28", hanger=None)
    assert _hung(check_context(_deck(own)).model) == {"JH28"}


def test_the_seat_a_house_hanger_states_is_graded() -> None:
    wide = replace(RATED, hanger=replace(RATED.hanger, clear_width_in=3.125))
    assert {f.result for f in hanger_seat_fit(check_context(_deck(wide)))} == {Result.FAIL}


def test_a_part_nobody_picked_moves_nothing() -> None:
    ctx = check_context(_deck(HANGER, picked=False))
    assert _hung(ctx.model) == {"LUS210Z"}
    assert [f.result for f in hanger_seat_fit(ctx)] == [Result.PASS]
    # Nor does its name catch the shared library's by its first letters.
    stub = replace(HANGER, model="LU")
    assert hardware_by_model("LUS28", _deck(stub)) is hardware_by_model("LUS28")


def test_a_built_up_line_takes_the_houses_own_part_for_its_ply_count() -> None:
    single = replace(HANGER, fits_nominal=("2x12",))
    triple = replace(HANGER, tag="house-forged-3", model="FORGED-212-3", fits_nominal=("3-2x12",))
    plan = _deck(single, triple)
    assert authored_hanger_item("FORGED-212", "3-2x12", plan) is triple
    # A shared part's built-up line keeps the shared part.
    assert authored_hanger_item("LUS210SS", "3-2x12", plan) is authored_hanger_item(
        "LUS210SS", "3-2x12")


@pytest.mark.parametrize("fields, message", [
    ({"hardware": (replace(HANGER, model="LUS210Z"),)}, "already defined"),
    # Sized names the joints derive, which are no record of their own; and a length's part number.
    ({"hardware": (replace(HANGER, model="LUS28"),)}, "already defined"),
    ({"hardware": (replace(HANGER, model="HU28-2Z"),)}, "already defined"),
    ({"hardware": (replace(HANGER, model="SDWS22400DB"),)}, "already defined"),
    ({"hardware": (HANGER, replace(HANGER, model="FORGED-210"))}, "already defined"),
    ({"hardware": (replace(HANGER, role="knee_brace"),)}, "not a hanger's"),
    ({"hardware": (replace(HANGER, hanger=replace(HANGER.hanger, gauge=13)),)}, "gauge 13"),
    ({"trim_profiles": {"BBD_TRANSITION": PROFILES["BBD_TRANSITION"]}}, "BBD_TRANSITION"),
    ({"trim_profiles": {"SHOP": TrimProfile(name="Shop")}}, "states no maker"),
    ({"trim_profiles": {"SHOP": TrimProfile(name="Shop", maker="A shop", closure="foam")}},
     "names foam"),
    *(({"trim_profiles": {"SHOP": replace(PROFILES["BBD_TRANSITION"], maker="A shop",
                                          **{field: value})}}, field) for field, value in (
        ("fastener_role", "glue"), ("fastener_spacing_in", 0.0), ("stock_lengths_in", ()),
        ("stock_lengths_in", (0.0,)), ("min_lap_in", 500.0))),
])
def test_a_house_part_that_cannot_be_read_one_way_is_refused(fields, message) -> None:
    with pytest.raises(ValueError, match=message):
        Library(**fields)


def test_a_kit_may_name_the_houses_own_profile() -> None:
    plan = clad_plan("board-and-batten", inch(0.75),
                     {TrimCondition.HORIZONTAL_JOINT: "SHOP_JOINT"},
                     panel_joint_elevations=(ft(5),))
    assert not [s for s in resolve(plan)[0].solids if "-BAND-" in s.tag]  # nothing defines it
    own = replace(PROFILES["BBD_TRANSITION"], name="Shop joint flashing", maker="A metal shop",
                  part_numbers=((26, "painted", 122.0, "SHOP-1"), (24, "PVDF", 122.0, "SHOP-2")))
    model, _ = resolve(plan.model_copy(update={"library": plan.library.model_copy(
        update={"trim_profiles": {"SHOP_JOINT": own}})}))
    assert {s.product for s in model.solids if "-BAND-" in s.tag} == {"SHOP_JOINT"}
    rows = [r for r in cladding_trim_takeoff(model) if r["profile"] == own.name]
    assert {r["part"] for r in rows} == {"SHOP-1"}
    assert all("SHOP-2" in r["note"] for r in rows)


def test_every_lookup_is_told_the_house() -> None:
    """A lookup without the plan reads the shared library alone and drops the house's part."""
    alone = {"hardware_by_model": 1, "allowable_for_model": 1, "screw_by_part_number": 1,
             "soffit_receiver": 1, "kit_part": 2}
    root = Path(typehaus.__file__).parent
    found = [f"{path.relative_to(root)}:{call.lineno}" for path in root.rglob("*.py")
             if any(name in (text := path.read_text()) for name in alone)
             for call in ast.walk(ast.parse(text)) if isinstance(call, ast.Call)
             and len(call.args) <= alone.get(getattr(call.func, "id", ""), -1)
             and not any(kw.arg == "plan" for kw in call.keywords)]
    assert found == []
