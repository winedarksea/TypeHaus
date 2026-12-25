"""``mep.condensate_overflow`` — IMC 2018 307.2.3, the four overflow guards.

A box with an air handler on a framed floor, an outdoor unit, a water heater on a bare slab
and three condensate runs. Each case re-authors the handler over one resolved model, so the
refs resolve against real runs and units.
"""

from __future__ import annotations

from functools import cache
from types import SimpleNamespace

import pytest
from _box_plan import box_floor, box_plan, box_storey, resolved

from typehaus.checks.mep.condensate_overflow import condensate_overflow
from typehaus.checks.registry import CheckContext
from typehaus.findings import Result
from typehaus.model import (
    DeckLayer,
    Equipment,
    Mount,
    MountKind,
    PipeRun,
    Slab,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import EquipmentKind, PipeSystem

_AH, _OD, _WH = "EQ-AH", "EQ-OD", "EQ-WH"


def _unit(tag: str, kind: EquipmentKind, x: float, **fields) -> Equipment:
    return Equipment(uid=f"{tag:X<10}"[:10], tag=tag, kind=kind, position=pt(ft(x), ft(7)),
                     footprint=(ft(2), ft(2)), **fields)


def _run(tag: str) -> PipeRun:
    return PipeRun(uid=f"{tag:X<10}"[:10], tag=tag, system=PipeSystem.DRAIN,
                   path=(pt(ft(5), ft(7)), pt(ft(5), ft(1))), diameter=inch(0.75),
                   elevations=(ft(1), inch(11)))


@cache
def _model():
    """Basement slab (the water heater) under a framed main floor (the air handler)."""
    plan = box_plan(
        _unit(_AH, EquipmentKind.AIR_HANDLER, 5, outdoor_ref=_OD,
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(0.75))),  # on the subfloor
        _unit(_OD, EquipmentKind.HEAT_PUMP, 30), _run("PR-DRAIN"), _run("PR-PRIMARY"),
        box_floor(tag="FS-MAIN", subfloor=DeckLayer(material_ref="wood", thickness=inch(0.75))),
        storey=box_storey("main", elevation=ft(10)))
    base = box_storey("base", elevation=ft(0))
    slab = Slab(uid="SL00000001", tag="SL-BASE", kind="pour",
                outline=(pt(ft(0), ft(0)), pt(ft(20), ft(0)), pt(ft(20), ft(14)),
                         pt(ft(0), ft(14))),
                thickness=inch(4), top_elevation=ft(0), assembly="EXT")
    plan = plan.model_copy(update={"storeys": (base, *plan.storeys)})
    return resolved(plan.with_elements("base", (slab, _unit(_WH, EquipmentKind.WATER_HEATER, 12))))


def _grade(**update):
    """The finding with ``update`` on the handler (``kind`` re-kinds the water heater)."""
    model = _model()
    target = _WH if "kind" in update else _AH
    bare = {"secondary_drain_pan": False, "overflow_drain_ref": None, "float_switch_ref": None}
    elements = [e.model_copy(update={**bare, **update}) if e.tag == target else e
                for e in model.plan.all_elements()]
    plan = SimpleNamespace(all_elements=lambda: elements)
    ctx = CheckContext(plan=plan, model=model, preferences=None, profile=None)
    return {f.element_tags[0]: f for f in condensate_overflow(ctx) if f.element_tags}[target]


def test_a_handler_naming_no_guard_is_unknown() -> None:
    assert _grade().result is Result.UNKNOWN


@pytest.mark.parametrize(("update", "result", "words"), [
    ({"float_switch_ref": _OD}, Result.PASS, "item 4"),
    ({"secondary_drain_pan": True, "float_switch_ref": _AH}, Result.PASS, "item 3"),
    ({"secondary_drain_pan": True, "overflow_drain_ref": "PR-DRAIN"}, Result.PASS, "item 1"),
    ({"overflow_drain_ref": "PR-DRAIN"}, Result.PASS, "item 2"),
    ({"overflow_drain_ref": "PR-PRIMARY", "pan_drain_ref": "PR-PRIMARY"}, Result.FAIL,
     "primary"),
    ({"float_switch_ref": "EQ-NOPE"}, Result.FAIL, "no equipment"),
    ({"float_switch_ref": _WH}, Result.FAIL, "neither"),
    ({"overflow_drain_ref": "PR-NOPE"}, Result.FAIL, "no pipe run"),
    ({"secondary_drain_pan": True}, Result.FAIL, "item 3 needs"),
    # A floor-standing unit on the bare basement slab: nothing below to damage.
    ({"kind": EquipmentKind.AIR_HANDLER}, Result.NOT_APPLICABLE, "SL-BASE"),
])
def test_each_option_and_each_dangling_ref(update, result, words) -> None:
    finding = _grade(**update)
    assert finding.result is result and words in finding.message, finding.message


@pytest.mark.catlin
def test_catlin_air_handler_has_a_pan_and_a_float_switch(catlin_model_ro) -> None:
    plan = SimpleNamespace(all_elements=catlin_model_ro.plan.all_elements)
    ctx = CheckContext(plan=plan, model=catlin_model_ro, preferences=None, profile=None)
    finding = {f.element_tags[0]: f for f in condensate_overflow(ctx)}["EQ-S-HP1-AH"]
    assert finding.result is Result.PASS and "item 3" in finding.message

