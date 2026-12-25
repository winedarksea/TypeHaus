"""A plan names a lining or an opening's catalog data in ``Library``; the loader fills it in."""

from __future__ import annotations

import pytest
from _box_plan import WOOD, box_library, box_plan
from pydantic import ValidationError

from typehaus.findings import Severity
from typehaus.model import (
    Door,
    ExteriorDoorInstallation,
    Layer,
    LayerFunction,
    NamedLining,
    OpeningData,
    Room,
    WallLiningException,
    centered,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import Occupancy
from typehaus.source.library_refs import apply_library_refs

_BOARDS = (Layer(name="board", material_ref=WOOD.tag, thickness=inch(0.5),
                 function=LayerFunction.FINISH),)
_SILL = ExteriorDoorInstallation(interior_material_ref=WOOD.tag)


def _room(**fields) -> Room:
    return Room(uid="R000000001", tag="RM-1", seed=pt(ft(5), ft(5)),
                occupancy=Occupancy.LIVING, **fields)


def _applied(*elements, **library):
    plan = box_plan(*elements, library=box_library(
        linings=(NamedLining(tag="LIN-BOARD", layers=_BOARDS),), **library))
    findings: list = []
    return apply_library_refs(plan, findings), [f.message for f in findings]


def test_a_named_lining_reads_as_if_its_layers_were_authored() -> None:
    def exception(**fields):
        return WallLiningException(uid="X000000001", tag="LX-1", wall_ref="W-1", **fields)

    plan, messages = _applied(_room(
        wall_lining_ref="LIN-BOARD", ceiling_lining_ref="LIN-BOARD",
        wall_lining_exceptions=(exception(lining_ref="LIN-BOARD"),)))
    assert not messages
    assert plan.by_tag("RM-1") == _room(wall_lining=_BOARDS, ceiling_lining=_BOARDS,
                                        wall_lining_exceptions=(exception(lining=_BOARDS),))


def test_a_lining_the_library_does_not_hold_is_an_error() -> None:
    _, messages = _applied(_room(ceiling_lining_ref="LIN-GONE"))
    assert "LIN-GONE" in messages[0]


def test_a_lining_is_stated_one_way() -> None:
    with pytest.raises(ValidationError, match="not both"):
        _room(ceiling_lining=_BOARDS, ceiling_lining_ref="LIN-BOARD")
    with pytest.raises(ValidationError, match="one of the two"):
        WallLiningException(uid="X000000001", tag="LX-1", wall_ref="W-1")


def _door(**fields) -> Door:
    return Door(uid="D000000001", tag="D-1", host="W-1", type_ref="DT", position=centered(),
                **fields)


def test_opening_data_reaches_the_opening_it_names() -> None:
    plan, messages = _applied(
        _door(), opening_data=(OpeningData(opening_ref="D-1", exterior_installation=_SILL),))
    assert not messages
    assert plan.by_tag("D-1").exterior_installation == _SILL


@pytest.mark.parametrize(("element", "ref", "says"), [
    (_door(exterior_installation=_SILL), "D-1", "stated twice"),
    (_room(), "RM-1", "Room does not have"),
])
def test_opening_data_that_cannot_land_is_an_error(element, ref, says) -> None:
    plan = box_plan(element, library=box_library(
        opening_data=(OpeningData(opening_ref=ref, exterior_installation=_SILL),)))
    findings: list = []
    apply_library_refs(plan, findings)
    assert says in findings[0].message and findings[0].severity is Severity.ERROR


def test_opening_data_for_an_opening_that_was_deleted_warns_and_the_house_loads() -> None:
    plan = box_plan(_door(), library=box_library(
        opening_data=(OpeningData(opening_ref="D-GONE", exterior_installation=_SILL),)))
    findings: list = []
    assert apply_library_refs(plan, findings).by_tag("D-1") == _door()
    assert [(f.severity, f.element_tags) for f in findings] == [(Severity.WARN, ("D-GONE",))]
