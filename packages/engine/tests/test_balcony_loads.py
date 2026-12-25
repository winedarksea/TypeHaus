"""The balcony's loads no tributary carries, against ``notes/balcony_moment_columns.md`` §20-§22.

Pure arithmetic first (the hand numbers are the note's), then the records they reach.
"""

from __future__ import annotations

import math
from types import SimpleNamespace

import pytest

from typehaus.engineering.balcony_loads import (
    PlanterAllowance,
    beam_reactions,
    planter_allowance,
)
from typehaus.engineering.column_stem import (
    StemDemand,
    plain_flexure_lb_in,
    reinforced_flexure_lb_in_per_ft,
    spread_width_in,
    stem_states,
)
from typehaus.engineering.dowel_development import confinement_term, general_development_in
from typehaus.engineering.glulam_beam import bearing_adjustment
from typehaus.findings import HouseInputError

#: §20: the house's allowance. 11" x 16" of soil at 120 pcf saturated plus 25 plf of box.
_PLANTER = PlanterAllowance(soil_width_in=11.0, soil_depth_in=16.0, soil_saturated_pcf=120.0,
                            box_and_support_plf=25.0)


def test_the_planter_line_load_is_soil_plus_box() -> None:
    assert _PLANTER.soil_plf == pytest.approx(146.667, abs=0.001)
    assert _PLANTER.plf == pytest.approx(171.667, abs=0.001)


@pytest.mark.parametrize(("change", "says"), [
    ({"soil_widht_in": 11.0}, "missing soil_width_in; unknown key soil_widht_in"),
    ({"soil_width_in": 11.0, "shelf_plf": 5.0}, "unknown key shelf_plf"),
])
def test_a_misspelled_planter_key_is_refused_not_read_as_no_planter(change, says) -> None:
    table = {"soil_depth_in": 16.0, "soil_saturated_pcf": 120.0, "box_and_support_plf": 25.0}
    ctx = SimpleNamespace(preferences=SimpleNamespace(
        structural=SimpleNamespace(balcony_planter=table | change)))
    with pytest.raises(HouseInputError, match=says):
        planter_allowance(ctx)


def test_a_beams_statics_do_not_split_its_load_equally() -> None:
    """§20a: 8" south, 88" back span, 20" north, a 9.75' strip. The north (rear) column takes
    more, the south (front) less than the equal split's 471 lb of dead (review B-03)."""
    dead, live, planter = beam_reactions(8 / 12, 88 / 12, 20 / 12, 9.75, _PLANTER.plf)
    assert dead == pytest.approx((406.99, 535.51), abs=0.05)
    assert sum(dead) == pytest.approx(97.5 * (8 + 88 + 20) / 12, abs=0.01)   # nothing lost
    assert live == pytest.approx((1701.82, 2153.86), abs=0.05)
    # The planter sits on the back span alone, so it splits evenly.
    assert planter == pytest.approx((629.44, 629.44), abs=0.01)


def test_live_load_on_the_far_overhang_unloads_a_bearing() -> None:
    """By hand, live 40 x 9.75 = 390 plf: 390 x 1.6667^2 / (2 x 7.3333) = 73.9 lb off the south
    bearing's 407.0, 390 x 0.6667^2 / 14.667 = 11.8 off the north's 535.5. A 5' overhang past a
    6' span lifts the far bearing: 97.5 x (6 / 2 - 25 / 12) - 390 x 25 / 12 = -723.1."""
    from typehaus.engineering.balcony_loads import least_reactions

    assert least_reactions(8 / 12, 88 / 12, 20 / 12, 9.75) == pytest.approx((333.1, 523.7), abs=0.1)
    assert least_reactions(0.0, 6.0, 5.0, 9.75)[0] == pytest.approx(-723.1, abs=0.1)


def test_the_bearing_adjustment_is_nds_3_10_4() -> None:
    assert bearing_adjustment(3.5, 6.25) == pytest.approx(1.1071, abs=0.0001)
    assert bearing_adjustment(3.0, 6.0) == pytest.approx(1.125)
    assert bearing_adjustment(6.0, 6.0) == 1.0          # 6" or longer: none
    assert bearing_adjustment(3.5, 2.0) == 1.0          # nearer than 3" to the end: none
    assert bearing_adjustment(3.5, None) == 1.0         # end distance unknown: not claimed


