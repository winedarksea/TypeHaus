"""The strip of roof a gable-end truss hands its wall, against hand sums.

A 20' x 14' box, ridge along x, trusses at 24" from the west wall's line. Each end frame is a 2x4
with its outer face on the wall's stud face, 2 1/2" outside that line, so its
centre is 1 3/4" out. 50 psf ground snow: 0.7 x 50 = 35, + 15 dead.

* West, a 16" rake ladder: the next truss is at 24", so L = 25.75" and a = 14.25". The outlookers
  lever the end frame up to (14.25 + 25.75)^2 / (2 x 25.75) = 31.07" = 2.589' x 50 = 129 plf.
* East, flush, where a porch roof in the same plane runs on: the last truss is at 216", the frame
  at 241.75", the deck's edge on the wall's outer face at 243", the porch's first truss inside
  its own wall line at 264.75". Own: 243 - (216 + 241.75) / 2 = 14.125". Porch:
  (264.75 + 241.75) / 2 - 243 = 10.25", its 3" lap over the box's own deck counted once. Together
  24.375", half of the 48.75" from truss to truss: 2.031' x 50 = 102 plf.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from _box_plan import (
    STUD_WALL,
    box_library,
    box_plan,
    box_project,
    box_roof,
    box_shell,
    resolved,
)

from typehaus.checks.structural.header_spans import header_span, wall_role_load
from typehaus.findings import Result
from typehaus.model import (
    Assembly,
    Door,
    DoorType,
    FramingSpec,
    Layer,
    LayerFunction,
    from_node,
    ft,
    inch,
)
from typehaus.model.enums import StructuralRole
from typehaus.model.refs import PublishedReaction
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.truss_gable_load import truss_strips
from typehaus.resolve.header_line_load import header_line_load
from typehaus.resolve.header_loads import LoadIndex

_WALL = STUD_WALL.model_copy(update={"layers": (*STUD_WALL.layers, Layer(
    name="siding", material_ref="wood", thickness=inch(0.5), function=LayerFunction.CLADDING))})
_TRUSSES = Assembly(tag="TRUSSES", layers=(Layer(
    name="truss", material_ref="wood", thickness=inch(11.875), function=LayerFunction.STRUCTURE,
    framing=FramingSpec(member="2x4", roof_frame="truss", spacing=inch(24), chord_member="2x4",
                        web_member="2x4")),))


def _box(role=StructuralRole.BEARING, each=None, porch_pitch=None, **roof):
    """The box, its porch, and a 34" door under the east gable with three 2x4s over it."""
    nodes, walls = box_shell(x=ft(22), width=ft(6), key="P", prefix="P")
    porch = box_roof(uid="RF0000000P", tag="RF-PORCH", bearing_refs=("W-P1", "W-P3"),
                     assembly="TRUSSES", gable_ends=("east",), overhang=ft(1),
                     edge_overhangs=(("west", ft(2)), ("east", ft(0))),
                     **({"pitch": porch_pitch} if porch_pitch else {}))
    door = Door(uid="D000000001", tag="D-1", host="W-2", type_ref="DT",
                position=from_node("N-2", ft(5)), header_spec="3-2x4")
    each = {**{tag: {"structural_role": role} for tag in ("W-2", "W-4")}, **(each or {})}
    plan = box_plan(
        box_roof(**{"assembly": "TRUSSES", "edge_overhangs": (("west", inch(16)), ("east", ft(0))),
                    **roof}),
        *nodes, *walls, porch, door, each=each, project=box_project(ground_snow_load_psf=50.0),
        library=box_library(assemblies=(_WALL, _TRUSSES), door_types=(
            DoorType(tag="DT", width=inch(34), height=ft(7), exterior=True),)))
    return SimpleNamespace(plan=plan, model=resolved(plan))


@pytest.fixture(scope="module")
def box():
    return _box()


