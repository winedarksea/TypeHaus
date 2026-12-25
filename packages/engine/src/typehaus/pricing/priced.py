"""The priced estimate of a resolved model, assembled one way for every command and API."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from typehaus.pricing.price_file import ZERO, PriceRange
from typehaus.pricing.prices import ESTIMATE_PLANS, Prices, estimate_costs
from typehaus.takeoff.labels import LabelIndex
from typehaus.takeoff.product_labels import product_labels
from typehaus.takeoff.space_summary import estimate_areas


def priced_estimate(bom: dict[str, Any], model: Any, prices: Prices | None, *,
                    labels: LabelIndex | None = None,
                    level_of: Mapping[str, str] | None = None) -> dict[str, Any] | None:
    """``estimate_costs`` over the model's own $/sf areas and specified products; None where
    the house states no prices."""
    if prices is None:
        return None
    return estimate_costs(bom, prices, estimate_areas(model), product_labels(model.plan),
                          labels, level_of=level_of)


def quantity_estimate(bom: dict[str, Any], *, labels: LabelIndex | None = None,
                      level_of: Mapping[str, str] | None = None) -> dict[str, Any]:
    """The estimate of a house that states no prices: every row it lists as unpriced, with its
    trade, codes and level. Each is at $0, which is not a price: a caller leaves the money out."""
    listed = estimate_costs(bom, Prices(path=Path()))["unpriced"]
    tables: dict[str, dict[str, PriceRange]] = {
        # Read from the same table as [placeables], which lists every one of its rows.
        name: {} for name, *_ in ESTIMATE_PLANS if name != "furnishings"}
    for row in listed:
        if row["section"] in tables:
            tables[row["section"]][row["key"]] = ZERO
    return estimate_costs(bom, Prices(path=Path(), **tables), labels=labels, level_of=level_of)
