"""Stair boards lying along walls: stations, loads and rows, oracled on the house's
``notes/stair_wall_fastening.md``."""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.joints.stair_ledger import shares, stair_fastenings
from typehaus.quantities import M_PER_IN
from typehaus.takeoff.hangers import _explicit_hanger_rows


def _record(model, stair: str, key: str):
    return next(f for f in stair_fastenings(model)
                if f.stair == stair and f.member.child_key == key)


def test_the_lever_rule_keeps_every_pound() -> None:
    loads = shares([1.0, 3.0], 0.0, 4.0, 10.0, [(0.5, 4.0), (1.5, 8.0), (3.5, 2.0)])
    assert loads == pytest.approx([30.0, 24.0])


def test_the_worst_framed_board_and_the_concrete_one_match_the_note(catlin_model_ro) -> None:
    framed = _record(catlin_model_ro, "ST-M2S", "landing-rim-upper-0")
    assert framed.holds and (framed.count, framed.item.model) == (6, "WSWH5")
    assert [s.demand_lb for s in framed.stations] == pytest.approx([426, 155], abs=2)
    cast = _record(catlin_model_ro, "ST-B2M", "landing-joist-upper-004")
    assert cast.holds and (cast.concrete, cast.count) == (True, 3)
    assert sum(s.demand_lb for s in cast.stations) == pytest.approx(236, abs=3)
    assert cast.member.material == "pt-syp"  # IRC R317.1, and the letter's species


def test_an_untreated_board_on_concrete_is_not_passed(catlin_model) -> None:
    catlin_model.stairs = [replace(stair, members=tuple(
        replace(m, material=None) if m.material == "pt-syp" else m for m in stair.members))
        for stair in catlin_model.stairs]
    record = _record(catlin_model, "ST-B2M", "landing-joist-upper-004")
    assert record.problem and not record.count and not record.holds


def test_no_hanger_is_billed_for_a_board_along_a_wall(catlin_model_ro) -> None:
    assert all(f.member.length_m > 12 * M_PER_IN for f in stair_fastenings(catlin_model_ro))
    assert not _explicit_hanger_rows(catlin_model_ro)
