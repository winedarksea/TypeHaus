"""What an estimate's prices rest on: dollars by kind and age, and the rows to look at.

Reads the ``sources`` each priced row carries (``pricing/price_sheets.py``). Dollars cover the
construction total only, so the shares add up to the number printed above them.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date as Date
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from typehaus.pricing.price_sheets import PriceBook

#: A ``prices.toml`` row says nothing about where it came from.
UNSOURCED = "unsourced"
UNDATED = "undated"
#: (days, label), youngest first; older than the last is :data:`_OLDER`.
_AGES = ((90, "90 days or less"), (180, "91 to 180 days"), (365, "181 days to a year"))
_OLDER = "over a year"


def _age(raw: str | None, as_of: Date | None) -> str:
    if raw is None or as_of is None:
        return UNDATED
    days = (as_of - Date.fromisoformat(raw)).days
    return next((label for limit, label in _AGES if days <= limit), _OLDER)


def _parts(row: Mapping[str, Any]) -> list[tuple[Mapping[str, Any], Mapping[str, float]]]:
    """(source, dollars) for a row: whole, or one per half when the halves differ."""
    sources = row.get("sources") or [{}]
    if len(sources) == 1:
        return [(sources[0], row["cost"])]
    return [(source, row[source["part"]]) for source in sources]


def _add(into: dict[str, dict[str, float]], name: str, cost: Mapping[str, float]) -> None:
    slot = into.setdefault(name, {"rows": 0, "low": 0.0, "high": 0.0})
    slot["rows"] += 1
    slot["low"] = round(slot["low"] + cost["low"], 2)
    slot["high"] = round(slot["high"] + cost["high"], 2)


def provenance(sections: Mapping[str, Mapping[str, Any]], book: PriceBook) -> dict[str, Any]:
    by_kind: dict[str, dict[str, float]] = {}
    by_age: dict[str, dict[str, float]] = {}
    material_only: dict[str, dict[str, float]] = {}
    undated: set[tuple[str, str]] = set()
    expired: dict[tuple[str, str, str], dict[str, Any]] = {}
    ties = []
    seen: set[tuple[str, str]] = set()
    for section, body in sections.items():
        for row in body["rows"]:
            name = (section, row["key"])
            if name not in seen and name in book.ties:
                ties.append({"section": section, "key": row["key"],
                             "files": list(book.ties[name])})
            seen.add(name)
            for source, _cost in _parts(row):
                until = source.get("valid_until")
                if until and book.as_of and Date.fromisoformat(until) < book.as_of:
                    expired[(*name, source["file"])] = {
                        "section": section, "key": row["key"], "file": source["file"],
                        "seller": source.get("seller"), "valid_until": until}
                if not source.get("date"):
                    undated.add(name)
            if not body["in_total"]:
                continue
            for source, cost in _parts(row):
                _add(by_kind, source.get("kind") or UNSOURCED, cost)
                _add(by_age, _age(source.get("date"), book.as_of), cost)
            if row["basis"] == "material":
                _add(material_only, section, row["cost"])
    order = [label for _days, label in _AGES] + [_OLDER, UNDATED]
    return {
        "as_of": book.as_of.isoformat() if book.as_of else None, "place": book.place,
        "sheets": len(book.sheets), "notices": list(book.notices),
        "by_kind": dict(sorted(by_kind.items(), key=lambda kv: (-kv[1]["high"], kv[0]))),
        "by_age": {label: by_age[label] for label in order if label in by_age},
        "material_only": dict(sorted(material_only.items())),
        "undated": [{"section": s, "key": k} for s, k in sorted(undated)],
        "expired": [expired[k] for k in sorted(expired)],
        "ties": ties,
    }


__all__ = ["UNDATED", "UNSOURCED", "provenance"]
