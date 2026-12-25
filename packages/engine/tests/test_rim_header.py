"""``structural.rim_header`` for D-B-SUNKEN against ``notes/sunken_door_band_header.md``
(§2-§5; the arithmetic is ``notes/engineering_review_2026-11-22/scratch/L3/hand.py``)."""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.engineering import band_header as bh
from typehaus.findings import Result
from typehaus.resolve.band_headers import band_header_findings

_IN = 0.0254


def _findings(ctx):
    from typehaus.checks.structural.rim_header import rim_header

    return rim_header(ctx)


def test_the_header_is_the_published_two_ply_row_with_the_seats_carried(catlin_ctx) -> None:
    header = next(f for f in _findings(catlin_ctx) if "rim header over" in f.message)
    assert header.result is Result.PASS
    # §3: 35.68 plf strip + two 325.73 lb seats at 7.969" from the bearings' centres, as the
    # equivalent uniform (shear governs, 148.5 plf), against the 6'-0" row, 1,582 plf.
    assert "148.5 of 1,582 plf" in header.message and "0.094" in header.message
    assert "2 seat loads of 325.7, 325.7 lb" in header.message


def test_equivalent_uniform_matches_the_hand_numbers() -> None:
    L, a = 69.3125, 7.96875
    w = 50.0 * (1.125 + 14.875 / 2) / 12.0 / 12.0 * 12.0
    shear, moment, deflection = bh.equivalent_uniform_plf(
        w, L, [(a, 325.73), (L - a, 325.73)])
    assert (shear, moment, deflection) == pytest.approx((148.5, 87.5, 96.8), abs=0.06)
    assert bh.two_ply_row(L / 12.0) == (6.0, 1582.0)


def test_fastening_seat_introduction_and_jambs_are_graded_apart(catlin_ctx) -> None:
    by_title = {f.message.split(":")[0].split("D-B-SUNKEN ")[1]: f
                for f in _findings(catlin_ctx)}
    joint = next(f for f in _findings(catlin_ctx) if "rim joint" in f.message)
    # TJ-8000 p.5: a joint at least 12" beyond the opening. FS-M-EAST's edge rim runs 12" past the
    # 18' seam (FS-M-WEST's stops where it starts), so the splice is 20.34" from the west jamb.
    assert joint.result is Result.PASS and "20.34\"" in joint.message
    by_title = {t: f for t, f in by_title.items() if "rim joint" not in t}
    assert set(by_title) == {
        "2-ply 1 1/4\" LSL rim header over 63.31\" (5.776 ft c-c, the 6 ft row)",
        "ply fastening", "seat load introduction", "jamb bearing, band to foundation"}
    assert all(f.result is Result.PASS for f in by_title.values())
    intro = by_title["seat load introduction"].message
    assert "390.9 of 560 plf" in intro and "0.9647" in intro          # §4
    jamb = by_title["jamb bearing, band to foundation"].message
    # §5: the rim under the 1,839 lb pack governs, 0.681; the header's seat reactions add
    # 428.8 lb below the band; the pack's 4 studs on the plate under them, 68.7 psi.
    assert "governs rim, vertical load under the pack at d/c 0.681" in jamb
    assert "151.2 of 360 psi" in jamb and "68.72 of 425 psi" in jamb
    assert "full-height studs, west end 1 of 2" in jamb               # R602.7.5, V 115 Exp B


def test_unequal_jambs_are_each_graded_at_their_own_end(monkeypatch) -> None:
    """A door in a north-south wall: 4 studs on 6" at the south, 2 on 4 1/2" at the north. With
    1,000 lb south and 900 north, the lighter north pack is the worse: 900 / (2 x 1.5 x 5.5) =
    54.5 psi against 1,000 / (4 x 1.5 x 5.5) = 30.3."""
    from types import SimpleNamespace as NS

    from typehaus.engineering import band_header_seats as seats

    def member(category, y_in):
        return NS(opening_tag="D", category=category, p0=(0.0, y_in * _IN), profile="2x6")

    wall = NS(axis=((0.0, 0.0), (0.0, 120.0 * _IN)), tag="W",
              members=[*(member("king", y) for y in (24.75, 26.25)),
                       *(member("jack", y) for y in (27.75, 29.25)),
                       member("jack", 90.75), member("king", 92.25)])
    header = NS(door="D", plies=(1,), pack_lo=24.0 * _IN, ro_lo=30.0 * _IN, ro_hi=90.0 * _IN,
                pack_hi=94.5 * _IN)
    upper = NS(axis=wall.axis, members=[NS(child_key="king-1", profile="2x6")])
    monkeypatch.setattr(seats, "seat_takedown", lambda _p, _m, _w, _at, _along, span, _t: (
        [NS(label="roof", lb=1_000.0 if span[0] < 1.0 else 900.0)], [], []))
    ctx = NS(plan=NS(project=NS(site=None)), model=NS(wall=lambda _tag: upper))
    states, inputs, missing, _notes = seats.jamb_states(
        ctx, header, wall, None, ["U:king-1"], 0.0, None, lambda s: (0.0, s))
    assert not missing and inputs[1].value == 1_000.0
    by_name = {s.name: s for s in states}
    studs = by_name["bearing, jamb pack studs on the plate under them"]
    assert studs.demand == pytest.approx(54.5, abs=0.1) and "2 studs" in studs.citation
    assert by_name["rim, concentrated vertical load under the pack"].demand == 1_000.0

    monkeypatch.setattr("typehaus.wind.wind_basis", lambda _s: NS(speed_mph=115, exposure="B"))
    names = [s.name for s in seats.stud_states(ctx, header, wall, 5.0)[0]]
    assert names[0] == "full-height studs, south end" and names[2].endswith("north end")


