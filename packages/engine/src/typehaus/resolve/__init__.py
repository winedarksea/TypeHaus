"""Resolve stage — validated PlanModel to the ResolvedModel IR.

The exported names load on first use. Python runs this file before any submodule, so an
eager import of the pipeline made ``resolve.overlay`` or ``resolve.compass`` load the whole
resolver, and every lower layer that borrows one of them close an import cycle.
"""

from __future__ import annotations

import importlib
from typing import Any

_HOMES = {
    "typehaus.resolve.pipeline": ("resolve", "resolve_preview"),
    "typehaus.resolve.clear_zones": ("ResolvedClearZone",),
    "typehaus.resolve.model": (
        "BoundaryCondition", "FramedMember", "ResolvedCanvasObject", "ResolvedFloorHeat",
        "ResolvedLayer", "ResolvedModel", "ResolvedOpening", "ResolvedRoof", "ResolvedRoom",
        "ResolvedSolid", "ResolvedStair", "ResolvedWall", "StackEdge"),
}
_HOME = {name: module for module, names in _HOMES.items() for name in names}

__all__ = list(_HOME)


def __getattr__(name: str) -> Any:
    if name in _HOME:
        return getattr(importlib.import_module(_HOME[name]), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted([*globals(), *__all__])
