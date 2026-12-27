"""The estimate as one flat CSV — the contractor-intake artifact.

RSMeans Online and Craftsman Cloud both accept CSV/Excel alongside their AI PDF upload, and
what their parsers want is exactly this: one clean row per item, each carrying a code, a
unit, a quantity and a price. Buildertrend and a QuickBooks job-cost import read the same
shape.

The column set is fixed and authored here (:data:`ESTIMATE_COLUMNS`) rather than derived
from whatever keys happen to be present, so adding a field to the estimate payload cannot
silently widen a file that somebody's import mapping is pinned to.

The price's own date, seller, kind and place come last (blank for a house with no price
sheets). A row no price reached is listed with its money blank and ``price_kind``
``unpriced``. A house with no prices at all gets every row with its money blank
(:func:`without_money`). Actual-vs-estimated rides in ``actual_cost`` and ``paid``, read from
``costs.toml`` through the same ``(section, key)`` join everything else uses, qualified by
trade where two trades bill one key — which is what lets the file round-trip: export, edit
``actual_cost`` in a spreadsheet, and ``haus costs import`` reads it back.
"""

from __future__ import annotations

from typing import Any

from typehaus.takeoff.costs import CostsState, entry_key

#: One row per priced BOM line. Order is the contract — see the module docstring.
ESTIMATE_COLUMNS = (
    "nahb_code", "csi_code", "trade", "section", "key", "description", "category", "level",
    "quantity", "unit", "waste_pct", "order_quantity", "basis",
    "unit_price_low", "unit_price_high",
    "material_low", "material_high", "labour_low", "labour_high",
    "total_low", "total_high", "actual_cost", "paid",
    "price_date", "price_seller", "price_kind", "price_place",
)

#: Column -> the field of a row's price sources it lists, material first.
_SOURCE_COLUMNS = {"price_date": "date", "price_seller": "seller", "price_kind": "kind",
                   "price_place": "place"}


#: ``price_kind`` of a row the house's sheets do not price.
UNPRICED = "unpriced"
#: Columns summed when two estimate rows share one ``(section, key, trade)``.
_ADDITIVE = ("quantity", "order_quantity", "total_low", "total_high",
             "material_low", "material_high", "labour_low", "labour_high")
#: What only a price can fill.
_MONEY = ("basis", "unit_price_low", "unit_price_high", "material_low", "material_high",
          "labour_low", "labour_high", "total_low", "total_high")


