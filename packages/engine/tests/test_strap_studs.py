"""A cast-in strap takes its double stud where the framing leaves one out, and FAILs without."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest

from typehaus.checks.structural.strap_holdown_embedment import strap_hold_down_embedment
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.strap_studs import backed_m, strap_stud_stations
from typehaus.resolve.model import FramedMember

IN = M_PER_IN


def _wall(*stations: float, y0: float = 0.0):
    """A 10 ft 2x6 wall along x, studs at ``stations`` (inches); its face is y = 2.75 in."""
    def stud(i: int, s: float) -> FramedMember:
        p = (s * IN, y0 * IN)
        return FramedMember("W", f"stud-{i}", "stud", "2x6", p, p, 0.0, 2.4, 2.4,
                            orient=(1.0, 0.0))
    ring = tuple((x * IN, y * IN) for x, y in ((0, -2.75), (120, -2.75), (120, 2.75), (0, 2.75)))
    sole = FramedMember("W", "plate-bottom", "plate", "2x6", (0.0, 0.0), (120 * IN, 0.0),
                        -0.04, 0.0, 3.0)
    members = (sole, *(stud(i, s) for i, s in enumerate(stations)))
    return SimpleNamespace(tag="W", storey="main", axis=((0.0, 0.0), (120 * IN, 0.0)),
                           members=members,
                           layers=(SimpleNamespace(function="structure", polygon=ring),))


def _stations(wall, at: float) -> list[float]:
    found = strap_stud_stations(wall, [(at * IN, 2.75 * IN)], (0.0, 0.0), (1.0, 0.0))
    return [round(s / IN, 3) for s in found]


@pytest.mark.parametrize(("studs", "want"), [
    ((30.0, 50.0), [39.25, 40.75]),   # an empty bay: both studs, about the strap
    ((39.25,), [40.75]),              # half backed: a sister tight to the stud there
    ((40.75,), [39.25]),
    ((39.25, 40.75), []),             # backed already
    ((39.0, 41.0), []),               # no room for one between them: the check FAILs it
])
def test_the_missing_studs_stand_behind_the_strap(studs, want) -> None:
    assert _stations(_wall(*studs), 40.0) == want


def test_a_stud_in_front_of_the_strap_backs_nothing() -> None:
    wall, crossing = _wall(39.25), _wall(40.75, y0=5.5)
    model = SimpleNamespace(walls=[wall, crossing], wall=lambda tag: wall)
    strap = SimpleNamespace(framed_tag="W", leaf_xy=(40 * IN, 2.75 * IN))
    assert backed_m(model, strap) == pytest.approx(1.5 * IN)
    assert _stations(wall, 40.0) == [40.75]


def test_every_catlin_strap_is_backed_and_one_moved_off_its_studs_fails(catlin_model) -> None:
    model = catlin_model
    assert model.embedded_straps
    for strap in model.embedded_straps:
        assert backed_m(model, strap) / IN == pytest.approx(3.0, abs=0.01), strap.tag
    ctx = SimpleNamespace(model=model)
    assert {f.result.name for f in strap_hold_down_embedment(ctx)} == {"PASS"}
    first = model.embedded_straps[0]
    wall = model.wall(first.framed_tag)
    bare = tuple(m for m in wall.members if m.category != "king")
    model.walls[model.walls.index(wall)] = replace(wall, members=bare)
    found = next(f for f in strap_hold_down_embedment(ctx) if first.tag in f.element_tags)
    assert found.result.name == "FAIL" and "double 2x" in found.message
