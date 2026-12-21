"""A staggered bearing wall is read as one row alone: IRC Table R602.3(5) (decision #178)."""

from __future__ import annotations

from types import SimpleNamespace

from typehaus.checks.structural.staggered_bearing import staggered_bearing_read
from typehaus.library import INT_2X4_STAGGERED_X_HALF
from typehaus.resolve.header_loads import HeaderCondition

_SPEC = next(layer.framing for layer in INT_2X4_STAGGERED_X_HALF.layers if layer.framing)


def _read(spec=_SPEC, height_ft=7.8, **load):
    stud = SimpleNamespace(category="stud", z0_m=0.0, z1_m=height_ft * 0.3048)
    wall = SimpleNamespace(members=(stud,), z0_m=0.0, z1_m=2.5)
    return staggered_bearing_read(wall, INT_2X4_STAGGERED_X_HALF, spec,
                                  HeaderCondition(exterior=False, **load))


def test_one_row_carries_one_floor_and_a_roof():
    one = (("FS-UPPER", "center"),)
    assert _read(floors=one)[0] is True
    assert _read(floors=one, roofs=("RF",))[0] is True  # 16" o.c., the column's own limit


def test_what_one_row_cannot_carry_fails_naming_the_term():
    ok, why = _read(floors=(("FS-2", "center"), ("FS-3", "center")))
    assert ok is False and "2 floors" in why  # 2x4: the table's dash
    ok, why = _read(floors=(("FS-2", "center"),), height_ft=10.5)
    assert ok is False and "10'" in why
    single = _SPEC.model_copy(update={"double_top_plate": False})
    ok, why = _read(spec=single, floors=(("FS-2", "center"),))
    assert ok is False and "top plate" in why
    assert _read()[0] is None  # nothing derivable: not a pass
