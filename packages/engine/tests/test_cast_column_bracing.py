"""What holds a cast column's head, and whose guard and fascia load it — on a house that is
not catlin (``engineering/deck_edge.py``, ``deck_post_unbraced.py``)."""

from __future__ import annotations

import pytest
from _cast_deck_plan import cast_deck, column, context, guard

from typehaus.engineering.item import Status


def _piers(ctx):
    from typehaus.engineering.pier_basis import cast_piers

    return {p.tag: p for p in cast_piers(ctx)}


def test_a_neighbouring_decks_guard_is_not_borrowed() -> None:
    """The guard under this deck, and a taller one beside it, load nothing here."""
    alone = _piers(context(*cast_deck()))
    crowded = _piers(context(*cast_deck(), guard("RL-UNDER-2", 0.1),
                             guard("RL-BESIDE-3", 7.125, height_in=96.0, x0=52.0)))
    for tag in ("PT-SW", "PT-NE"):
        assert alone[tag].lateral_system and "RL-DECK-1" in alone[tag].moment_basis
        assert crowded[tag].guard_base_moment_lb_ft == alone[tag].guard_base_moment_lb_ft
        assert crowded[tag].wind_base_moment_lb_ft == pytest.approx(
            alone[tag].wind_base_moment_lb_ft)


def test_a_high_deck_with_no_guard_names_it_and_a_low_one_needs_none() -> None:
    from typehaus.engineering.deck_post import compute

    record = {r.key: r for r in compute(context(
        *cast_deck(with_guard=False), guard("RL-UNDER-2", 0.1)))}["PT-SW"]
    assert record.status is Status.INCOMPLETE
    assert "no Railing stands on its sheet" in record.missing[0]
    low = _piers(context(*cast_deck(top_ft=2.0, with_guard=False)))["PT-SW"]
    assert low.lateral_system and low.guard_base_moment_lb_ft == 0.0


def test_a_lone_column_is_incomplete_and_a_held_one_names_its_holder() -> None:
    """k = 1.0 needs a holder: hand values k*lu/r 40 held and 84 free (12" round, 10' tall)."""
    from typehaus.engineering.deck_post import compute

    lone = next(r for r in compute(context(*column("LONE", 60.0, 30.0))) if r.key == "PT-LONE")
    assert lone.status is Status.INCOMPLETE
    assert "what holds the head of PT-LONE" in lone.missing[0]
    text = " ".join((lone.summary, *lone.missing, *lone.notes))
    assert "braced bays" not in text and "k*lu/r 84.0" in text
    held = next(r for r in compute(context(*column("HELD", 60.0, 30.0, within_wall="W-S")))
                if r.key == "PT-HELD")
    assert held.status is Status.OK
    assert "held by W-S, the wall it stands in" in " ".join(held.notes)
    assert "k*lu/r = 40.0" in " ".join(held.notes)
