"""Two small pieces of ``server/state.py`` that need nothing from the state itself."""

from __future__ import annotations

import os
import time
from typing import Any

from typehaus.model.plan import PlanModel


def plan_dump(plan: PlanModel) -> tuple[dict[str, Any], dict[str, Any]]:
    """A comparable dump: ``PlanModel.model_dump`` serializes elements as the base
    ``Element`` (uid and tag only), so each element is dumped with its own fields."""
    return (plan.model_dump(exclude={"elements"}),
            {el.tag: el.model_dump() for el in plan.all_elements()})


def debug_delay() -> None:
    """``TYPEHAUS_DEBUG_DELAY_MS`` injects latency into a mutation, for the browser harness."""
    delay_ms = os.environ.get("TYPEHAUS_DEBUG_DELAY_MS")
    if delay_ms:
        time.sleep(float(delay_ms) / 1000.0)
