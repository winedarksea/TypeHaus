"""A profile is data, and the engine refuses what it cannot answer for."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest
from _helpers import HOUSES, copy_house

from typehaus.checks import build_context
from typehaus.checks.permit import evaluate_permit_checklist
from typehaus.checks.registry import CheckReport
from typehaus.checks.soil import governing_frost_depth_in
from typehaus.findings import HouseInputError
from typehaus.jurisdictions import (
    UnknownProfile,
    UnsupportedEdition,
    get_profile,
    register_profile,
)
from typehaus.jurisdictions.minnesota import MN_2020
from typehaus.model.project import Site
from typehaus.preferences import load_preferences, resolve_profile
from typehaus.quantities import ft, inch
from typehaus.source import load_plan


def test_a_checklist_with_nothing_that_must_pass_keeps_the_permit_gate_shut() -> None:
    staged = tuple(replace(spec, blocking=False) for spec in MN_2020.permit_items)
    for items in ((), staged):
        checklist = evaluate_permit_checklist(
            CheckReport(findings=[]), replace(MN_2020, permit_items=items))
        assert not checklist.ok and not checklist.sealed
        assert "lists no permit requirement" in next(
            item.detail for item in checklist.items if item.label == "Permit checklist")


@pytest.mark.parametrize("field, value", [
    ("nec_edition", "2023 NEC"), ("irc_year", 2021), ("asce7_edition", "7-22")])
def test_a_profile_naming_an_edition_no_rule_is_read_from_is_refused(field, value) -> None:
    with pytest.raises(UnsupportedEdition, match=f"{field}.*{value}"):
        register_profile(replace(MN_2020, name="elsewhere", **{field: value}))
    with pytest.raises(UnknownProfile):
        get_profile("elsewhere")


_PLACE = """
extends = "mn-2020"
name = "river-city"
[values]
frost_depth_in = 50
seismic_design_category = "C"
[climate]
window_u_max = 0.25
[[permit_items]]
label = "Tree preservation"
check_ids = ["code.R311_6_hallway_width"]
"""


def test_a_house_extends_a_place_with_values_and_checklist_lines(tmp_path) -> None:
    (tmp_path / "preferences.toml").write_text('[project]\njurisdiction = "mn-2020"')
    (tmp_path / "jurisdiction.toml").write_text(_PLACE)
    preferences = load_preferences(tmp_path)
    place = resolve_profile(preferences)
    assert (place.name, place.frost_depth_in, place.seismic_design_category) == (
        "river-city", 50, "C")
    assert place.climate == replace(MN_2020.climate, window_u_max=0.25)
    assert place.permit_items[:-1] == MN_2020.permit_items
    assert place.permit_items[-1].label == "Tree preservation"
    assert place.deferral_rule == MN_2020.deferral_rule
    assert not place.seismic_basis  # the state's reason is for the state's category
    assert resolve_profile(preferences, "river-city") is place
    assert resolve_profile(preferences, "mn-2020") is MN_2020


def test_the_deepest_stated_frost_depth_governs(tmp_path) -> None:
    (tmp_path / "preferences.toml").write_text("")
    (tmp_path / "jurisdiction.toml").write_text(
        _PLACE.replace("frost_depth_in = 50", "frost_depth_in = 12"))
    assert resolve_profile(load_preferences(tmp_path)).frost_depth_in == 42

    def governing(site_in, profile):
        site = Site(lat=45, lon=-93, elevation=ft(0),
                    frost_depth=None if site_in is None else inch(site_in))
        return governing_frost_depth_in(
            SimpleNamespace(project=SimpleNamespace(site=site)), profile)

    none_stated = replace(MN_2020, frost_depth_in=None)
    assert [governing(d, MN_2020) for d in (None, 12, 60)] == [42, 42, pytest.approx(60)]
    assert governing(36, none_stated) == pytest.approx(36)
    assert governing(None, none_stated) is None


@pytest.mark.parametrize(("was", "now", "said"), [
    ("frost_depth_in", "frost_depth", "[values]: unknown key frost_depth; did you mean"),
    ("frost_depth_in = 50", 'nec_edition = "2023"', "[values]: unknown key nec_edition"),
    ("frost_depth_in = 50", 'edition = "2024 IRC"', "[values]: unknown key edition"),
    ('"C"', "3", "[values] seismic_design_category: expected a string"),
    ('extends = "mn-2020"', "", "missing extends"),
    ('extends = "mn-2020"', 'extends = "wi"', "extends: unknown jurisdiction profile 'wi'"),
    ('name = "river-city"', 'name = "mn-2020"', "name: 'mn-2020' is a shipped place"),
    ('label = "Tree preservation"', f'label = "{MN_2020.permit_items[0].label}"',
     "[[permit_items]] entry 1: the checklist already has a line"),
    ('["code.R311_6_hallway_width"]', "[]", "[[permit_items]] entry 1: check_ids"),
])
def test_a_place_the_engine_cannot_use_is_refused(tmp_path, was, now, said) -> None:
    (tmp_path / "jurisdiction.toml").write_text(_PLACE.replace(was, now))
    with pytest.raises(HouseInputError) as exc:
        load_preferences(tmp_path)
    assert str(exc.value).startswith("jurisdiction.toml")
    assert said in str(exc.value)


def test_a_house_stages_only_what_its_place_lets_it(tmp_path) -> None:
    def staged(check_id: str, why: str = "the utility has not said"):
        (tmp_path / "preferences.toml").write_text(f'[checks.staged]\n"{check_id}" = "{why}"')
        return resolve_profile(load_preferences(tmp_path))

    assert set(MN_2020.stageable) <= MN_2020.permit_check_ids()
    house = staged("electrical.panel_sccr")
    assert house.permit_check_ids() == MN_2020.permit_check_ids() - {"electrical.panel_sccr"}
    assert house.permit_exclusions[-1] == ("electrical.panel_sccr", "the utility has not said")
    # The line it alone answered goes with it; the surge line keeps its other check.
    assert len(house.permit_items) == len(MN_2020.permit_items) - 1
    assert len(staged("electrical.spd_nominal_discharge").permit_items) == len(
        MN_2020.permit_items)
    with pytest.raises(HouseInputError, match="code.R311_7_stair_geometry cannot be staged"):
        staged("code.R311_7_stair_geometry")
    with pytest.raises(HouseInputError, match="say why beside electrical.panel_sccr"):
        staged("electrical.panel_sccr", "")


def test_the_two_files_must_name_one_place(tmp_path) -> None:
    (tmp_path / "preferences.toml").write_text('[project]\njurisdiction = "mn-2024"')
    (tmp_path / "jurisdiction.toml").write_text(_PLACE)
    with pytest.raises(HouseInputError, match="jurisdiction.toml makes 'river-city'"):
        load_preferences(tmp_path)


def test_the_checks_run_under_the_house_s_own_place(tmp_path) -> None:
    house = copy_house(HOUSES / "empty", tmp_path / "house")
    (house / "jurisdiction.toml").write_text(_PLACE)
    plan = load_plan(house).plan
    ctx, _findings = build_context(plan, house)
    assert ctx.profile.name == "river-city"
    (house / "jurisdiction.toml").write_text(_PLACE.replace("hallway_width", "nothing"))
    with pytest.raises(HouseInputError, match="no check is named code.R311_6_nothing"):
        build_context(plan, house)
