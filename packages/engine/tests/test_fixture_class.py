"""Rules read what a fixture IS (``fixture_class``), never how it is drawn.

A type states its class or takes the one its symbol stands for; every plumbing symbol has a
class, and every class a code table should value has a row or is exempt here by name.
"""

from __future__ import annotations

import ast
from pathlib import Path
from types import SimpleNamespace

import pytest

import typehaus
from typehaus.model.fixture_class import SHOWERS, FixtureClass
from typehaus.model.placeable_symbols import model_parts, symbol_names
from typehaus.model.placeable_symbols._frame import is_counter_part
from typehaus.model.placeable_symbols.registry import symbol_row
from typehaus.model.placeable_symbols.symbol_classes import fixture_class
from typehaus.model.types import FixtureType
from typehaus.quantities import ft
from typehaus.takeoff.plumbing_calc import DFU_BY_CLASS, WSFU_BY_CLASS, fixture_units

_C = FixtureClass
# A hose bibb discharges to grade and a filler is its bath's trim.
_NO_DRAIN = {_C.HOSE_BIBB, _C.YARD_HYDRANT, _C.TUB_FILLER}
# A floor drain is the opening itself: it receives, it is never supplied.
_NO_SUPPLY = {_C.FLOOR_DRAIN}


# Appliances the plumbing tables do not value.
_DRY = {_C.CLOTHES_DRYER, _C.RANGE, _C.MICROWAVE, _C.REFRIGERATOR, _C.RANGE_HOOD,
        _C.GARAGE_DOOR_OPENER}


def test_every_drawn_class_has_a_row_or_is_exempt() -> None:
    drawn = {row.fixture_class for row in map(symbol_row, symbol_names())} - {None} - _DRY
    assert drawn - set(DFU_BY_CLASS) == _NO_DRAIN
    assert drawn - set(WSFU_BY_CLASS) == _NO_SUPPLY


def test_every_drawn_counter_open_over_a_bowl_says_so() -> None:
    """A counter whose parts leave the middle of the footprint bare is cut round a bowl."""
    open_counters = set()
    for symbol in symbol_names():
        counters = [p for p in model_parts(symbol, 0.9, 0.6, 0.9) if is_counter_part(p)]
        covered = any(all(abs(p["center"][axis]) < p["size"][axis] / 2 for axis in (0, 1))
                      for p in counters)
        if counters and not covered:
            open_counters.add(symbol)
    assert open_counters
    assert open_counters <= {n for n in symbol_names() if symbol_row(n).cuts_own_counter}


def test_a_house_vanity_states_its_own_deck() -> None:
    """Its slab meets the stated deck, not the spout, and takes the top's place at a cutout."""
    from typehaus.resolve.geometry_countertops import countertop_top_z, slab_hosts

    vanity = FixtureType(tag="FX-V", name="Slab vanity", footprint=(ft(4), ft(2)), height=ft(4),
                         plan_symbol="acme-vanity", cuts_own_counter=True,
                         counter_deck_height=ft(3))
    ring = ((0.0, 0.0), (1.2, 0.0), (1.2, 0.6), (0.0, 0.6))
    placed = SimpleNamespace(tag="V1", type_ref="FX-V", footprint=ring, body_z1_m=ft(4).meters)
    top = SimpleNamespace(tag="CT", hosts=("V1",), cutouts=())
    library = SimpleNamespace(furniture_types=(), fixture_types=(vanity,), appliance_types=(),
                              equipment_types=())
    model = SimpleNamespace(plan=SimpleNamespace(library=library), canvas_objects=[placed],
                            countertops=[top])
    assert countertop_top_z(model, top) == pytest.approx(ft(3).meters)
    assert slab_hosts(model) == {}
    top.cutouts = (ring,)
    assert slab_hosts(model) == {"V1": "CT"}


@pytest.mark.parametrize("symbol", ["vanity", "sektion-vanity", "drawer-vanity", "havback-vanity",
                                    "door-drawer-vanity", "drawer-vanity-indy", "sunnersta-sink"])
