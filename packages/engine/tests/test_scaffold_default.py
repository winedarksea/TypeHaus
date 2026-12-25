"""`haus new`'s default template still scaffolds a house that loads and resolves.

Split out of the `slow` ``test_scaffold_m2`` and left unmarked: the one starter smoke the
standard gate keeps, since a broken template is what every new house starts from.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from typehaus.cli.scaffold import scaffold_house
from typehaus.resolve import resolve
from typehaus.source import load_plan


def test_default_scaffold_builds_and_resolves(tmp_path: Path):
    house = tmp_path / "myhouse"
    created = scaffold_house(house, "My House")
    assert (house / "brief.md") in created
    assert (house / "preferences.toml") in created
    manifest = (house / "plan" / "manifest.py").read_text()
    assert manifest.count('name="My House"') == 2  # the project and its building
    preferences = (house / "preferences.toml").read_text()
    assert "staged" not in preferences and "permit gate" not in preferences  # the starter's own
    assert "\n[acoustics]\n" in preferences and "fortified_roof" in preferences
    result = load_plan(house)
    assert result.ok, [f.message for f in result.findings if f.severity.value == "error"]
    model, _ = resolve(result.plan)
    assert model.walls and model.rooms


pytestmark = pytest.mark.slow
