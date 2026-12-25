"""What a new author's mistakes say: one line naming the file or flag, never a traceback."""

from __future__ import annotations

import json
from dataclasses import fields

import pytest
from _helpers import HOUSES, copy_house
from typer.testing import CliRunner

from typehaus.checks.registry import Preferences
from typehaus.cli.app import app
from typehaus.findings import HouseInputError
from typehaus.preferences import (
    FramingPreferences,
    MepPreferences,
    PlumbingPreferences,
    StructuralPreferences,
    load_preferences,
)


@pytest.fixture
def house(tmp_path):
    return copy_house(HOUSES / "empty", tmp_path / "house")


def _refusal(*args: object) -> str:
    result = CliRunner().invoke(app, [str(arg) for arg in args])
    assert result.exit_code == 2, result.output
    return result.output


def test_new_refuses_a_directory_that_holds_something(house) -> None:
    before = {p: p.read_bytes() for p in house.rglob("*") if p.is_file()}
    result = CliRunner().invoke(app, ["new", str(house), "--template", "empty"])
    assert result.exit_code == 1
    assert "exists and is not an empty directory" in result.output
    assert {p: p.read_bytes() for p in house.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize("command", ["check", "permit-check"])
def test_the_house_names_its_own_jurisdiction(house, command) -> None:
    """Both commands used to pass the engine default as though it were an explicit flag."""
    prefs = house / "preferences.toml"
    prefs.write_text(prefs.read_text().replace('"mn-2020"', '"wi-2024"'))
    assert "unknown jurisdiction profile 'wi-2024'" in _refusal(command, house)


def test_the_places_coverage_statement_can_be_read(house) -> None:
    result = CliRunner().invoke(app, ["permit-check", str(house), "--coverage"])
    assert result.exit_code == 0 and result.output.startswith("mn-2020: ")
    assert "hallway width" in " ".join(result.output.split())


def _other_value(field, default):
    if "str" in field.type:
        return "other"
    if field.type == "dict":
        return {"key": 1.5}
    return (default or 0.0) + 1.25


def test_every_preference_comes_back_from_the_file(tmp_path) -> None:
    """Seven fields used to be declared, authored and never read."""
    tables = {"framing": FramingPreferences, "plumbing": PlumbingPreferences,
              "mep": MepPreferences, "structural": StructuralPreferences}
    expected = {name: {f.name: _other_value(f, getattr(cls(), f.name)) for f in fields(cls)}
                for name, cls in tables.items()}
    expected["envelope"] = {f.name: _other_value(f, getattr(Preferences(), f.name))
                            for f in fields(Preferences)
                            if f.type.startswith("float") and f.name != "min_partition_stc"}
    lines = []
    for name, values in expected.items():
        lines.append(f"[{name}]")
        lines += [f"{key} = " + ("{ key = 1.5 }" if isinstance(value, dict)
                                 else json.dumps(value)) for key, value in values.items()]
    (tmp_path / "preferences.toml").write_text("\n".join(lines))
    read = load_preferences(tmp_path)
    for name, values in expected.items():
        held = read if name == "envelope" else getattr(read, name)
        assert {key: getattr(held, key) for key in values} == values


@pytest.mark.parametrize(("text", "said"), [
    ("[envelop]\nwindow_u = 0.2", "unknown key envelop; did you mean envelope?"),
    ("[framing]\nmodule = 24", "[framing]: unknown key module; did you mean module_in?"),
    ("[check]\nsuppress = []", "unknown key check; did you mean checks?"),
    ('[envelope]\nach50 = "2.5"', "[envelope] ach50: expected a number, got '2.5'"),
    ('[checks]\nsuppress = "code.x"', "[checks] suppress: expected a list of strings"),
    ('[[underlay]]\npath = "a.png"\nstorey = "main"',
     "[[underlay]] entry 1: missing width_m, height_m"),
    ("[print.review_stamp]\nwidth_in = 5", "[print.review_stamp]: missing height_in"),
    ("framing = 3", "framing: expected a table"),
    ('[[stated_basis]]\napplies_to = ["glulam_beam"]\nsubject = "x"',
     "[[stated_basis]] entry 1: missing statement"),
    *((f"[structural]\n{key} = {value}", f"[structural] {key}: must be a finite number above 0")
      for key, value in (("retaining_backfill_step_ft", 0), ("retaining_backfill_step_ft", -1.0),
                         ("retaining_lean_wall_width_in", 0.0),
                         ("retaining_lean_wall_fc_psi", "nan"),
                         ("deck_balanced_snow_psf", 0))),
    ("not toml", "Expected '='"),
])
def test_a_preference_the_engine_cannot_use_is_refused(tmp_path, text, said) -> None:
    (tmp_path / "preferences.toml").write_text(text)
    with pytest.raises(HouseInputError) as exc:
        load_preferences(tmp_path)
    assert str(exc.value).startswith("preferences.toml")
    assert said in str(exc.value)


@pytest.mark.parametrize("flag", ["--item", "--fingerprint"])
def test_an_engineering_item_the_house_does_not_have_is_refused(house, flag) -> None:
    result = CliRunner().invoke(app, ["engineering", str(house), flag, "rafter/NOPE"])
    assert result.exit_code == 1
    assert "rafter/NOPE: no such engineering item" in result.output


@pytest.mark.parametrize("command", [
    ("takeoff",), ("tasks",), ("schedule",), ("order", "--brand", "IKEA"), ("bids", "--all")])
def test_a_malformed_price_file_reads_the_same_everywhere(house, command) -> None:
    (house / "prices.toml").write_text("[lumbr]\nstud = 3\n")
    assert "prices.toml: unknown section(s) ['lumbr']" in _refusal(command[0], house, *command[1:])


def test_a_malformed_tasks_file_is_a_house_input_error_for_a_packet(tmp_path) -> None:
    from typehaus.cli.packets import check_packet_name

    (tmp_path / "tasks.toml").write_text("not toml")
    with pytest.raises(HouseInputError):
        check_packet_name("all", tmp_path)
