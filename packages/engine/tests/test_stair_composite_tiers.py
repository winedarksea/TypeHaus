"""Broad exterior tiers have a close-spaced carriage and a separate wear-board order."""

from types import SimpleNamespace

import pytest

from typehaus.model.spatial import Stair
from typehaus.quantities import ft, inch, pt
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.stairs.dispatch import _resolve_stair
from typehaus.resolve.stairs.winder import _winder_stair_members
from typehaus.takeoff.framing import framing_takeoff, sheet_goods_takeoff
from typehaus.takeoff.stairs import stair_finish_takeoff, stair_tread_takeoff


def _tiers(**overrides):
    spec = dict(
        uid="TESTTIER01", tag="ST-TIERS", from_storey="main", to_storey="main",
        start=pt(ft(20), ft(40)), width=ft(6), run_direction="x", run_reversed=True,
        base_elevation=inch(-34), top_elevation=ft(0), tread_depth=inch(24),
        nosing_depth=inch(0), stringer_spacing=inch(12), tread_thickness=inch(1),
        material="kdat", tread_material="composite-deck",
    )
    spec.update(overrides)
    return Stair(**spec)


def _resolve(stair):
    storey = SimpleNamespace(tag="main", elevation=ft(0))
    plan = SimpleNamespace(storey=lambda tag: storey, storeys=[storey],
                           storey_elements=lambda tag: [stair],
                           all_elements=lambda: [stair], standard=lambda _cls: None,
                           library=SimpleNamespace(materials=[]),
                           by_tag=lambda tag: stair if tag == stair.tag else None)
    model = ResolvedModel(plan)
    resolved, findings = _resolve_stair(model, stair, "main")
    if resolved is not None:
        model.stairs.append(resolved)
    return model, findings


@pytest.mark.parametrize("direction", ["x", "y"])
@pytest.mark.parametrize("reversed_run", [True, False])
def test_maximum_stringer_spacing_and_finished_rises(direction, reversed_run):
    model, findings = _resolve(_tiers(run_direction=direction, run_reversed=reversed_run,
                                      width=inch(73)))
    assert not findings
    stair = model.stairs[0]
    strings = [m for m in stair.members if m.category == "stringer"]
    axis = 1 if direction == "x" else 0
    stations = sorted(m.p0[axis] for m in strings)
    assert len(strings) == 8  # ceil(73 / 12) bays + both end members
    # The two end members sit inside the width, inset half a ply each.
    assert stations[-1] - stations[0] == pytest.approx(inch(73 - 1.5).meters)
    assert max(b - a for a, b in zip(stations, stations[1:], strict=False)) <= inch(12).meters
    assert {m.material for m in strings} == {"kdat"}
    treads = sorted((m for m in stair.members if m.category == "tread"),
                     key=lambda m: m.z1_m)
    assert len(treads) == 4
    assert {m.material for m in treads} == {"composite-deck"}
    surfaces = [stair.base_elevation_m, *(m.z1_m for m in treads),
                stair.arrival_elevation_m]
    assert [b - a for a, b in zip(surfaces, surfaces[1:], strict=False)] == pytest.approx(
        [inch(34).meters / 5] * 5)
    for tread in treads:
        section = cross_section(tread.profile)
        assert section.depth_m == pytest.approx(inch(1).meters)
        assert section.width_m == pytest.approx(inch(24).meters)
    assert all(m.z1_end_m == pytest.approx(-inch(1).meters) for m in strings)


def test_composite_tiers_bill_area_once_and_keep_framing_separate():
    model, findings = _resolve(_tiers())
    assert not findings
    finish = stair_finish_takeoff(model)[0]
    assert finish["tread_material"] == "composite-deck"
    assert finish["tread_run_in"] == 24
    assert finish["tread_area_sqft"] == 48  # four tiers, each 6 x 2 feet
    # By the piece, never by the sheet: a wear surface is not a 4x8 panel.
    assert not sheet_goods_takeoff(model)
    [pieces] = stair_tread_takeoff(model)
    assert (pieces["material"], pieces["use"], pieces["pieces"]) == ("composite-deck", "tread", 4)
    assert (pieces["thickness_in"], pieces["width_in"], pieces["length_in"]) == (1, 24, 72)
    assert pieces["area_sqft"] == 48 and pieces["supply"] == "purchased"
    lumber = framing_takeoff(model)
    assert sum(row["pieces"] for row in lumber) == 7
    assert {row["material"] for row in lumber} == {"kdat"}
    assert all(row["profile"] == "2x12" for row in lumber)


