"""The priced estimate of a resolved model, assembled one way for every command and API."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from typehaus.pricing.prices import Prices, estimate_costs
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