def test_dowel_development_on_the_general_equation() -> None:
    """§21: a #5, f'c 5,000, cb 1.90" half spacing, 3.31" cover to centre: 12.7", not the
    simplified row's 21.2"."""
    confinement = confinement_term(3.3125, 1.90, 0.625)
    assert confinement == 2.5                      # 1.90 / 0.625 = 3.04, capped
    ld = general_development_in(0.625, 5000.0, 60_000.0, confinement)
    assert ld == pytest.approx(3 / 40 * 60_000 / math.sqrt(5000) * 0.8 / 2.5 * 0.625, rel=1e-9)
    assert ld == pytest.approx(12.73, abs=0.01)
    assert 1.3 * ld == pytest.approx(16.55, abs=0.01)
    assert general_development_in(0.1, 5000.0, 60_000.0, 2.5) == 12.0     # §25.4.2.1's floor


def test_the_stem_rows_are_the_note_22_hand_numbers() -> None:
    """§22/§27: plain concrete, phi 0.60, 5 sqrt(f'c) S, the moment AND V x over the 48",
    the spread stopped at the pour's end; and the cantilever section per foot."""
    demand = StemDemand("1.2D + 1.0W + L", 4_612.0 * 12.0, 320.0)
    assert plain_flexure_lb_in(5000.0, 108.0, 12.0) == pytest.approx(
        0.6 * 5 * math.sqrt(5000) * 108 * 144 / 6, rel=1e-12)
    # 6" radius + 48" spread = 54" each way; a pour end 23.3" north stops that side.
    assert spread_width_in(6.0, 48.0, 1e9, 1e9) == 108.0
    assert spread_width_in(6.0, 48.0, 23.3, 1e9) == pytest.approx(77.3)
    for north, width in ((1e9, 108.0), (23.3, 77.3)):
        states, inputs = stem_states(
            tag="PT-X", fc_psi=5000.0, thickness_in=12.0, column_width_in=12.0,
            embedment_in=48.0, north_in=north, south_in=1e9, demand=demand)
        (below,) = states
        # M_u + V_u x = 4,612 + 320 x 4' = 5,892 lb-ft (the shear's lever is in it)
        assert below.demand == pytest.approx(4_612.0 + 320.0 * 4.0, abs=0.01)
        assert below.capacity == pytest.approx(
            0.6 * 5 * math.sqrt(5000) * width * 144 / 6 / 12, rel=1e-9)
        assert inputs
    # #6 @ 38" on the earth face of a 12" stem, 3" cover: d 8.625, 0.1389 in2/ft
    assert reinforced_flexure_lb_in_per_ft(5000.0, 12.0, 3.0, 0.75, 0.44 * 12 / 38) / 12.0 \
        == pytest.approx(5_340.0, rel=0.001)


def _deck_ctx(ground=None, **structural):
    from types import SimpleNamespace

    plan = SimpleNamespace(project=SimpleNamespace(
        site=SimpleNamespace(ground_snow_load_psf=ground)))
    return SimpleNamespace(plan=plan, preferences=SimpleNamespace(
        structural=SimpleNamespace(**structural), stated_bases=()))


