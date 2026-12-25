"""A box house with a backup microgrid: one battery, one inverter, three circuits.

The figures are round so ``test_backup_calc``'s arithmetic is checkable by hand: 10 kWh
nameplate, an 8/16 kW inverter drawing 50 W idle at 90%, an always-on circuit of 100 W and a
pump of 60 W average, and a surplus circuit of 450 W.
"""

from __future__ import annotations

from functools import cache
from types import SimpleNamespace

from _box_plan import box_library, box_plan, resolved

from typehaus.model import (
    Circuit,
    ElectricalDevice,
    ElectricalDeviceType,
    Equipment,
    EquipmentType,
    Mount,
    MountKind,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import BackupTier, DeviceKind, EquipmentKind

BATTERY_TYPE, INVERTER_TYPE = "EQ-T-BATT", "EQ-T-INV"


def _circuit(uid: str, tag: str, va: float, duty: float, tier: BackupTier, **fields) -> Circuit:
    return Circuit(uid=uid, tag=tag, panel_ref="ED-PANEL", breaker_amps=20, load_va=va,
                   duty_cycle=duty, backup_tier=tier, **fields)


CIRCUITS = (
    _circuit("CKT0000001", "CKT-A", 1000, 0.10, BackupTier.ALWAYS_ON),
    _circuit("CKT0000002", "CKT-PUMP", 1200, 0.05, BackupTier.ALWAYS_ON),
    _circuit("CKT0000003", "CKT-SUR", 900, 0.50, BackupTier.SURPLUS),
)

_TYPES = (
    EquipmentType(tag=BATTERY_TYPE, name="Battery", footprint=(inch(18), inch(10)),
                  height=inch(36), storage_kwh=10.0),
    EquipmentType(tag=INVERTER_TYPE, name="Inverter", footprint=(inch(27), inch(12)),
                  height=inch(35), inverter_kw_continuous=8.0, inverter_kw_surge=16.0,
                  pv_input_kw=12.0, inverter_idle_w=50.0, inverter_efficiency=0.90),
)
_DATA_TYPE = ElectricalDeviceType(tag="ED-T-CAM", name="Camera", footprint=(inch(4), inch(4)),
                                  height=inch(2), poe_watts=13.2)


def _equipment(uid: str, tag: str, kind: EquipmentKind, type_ref: str, x: float) -> Equipment:
    return Equipment(uid=uid, tag=tag, kind=kind, type_ref=type_ref, position=pt(ft(x), ft(7)),
                     footprint=(inch(18), inch(10)), mount=Mount(kind=MountKind.FLOOR))


@cache
def ess_plan():
    elements = (
        _equipment("EQBATT0001", "EQ-BATT", EquipmentKind.BATTERY, BATTERY_TYPE, 4),
        _equipment("EQINV00001", "EQ-INV", EquipmentKind.INVERTER, INVERTER_TYPE, 8),
        ElectricalDevice(uid="EDCAM00001", tag="ED-CAM", kind=DeviceKind.DATA_OUTLET,
                         type_ref="ED-T-CAM", position=pt(ft(12), ft(7))),
    )
    library = box_library(equipment_types=_TYPES, electrical_device_types=(_DATA_TYPE,),
                          circuits=CIRCUITS)
    return box_plan(*elements, library=library)


@cache
def ess_model():
    """Resolved once per worker; ``backup_house`` edits copies."""
    return resolved(ess_plan())


def backup_house(*, circuits=None, types=None, equipment=True, array_kw: float = 5.0):
    """A shallow copy of the model with the library edited and ``array_kw`` of panels.

    ``ResolvedModel`` is a mutable dataclass and the calc reads only ``model.plan`` and
    ``model.solar_panels``, so a copy is all a variant needs.
    """
    import copy

    model = copy.copy(ess_model())
    plan = model.plan
    updates = {}
    if circuits is not None:
        updates["circuits"] = tuple(circuits)
    if types is not None:
        updates["equipment_types"] = tuple(types)
    if updates:
        plan = plan.model_copy(update={"library": plan.library.model_copy(update=updates)})
    if not equipment:
        storey = plan.storeys[0].tag
        plan = plan.with_elements(storey, [e for e in plan.storey_elements(storey)
                                           if e.element_kind != "Equipment"])
    model.plan = plan
    model.solar_panels = [SimpleNamespace(watts=array_kw * 1000.0)] if array_kw else []
    return model


def retyped(tag: str, **update) -> tuple:
    """The equipment types with ``tag``'s edited."""
    return tuple(t.model_copy(update=update) if t.tag == tag else t for t in _TYPES)


def edited(tag: str, **update) -> tuple:
    """The circuits with ``tag``'s edited."""
    return tuple(c.model_copy(update=update) if c.tag == tag else c for c in CIRCUITS)
