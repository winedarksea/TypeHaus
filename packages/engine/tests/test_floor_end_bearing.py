"""Where a deck's joists stop, what they are seated on, and what a truss order says.

The one member this house buys made-to-length is the second floor's open-web floor truss,
and until ``resolve/floor_ends.py`` existed the model could not state either number a
fabricator needs. The trusses were drawn 18'-0" long — the *bearing grid*, not the member —
running out to x=0'-0", which is the outside of the sheathing, half an inch past the plate
they sit on. At the other end they were cut on the centreline of the 2x6 they share with the
east half's I-joists: 2 3/4" of seat each (both clear the 1 3/4" minimum; the truss's
published reaction rises with the seat, so the split went 3 1/2" / 2").
"""

from __future__ import annotations

import pytest

from typehaus.resolve.model import EDGE_RIM_PREFIX

M_PER_IN = 0.0254


@pytest.fixture(scope="module")
def catlin(catlin_model_ro):
    return catlin_model_ro


def _floor(model, tag):
    return next(f for f in model.floors if f.tag == tag)


def _inches(metres: float) -> float:
    return round(metres / M_PER_IN, 4)


@pytest.mark.catlin
def test_the_truss_is_the_length_it_is_fabricated_to(catlin):
    """17'-11" tip to tip: the 18'-0" grid less 1 1/4" of rim and 3/4" of plate split.

    West end: the plate runs x 0 1/2"..6", the rim board takes the first 1 1/4" of it, and
    the truss starts behind the rim at 1 3/4". East end: 3 1/2" onto the x=18' plate, whose
    near face is at 17'-9 1/4".
    """
    west = _floor(catlin, "FS-S-WEST")
    full = [m for m in west.members
            if m.category == "joist" and m.length_m > 4.0]
    # The y=25'-4" line is FO-S-STAIR's trimmer pack over the well; y=0 an LSL rim.
    assert len(full) == 18
    assert {_inches(m.length_m) for m in full} == {215.0}
    assert _inches(west.ends.tip_lo) == 1.75
    assert _inches(west.ends.tip_hi) == 216.75


@pytest.mark.catlin
def test_the_two_halves_of_the_second_floor_meet_on_the_plate_they_share(catlin):
    """3 1/2" of seat to the truss, 2" to the I-joist, and the 5 1/2" plate exactly spent.

    Both numbers are authored (``params/second_deck.py``) precisely because the split is a
    decision: a centreline split gives 2 3/4" each, which clears both 1 3/4" minimums but
    leaves the truss's published reaction (3,500 lb at 3 1/2") on the table.
    """
    west, east = _floor(catlin, "FS-S-WEST"), _floor(catlin, "FS-S-EAST")
    assert west.ends.tip_hi == pytest.approx(east.ends.tip_lo)
    assert _inches(west.ends.seat_hi) == 3.5
    assert _inches(east.ends.seat_lo) == 2.0
    assert _inches(west.ends.seat_hi) + _inches(east.ends.seat_lo) == 5.5


@pytest.mark.catlin
def test_a_shared_plate_carries_no_rim_from_either_deck(catlin):
    """Two coincident bands, billed twice and interpenetrating both decks' joists, are gone.

    The rims that remain are the free ends, where a band board has a framing face to sit
    flush with — and there its outboard face is that face, not a half-thickness past it.
    """
    for tag in ("FS-S-WEST", "FS-S-EAST"):
        floor = _floor(catlin, tag)
        assert len([m for m in floor.members if m.category == "rim"
                    and not m.child_key.startswith(EDGE_RIM_PREFIX)]) == 1, tag
        assert (floor.ends.rim_lo is None) != (floor.ends.rim_hi is None), tag
    west = _floor(catlin, "FS-S-WEST")
    rim = next(m for m in west.members if m.category == "rim"
               and not m.child_key.startswith(EDGE_RIM_PREFIX))
    # 1 1/4" band, outboard face on the 0 1/2" stud face: axis at 1 1/8".
    assert _inches(rim.p0[0]) == 1.125


@pytest.mark.catlin
def test_the_fabrication_schedule_states_span_and_bearing(catlin):
    """The truss order's four numbers, none of them restated anywhere else."""
    from typehaus.takeoff.fabrication import fabricated_member_schedule

    rows = [row for row in fabricated_member_schedule(catlin)
            if row["floor"] == "FS-S-WEST" and row["category"] == "joist"]
    full = next(row for row in rows if row["pieces"] == 18)
    assert full["overall_length_ft_in"] == "17'-11\""
    assert full["clear_span_ft_in"] == "17'-3.25\""
    assert (full["bearing_low_in"], full["bearing_high_in"]) == (4.25, 3.5)
    assert full["chord_clear_opening_in"] == 8.875
    assert full["spacing_in"] == 16.0
    # The stair- and chase-clipped pieces land on a header, not a plate, and claim no seat.
    clipped = [row for row in rows if row is not full]
    assert clipped and all(row["clear_span_ft_in"] is None for row in clipped)


def _two_decks(end_bearing=()):
    """Two I-joist decks over the invariant house's middle partition, sharing its plate."""
    from _box_plan import box_project, box_storey
    from _invariant_house import _shell, invariant_library

    from typehaus.model import FloorSystem, JoistSpec, PlanModel, Wall, ft

    mid = Wall(uid="WMID000001", tag="W-MID", start_node="N-MS-main", end_node="N-MN-main",
               assembly="INT_2X4_PARTITION_HALF", top=ft(9))

    def deck(uid, tag, a, b, **fields):
        return FloorSystem(uid=uid, tag=tag, joists=JoistSpec(
            member="11.875 I-joist", direction="x", bearing_refs=(a, b), **fields))

    plan = PlanModel(project=box_project(), library=invariant_library(),
                     storeys=(box_storey("main"),))
    return plan.with_elements("main", (
        *_shell("main"), mid,
        deck("FS00000001", "FS-W", "W-W-main", "W-MID", end_bearing=end_bearing),
        deck("FS00000002", "FS-E", "W-MID", "W-E-main")))


@pytest.mark.parametrize(("seat", "result"), [(None, "pass"), ("1.5", "fail")])
def test_end_bearing_is_graded_against_what_the_member_needs(seat, result):
    """An I-joist on 1 1/2" passes the sawn 1 1/2" code floor and fails its own 1 3/4"."""
    from _helpers import check_context

    from typehaus.checks.structural.bearing_seat import floor_end_bearing
    from typehaus.quantities import inch

    bearing = () if seat is None else (("W-MID", inch(float(seat))),)
    findings = floor_end_bearing(check_context(_two_decks(bearing)))
    assert [f.result.value for f in findings] == [result]
    if result == "fail":
        assert findings[0].element_tags == ("FS-W",)
        assert 'takes 1.5" of bearing' in findings[0].message
