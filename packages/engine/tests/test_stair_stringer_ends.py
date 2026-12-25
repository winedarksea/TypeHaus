"""Free stringer ends, against houses/catlin/notes/stair_stringer_ends.md and
outside_stair_ends.md (the two straight flights)."""

from __future__ import annotations

from dataclasses import replace

import pytest
from _helpers import check_context

from typehaus.checks.structural.stair_stringer_ends import flight_ends, stringer_reactions_lb
from typehaus.checks.structural.stair_stringers import _flights
from typehaus.emit.draw.schedules.stringer_rows import stringer_items
from typehaus.resolve.stairs.stringer_ends import FOOT, HEAD, is_free

_PSF = 52.0


def _ends(model, stair, flight):
    return flight_ends(check_context(model=model), stair, flight, _flights(stair)[flight], _PSF)


def _with(model, tag, change):
    """``(model, stair)`` with ``change`` applied to every member of ``tag``; None drops it."""
    stair = next(s for s in model.stairs if s.tag == tag)
    edited = replace(stair, members=tuple(m for m in map(change, stair.members) if m))
    return replace(model, stairs=[edited if s is stair else s for s in model.stairs]), edited


def test_every_free_end_is_carried(catlin_model_ro):
    for tag in ("ST-B2M", "ST-M2S"):
        stair = next(s for s in catlin_model_ro.stairs if s.tag == tag)
        for flight in _flights(stair):
            assert [end.ok for end in _ends(catlin_model_ro, stair, flight)] == [True, True]


def test_the_outside_flights_ends_are_carried(catlin_model_ro):
    """outside_stair_ends.md §3, §5; A-605 has no open end left."""
    ends = {}
    for tag in ("ST-SG-PORCH", "ST-G-SERVICE"):
        stair = next(s for s in catlin_model_ro.stairs if s.tag == tag)
        ends[tag] = _ends(catlin_model_ro, stair, "stringer")
        assert [end.ok for end in ends[tag]] == [True, True]
    assert "LSCZ) 69 lb <= 650 lb" in ends["ST-SG-PORCH"][0].text
    assert "truss" not in ends["ST-SG-PORCH"][0].text
    assert stringer_items(catlin_model_ro) == []


@pytest.mark.parametrize(("connection", "which"), [(HEAD, 0), (FOOT, 1)])
def test_an_end_with_no_board_is_open_not_passed(catlin_model_ro, connection, which):
    model, stair = _with(catlin_model_ro, "ST-M2S", lambda m: None
                         if m.connection == f"{connection}upper" else m)
    assert _ends(model, stair, "stringer-upper")[which].ok is None


def test_a_tab_too_near_the_boards_end_fails(catlin_model_ro):
    """ER-280 Table 2 fn. 5: the inner stringer back where it stood, 2" nearer the partition."""
    def back(m):
        if m.child_key != "stringer-upper-2":
            return m
        return replace(m, p0=(m.p0[0] + 0.0508, m.p0[1]), p1=(m.p1[0] + 0.0508, m.p1[1]))
    model, stair = _with(catlin_model_ro, "ST-M2S", back)
    head = _ends(model, stair, "stringer-upper")[0]
    assert head.ok is False and "3 1/2" in head.text


def test_the_truss_order_carries_the_stair(catlin_model_ro):
    """§6: the loads on the order are the reactions at ST-M2S's two upper heads."""
    stair = next(s for s in catlin_model_ro.stairs if s.tag == "ST-M2S")
    loads = stringer_reactions_lb(stair, _PSF)
    want = {round(m.p1[0] / 0.0254, 1): round(loads[m.child_key])
            for m in _flights(stair)["stringer-upper"] if is_free(m)}
    order = catlin_model_ro.plan.by_tag("FS-S-WEST").truss_order
    got = {round(load.x0.inches, 1): load.load_lb for load in order.loads
           if "ST-M2S" in load.source}
    assert got == want
