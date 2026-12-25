"""A profile is data, and the engine refuses what it cannot answer for."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest
from _helpers import HOUSES, copy_house

from typehaus.checks import build_context
from typehaus.checks.permit import PermitChecklist, evaluate_permit_checklist
from typehaus.checks.registry import CheckReport, book_of
from typehaus.checks.soil import frost_depth_basis, governing_frost_depth_in
from typehaus.emit.draw.issue_status import open_items
from typehaus.emit.draw.schedules.cover_data import code_rows
from typehaus.findings import HouseInputError, Result, passed
from typehaus.findings import unknown as unknown_finding
from typehaus.jurisdictions import (
    UnknownProfile,
    UnsupportedEdition,
    get_profile,
    register_profile,
)
from typehaus.jurisdictions.minnesota import MN_2020
from typehaus.jurisdictions.model_2018 import MODEL_2018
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


def _reviewed(place, unknown=(), silent=(), aside=()) -> PermitChecklist:
    """``place``'s checklist where every check its books hold passes, but for the ones named."""
    ids = sorted({check for spec in place.permit_items for check in spec.check_ids})
    skipped = tuple((i, book_of(i)) for i in ids if book_of(i) and book_of(i) not in place.books)
    ran = [i for i in ids if i not in dict(skipped) and i not in silent]
    return evaluate_permit_checklist(CheckReport(
        findings=[finding(i, "said") for i in ran if i not in aside
                  for finding in ((unknown_finding if i in unknown else passed),)],
        suppressed=[unknown_finding(i, "said") for i in aside],
        ran=tuple(ran), not_run=skipped), place)


_DRAIN, _MIXED = "code.R405_1_foundation_drainage", "Foundation drainage and waterproofing"


def test_a_line_only_an_unadopted_book_would_answer_prints_open_and_does_not_block() -> None:
    checklist = _reviewed(MODEL_2018)
    lines = {item.label: item for item in checklist.items}
    assert checklist.ok and open_items(checklist).unresolved == ()
    for label in ("Passive radon control system", _MIXED):
        line = lines[label]
        assert (line.result, line.blocking) == (Result.UNKNOWN, False)
        assert line.detail == (
            "not graded here: model-2018 does not adopt another state's own rules")
        name = f"{line.name} ({line.detail})"
        assert name in open_items(checklist).other and name in open_items(checklist).set_aside
    assert not any(item.left_out for item in _reviewed(MN_2020).items)


@pytest.mark.parametrize(("other", "said"), [
    ({"unknown": (_DRAIN,)}, "said; not graded here"),
    ({"silent": (_DRAIN,)}, "no evaluable model input; not graded here"),   # never ran
    ({"aside": (_DRAIN,)}, "set aside by the house"),
])
def test_any_other_open_check_on_that_line_blocks_as_before(other, said) -> None:
    checklist = _reviewed(MODEL_2018, **other)
    line, = [item for item in checklist.items if item.label == _MIXED]
    assert line.result is Result.UNKNOWN and line.blocking and not line.left_out
    assert said in line.detail and not checklist.ok


def test_a_place_whose_books_grade_no_blocking_line_keeps_the_gate_shut() -> None:
    radon = tuple(spec for spec in MODEL_2018.permit_items if spec.label.startswith("Passive"))
    checklist = _reviewed(replace(MODEL_2018, permit_items=radon))
    assert not checklist.ok
    assert "lists no permit requirement" in checklist.items[1].detail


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


def _place(tmp_path, text: str):
    (tmp_path / "jurisdiction.toml").write_text(text)
    return resolve_profile(load_preferences(tmp_path))


def test_a_place_outside_every_shipped_one_states_its_own_values(tmp_path) -> None:
    """Hand-read: a shallow frost depth stands, dropped books are gone, and the cover says
    whose code is enforced and that the difference is unread."""
    place = _place(tmp_path, """
extends = "model-2018"
name = "piedmont"
enforced_code = "2021 Piedmont Residential Code"
books = ["irc-2018", "imc-2018", "iecc-2012"]
[values]
frost_depth_in = 18
""")
    assert (place.frost_depth_in, place.frost_depth_note, place.irc_year) == (18, "", 2018)
    assert not place.adopts("upc-2018") and not place.adopts("nec-2026")
    assert not place.nec_edition and not place.nec_base
    assert (place.climate, place.seismic_design_category, place.soil_bearing_psf,
            place.seal_certification, place.locate, place.forms) == (None,) * 5 + ((),)
    cover = {row.label: row.value for row in code_rows(place)}
    assert cover["Place"] == "piedmont"
    assert cover["Building code"] == "2021 Piedmont Residential Code"
    assert cover["Checked"] == (
        "Checked against the 2018 International Residential Code; piedmont enforces the 2021 "
        "Piedmont Residential Code; the differences have not been examined.")
    assert "Place" not in {row.label for row in code_rows(MN_2020)}


def test_a_moved_climate_zone_states_every_limit(tmp_path) -> None:
    limits = ("ceiling_r = 49\nfloor_r = 19\nbasement_wall_r = 10\nslab_r = 10\n"
              "window_u_max = 0.35\ndoor_u_max = 0.35\nwall_u_max = 0.06\n")
    moved = _PLACE.replace("window_u_max = 0.25\n", 'zone = "4A"\n' + limits)
    with pytest.raises(HouseInputError, match="zone '4A' is not mn-2020's zone 6.*ach50_max"):
        _place(tmp_path, moved)
    climate = _place(tmp_path, moved.replace("[[", "ach50_max = 3\n[[", 1)).climate
    assert (climate.zone, climate.neighbour_zone, climate.wall_options) == ("4A", "", ())
    same = _PLACE.replace("window_u_max", 'zone = "6"\nwindow_u_max')
    assert _place(tmp_path, same).climate.neighbour_zone == "7"


def test_the_deepest_stated_frost_depth_governs(tmp_path) -> None:
    (tmp_path / "preferences.toml").write_text("")
    shallow = _place(tmp_path, _PLACE.replace("frost_depth_in = 50", "frost_depth_in = 12"))
    assert shallow.frost_depth_in == 42

    def plan(site_in):
        return SimpleNamespace(project=SimpleNamespace(site=Site(
            lat=45, lon=-93, elevation=ft(0),
            frost_depth=None if site_in is None else inch(site_in))))

    def governing(site_in, profile):
        return governing_frost_depth_in(plan(site_in), profile)

    said = frost_depth_basis(plan(18), shallow)
    assert said.startswith("mn-2020's; the 12\" in jurisdiction.toml was read")
    assert "the site's 18\" was read" in said
    assert "mn-2020's 42\" is shallower" in frost_depth_basis(plan(60), MN_2020)
    assert frost_depth_basis(plan(None), MN_2020) == frost_depth_basis(plan(42), MN_2020) == ""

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
    ('extends = "mn-2020"', 'extends = "wi"', "defines: mn-2020, model-2018. A house anywhere"),
    ("[values]", 'books = ["irc-2018", "ipc-2018"]\n[values]',
     "books: ipc-2018 cannot be added; keep any of irc-2018, imc-2018"),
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
