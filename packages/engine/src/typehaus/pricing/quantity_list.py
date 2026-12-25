"""The bill of a house that states no prices: every quantity, in the unit its own row states.

Not :func:`~typehaus.pricing.prices.estimate_costs` with a blank price book: there the price
picks the unit, the field it multiplies and how finely a row is keyed. Here the row does. Each is
keyed as narrowly as a price could be, so a 2" and a 1 1/2" vent stay two lines.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import Any

from typehaus.pricing.price_file import ZERO
from typehaus.pricing.prices import (
    ALLOWANCES,
    ALTERNATE_UNITS,
    ESTIMATE_PLANS,
    UNPRICED_VIEWS,
    _describe,
    _unread_table_rows,
    candidate_keys,
    qualifier_fields,
    row_key,
)
from typehaus.takeoff.labels import EMPTY_LABELS, LabelIndex
from typehaus.takeoff.solid_sections import SOLID_SECTIONS, row_section, row_trade_material

#: Read by a plan but listed elsewhere: [placeables] lists every row [furnishings] could, and an
#: allowance comes out of a price file.
_LISTED_ELSEWHERE = frozenset({"furnishings", ALLOWANCES})
#: Read by no plan and no view, yet every piece is already in ``framing_by_size``.
_VIEWS = frozenset(UNPRICED_VIEWS) | {"fabricated_members"}
#: What a priced house pays by an allowance off a view: ``(table, key field, quantity field,
#: unit, words, the flag a row must carry)``. No other table holds these quantities.
_BY_ALLOWANCE = (
    ("hardwood", "material", "rough_board_feet", "BF", "rough stock", None),
    ("stair_finish", "stair", "tread_lf", "LF", "stair nosing", "has_nosing"),
    ("appliance_vents", "system", "supports", "ea", "vent hangers", None),
)


def _own_quantity(row: Mapping[str, Any], section: str, field: str, unit: str
                  ) -> tuple[float, str]:
    """The row's quantity and unit: the unit it states, else its section's, else the first
    other measure it holds (a cleanout cap has no volume, so it is counted)."""
    alternates = ALTERNATE_UNITS.get(section) or {}
    own = row.get("unit")
    if isinstance(own, str) and own:
        fields = {name.lower(): column for name, column in alternates.items()}
        return float(row.get(fields.get(own.lower(), field)) or 0.0), own
    measures = [(field, unit), *((alternates[name], name) for name in ("cy", "ea")
                                 if name in alternates), ("board_feet", "BF")]
    return next(((float(row[column]), name) for column, name in measures if row.get(column)),
                (0.0, unit))


def _twice(row: Mapping[str, Any]) -> str:
    """Words for a quantity another table lists too, so nobody prices it in both."""
    tables = [flag.removeprefix("also_in_") for flag, on in sorted(row.items())
              if flag.startswith("also_in_") and on]
    return f" (also listed in {', '.join(tables)}: price one)" if tables else ""


def _entries(bom: Mapping[str, Any], labels: LabelIndex) -> Iterator[tuple[str, dict, dict]]:
    """``(section, bom row, {key, quantity, unit, description})`` for everything to buy."""
    for section, table, key_field, field, unit in ESTIMATE_PLANS:
        if section in _LISTED_ELSEWHERE:
            continue
        for row in bom.get(table) or []:
            if section in SOLID_SECTIONS and row_section(row) != section:
                continue
            quantity, own = _own_quantity(row, section, field, unit)
            key = candidate_keys(row_key(row, key_field),
                                 tuple(row.get(f) for f in qualifier_fields(section)))[0]
            yield section, row, {"key": key, "quantity": quantity, "unit": own,
                                 "description": _describe(row, section, key, labels)
                                 + _twice(row)}
    for table, key_field, field, unit, words, flag in _BY_ALLOWANCE:
        for row in bom.get(table) or []:
            if (flag is None or row.get(flag)) and not _twice(row):
                yield table, row, {
                    "key": str(row[key_field]), "quantity": float(row.get(field) or 0.0),
                    "unit": unit, "description": f"{row.get('use') or row[key_field]}: {words}"}
    read = {table for _, table, *_ in ESTIMATE_PLANS} | _VIEWS
    for table, rows in bom.items():
        if table not in read and isinstance(rows, list):
            for row in _unread_table_rows(table, rows):
                yield table, row, {**row, "description": row["key"]}


def quantity_estimate(bom: Mapping[str, Any], *, labels: LabelIndex | None = None,
                      level_of: Mapping[str, str] | None = None) -> dict[str, Any]:
    """The bill in :func:`~typehaus.takeoff.estimate_csv.estimate_rows`' shape. Every price is
    $0, which is not a price: a caller leaves the money out."""
    from typehaus.takeoff.cost_categories import CategoryFacts, category_of
    from typehaus.takeoff.cost_codes import SECTION_CODES, cost_code
    from typehaus.takeoff.tasks import row_level

    facts = CategoryFacts.from_bom(bom)
    sections: dict[str, dict[str, Any]] = {}
    for section, row, entry in _entries(bom, labels or EMPTY_LABELS):
        if not entry["quantity"]:
            continue
        built = {**entry, "quantity": round(entry["quantity"], 2),
                 "unit_price": ZERO.as_dict(), "cost": ZERO.as_dict()}
        if section in SECTION_CODES or section in SOLID_SECTIONS:
            code = cost_code(section, entry["key"], material=row_trade_material(row), row=row)
            built |= code.as_dict()
            built["category"] = category_of(section, entry["key"], code.trade, row, facts)
        if level_of is not None:
            built["level"] = row_level(row.get("tags"), level_of)
        sections.setdefault(section, {"rows": []})["rows"].append(built)
    return {"sections": sections}
