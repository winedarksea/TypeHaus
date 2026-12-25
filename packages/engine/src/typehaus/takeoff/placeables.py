"""Placeable and radiant-floor takeoffs — the engine twin of the UI's BOM sections.

The browser's bill of materials (``ui/src/model/bom.ts`` — ``placeablesSection``) already
counts every free-placed and wall-attached component from ``model.canvas_objects``; this
module gives ``bill_of_materials`` the same rows so casework, appliances, fixtures,
equipment, registers and electrical devices reach the engine BOM (and `haus takeoff`)
instead of existing only on screen. Hosted openings are deliberately excluded: they are
billed by the openings/glazing sections as the same product, and double-billing a door is
worse than omitting it.
"""

from __future__ import annotations

import math

from shapely.geometry import Polygon

from typehaus.resolve.model import ResolvedModel

_M_TO_FT = 3.280839895013123
# Frames closer than this share one run of rail or toe kick (a sealed 1/8" joint does).
_RUN_TOUCH_TOLERANCE_M = 0.0127


def placeables_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """Count every resolved placeable, one row per (catalog type, domain, storey).

    Mirrors the UI's ``placeablesSection``: the row key is the catalog ``type`` (falling
    back to the element kind for typeless objects), the basis is ``domain · storey``, and
    ``domain == "opening"`` records are skipped because hosted openings are already billed
    as products elsewhere in the BOM. Rows reconcile 1:1 with ``model.canvas_objects``
    minus that exclusion, plus one row per typed alarm head (``model.alarm_heads``) — nothing
    placed is silently dropped. An untyped alarm names no product and is not billed here.
    """
    Row = dict[str, object]
    groups: dict[tuple[str, str, str], Row] = {}
    linear: dict[tuple[str, str, str], list[tuple[object, float]]] = {}
    types = _placeable_types(model)
    for item in model.canvas_objects:
        if item.domain == "opening":
            continue
        key = (item.type_ref or item.kind, item.domain, item.storey)
        row = groups.get(key)
        if row is None:
            product = types.get(item.type_ref or "")
            row = groups[key] = {"type": key[0], "domain": item.domain,
                                 "storey": item.storey, "count": 0, "tags": [],
                                 # The facts ``cost_codes._fact_code`` files the row by, and
                                 # the plain name a supplier can quote from.
                                 "name": getattr(product, "name", None) or None,
                                 "services": _services(product),
                                 "equipment_kind": _equipment_kind(model, item)}
            if bid_trade := getattr(product, "bid_trade", None):
                row["bid_trade"] = bid_trade
        row["count"] = int(row["count"]) + 1
        tags = row["tags"]
        assert isinstance(tags, list)
        tags.append(item.tag)
        product = types.get(item.type_ref or "")
        neck = getattr(product, "neck", None)
        included = {component.product_ref for component in getattr(neck, "components", ())
                    if component.product_ref and not component.clearance_only}
        if getattr(neck, "product_ref", None):
            included.add(neck.product_ref)
        if included:
            # These are the contents of one priced terminal assembly, not extra purchases.
            row["included_products"] = [
                {"product_ref": ref, "quantity_per_assembly": 1}
                for ref in sorted(included)]
        for part in getattr(product, "parts", ()):
            part_key = (part.product_ref, item.domain, item.storey)
            part_product = model.plan.library.product(part.product_ref)
            part_row = groups.setdefault(part_key, {
                "type": part.product_ref, "domain": item.domain, "storey": item.storey,
                "count": 0, "tags": [], "name": getattr(part_product, "name", None),
                "services": [], "equipment_kind": None, "roles": [],
                "brand": getattr(part_product, "brand", None),
                "sku": getattr(part_product, "sku", None) or None,
            })
            # Pieces; a stock-length product is re-counted as sticks per run below.
            part_row["count"] += part.quantity
            if part.length is not None:
                linear.setdefault(part_key, []).append(
                    (item.footprint, part.length.meters * part.quantity))
            part_row["tags"].append(item.tag)
            if part.role not in part_row["roles"]:
                part_row["roles"].append(part.role)
    for head in model.alarm_heads:
        if head.type_ref is None:
            continue
        key = (head.type_ref, "electrical", head.storey)
        product = types.get(head.type_ref)
        row = groups.setdefault(key, {
            "type": head.type_ref, "domain": "electrical", "storey": head.storey, "count": 0,
            "tags": [], "name": getattr(product, "name", None) or None,
            "services": _services(product), "equipment_kind": None})
        row["count"] = int(row["count"]) + 1
        row["tags"].append(head.tag)
    for key, pieces in linear.items():
        product = model.plan.library.product(key[0])
        stock = getattr(getattr(product, "stock_length", None), "meters", None)
        if stock is not None:
            groups[key]["count"] = _sticks(pieces, stock)
        groups[key]["length_ft"] = round(sum(length for _, length in pieces) * _M_TO_FT, 2)
    return [{**groups[key], "tags": sorted(groups[key]["tags"])} for key in sorted(groups)]


def _sticks(pieces: list[tuple[object, float]], stock_m: float) -> int:
    """Whole sticks for linear stock: touching frames splice one run, rounded up per run."""
    shapes = [Polygon(ring) for ring, _ in pieces]
    parent = list(range(len(pieces)))

    def root(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(shapes)):
        for j in range(i + 1, len(shapes)):
            if shapes[i].distance(shapes[j]) <= _RUN_TOUCH_TOLERANCE_M:
                parent[root(i)] = root(j)
    runs: dict[int, float] = {}
    for index, (_, length) in enumerate(pieces):
        runs[root(index)] = runs.get(root(index), 0.0) + length
    return sum(math.ceil(total / stock_m - 1e-9) for total in runs.values())


def _placeable_types(model: ResolvedModel) -> dict[str, object]:
    library = model.plan.library
    return {t.tag: t for name in ("furniture_types", "fixture_types", "appliance_types",
                                  "equipment_types", "register_types",
                                  "electrical_device_types")
            for t in getattr(library, name, ())}


def _services(product: object) -> list[str]:
    """Every service the type needs or ports — the water heater's hot/cold legs are ports,
    a dishwasher's drain is a need."""
    found = {s.value for s in getattr(product, "needs", ()) or ()}
    found |= {p.service.value for p in getattr(product, "ports", ()) or ()}
    return sorted(found)


def _equipment_kind(model: ResolvedModel, item) -> str | None:
    if item.kind != "Equipment":
        return None
    element = model.plan.by_tag(item.tag)
    kind = getattr(element, "kind", None)
    return getattr(kind, "value", kind) if kind is not None else None


def floor_heat_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """One row per resolved radiant zone: the length the order is placed for, of cable where
    ``system`` is electric and of tube where it is hydronic.

    Kept in the BOM payload so every consumer (CLI, server, pricing) reads the same rows.
    """
    return [{"tag": zone.tag, "storey": zone.storey, "system": zone.system,
             "wire_length_ft": round(zone.wire_length_m * _M_TO_FT, 1)}
            for zone in model.floor_heat]
