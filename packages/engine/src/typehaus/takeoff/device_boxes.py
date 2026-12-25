"""Device boxes, covers or rings and wall plates (→ resolve/device_boxes.py, decision #93).

The device itself bills in ``[placeables]`` by its type; this is the box behind it and the
cover or ring in front, so neither is billed twice; a bracket bought apart from its box
(``BoxSupport.product_ref``, #149) is a ``support`` line.
"""

from __future__ import annotations

from typehaus.resolve.model import ResolvedModel


def device_box_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """One row per (box, cover or plate Product, mounting): count, role, the devices served.

    Split by mounting because one product can serve two mountings that install differently:
    RACO 232 is a Tapcon-set surface box on concrete and a flush box a raceway reaches in a
    framed cavity. ``[electrical_boxes]`` may key ``<product>:<mounting>`` (pricing/prices.py).
    """
    rows: dict[tuple[str, str], dict[str, object]] = {}
    for box in model.device_boxes:
        for role, ref in (("box", box.box_product), ("cover", box.cover_product),
                          ("plate", box.plate_product), ("support", box.support_product)):
            if ref is None or (role == "box" and box.box_supplied):
                continue  # a fixture-supplied box is in the fixture's price
            product = model.plan.library.product(ref)
            row = rows.setdefault((ref, box.mounting), {
                "product": ref, "role": role, "mounting": box.mounting,
                "name": (product.name or product.model) if product is not None else ref,
                "count": 0, "tags": []})
            row["count"] = int(row["count"]) + 1
            tags = row["tags"]
            assert isinstance(tags, list)
            tags.extend(box.device_tags or (box.device_tag,))
    return [{**row, "tags": sorted(row["tags"])}  # type: ignore[arg-type]
            for row in (rows[key] for key in sorted(rows))]
