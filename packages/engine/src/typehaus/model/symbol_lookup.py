"""Which generated 3D symbol a catalog type draws with.

A leaf, so ``resolve`` can read it: ``model/canvas.py`` itself imports ``resolve``.
"""

from __future__ import annotations

from typing import Any


def model_symbol_for(item: Any) -> str | None:
    """An explicit generated model takes precedence over the plan symbol's massing."""
    representation = getattr(item, "model_representation", None)
    return getattr(representation, "symbol", None) or getattr(item, "plan_symbol", None)