def test_a_deck_in_snow_is_incomplete_until_the_house_says_why() -> None:
    """The engine excludes no snow on anyone's behalf. ASCE 7-16 §2.4.1 adds it to the live load
    (note §20: 10 + 30 + 30 = 70 psf against the 50 graded), so any ground snow is a missing
    input until the house says the two are never together, or that its decks carry none."""
    from typehaus.engineering import fingerprint
    from typehaus.engineering.deck_snow import deck_basis_text, with_deck_snow
    from typehaus.engineering.item import EngineeringRecord, LimitState, Quantity, Status

    beam = EngineeringRecord(
        item_id="glulam_beam/B-1", kind="glulam_beam", key="B-1", status=Status.OK,
        inputs=(Quantity("depth", 12.0, "in"),),
        limit_states=(LimitState("bending", 9, 10, "psi", "x"),))
    snows = {"deck_snow_psf": 35.0, "deck_balanced_snow_psf": 42.0}

    silent = with_deck_snow(beam, _deck_ctx(**snows))
    assert silent.status is Status.INCOMPLETE and silent.bases == ()
    assert "42 psf" in silent.missing[0] and "deck_snow_excluded" in silent.missing[0]
    assert with_deck_snow(beam, _deck_ctx()).status is Status.INCOMPLETE      # no snow stated
    # the joist table's screen is not a design snow: it never stands in for the ground snow
    screened = with_deck_snow(beam, _deck_ctx(ground=100.0, deck_snow_psf=35.0))
    assert screened.status is Status.INCOMPLETE and "100 psf" in screened.missing[0]
    assert with_deck_snow(beam, _deck_ctx(deck_snow_psf=35.0)).status is Status.INCOMPLETE

    light = with_deck_snow(beam, _deck_ctx(ground=5.0))
    assert light.status is Status.INCOMPLETE and "D + 0.75L + 0.75S" in light.missing[0]
    assert all(f"deck_snow_{way}" in light.missing[0] for way in ("not_concurrent", "excluded"))
    assert "enough for snow up to 40 psf" in light.missing[0]
    assert with_deck_snow(beam, _deck_ctx(ground=0.0)).status is Status.OK
    apart = with_deck_snow(beam, _deck_ctx(ground=40.0, deck_snow_not_concurrent="Shovelled."))
    assert apart.status is Status.OK and apart.bases[0].statement == "Shovelled."
    heavy = with_deck_snow(beam, _deck_ctx(ground=41.0, deck_snow_not_concurrent="Shovelled."))
    assert heavy.status is Status.INCOMPLETE and "over the 40 psf" in heavy.missing[0]
    assert "not_concurrent" not in heavy.missing[0]

    reason = "Elevated and wind-swept."
    ctx = _deck_ctx(**snows, deck_snow_excluded=reason)
    stated = with_deck_snow(beam, ctx)
    assert stated.status is Status.OK and [b.statement for b in stated.bases] == [reason]
    # the ratio is the same and the statement is not: each is what a seal was put on
    assert silent.ratio == apart.ratio == stated.ratio
    assert len({fingerprint(r) for r in (beam, apart, heavy, stated)}) == 4
    text = deck_basis_text(ctx)
    for fragment in ("40 psf live + 10 psf dead", "42 psf", "35 psf", reason):
        assert fragment in text
    assert "owner" not in deck_basis_text(_deck_ctx(**snows))


def test_a_glulam_that_lifts_off_a_bearing_says_what_closes_it(catlin_ctx, monkeypatch) -> None:
    from typehaus.engineering import balcony_loads
    from typehaus.engineering.glulam_beam import compute
    from typehaus.engineering.item import Status

    monkeypatch.setattr(balcony_loads, "least_reactions", lambda *_: (-723.0, 500.0))
    record = compute(catlin_ctx.engineering.context)[0]
    assert record.status is Status.INCOMPLETE
    for words in ("723 lb", "is not read here", "shorten that overhang", "have the engineer"):
        assert words in record.missing[0]


def test_every_record_under_a_decks_gravity_load_answers_for_its_snow(monkeypatch) -> None:
    """Each kind that reads the 40 + 10 psf, or a column's share of it, and only where it does."""
    from types import SimpleNamespace as NS

    from typehaus.engineering import pier_basis
    from typehaus.engineering.deck_snow import carries_deck
    from typehaus.engineering.item import EngineeringRecord, Quantity, Status

    elements = {"FS-DECK": NS(service="deck"), "FS-1": NS(service="floor"),
                "PT-1": NS(supported_by="W-1"), "PT-2": NS(supported_by="W-2")}
    monkeypatch.setattr(pier_basis, "cast_piers", lambda ctx: [
        NS(tag="PT-1", deck_live_effective_lb=900.0), NS(tag="PT-2", deck_live_effective_lb=0.0)])
    ctx = NS(plan=NS(by_tag=elements.get))

    def carries(kind, key, *tags, inputs=()):
        return carries_deck(EngineeringRecord(
            item_id=f"{kind}/{key}", kind=kind, key=key, status=Status.OK,
            element_tags=tags, inputs=inputs), ctx)

    assert carries("glulam_beam", "B-1") and carries("post_bearing", "PT-9")
    assert carries("deck_post", "PT-1") and not carries("deck_post", "PT-2")
    assert carries("retaining_wall", "W-1") and not carries("retaining_wall", "W-2")
    assert carries("girder_footing", "FT-1", "FS-DECK")
    assert not carries("girder_footing", "FT-1", "FS-1")
    assert carries("lateral_system", "RF-1", inputs=(Quantity("PT-1.deck_live", 900.0, "lb"),))
    assert not carries("lateral_system", "RF-1") and not carries("deck_tie", "FS-DECK")