def test_the_lvl_plies_and_their_engineered_item_are_gone(catlin_ctx) -> None:
    assert "band_header/D-B-SUNKEN" not in catlin_ctx.engineering
    floor = next(f for f in catlin_ctx.model.floors if f.tag == "FS-M-EAST")
    assert not [m for m in floor.members if "LVL" in m.profile]
    header = [m for m in floor.members if m.category == "sister_joist"
              and m.profile == "1.25x11.875 rim"]
    assert len(header) == 1


def test_the_wall_frames_no_header_and_an_empty_band_is_an_error(catlin_model) -> None:
    wall = catlin_model.wall("W-B-S3-FR")
    assert not [m for m in wall.members if m.category == "header"]
    [nailer] = [m for m in wall.members if m.child_key.startswith("headnailer")]
    assert nailer.z1_m - nailer.z0_m == pytest.approx(1.5 * _IN)
    plate = min(m.z0_m for m in wall.members if m.child_key.startswith("plate-top"))
    assert all(m.z1_m == pytest.approx(plate) for m in wall.members if m.category == "jack")
    assert band_header_findings(catlin_model) == []
    index, floor = next((i, f) for i, f in enumerate(catlin_model.floors)
                        if f.tag == "FS-M-EAST")
    catlin_model.floors[index] = replace(floor, members=tuple(
        m for m in floor.members if m.category != "sister_joist"))
    [finding] = band_header_findings(catlin_model)
    assert finding.check_id == "integrity.header_in_band"


def test_one_rim_board_runs_past_the_seam(catlin_model_ro) -> None:
    """``JoistSpec.edge_rim_extend`` / ``edge_rim_trim``: the splice is where the crew puts it."""
    ends = {}
    for floor in catlin_model_ro.floors:
        if floor.tag in ("FS-M-WEST", "FS-M-EAST"):
            rim = next(m for m in floor.members if m.child_key.startswith("edge-rim-"))
            ends[floor.tag] = sorted(p[0] / _IN for p in (rim.p0, rim.p1))
    assert ends["FS-M-WEST"][1] == pytest.approx(204.0, abs=1e-3)
    assert ends["FS-M-EAST"][0] == pytest.approx(204.0, abs=1e-3)


def _rafter_house(spacing, ground, overhang):
    """``(plan, model)``: the open box under a gable of 2x10 rafters, its ridge along x."""
    from _box_plan import box_library, box_plan, box_project, box_roof, resolved

    from typehaus.model import Assembly, FramingSpec, Layer, LayerFunction, ft, inch

    rafters = Assembly(tag="RAFTERS", layers=(Layer(
        name="rafter", material_ref="wood", thickness=inch(9.25),
        function=LayerFunction.STRUCTURE,
        framing=FramingSpec(member="2x10", spacing=inch(spacing))),))
    base = box_library()
    plan = box_plan(box_roof(assembly="RAFTERS", overhang=ft(overhang)),
                    library=base.model_copy(update={"assemblies": (*base.assemblies, rafters)}),
                    project=box_project(ground_snow_load_psf=ground))
    return plan, resolved(plan)


@pytest.mark.parametrize(("spacing", "ground", "overhang", "want"), [
    # An open box, C_t 1.2: 0.7 x 1.2 x 50 + 15 = 57. The roof laps the 5 1/2" wall by 2 3/4".
    (24, 50.0, 0.0, (57.0, 1.0 + 2.75 / 12)),
    (16, 50.0, 0.0, (57.0, 2 / 3 + 2.75 / 12)),
    (16, 100.0, 0.0, (99.0, 2 / 3 + 2.75 / 12)),
    (24, 20.0, 0.0, (35.0, 1.0 + 2.75 / 12)),       # never under the 20 psf roof live load
    (24, 50.0, 1.0, (57.0, 2.0)),                   # a 12" rake hangs on the gable too
])
def test_a_gable_carries_the_houses_own_roof(spacing, ground, overhang, want) -> None:
    """Note §5: ``0.7 C_t p_g + 15`` over half the spacing and the rake's overhang."""
    from typehaus.engineering.jamb_takedown import gable_roof

    plan, model = _rafter_house(spacing, ground, overhang)
    wall = model.wall("W-2")
    assert gable_roof(plan, model, wall, wall.axis[0]) == pytest.approx(want, abs=0.01)


def test_a_raked_wall_inside_the_house_carries_one_rafter_bay() -> None:
    """Note §5: at mid-roof, half a 24" bay on each side: 2 ft, not the 10' to the gable."""
    from typehaus.engineering.jamb_takedown import gable_roof

    plan, model = _rafter_house(24, 50.0, 1.0)
    assert gable_roof(plan, model, model.wall("W-2"), (120 * _IN, 84 * _IN)) == pytest.approx(
        (57.0, 2.0), abs=0.01)


@pytest.mark.parametrize(("density", "want"), [
    (None, None),       # nobody stated what it weighs: missing, not 15
    (400.0, 15.0),      # 5 1/2" at a 0.23 framing factor is 2.6 psf: the floor stands
    (6000.0, 39.5),     # 0.1397 m x 6,000 x 0.23 = 192.8 kg/m2
])
def test_a_wall_weighs_what_its_layers_do(density, want) -> None:
    from _box_plan import WOOD, box_library, box_plan, resolved

    from typehaus.engineering.jamb_takedown import wall_dead_psf

    plan = box_plan(library=box_library(
        materials=(WOOD.model_copy(update={"density": density}),)))
    assert wall_dead_psf(plan, resolved(plan).wall("W-1")) == (
        None if want is None else pytest.approx(want, abs=0.1))
