"""What a type is: as it states, else as the symbol it draws with is registered.

A house's own tub or vanity states ``fixture_class`` and needs no row in ``registry.py``.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from typehaus.model.fixture_class import FixtureClass
from typehaus.model.placeable_symbols.registry import symbol_row


def stated_or_drawn(product: Any, fact: str) -> Any:
    """``fact`` as the type states it, else as its plan (then its 3D) symbol's row has it."""
    stated = getattr(product, fact, None)
    if stated is not None:
        return stated
    representation = getattr(product, "model_representation", None)
    for symbol in (getattr(product, "plan_symbol", None),
                   getattr(representation, "symbol", None)):
        row = symbol_row(symbol)
        if row is not None and (value := getattr(row, fact)):
            return value
    return None


def fixture_class(product: Any) -> FixtureClass | None:
    """What this type is: ``None`` where neither it nor its symbol says, which a rule reports
    as UNKNOWN."""
    return stated_or_drawn(product, "fixture_class")


def types_classed(library: Any, classes: Iterable[FixtureClass]) -> frozenset[str]:
    """Tags of the fixture and appliance types that are one of ``classes``."""
    return frozenset(t.tag for t in (*library.fixture_types, *library.appliance_types)
                     if fixture_class(t) in classes)


def classes_by_tag(plan: Any) -> dict[str, FixtureClass | None]:
    """Every placed fixture's and appliance's class, by its own tag."""
    types = {t.tag: fixture_class(t)
             for t in (*plan.library.fixture_types, *plan.library.appliance_types)}
    return {e.tag: types.get(e.type_ref) for e in plan.all_elements()
            if e.element_kind in ("Fixture", "Appliance")}
