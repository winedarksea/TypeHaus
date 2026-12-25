"""Rules read what a fixture IS (``fixture_class``), never how it is drawn.

A type states its class or takes the one its symbol stands for; every plumbing symbol has a
class, and every class a code table should value has a row or is exempt here by name.
"""

from __future__ import annotations

import ast
from pathlib import Path
from types import SimpleNamespace

import typehaus
from typehaus.model.fixture_class import SHOWERS, FixtureClass
from typehaus.model.placeable_symbols import SYMBOL_NAMES
from typehaus.model.placeable_symbols.plumbing import PLUMBING_SYMBOLS
from typehaus.model.placeable_symbols.symbol_classes import SYMBOL_CLASSES, fixture_class
from typehaus.model.types import FixtureType
from typehaus.quantities import ft
from typehaus.takeoff.plumbing_calc import DFU_BY_CLASS, WSFU_BY_CLASS, fixture_units

_C = FixtureClass
# A hose bibb discharges to grade and a filler is its bath's trim.
_NO_DRAIN = {_C.HOSE_BIBB, _C.YARD_HYDRANT, _C.TUB_FILLER}
# A floor drain is the opening itself: it receives, it is never supplied.
_NO_SUPPLY = {_C.FLOOR_DRAIN}


def test_every_plumbing_symbol_has_a_class_the_tables_value() -> None:
    assert set(PLUMBING_SYMBOLS) <= set(SYMBOL_CLASSES) <= SYMBOL_NAMES
    drawn = {SYMBOL_CLASSES[symbol] for symbol in PLUMBING_SYMBOLS}
    assert drawn - set(DFU_BY_CLASS) == _NO_DRAIN
    assert drawn - set(WSFU_BY_CLASS) == _NO_SUPPLY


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
    "resolve/fixture_accessories.py": "the hose outlet's point (resolve-3-09)",
    "resolve/geometry_countertops.py": "which drawn counter a slab replaces (resolve-4-02)",
    "resolve/millwork.py": "a board must be DRAWN as one rectangular board",
    "resolve/tub_enclosures.py": "clears the drawn shell",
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
