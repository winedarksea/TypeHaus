"""Which circuits feed something whose load nobody states.

One such load is enough: the circuit's sum is then short, whatever else is on it. A sum that
counts such a circuit as 0 VA is short by an unknown amount, so every reader of the service load
(the checks, the panel schedule, the takeoff, the app) asks here first.
"""

from __future__ import annotations

from collections.abc import Collection

from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.lighting_supplies import input_va
from typehaus.takeoff.service_load import (
    _ALLOWANCE_BUCKETS,
    _connected_va,
    _evse_unrated,
    circuit_bucket,
    circuit_consumers,
)

_GENERAL_OUTLETS = frozenset({"receptacle", "gfci"})
_LOAD_KINDS = frozenset({"light", "led_driver", "receptacle_240"})
UNSTATED_FIX = ("state load_va on the circuit from the appliance's nameplate (0 where nothing is "
                "connected yet), or load_va on its device type")


def unstated_parts(model: ResolvedModel, served: list) -> list:
    """What on a circuit draws current that the sum of its consumers does not hold.

    Switches, outlets and boxes are not loads. An alarm head's draw is exempt.
    """
    types = {t.tag: t for t in model.plan.library.electrical_device_types}
    parts = []
    for element in served:
        if element.element_kind == "Alarm":
            continue
        product = types.get(getattr(element, "type_ref", None) or "")
        if element.element_kind == "LightRun":  # a 24 V run's load is on its supply
            if element.psu_ref is None and getattr(product, "watts_per_ft", None) is None:
                parts.append(element)
        elif element.element_kind == "ElectricalDevice":
            if (element.kind.value in _LOAD_KINDS and not element.psu_ref
                    and (product is None or input_va(product) is None)):
                parts.append(element)
        else:  # equipment and the like: only the circuit's own load_va counts it
            parts.append(element)
    return parts


def sum_is_short(model: ResolvedModel, circuit, served: list) -> bool:
    """Whether the circuit's connected VA leaves something out, allowance circuits included."""
    return (circuit.load_va is None and not _evse_unrated(model, circuit, served)
            and bool(unstated_parts(model, served)))


def load_unstated(model: ResolvedModel, circuit, served: list) -> bool:
    """Whether a load is missing here, rather than honestly none or counted another way."""
    if circuit.load_va is not None or circuit.source or circuit.spd:
        return False
    kinds = [getattr(getattr(e, "kind", None), "value", "") for e in served]
    if "panel" in kinds:  # a feeder: its panel's own circuits carry the load
        return False
    if _evse_unrated(model, circuit, served):  # 120.57 gives the figure
        return False
    parts = unstated_parts(model, served)
    if not parts and _connected_va(model, circuit, served) > 0:
        return False
    if not served:
        return "spare" not in circuit.description.lower()
    if circuit_bucket(model, circuit, served) in _ALLOWANCE_BUCKETS:
        return False
    if parts:
        return True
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
