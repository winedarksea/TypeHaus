"""Remember what a plan derives from the model: a plan is built once for every scale it tries."""

from __future__ import annotations

import weakref
from collections.abc import Callable, Hashable
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_KEPT: dict[int, tuple[weakref.ref, tuple, dict[Hashable, Any]]] = {}


def memo(model: ResolvedModel, key: Hashable, make: Callable[[], Any]) -> Any:
    """``make()``, once per model and ``key``; a model changed in place starts over."""
    signature = (id(model.plan), len(model.walls), len(model.solids), len(model.floors),
                 len(model.openings), sum(len(r.members) for r in model.roofs))
    here = id(model)
    kept = _KEPT.get(here)
    if kept is None or kept[0]() is not model or kept[1] != signature:
        # Bound as a default: at interpreter exit the module global is already gone.
        kept = (weakref.ref(model, lambda _ref, store=_KEPT: store.pop(here, None)), signature, {})
        _KEPT[here] = kept
    if key not in kept[2]:
        kept[2][key] = make()
    return kept[2][key]
