"""A house states the stock and products the engine used to fix; one that states none keeps them."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import box_plan, resolved

from typehaus.model import RoofFramingStandard, inch
from typehaus.resolve.framing.roof import _shallow_closure
from typehaus.resolve.framing.roof_ridge_closure import RIDGE_CLOSURE_CONNECTION


def _rake(plan):
    members = resolved(plan).roofs[0].members
    return ({m.profile for m in members if m.category == "outlooker"},
            {m.profile for m in members if m.category == "barge_rafter"},
            sum(m.category == "outlooker" for m in members))


def test_the_rake_ladder_is_the_houses_stock() -> None:
    lookouts, barges, count = _rake(box_plan(roof=True))
    assert (lookouts, barges) == ({"2x4"}, {"2x6"})
    stock = RoofFramingStandard(uid="RFS0000001", tag="RFS", outlooker_member="2x6",
                                outlooker_spacing=inch(16), barge_member="2x8")
    authored = _rake(box_plan(stock, roof=True))
    assert authored[:2] == ({"2x6"}, {"2x8"}) and authored[2] > count


def test_a_stock_that_is_no_size_is_refused() -> None:
    with pytest.raises(ValueError, match="stock size"):
        RoofFramingStandard(tag="R", barge_member="two by six")


def test_a_ridge_closure_deeper_than_its_stock_names_the_field() -> None:
    block = SimpleNamespace(connection=RIDGE_CLOSURE_CONNECTION,
                            section_ring=((0.0, 0.0), (0.0, inch(15).meters)))
    roof = SimpleNamespace(tag="RF")
    (finding,) = _shallow_closure(roof, (block,), "1.5x14 LSL")
    assert '15.0"' in finding.message and "ridge_closure_member" in finding.message
    assert not _shallow_closure(roof, (block,), "1.5x16 LSL")