def _strips(ctx, tag="RF"):
    roof = next(r for r in ctx.model.roofs if r.tag == tag)
    return {(s.wall, s.edge.roof): s.edge.width_m and s.edge.width_m / M_PER_IN
            for s in truss_strips(ctx.model, roof)}


def _line(ctx, tag):
    index, wall = LoadIndex.of(ctx.plan, ctx.model), ctx.model.wall(tag)
    return header_line_load(ctx, index, wall, index.condition(wall, 1.0, 2.0))


def test_each_gable_wall_takes_its_strip_and_the_roof_that_runs_on(box) -> None:
    assert _strips(box) == {("W-4", "RF"): pytest.approx(31.068, abs=0.001),
                            ("W-2", "RF"): pytest.approx(14.125),
                            ("W-2", "RF-PORCH"): pytest.approx(10.25)}
    west, east = _line(box, "W-4"), _line(box, "W-2")
    assert (west.dead_plf, west.snow_plf) == pytest.approx((38.83, 90.61), abs=0.01)
    assert (east.dead_plf, east.snow_plf) == pytest.approx((30.47, 71.09), abs=0.01)


def test_three_2x4s_read_the_two_ply_row_under_both_strips(box) -> None:
    assert not [f for f in wall_role_load(box) if {"W-2", "W-4"} & set(f.element_tags)]
    [door] = [f for f in header_span(box) if "D-1" in f.element_tags]
    # R602.7(1), "Roof and ceiling", 50 psf, 12': 2-2x4 at 3'-5" on one jack.
    assert door.result is Result.PASS and "3'-5\"" in door.message and "102 plf" in door.message


def test_a_nonbearing_gable_under_a_truss_is_said() -> None:
    said = [f for f in wall_role_load(_box(StructuralRole.NONBEARING))
            if f.result is Result.ADVISORY]
    assert {tag for f in said for tag in f.element_tags} == {"W-2", "W-4"}
    assert all("under a gable-end truss" in f.message for f in said)
    assert any("129 plf" in f.message for f in said)


def test_a_roof_in_another_plane_hands_the_frame_nothing() -> None:
    from typehaus.quantities import Pitch

    assert ("W-2", "RF-PORCH") not in _strips(_box(porch_pitch=Pitch(3, 12)))


def test_a_truss_that_may_span_clear_leaves_the_wall_unknown() -> None:
    # A field truss at the end, by the roof's own word: nothing is known to land on the wall.
    field = _box(gable_ends=("west",))
    assert not [key for key in _strips(field) if key[0] == "W-2"]
    assert [f.result for f in wall_role_load(field) if "W-2" in f.element_tags] == [Result.UNKNOWN]
    # A fabricator's gable truss with a reaction at its heels: a load, its amount not stated.
    sealed = _box(published_reactions=(PublishedReaction(
        source="Shop drawing 1", table="T1", member="truss-010", uplift_lb=100.0,
        gravity_lb=900.0, condition="spans clear"),))
    assert _strips(sealed)["W-2", "RF"] is None and "Shop drawing 1" in _line(sealed, "W-2")
    [door] = [f for f in header_span(sealed) if "D-1" in f.element_tags]
    assert door.result is Result.UNKNOWN
    # The role is not known either, where the wall is authored NONBEARING.
    unsized = _box(StructuralRole.NONBEARING, published_reactions=(PublishedReaction(
        source="Shop drawing 1", table="T1", member="truss-010", uplift_lb=100.0,
        gravity_lb=900.0, condition="spans clear"),))
    [role] = [f for f in wall_role_load(unsized) if "W-2" in f.element_tags]
    assert role.result is Result.UNKNOWN and "Shop drawing 1" in role.message


def test_a_wall_that_runs_up_past_the_truss_is_not_said_to_carry_it() -> None:
    ctx = _box(each={"W-4": {"top": ft(13), "structural_role": StructuralRole.BEARING}})
    assert _strips(ctx)["W-4", "RF"] is None and "runs up past" in _line(ctx, "W-4")