def test_a_declared_cutout_hands_a_drawn_bowls_counter_to_the_slab(symbol):
    """Without one the top holding the bowl stays; either way the slab is at the deck."""
    from typehaus.resolve.geometry_countertops import countertop_top_z, slab_hosts

    basin = FixtureType(tag="FX-V", name="Vanity", footprint=(ft(3), ft(2)), height=ft(3.5),
                        plan_symbol=symbol)
    ring = ((0.0, 0.0), (0.9, 0.0), (0.9, 0.6), (0.0, 0.6))
    placed = SimpleNamespace(tag="V1", type_ref="FX-V", footprint=ring, body_z1_m=ft(3.5).meters)
    top = SimpleNamespace(tag="CT", hosts=("V1",), cutouts=())
    library = SimpleNamespace(furniture_types=(), fixture_types=(basin,), appliance_types=(),
                              equipment_types=())
    model = SimpleNamespace(plan=SimpleNamespace(library=library), canvas_objects=[placed],
                            countertops=[top])
    assert countertop_top_z(model, top) < ft(3.5).meters
    assert slab_hosts(model) == {}
    top.cutouts = (((0.3, 0.2), (0.6, 0.2), (0.6, 0.4), (0.3, 0.4)),)
    assert slab_hosts(model) == {"V1": "CT"}


def test_a_new_tub_grades_on_its_stated_class_alone() -> None:
    """A house's own tub, drawn with a symbol no table knows, needs no engine edit."""
    from typehaus.checks.mep.electrical_code import _fixture_reach_kind
    from typehaus.model import Service
    from typehaus.resolve.mep_trap_arm import under_floor_weir_m

    tub = FixtureType(tag="FX-NEW", name="Slipper bath", footprint=(ft(5), ft(3)), height=ft(2),
                      plan_symbol="acme-slipper", fixture_class=_C.BATHTUB,
                      needs=frozenset({Service.DRAIN, Service.WATER_HOT, Service.WATER_COLD}))
    placed = SimpleNamespace(tag="FX-1", element_kind="Fixture", type_ref=tub.tag, room="RM")
    plan = SimpleNamespace(all_elements=lambda: [placed],
                           library=SimpleNamespace(fixture_types=(tub,), appliance_types=()))
    row, = fixture_units(plan)
    assert (row.dfu, row.wsfu_total) == (2.0, 4.0)
    assert _fixture_reach_kind(tub) == "bathing"
    assert under_floor_weir_m(SimpleNamespace(plan=plan), "FX-1", 3.0, (0, 0, 0.0)) is not None
    unstated = tub.model_copy(update={"fixture_class": None})
    assert fixture_class(unstated) is None


def test_the_stated_class_outranks_the_symbol() -> None:
    drawn = FixtureType(tag="FX-T", name="t", footprint=(ft(1), ft(1)), height=ft(1),
                        plan_symbol="lavatory-wall-hung")
    assert fixture_class(drawn) is _C.LAVATORY
    assert fixture_class(drawn.model_copy(update={"fixture_class": _C.BAR_SINK})) is _C.BAR_SINK
    assert _C.TUB_SHOWER in SHOWERS


#: Who may still read ``plan_symbol`` outside ``model/`` (which draws) and ``emit/``, and why.
_READS_THE_DRAWING = {
    "source/placeables.py": "loads the field",
    "source/placeable_import.py": "keeps the field across a re-import",
    "source/macros_placeables.py": "guesses a kind for a UI drop from every word the type has",
    "resolve/fixture_units.py": "carries it as a label for the plumbing reader",
    "resolve/millwork.py": "a board must be DRAWN as one rectangular board",
    "checks/mep/electrical_spacing.py": "a fireplace, which no Equipment kind names",
    "takeoff/order_list.py": "a SEKTION glyph with no product is a gap in the IKEA list",
}


def test_no_rule_reads_the_drawing_symbol() -> None:
    root = Path(typehaus.__file__).parent
    found = set()
    for path in root.rglob("*.py"):
        rel = path.relative_to(root).as_posix()
        if rel.startswith(("model/", "emit/", "library/")):
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            if (isinstance(node, ast.Attribute) and node.attr == "plan_symbol") or (
                    isinstance(node, ast.Constant) and node.value == "plan_symbol"):
                found.add(rel)
    assert found == set(_READS_THE_DRAWING), (
        "read `fixture_class` instead of `plan_symbol`, or retire the row that no longer needs it")
