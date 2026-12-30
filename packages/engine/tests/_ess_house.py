"""A box house with a backup microgrid: one battery, one inverter, three circuits.

The figures are round so ``test_backup_calc``'s arithmetic is checkable by hand: 10 kWh
nameplate, an 8/16 kW inverter drawing 50 W idle at 90%, an always-on circuit of 100 W and a
pump of 60 W average, and a surplus circuit of 450 W.

:func:`closet` is the same battery and inverter as an ESS closet for the rule tests: the box
is one storage room in Type X, with a 225 A panel, both alarms, an outdoor rapid-shutdown
initiator, an EV charger and stand-in PV records.
"""

from __future__ import annotations

from functools import cache
from types import SimpleNamespace

from _box_plan import STUD_WALL, WOOD, box_library, box_plan, box_roof, resolved
from _nec_box import two_room_plan

from typehaus.library.materials import gypsum
from typehaus.model import (
    Alarm,
    AlarmKind,
    Appliance,
    ApplianceType,
    Assembly,
    Circuit,
    ClearancePolicy,
    ClearanceZone,
    ElectricalDevice,
    ElectricalDeviceType,
    Equipment,
    EquipmentType,
    Footprint2D,
    Layer,
    LayerFunction,
    Location,
    Mount,
    MountKind,
    Occupancy,
    Room,
    WallAttachment,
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


# --- the ESS closet the R327 / NEC rule tests edit -------------------------------------------

_X = (Layer(name="x", material_ref="gwb-x", thickness=inch(0.625),
            function=LayerFunction.FINISH),)
#: ``EXT`` carries 5/8" Type X; ``PLAIN`` is the same thickness in regular board.
CLOSET_WALLS = tuple(
    Assembly(tag=tag, layers=(*STUD_WALL.layers, _X[0].model_copy(update={"material_ref": ref})))
    for tag, ref in (("EXT", "gwb-x"), ("PLAIN", "gwb")))


def _dtype(tag: str, **fields) -> ElectricalDeviceType:
    return ElectricalDeviceType(tag=tag, name=tag, footprint=(inch(4), inch(4)),
                                height=inch(4), **fields)


CLOSET_TYPES = {
    "equipment_types": (
        EquipmentType(
            tag=BATTERY_TYPE, name="Battery", footprint=(inch(18), inch(10)), height=inch(36),
            storage_kwh=10.0, ul_9540_listed=True, battery_nominal_voltage_v=51.2,
            clearances=(ClearanceZone(
                purpose="ess separation", policy=ClearancePolicy.REQUIRED,
                footprint=Footprint2D(points=tuple(pt(inch(x), inch(y)) for x, y in (
                    (-45, -41), (45, -41), (45, 41), (-45, 41))))),)),
        EquipmentType(
            tag=INVERTER_TYPE, name="Inverter", footprint=(inch(27), inch(12)),
            height=inch(35), inverter_kw_continuous=8.0, max_overcurrent_a=60,
            rsd_shutdown_scope=("pv_array", "ac_output", "ess")),
    ),
    "electrical_device_types": (
        _dtype("ED-T-PANEL", bus_amps=225, service_amps=200, main_feed_end="top", spaces=60),
        _dtype("ED-T-RSD", rsd_initiator=True),
        _dtype("ED-T-OUTLET"),
    ),
    "appliance_types": (ApplianceType(tag="APPL-T-EVSE", name="EVSE",
                                      footprint=(inch(10), inch(6)), height=inch(14),
                                      connector_holster_height=inch(48)),),
}

CLOSET_CIRCUITS = (
    *(c.model_copy(update={"slot": slot}) for c, slot in zip(CIRCUITS, (2, 4, 6), strict=True)),
    Circuit(uid="CKT0000004", tag="CKT-GRID", panel_ref="ED-PANEL", breaker_amps=50, poles=2,
            slot=57, source=True, conductor_awg="6"),
    Circuit(uid="CKT0000005", tag="CKT-EV", panel_ref="ED-PANEL", breaker_amps=40, poles=2,
            slot=1, load_va=7200, load_class="ev"),
    # Takes the other-than-main breaker sum over the bus, so 705.12(B)(3) does not hold.
    Circuit(uid="CKT0000006", tag="CKT-MORE", panel_ref="ED-PANEL", breaker_amps=100, poles=2,
            slot=5),
)


def _placed(uid: str, tag: str, kind: EquipmentKind, type_ref: str, room: str,
            x: float) -> Equipment:
    return _equipment(uid, tag, kind, type_ref, x).model_copy(
        update={"room": room, "circuit": "CKT-GRID"})


def _on_wall(uid: str, tag: str, kind: DeviceKind, type_ref: str, face: str) -> ElectricalDevice:
    """On the south wall: ``left`` is indoors, ``right`` outdoors."""
    return ElectricalDevice(
        uid=uid, tag=tag, kind=kind, type_ref=type_ref,
        mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
        location=Location(attachment=WallAttachment(wall_ref="W-1b", face=face,
                                                    distance_from_start=ft(5))))


FAR = {"RM-ESS": "RM-MECH", "RM-MECH": "RM-ESS"}


def closet_elements() -> tuple:
    return (
        box_roof(bearing_refs=("W-4", "W-2"), ridge_direction="y"),  # carries the lid
        Room(uid="RMESS00001", tag="RM-ESS", seed=pt(ft(5), ft(7)),
             occupancy=Occupancy.STORAGE, ceiling=ft(8), ceiling_lining=_X),
        Room(uid="RMMECH0001", tag="RM-MECH", seed=pt(ft(15), ft(7)),
             occupancy=Occupancy.MECHANICAL),
        _placed("EQBATT0001", "EQ-BATT", EquipmentKind.BATTERY, BATTERY_TYPE, "RM-ESS", 8.5),
        # Across the partition: 36" from the pack, inside its zone in plan.
        _placed("EQINV00001", "EQ-INV", EquipmentKind.INVERTER, INVERTER_TYPE, "RM-MECH", 11.5),
        ElectricalDevice(uid="EDPANEL001", tag="ED-PANEL", kind=DeviceKind.PANEL,
                         type_ref="ED-T-PANEL", position=pt(ft(17), ft(7)), room="RM-MECH"),
        _on_wall("EDRSD00001", "ED-RSD", DeviceKind.SWITCH, "ED-T-RSD", "right"),
        Appliance(uid="APEVSE0001", tag="AP-EVSE", type_ref="APPL-T-EVSE",
                  room="RM-MECH", position=pt(ft(14), ft(12))),
        ElectricalDevice(uid="EDEVSE0001", tag="ED-EV", kind=DeviceKind.RECEPTACLE,
                         type_ref="ED-T-OUTLET", circuit="CKT-EV", room="RM-MECH",
                         position=pt(ft(14), ft(13))),
        Alarm(uid="ALSMOKE001", tag="AL-SMOKE", kind=AlarmKind.SMOKE, room="RM-ESS"),
        Alarm(uid="ALHEAT0001", tag="AL-HEAT", kind=AlarmKind.HEAT, room="RM-ESS"),
    )


def modules(count: int = 4, **update) -> list:
    """Stand-in PV records, one string, each with its own shutdown receiver."""
    fields = {"string": "STR-1", "voc": 40.0, "voc_cold": 45.0, "isc": 14.0, "rsd": True,
              "watts": 450.0, **update}
    return [SimpleNamespace(tag=f"PV-{i}", **fields) for i in range(1, count + 1)]


@cache
def _closet_model():
    return resolved(closet_plan())


def closet_plan(*, types: dict | None = None, circuits=None, edit: dict | None = None,
                drop: tuple = (), partition: str = "EXT", board_room: str = "RM-ESS"):
    """The closet, with ``types={tag: fields}``, ``circuits``, ``edit={tag: fields}`` for
    placed elements and ``drop`` tags. The partition's board faces ``board_room``."""
    catalog = {name: tuple(t.model_copy(update=(types or {}).get(t.tag, {})) for t in rows)
               for name, rows in CLOSET_TYPES.items()}
    elements = tuple(e.model_copy(update=(edit or {}).get(e.tag, {}))
                     for e in closet_elements() if e.tag not in drop)
    plan = two_room_plan(
        *elements,
        materials=(WOOD, *(m for m in gypsum.MATERIALS if m.tag in ("gwb", "gwb-x"))),
        assemblies=CLOSET_WALLS,
        circuits=CLOSET_CIRCUITS if circuits is None else tuple(circuits), **catalog)
    lining = {"assembly": partition, "interior_room": FAR[board_room]}  # layer 0 is the stud
    return plan.with_elements("main", [
        e.model_copy(update=lining) if e.tag == "W-P" else e
        for e in plan.storey_elements("main")])


def closet(*, panels: list | None = None, conduits: list | None = None, bonds=None, **edits):
    """``(plan, model)``: :func:`closet_plan` resolved, PV records swapped in on a copy.

    The unedited plan resolves once per worker; any edit resolves its own."""
    import copy

    model = resolved(closet_plan(**edits)) if edits else copy.copy(_closet_model())
    model.solar_panels = modules() if panels is None else panels
    model.conduits = conduits or []
    if bonds is not None:
        model.grounding = SimpleNamespace(bonds=bonds)
    return model.plan, model
