"""``[column_trim]``: the bead in a round column's reveal ring (``Post.top``), and its bed.

The bead bills by the foot round its flat face (``column_bead`` solids) and by the stick of
its product's ``stock_length``, pooled, since one stick rings more than one column; the
sealant by the cartridge at the reveal's ``sealant_per_tube``. Priced keyed on ``product``.
"""

from __future__ import annotations

import math
from typing import Any

from typehaus.model.structure import Post
from typehaus.quantities import M_PER_FT


def column_trim_takeoff(model: Any) -> list[dict[str, Any]]:
    library = model.plan.library
    reveals = {e.tag: e.top.reveal for e in model.plan.all_elements()
               if isinstance(e, Post) and e.top is not None and e.top.reveal is not None}
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    for solid in model.solids:
        if solid.category != "column_bead" or not solid.trim_length_m:
            continue
        reveal = reveals[solid.host_ref]
        for item, product in (("bead", solid.product), ("sealant", reveal.sealant_ref)):
            if product is None:
                continue
            row = rows.setdefault((item, product), {
                "item": item, "product": product, "count": 0, "length_m": 0.0,
                "per_piece_m": None, "tags": set()})
            row["length_m"] += solid.trim_length_m
            row["tags"].add(solid.host_ref)
            if item == "sealant":
                row["per_piece_m"] = reveal.sealant_per_tube.meters
            else:
                stock = library.product(product).stock_length if library.product(product) else None
                row["per_piece_m"] = stock.meters if stock is not None else None
    out = []
    for _, row in sorted(rows.items()):
        per = row.pop("per_piece_m")
        length = row.pop("length_m")
        row["count"] = math.ceil(length / per - 1e-9) if per else 0
        row["length_ft"] = round(length / M_PER_FT, 2)
        out.append({**row, "tags": sorted(row["tags"])})
    return out
