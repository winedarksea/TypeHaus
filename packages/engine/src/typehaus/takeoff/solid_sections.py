"""Which estimate section prices a ``structural_solids`` row — exactly one of four.

The table holds a volume for every resolved solid (a pour, a timber, a drywell, a pane of
polycarbonate), so no single $/cy section can honestly be named for it. Each row files by
material first, then by its category's trade (``vocabulary/trade_rules.solid_trades``):

- ``concrete`` — cast concrete of any mix, or a concrete-trade category the model gave no material;
- ``timber``   — engineered and treated structural lumber (:data:`TIMBER_MATERIALS`);
- ``site``     — stormwater, planting and aggregate: the excavator's and landscaper's;
- ``solids``   — everything else: glazing, elm, aluminium, composite, soffits, screens.

A row carrying a material outside its section's own (a composite deck in ``solids``)
prices only on a QUALIFIED key (``slab:PORCH_DECK_COMPOSITE``): it usually bills as lumber
or sheet goods elsewhere too, so a bare-category rate would double-count it.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from typehaus.resolve.assembly_material import assembly_structure_material, is_concrete
from typehaus.vocabulary.trade_rules import solid_trades

SOLID_SECTIONS = ("concrete", "timber", "site", "solids")

#: Only members that really are sticks: ``spf`` is also the structure of a stud-wall
#: assembly a non-lumber solid can carry (a rainscreen bug screen holding ``EXT_2X6``).
TIMBER_MATERIALS = frozenset({"lvl", "lsl", "kdat", "glulam-treated", "glulam-treated-df"})

SITE_TRADES = frozenset({"drainage", "landscaping", "earth"})


def solid_section(category: str | None, material: str | None,
                  stated: Mapping[str, str] | None = None) -> str:
    """The one section that prices a ``structural_solids`` row."""
    if material in TIMBER_MATERIALS:
        return "timber"
    trade = solid_trades(category, material, stated)[0]
    if trade == "concrete" and material in (None, "", "concrete"):
        return "concrete"
    return "site" if trade in SITE_TRADES else "solids"


def bare_key_prices(section: str, material: str | None) -> bool:
    """May an unqualified category key price this row in ``section``? Not when the row
    carries a material its section does not own — see the module docstring."""
    return section in ("concrete", "timber") or not material


def row_section(row: Mapping[str, object]) -> str:
    return solid_section(row.get("category"), row_trade_material(row),  # type: ignore[arg-type]
                         row.get(STATED_TRADE))  # type: ignore[arg-type]


#: On a row whose pour is not tagged ``concrete``; dropped from what is exported.
_POUR = "is_pour"
#: On a row whose material states its trade (``Material.trade``): ``{tag: trade}``, as
#: ``vocabulary/trade_rules`` reads it. Dropped from what is exported.
STATED_TRADE = "stated_trade"
_UNEXPORTED = frozenset({_POUR, STATED_TRADE})


def structure_facts(plan, assembly: str | None) -> dict[str, object]:
    """A row's ``structure_material``, and that it is a pour where the tag does not say so."""
    ref = assembly_structure_material(plan, assembly)
    pour = ref != "concrete" and is_concrete(plan, ref)
    return {"structure_material": ref, **({_POUR: True} if pour else {})}


def row_trade_material(row: Mapping[str, object]) -> str | None:
    """What the row is made of for its section, trade and unit: ``concrete`` for any pour."""
    return "concrete" if row.get(_POUR) else row.get("structure_material")  # type: ignore[return-value]


def exported(bom: Mapping[str, Any]) -> dict[str, Any]:
    """The bill of materials as a report or an API prints it."""
    def rows(table: Any) -> Any:
        if not isinstance(table, list) or not any(
                isinstance(row, dict) and not _UNEXPORTED.isdisjoint(row) for row in table):
            return table
        return [{k: v for k, v in row.items() if k not in _UNEXPORTED} for row in table]

    return {section: rows(table) for section, table in bom.items()}
