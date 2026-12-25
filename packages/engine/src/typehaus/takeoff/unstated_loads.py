"""Which circuits feed something whose load nobody states.

A sum that counts such a circuit as 0 VA is short by an unknown amount, so every reader of the
service load (the checks, the panel schedule, the takeoff, the app) asks here first.
"""

from __future__ import annotations

from collections.abc import Collection

from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.service_load import (
    _ALLOWANCE_BUCKETS,
    _connected_va,
    circuit_bucket,
    circuit_consumers,
)

_GENERAL_OUTLETS = frozenset({"receptacle", "gfci"})
UNSTATED_FIX = ("state load_va on the circuit from the appliance's nameplate (0 where nothing is "
                "connected yet), or load_va on its device type")


def load_unstated(model: ResolvedModel, circuit, served: list) -> bool:
    """Whether a load is missing here, rather than honestly none or counted another way."""
    if circuit.load_va is not None or circuit.source or circuit.spd:
        return False
    if _connected_va(model, circuit, served) > 0:
        return False
    kinds = [getattr(getattr(e, "kind", None), "value", "") for e in served]
    if "panel" in kinds:  # a feeder: its panel's own circuits carry the load
        return False
    if not served:
        return "spare" not in circuit.description.lower()
    if circuit_bucket(model, circuit, served) in _ALLOWANCE_BUCKETS:
        return False
    if all(kind in _GENERAL_OUTLETS for kind in kinds) and (
            len(kinds) > 1 or "receptacle" in circuit.description.lower()):
        return False
    return not all(e.element_kind == "Alarm" for e in served)


def unstated_circuits(model: ResolvedModel, tags: Collection[str] | None = None) -> list[str]:
    """The tags of every such circuit, in the order the house lists them."""
    served = circuit_consumers(model)
    return [c.tag for c in model.plan.library.circuits
            if (tags is None or c.tag in tags)
            and load_unstated(model, c, served.get(c.tag, []))]


def unstated_words(model: ResolvedModel, tags: Collection[str]) -> str:
    """``CKT-DW (Dishwasher), CKT-RANGE (Electric range)``."""
    return ", ".join(f"{c.tag} ({c.description})" for c in model.plan.library.circuits
                     if c.tag in tags)
