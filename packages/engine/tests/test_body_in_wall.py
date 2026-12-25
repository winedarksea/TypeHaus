"""``advisory.body_in_wall``: a floor-standing body pushed into a wall is reported."""

from __future__ import annotations

from _box_plan import box_library, box_plan
from _helpers import check_context

from typehaus.checks.advisory.body_in_wall import body_in_wall
from typehaus.findings import Result
from typehaus.model import (
    Fixture,
    FixtureType,
    Mount,
    MountKind,
    Room,
    RoughOpening,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import Occupancy
from typehaus.model.refs import from_node
from typehaus.resolve import resolve

TUB = FixtureType(tag="FX-TUB", name="Tub", footprint=(inch(60), inch(30)), height=inch(20))
FACE_IN = 2.75  # the south wall's room face: a 5 1/2" stud wall on its centreline


def _grade(back_in: float, *more, **fixture):
    """A tub whose back is ``back_in`` north of the south wall's room face."""
    tub = Fixture(uid="FX00000001", tag="FX-1", type_ref="FX-TUB",
                  mount=Mount(kind=MountKind.FLOOR),
                  position=pt(ft(8), inch(FACE_IN + 15 + back_in)), **fixture)
    room = Room(uid="RM00000001", tag="RM-1", seed=pt(ft(10), ft(7)),
                occupancy=Occupancy.BATHROOM, floor_finish="wood")
    plan = box_plan(room, tub, *more, library=box_library(fixture_types=(TUB,)))
    model, _ = resolve(plan)
    (finding,) = body_in_wall(check_context(model=model))
    return finding


def test_a_tub_against_the_wall_is_clear_and_one_pushed_in_is_not():
    assert _grade(0).result is Result.PASS
    assert _grade(-0.2).result is Result.PASS  # under the 1/4" tolerance
    buried = _grade(-5)
    assert buried.result is Result.ADVISORY and buried.element_tags == ("FX-1", "W-1")
    assert 'stands 5.0" inside W-1' in buried.message
    # The wall its pipes are in is still a wall.
    assert _grade(-5, wall_ref="W-1").result is Result.ADVISORY


def test_a_niche_that_holds_the_body_is_not_a_clash():
    def niche(height):
        return RoughOpening(uid="RO00000001", tag="RO-1", host="W-1", width=inch(62),
                            height=height, sill_height=inch(0),
                            position=from_node("N-1", ft(8) - inch(31)))

    assert _grade(-5, niche(inch(24))).result is Result.PASS
    assert _grade(-5, niche(inch(12))).result is Result.ADVISORY
