"""What a new author's mistakes say: one line naming the file or flag, never a traceback."""

from __future__ import annotations

import pytest
from _helpers import HOUSES, copy_house
from typer.testing import CliRunner

from typehaus.cli.app import app


@pytest.fixture
def house(tmp_path):
    return copy_house(HOUSES / "empty", tmp_path / "house")


def _refusal(*args: object) -> str:
    result = CliRunner().invoke(app, [str(arg) for arg in args])
    assert result.exit_code == 2, result.output
    return result.output


@pytest.mark.parametrize("command", ["check", "permit-check"])
def test_the_house_names_its_own_jurisdiction(house, command) -> None:
    """Both commands used to pass the engine default as though it were an explicit flag."""
    prefs = house / "preferences.toml"
    prefs.write_text(prefs.read_text().replace('"mn-2020"', '"wi-2024"'))
    assert "unknown jurisdiction profile 'wi-2024'" in _refusal(command, house)