def estimate_rows(estimate: dict[str, Any],
                  state: CostsState | None = None) -> list[dict[str, Any]]:
    """Flatten ``estimate_costs``'s nested payload into CSV rows, deterministically sorted.

    **One row per ``(section, key, trade)``.** The estimate payload can carry several rows
    under one key — ``structural_solids`` bills three different assemblies as
    ``concrete/column`` — and those are summed here, their descriptions merged. Rows of one
    key that file on DIFFERENT trades stay apart (2x8 blocking is framing's and the stair
    landing's both), so an estimator's import sees each trade's quantity. ``costs.toml``
    files a split key's actuals per trade (:func:`typehaus.takeoff.costs.entry_key`).

    A house with no prices can state one key in two units; those stay two rows.

    Sorted by ``(section, key, trade)`` rather than left in payload order: the payload's order is
    ``ESTIMATE_PLANS``' order, which is authored for reading, and a re-export after an
    unrelated plan edit should diff as the rows that changed and nothing else.
    """
    entries = (state.entries if state is not None else {})
    trades_of: dict[tuple[str, str], set[str]] = {}
    for section, body in estimate.get("sections", {}).items():
        for row in body.get("rows", []):
            trades_of.setdefault((section, row["key"]), set()).add(row.get("trade") or "")
    merged: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    descriptions: dict[tuple[str, str, str, str], list[str]] = {}
    for section, body in estimate.get("sections", {}).items():
        section_entries = entries.get(section, {})
        for row in body.get("rows", []):
            trade = row.get("trade") or ""
            split = len(trades_of[(section, row["key"])]) > 1
            entry = section_entries.get(entry_key(row["key"], trade if split else None))
            built = {
                "nahb_code": row.get("nahb_code"),
                "csi_code": row.get("csi_code"),
                "trade": row.get("trade"),
                "section": section,
                "key": row["key"],
                "description": row.get("description"),
                "quantity": row["quantity"],
                "unit": row["unit"],
                "waste_pct": row.get("waste_pct", 0.0),
                "order_quantity": row.get("order_quantity", row["quantity"]),
                "basis": row.get("basis"),
                "unit_price_low": row["unit_price"]["low"],
                "unit_price_high": row["unit_price"]["high"],
                # Blank, not zero, where the split is unknown: an ``installed`` row with no
                # declared split has no material figure, and a 0 would read as "free".
                **_split_columns(row),
                "total_low": row["cost"]["low"],
                "total_high": row["cost"]["high"],
                "actual_cost": getattr(entry, "actual_cost", None),
                "paid": getattr(entry, "paid", False),
                "category": row.get("category"),
                "level": row.get("level"),
                **_source_columns(row),
            }
            slot = (section, row["key"], trade, row["unit"])
            descriptions.setdefault(slot, [])
            if built["description"] and built["description"] not in descriptions[slot]:
                descriptions[slot].append(built["description"])
            if slot not in merged:
                merged[slot] = built
                continue
            first = merged[slot]
            for column in _ADDITIVE:
                left, right = first.get(column), built.get(column)
                # A blank material/labour column means "this row is merged, the split is
                # not known". Adding a known half to an unknown one would report a split
                # that covers only part of the money, so the pair goes blank instead.
                first[column] = None if left is None or right is None else round(
                    left + right, 2)
            for column in _SOURCE_COLUMNS:
                first[column] = _join(first[column], built[column])
            first["unit_price_low"] = min(first["unit_price_low"], built["unit_price_low"])
            first["unit_price_high"] = max(first["unit_price_high"], built["unit_price_high"])
            # Lines on two levels under one key are, together, the whole building's.
            if first["level"] != built["level"]:
                first["level"] = "building"
    for slot, row in merged.items():
        names = descriptions.get(slot, [])
        row["description"] = "; ".join(names[:4]) + (" …" if len(names) > 4 else "")
    out = [(slot, row) for slot, row in merged.items()]
    out += [((row["section"], str(row["key"]), row["trade"] or "", row["unit"]), row)
            for row in _unpriced(estimate, entries)]
    return [row for _slot, row in sorted(out, key=lambda pair: pair[0])]


def _unpriced(estimate: dict[str, Any], entries: Any) -> list[dict[str, Any]]:
    """The quantities no price reached, money blank: a half-priced bill must not read short."""
    from typehaus.takeoff.cost_codes import SECTION_CODES, cost_code
    from typehaus.takeoff.solid_sections import SOLID_SECTIONS

    out = []
    for row in estimate.get("unpriced", []):
        section, key = row["section"], str(row["key"])
        coded = section in SECTION_CODES or section in SOLID_SECTIONS
        facts = row if section == "install_parts" else None
        code = cost_code(section, key, row=facts).as_dict() if coded else {}
        entry = entries.get(section, {}).get(key)
        out.append({
            **dict.fromkeys(ESTIMATE_COLUMNS), **{name: code.get(name) for name in (
                "nahb_code", "csi_code", "trade")},
            "section": section, "key": key, "description": key,
            "quantity": row["quantity"], "unit": row["unit"], "waste_pct": 0.0,
            "order_quantity": row["quantity"], "price_kind": UNPRICED,
            "actual_cost": getattr(entry, "actual_cost", None),
            "paid": getattr(entry, "paid", False)})
    return out


def without_money(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The rows of a house that states no prices: a blank to fill in, never a $0."""
    return [{**row, **dict.fromkeys(_MONEY)} for row in rows]


def _join(*values: str | None) -> str | None:
    """Distinct values in first-seen order: a row's halves may have two sources."""
    parts = [part for value in values if value for part in value.split("; ")]
    return "; ".join(dict.fromkeys(parts)) or None


def _source_columns(row: dict[str, Any]) -> dict[str, str | None]:
    sources = row.get("sources") or []
    return {column: _join(*(source.get(name) for source in sources))
            for column, name in _SOURCE_COLUMNS.items()}


def _split_columns(row: dict[str, Any]) -> dict[str, Any]:
    merged = row.get("merged") or {"low": 0.0, "high": 0.0}
    is_merged = bool(merged.get("low") or merged.get("high"))
    material = row.get("material") or {}
    labour = row.get("labour") or {}
    if is_merged:
        return {"material_low": None, "material_high": None,
                "labour_low": None, "labour_high": None}
    return {"material_low": material.get("low"), "material_high": material.get("high"),
            "labour_low": labour.get("low"), "labour_high": labour.get("high")}
