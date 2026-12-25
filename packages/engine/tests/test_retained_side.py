"""A yard wall with no closed loop names the side its soil stands on (``retained_side``)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import box_library, box_plan, resolved

from typehaus.checks.integrity.retained_side import retained_side
from typehaus.engineering import EngineeringContext
from typehaus.engineering.retaining_basis import _geometry
from typehaus.engineering.retaining_system import _members
from typehaus.engineering.soil import presumptive
from typehaus.engineering.srw_tiers import _face
from typehaus.model import (
    Assembly,
    BarSpec,
    Footing,
    FoundationWall,
    Layer,
    LayerFunction,
    Material,
    Node,
    ReinforcementSpec,
    ft,
    inch,
    pt,
)


def _yard_context(*, centred=False, **fields):
    """An 8" wall running east on a 4' footing set 8" to its left (north), or centred."""
    pour = Assembly(tag="RW", layers=(Layer(name="wall", material_ref="concrete",
                                            thickness=inch(8), function=LayerFunction.STRUCTURE),))
    base = box_library()
    library = base.model_copy(update={
        "materials": (*base.materials, Material(tag="concrete", name="Concrete", r_per_inch=0.1)),
        "assemblies": (*base.assemblies, pour)})
    wall = FoundationWall(uid="WRW0000001", tag="W-RW", start_node="N-RW1", end_node="N-RW2",
                          assembly="RW", top=ft(0), top_elevation=ft(0),
                          bottom_elevation=ft(-6), unbalanced_fill=ft(5),
                          lateral_support="unsupported", **fields)
    plan = box_plan(
        Node(uid="NRW0000001", tag="N-RW1", position=pt(ft(30), ft(0)), open_end=True),
        Node(uid="NRW0000002", tag="N-RW2", position=pt(ft(50), ft(0)), open_end=True),
        wall, Footing(uid="FRW0000001", tag="FT-RW", under="W-RW", width=ft(4), depth=ft(1),
                      offset=None if centred else inch(8)),
        library=library)
    return EngineeringContext(plan=plan, model=resolved(plan), soil_class="GM"), wall


def _yard_wall(**fields):
    return _geometry(*_yard_context(**fields))


def test_an_open_wall_line_that_states_no_side_is_not_guessed() -> None:
    geometry, missing = _yard_wall()
    assert geometry is None
    assert "retained_side" in missing[0]


@pytest.mark.parametrize(("side", "toe_in", "heel_in"),
                         [("north", 12.0, 28.0), ("south", 28.0, 12.0)])
def test_the_stated_side_is_where_the_heel_is(side, toe_in, heel_in) -> None:
    # (48 - 8) / 2 = 20" each way, and the 8" offset moves it north.
    geometry, missing = _yard_wall(retained_side=side)
    assert not missing
    assert geometry.toe_ft * 12.0 == pytest.approx(toe_in)
    assert geometry.heel_ft * 12.0 == pytest.approx(heel_in)


def test_a_side_the_wall_runs_along_is_refused() -> None:
    geometry, missing = _yard_wall(retained_side="east")
    assert geometry is None
    assert "retained_side" in missing[0]


def test_a_side_the_wall_runs_along_is_not_guessed_on_a_centred_footing() -> None:
    """The footing says nothing here, so only the push direction and the tiers need the side."""
    ctx, wall = _yard_context(centred=True, retained_side="east")
    members, missing = _members(ctx, [wall], soil=presumptive("GM"), soil_pcf=120.0)
    assert not members
    assert "retained_side" in missing[0]
    face, basis = _face(ctx, wall, ctx.model.wall("W-RW"))
    assert face is None and "retained_side" in basis


@pytest.mark.parametrize(("side", "face", "count"), [
    (None, "exterior", 0), ("north", "exterior", 0), ("east", "exterior", 0),
    ("south", "exterior", 1), ("south", None, 0)])
def test_a_side_opposite_the_exterior_face_is_reported(side, face, count) -> None:
    """The wall runs east, so its exterior face, and the bars authored on it, are north. A bare
    pour with centred bars has nothing on the wrong face."""
    bars = ReinforcementSpec(bars=(BarSpec(role="vertical", bar=5, spacing=inch(12), face=face),))
    ctx, _ = _yard_context(retained_side=side, reinforcement=bars)
    findings = retained_side(SimpleNamespace(plan=ctx.plan, model=ctx.model))
    assert len(findings) == count
    for finding in findings:
        assert all(word in finding.message for word in ("W-RW", "south", "north"))
        assert "reverse" in finding.fix_hint
