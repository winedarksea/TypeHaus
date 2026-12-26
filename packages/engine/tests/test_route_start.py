"""What a selector says in a house with nothing drawn, or nothing drawn where it looks."""

from __future__ import annotations

import json

import pytest
from _sketched_house import sketched_house
from typer.testing import CliRunner


@pytest.fixture()
def route(tmp_path, monkeypatch):
    """``haus route`` on a sketched house with the named trades drawn in it."""
    from typehaus.cli import cmd_route
    from typehaus.cli.app import app

    def run(*args: str, drawn: tuple[str, ...] = ()):
        model = sketched_house(*drawn)
        monkeypatch.setattr(cmd_route, "_load", lambda _house: (tmp_path, model))
        monkeypatch.setattr(cmd_route, "_unconnected_fixtures", lambda _d, _m: ["FX-LAV"])
        return CliRunner().invoke(app, ["route", str(tmp_path), *args])

    return run


def test_a_house_with_nothing_drawn_says_what_to_draw() -> None:
    from typehaus.cli.route_start import what_to_draw

    drain, duct, water = what_to_draw(sketched_house())
    assert drain == ("no drain on main: draw the building drain and a stack or collector "
                     "(PipeRun, system DRAIN) passing 2 ft below to 6 in above main; "
                     "3 fixtures wait")
    assert "2 registers wait" in duct and "3 fixtures wait" in water
    assert what_to_draw(sketched_house("drain", "duct", "supply")) == []


@pytest.mark.parametrize("args", (
    ("--run", "PR-COL"), ("--fixture", "FX-LAV"), ("--unconnected",), ("--tree", "PR-COL"),
    ("--group", "RM-1"), ("--house",), ("--space", "PR-COL")))
def test_every_selector_says_what_to_draw_first(route, args) -> None:
    told = route(*args)
    said = " ".join(told.output.split())
    assert told.exit_code == 1, said
    assert "no drain on main: draw the building drain and a stack or collector" in said


def test_house_with_nothing_drawn_is_not_a_success(route) -> None:
    told = route("--house", "--trades", "supply", "--json", drawn=("drain",))
    assert told.exit_code == 1
    said = json.loads(told.output)["problems"]
    assert said[0].startswith("no supply run is drawn") and "3 fixtures wait" in said[1]
    # A scope that is only empty of the runs that are drawn stays a success.
    assert route("--house", "--storey", "main", drawn=("drain",)).exit_code == 0


def test_a_floor_with_a_drain_is_not_told_to_draw_one(route) -> None:
    assert "draw" not in route("--run", "NOT-A-RUN", drawn=("drain", "duct", "supply")).output
