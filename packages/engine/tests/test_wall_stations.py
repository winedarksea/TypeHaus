"""Which dimension string gives each inside wall of a floor plan."""

from __future__ import annotations

from types import SimpleNamespace

from typehaus.emit.draw.floor_sheet.wall_stations import side_strings

IN = 0.0254
FACES = (0.0, 480 * IN, 0.0, 360 * IN)
OUT = {"S": -30.0, "N": 390.0}


def _wall(x: float, y0: float, y1: float) -> SimpleNamespace:
    """A north-south 2x4 wall whose west stud face is at ``x``, inches."""
    x0, x1, y0, y1 = (v * IN for v in (x, x + 3.5, y0, y1))
    studs = SimpleNamespace(function="structure", polygon=[(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    middle = (x0 + x1) / 2
    return SimpleNamespace(axis=((middle, y0), (middle, y1)), layers=[studs])


def _inches(chain: list[float]) -> list[int]:
    return [round(v / IN) for v in chain]


def test_each_wall_goes_to_the_string_it_stands_nearer() -> None:
    strings = side_strings([_wall(120, 0, 170), _wall(200, 190, 360)], [], FACES, OUT)
    assert _inches(strings["S"].chain) == [0, 120, 480]
    assert _inches(strings["N"].chain) == [0, 200, 480]


def test_walls_under_a_foot_apart_never_share_a_string() -> None:
    long, short = _wall(120, 0, 170), _wall(126, 0, 60)
    strings = side_strings([long, short], [], FACES, OUT)
    assert _inches(strings["S"].chain) == [0, 120, 480]
    assert _inches(strings["N"].chain) == [0, 126, 480]   # there is room for it on the far side
    alone = side_strings([long, short], [], FACES, {"S": OUT["S"]})
    assert [_inches(own) for own in alone["S"].alone] == [[0, 126]]


def test_separate_walls_two_inches_apart_each_have_their_own_figure() -> None:
    long, short = _wall(120, 0, 170), _wall(118, 220, 300)
    strings = side_strings([long, short], [], FACES, {"S": OUT["S"]})
    assert _inches(strings["S"].chain) == [0, 120, 480]
    assert [_inches(own) for own in strings["S"].alone] == [[0, 118]]
    assert not strings["S"].steps


def test_a_wall_of_two_stud_sizes_is_one_station_and_a_step() -> None:
    strings = side_strings([_wall(120, 0, 100), _wall(118, 100, 160)], [], FACES, OUT)
    assert _inches(strings["S"].chain) == [0, 120, 480]
    (step,) = strings["S"].steps
    assert _inches([step.near, step.far, step.where, step.length]) == [118, 120, 100, 100]
    assert step.way == -1   # toward the run whose face is set back


def test_a_short_wall_is_placed() -> None:
    strings = side_strings([_wall(120, 0, 8)], [], FACES, OUT)
    assert _inches(strings["S"].chain) == [0, 120, 480]
