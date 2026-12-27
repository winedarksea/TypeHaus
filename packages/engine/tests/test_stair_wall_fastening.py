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


def test_the_lever_rule_balances_force_and_moment() -> None:
    at, points = [1.0, 3.0, 5.0], [(0.5, 4.0), (1.5, 8.0), (5.5, 2.0)]
    loads = shares(at, 0.0, 6.0, 10.0, points)
    assert loads[0] == pytest.approx((4 * 1.25 + 8 * 0.75 + 10 * 1.25 + 10, 0.0))
    net = [down - up for down, up in loads]
    assert sum(net) == pytest.approx(60 + 14)
    assert sum(r * s for r, s in zip(net, at, strict=True)) == pytest.approx(
        60 * 3 + sum(s * load for s, load in points))


def test_the_worst_framed_board_and_the_concrete_one_match_the_note(catlin_model_ro) -> None:
    framed = _record(catlin_model_ro, "ST-M2S", "landing-rim-upper-0")
    assert framed.holds and (framed.count, framed.item.model) == (6, "WSWH5")
    assert [s.demand_lb for s in framed.stations] == pytest.approx([599, 194], abs=2)
    assert framed.worst.ratio == pytest.approx(0.80, abs=0.01)
    cast = _record(catlin_model_ro, "ST-B2M", "landing-joist-upper-004")
    assert cast.holds and (cast.concrete, cast.count) == (True, 3)
    assert cast.worst.demand_lb == pytest.approx(235, abs=2)
    assert cast.member.material == "pt-syp"  # IRC R317.1, and the letter's species


def test_two_studs_too_close_for_a_lever_are_one_station(catlin_model_ro) -> None:
    doubled = _record(catlin_model_ro, "ST-B2M", "landing-rim-upper-0")
    assert (doubled.studs, doubled.worst.studs) == (5, 2)
    assert doubled.worst.demand_lb == pytest.approx(418, abs=2)
    assert doubled.worst.capacity_lb == 750  # twice the half row at 2.6" from the board's end
    pair = _record(catlin_model_ro, "ST-M2S", "landing-rim-lower-1").worst
    assert (pair.demand_lb, pair.capacity_lb) == (pytest.approx(778, abs=4), 1500)


def test_an_untreated_board_on_concrete_is_not_passed(catlin_model) -> None:
    catlin_model.stairs = [replace(stair, members=tuple(
        replace(m, material=None) if m.material == "pt-syp" else m for m in stair.members))
        for stair in catlin_model.stairs]
    record = _record(catlin_model, "ST-B2M", "landing-joist-upper-004")
    assert record.problem and not record.count and not record.holds


def test_no_hanger_is_billed_for_a_board_along_a_wall(catlin_model_ro) -> None:
    assert all(f.member.length_m > 12 * M_PER_IN for f in stair_fastenings(catlin_model_ro))
    assert not _explicit_hanger_rows(catlin_model_ro)
