"""A single-storey room's ceiling is the board under the roof over it, not the first roof listed."""

from __future__ import annotations

import pytest
from test_roof_eave_blocking import PLATE_TOP_FT, _plan

from typehaus.model import (
    Assembly,
    Layer,
    LayerFunction,
    Node,
    Roof,
    Room,
    Wall,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import Occupancy
from typehaus.resolve import resolve


def _ranch(*, porch: bool = False, frame: str = "truss", **room):
    """The 20'x14' box, its roof lined with 5/8" board, one bedroom in it; ``porch`` lists an
    unlined roof over two posts' walls to the south before it."""
    plan = _plan(eave_blocking=None, frame=frame)
    walls, roof = plan.library.assemblies
    board = Layer(name="gwb", material_ref="wood", thickness=inch(0.625),
                  function=LayerFunction.FINISH)
    lined = roof.model_copy(update={"default_lining": (board,)})
    library = plan.library.model_copy(update={"assemblies": (
        walls, lined, Assembly(tag="PORCH", layers=roof.layers))})
    bedroom = Room(uid="RM00000001", tag="RM-BED", seed=pt(ft(10), ft(7)),
                   occupancy=Occupancy.BEDROOM, floor_finish="wood", **room)
    elements = [*plan.storey_elements("main"), bedroom]
    if porch:
        nodes = [Node(uid=f"N00000001{i}", tag=f"N-P{i}", position=pt(ft(x), ft(y)))
                 for i, (x, y) in enumerate(((0, -8), (20, -8), (0, 1), (20, 1)))]
        beams = [Wall(uid=f"W00000001{i}", tag=f"W-P{i}", start_node=f"N-P{i}",
                      end_node=f"N-P{i + 1}", assembly="EXT", top=ft(PLATE_TOP_FT))
                 for i in (0, 2)]
        main = next(e for e in elements if isinstance(e, Roof))
        over = main.model_copy(update={"uid": "RF00000002", "tag": "RF-PORCH", "assembly": "PORCH",
                                       "bearing_refs": ("W-P0", "W-P2")})
        elements = [*nodes, *beams, over, *elements]
    return plan.model_copy(update={"library": library}).with_elements("main", elements)


def test_the_roof_over_the_room_hangs_its_ceiling_whichever_is_listed_first():
    model, _ = resolve(_ranch(porch=True))
    assert [r.tag for r in model.roofs] == ["RF-PORCH", "RF"]
    (ceiling,) = model.ceilings
    assert ceiling.room_ref == "RM-BED" and [ly.name for ly in ceiling.layers] == ["gwb"]


def test_a_room_under_flat_trusses_has_a_clear_height_with_none_authored():
    model, _ = resolve(_ranch())
    (room,) = model.rooms
    # 9'-0" plate, less the 5/8" board: the slabless box's floor is its storey datum.
    assert room.clear_height_m == pytest.approx(ft(PLATE_TOP_FT).meters - inch(0.625).meters)
    assert room.clear_height_m == pytest.approx(model.ceilings[0].z0_m)
