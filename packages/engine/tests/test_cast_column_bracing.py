"""What holds a cast column's head, and whose guard and fascia load it — on a house that is
not catlin (``engineering/deck_edge.py``, ``deck_post_unbraced.py``)."""

from __future__ import annotations

import pytest
from _cast_deck_plan import cast_deck, column, context, guard, wall_ties

from typehaus.engineering.balcony_wind import guard_band
from typehaus.engineering.deck_edge import guards_on
from typehaus.engineering.deck_tie_basis import deck_wind
from typehaus.engineering.item import Status
from typehaus.model import DeckLayer, FloorSystem, JoistSpec, Node, Wall, ft, inch, pt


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
    assert "no guard stands on the sheet of FS-DECK" in record.missing[0]
    low = _piers(context(*cast_deck(top_ft=2.0, with_guard=False)))["PT-SW"]
    assert low.lateral_system and low.guard_base_moment_lb_ft == 0.0


def test_a_tied_deck_names_its_missing_guard_too() -> None:
    from typehaus.engineering.deck_tie import compute

    (guarded,) = compute(context(*cast_deck(), *wall_ties()))
    assert guarded.status is Status.OK
    assert any(s.name == "tie interaction, guard" for s in guarded.limit_states)
    (bare,) = compute(context(*cast_deck(with_guard=False), *wall_ties()))
    assert bare.status is Status.INCOMPLETE
    assert "no guard stands on the sheet of FS-DECK" in bare.missing[0]
    (low,) = compute(context(*cast_deck(top_ft=2.0, with_guard=False), *wall_ties()))
    assert low.status is Status.OK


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


_FRAME = cast_deck(with_guard=False)[:-1]


def _sheet(tag: str, x0: float, x1: float, top_ft: float = 7.0):
    """A second 8' deep deck sheet over ``cast_deck``'s beams, y 0'..8'."""
    ring = tuple(pt(ft(x), ft(y)) for x, y in ((x0, 0), (x1, 0), (x1, 8), (x0, 8)))
    return FloorSystem(uid=f"FS{tag[-1]:0>8}", tag=tag, service="deck", outline=ring,
                       top_elevation=ft(top_ft),
                       subfloor=DeckLayer(material_ref="wood", thickness=inch(1.5)),
                       joists=JoistSpec(member="2x8", direction="y",
                                        bearing_refs=("BM-S", "BM-N")))


def _run(guards) -> list[tuple]:
    return [(g.tag, [round(p.xy_m[0] / 0.3048, 2) for p in g.path]) for g in guards]


def test_a_guard_past_two_decks_is_clipped_to_each_and_no_neighbour_is_borrowed() -> None:
    long = guard("RL-LONG-1", 7.0).model_copy(update={
        "path": (pt(ft(40), ft(0)), pt(ft(60), ft(0)))})
    beside = guard("RL-NEXT-2", 7.0).model_copy(update={
        "path": (pt(ft(50), ft(8)), pt(ft(60), ft(8)))})
    ctx = context(*_FRAME, _sheet("FS-W-1", 40, 50), _sheet("FS-E-2", 50, 60), long, beside)
    west, east = (guards_on(ctx.plan, ctx.model, ctx.plan.by_tag(t)) for t in ("FS-W-1", "FS-E-2"))
    assert _run(west) == [("RL-LONG-1", [40.0, 50.5])]
    assert _run(east) == [("RL-LONG-1", [49.5, 60.0]), ("RL-NEXT-2", [50.0, 60.0])]


def test_a_rail_on_a_curb_is_its_decks_and_one_on_the_step_above_is_not() -> None:
    curb = guard("RL-CURB-1", 7.75)
    low = _sheet("FS-LOW-1", 40, 50)
    ctx = context(*_FRAME, low, curb)
    assert _run(guards_on(ctx.plan, ctx.model, low))[0][0] == "RL-CURB-1"
    step = guard("RL-STEP-2", 8.5, x0=50.0)
    ctx = context(*_FRAME, low, _sheet("FS-HIGH-2", 50, 60, 8.5), step)
    assert guards_on(ctx.plan, ctx.model, low) == []


def test_a_guard_wall_loads_a_cast_deck_as_a_solid_band() -> None:
    """10' of 3'-6" solid wall, wind along y: 35 sf at q_h G C_f 0.6 on four columns."""
    from typehaus.wind_tables import GUST_EFFECT_RIGID, MAX_VERIFIED_CASE_AB

    nodes = tuple(Node(uid=f"NG{i:0>8}", tag=f"NG-{i}", position=pt(ft(x), ft(0)), open_end=True)
                  for i, x in enumerate((40.25, 49.75)))
    wall = Wall(uid="WG00000001", tag="W-GUARD", start_node="NG-0", end_node="NG-1",
                assembly="EXT", base_elevation=ft(7.0), top=ft(3.5), guard=True)
    ctx = context(*cast_deck(with_guard=False), *nodes, wall)
    pier = _piers(ctx)["PT-SW"]
    assert pier.lateral_gap is None and "W-GUARD" in pier.moment_basis
    wind = deck_wind(ctx, ctx.plan.by_tag("FS-DECK"))
    (found,) = wind.guards
    band = guard_band(ctx.plan, "y", found)
    assert band.area_sf == pytest.approx(9.5 * (10.5 - wind.guards[0].base_elevation.inches / 12))
    assert guard_band(ctx.plan, "x", found) is None
    shear = 0.6 * wind.q_h_psf * GUST_EFFECT_RIGID * MAX_VERIFIED_CASE_AB * band.area_sf
    assert f"guard {shear:,.0f}" in pier.moment_basis