def test_unset_options_preserve_two_stringers_and_lumber_treads():
    model, findings = _resolve(_tiers(stringer_spacing=None, tread_material=None,
                                      tread_thickness=None))
    assert not findings
    stair = model.stairs[0]
    assert len([m for m in stair.members if m.category == "stringer"]) == 2
    treads = [m for m in stair.members if m.category == "tread"]
    assert {m.profile for m in treads} == {"deck 24x1.5"}
    assert {m.material for m in treads} == {"kdat"}
    assert not sheet_goods_takeoff(model)
    assert sum(row["pieces"] for row in framing_takeoff(model)) == 6


@pytest.mark.parametrize("name", ["stringer_spacing", "tread_thickness"])
@pytest.mark.parametrize("value", [inch(0), inch(-1)])
def test_nonpositive_support_or_board_dimensions_report_integrity(name, value):
    model, findings = _resolve(_tiers(**{name: value}))
    assert not model.stairs
    assert findings[0].check_id == "integrity.stair_geometry"


def test_stringer_spacing_lays_out_a_winder_straight_flight():
    """A winder's straight flight takes ``stringer_spacing`` and the stringer's own stock."""
    stair = _tiers(layout="right_angle_winder", winder_count=3, turn_direction="right",
                   width=ft(3), stringer_spacing=inch(18),
                   stringer_profile="1.75x11.875 LSL")
    members = _winder_stair_members(stair, 0.0, 0.0, 0.0, 16, inch(7.5).meters,
                                    inch(10).meters, inch(11).meters, inch(1).meters)
    strings = [m for m in members if m.category == "stringer"]
    assert len(strings) == 3
    assert {m.profile for m in strings} == {"1.75x11.875 LSL"}
    assert strings[0].z1_m - strings[0].z0_m == pytest.approx(  # plumb, on a 7.5:10 rake
        inch(11.875 * 1.25).meters)


def test_shared_trex_product_dimensions_and_catalog_registration():
    from typehaus.emit.draw.palette import DETAIL_FILL, DETAIL_HATCH
    from typehaus.library import (
        ALL_MATERIALS,
        TREX_ENHANCE_BASICS,
        TREX_ENHANCE_BASICS_BOARD_WIDTH,
        TREX_ENHANCE_BASICS_DECK_LAYER,
        TREX_ENHANCE_BASICS_STAIR_SUPPORT_SPACING,
    )

    assert TREX_ENHANCE_BASICS.finish == "composite-deck-board"
    assert "Tide Pool" in TREX_ENHANCE_BASICS.name
    assert TREX_ENHANCE_BASICS in ALL_MATERIALS
    assert sum(m.tag == "trex-enhance-basics" for m in ALL_MATERIALS) == 1
    assert any(m.tag == "composite-deck" for m in ALL_MATERIALS)
    assert TREX_ENHANCE_BASICS_DECK_LAYER.material_ref == TREX_ENHANCE_BASICS.tag
    assert TREX_ENHANCE_BASICS_DECK_LAYER.thickness.inches == pytest.approx(0.94)
    assert TREX_ENHANCE_BASICS_BOARD_WIDTH.inches == pytest.approx(5.5)
    assert TREX_ENHANCE_BASICS_STAIR_SUPPORT_SPACING.inches == pytest.approx(9)
    # Tide Pool is its own colour, so the detail fill follows the Material, not the generic deck.
    assert DETAIL_FILL["trex-enhance-basics"] == TREX_ENHANCE_BASICS.color
    assert DETAIL_HATCH["trex-enhance-basics"] == DETAIL_HATCH["composite-deck"]


def test_stringer_tape_follows_notches_and_is_not_a_sheet():
    from typehaus.takeoff.member_protection import member_protection_takeoff

    model, findings = _resolve(_tiers(width=inch(36), tread_depth=inch(11),
                                     tread_thickness=inch(0.94), stringer_spacing=inch(9),
                                     top_protection="butyl-tape"))
    assert not findings
    [row] = member_protection_takeoff(model)
    assert row == dict(material="butyl-tape", scope="stair", width_in=1.5,
                       count=5, length_ft=29.7, tags=["ST-TIERS"])
    assert not sheet_goods_takeoff(model)
    assert member_protection_takeoff(_resolve(_tiers())[0]) == []


@pytest.mark.parametrize("overrides", [{"carriage": "box"}, {"carriage": "cast"},
                                        {"layout": "right_angle_winder"}])
def test_tape_requires_a_supported_carriage(overrides):
    with pytest.raises(ValueError, match="top_protection requires a straight stringer stair"):
        _tiers(top_protection="butyl-tape", **overrides)
