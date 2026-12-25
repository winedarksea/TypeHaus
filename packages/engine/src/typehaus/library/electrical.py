"""Ordinary electrical-device catalog shared by house plans."""

from __future__ import annotations

from typehaus import ElectricalDeviceType, Service, ServicePort
from typehaus.library.network_devices import ACCESS_POINT_DEVICE_TYPES
from typehaus.model import DeviceKind, ModelRepresentation
from typehaus.model.nec import NEC, cite
from typehaus.quantities import ft, inch

_P120 = (ServicePort(tag="power", service=Service.POWER_120, position=(ft(0), ft(0), ft(0))),)
_P240 = (ServicePort(tag="power", service=Service.POWER_240, position=(ft(0), ft(0), ft(0))),)
_SOURCE = (
    "Commodity electrical device class; final selection must meet the governing electrical code."
)


# Wiring-device faces: footprint = (face width, projection past the plate), height = face
# height (placeable_symbols/switches.py). The plate and box are derived, never in the type.
_DECORA = (inch(1.31), inch(0.2))
_DECORA_2G = (inch(2.75), inch(0.2))
_DECORA_H = inch(2.63)
_ROUND_240 = (inch(2.5), inch(0.25))
_ROUND_240_H = inch(2.5)


def _device(tag: str, kind: DeviceKind, name: str, footprint, height, ports,
            **facts) -> ElectricalDeviceType:
    return ElectricalDeviceType(
        tag=tag, kind=kind, name=name, footprint=footprint, height=height, ports=ports,
        source=_SOURCE, **facts
    )


ALL_ELECTRICAL_DEVICE_TYPES = (
    _device("ED-T-SWITCH", DeviceKind.SWITCH, "Wall switch", _DECORA, _DECORA_H, _P120,
            model_representation=ModelRepresentation(symbol="wall-switch-toggle")),
    _device("ED-T-RECEPTACLE", DeviceKind.RECEPTACLE, "Receptacle", _DECORA, _DECORA_H, _P120,
            model_representation=ModelRepresentation(symbol="receptacle-duplex")),
    _device(
        "ED-T-JBOX", DeviceKind.JUNCTION_BOX,
        "NEMA 3R weatherproof junction box",
        (inch(6), inch(6)),
        inch(4),
        _P120,
        plan_symbol="junction-box",
    ),
    _device("ED-T-RECEPTACLE-GFCI", DeviceKind.RECEPTACLE_GFCI, "GFCI receptacle",
            _DECORA, _DECORA_H, _P120,
            model_representation=ModelRepresentation(symbol="receptacle-gfci")),
    _device(
        "ED-T-RECEPTACLE-WR-GFCI", DeviceKind.RECEPTACLE_GFCI,
        "WR GFCI receptacle, in-use cover, non-metallic gasketed box",
        _DECORA,
        _DECORA_H,
        _P120,
        nema="5-20R",
        weather_resistant=True,
        in_use_cover=True,
        model_representation=ModelRepresentation(symbol="receptacle-gfci"),
    ),
    _device(
        "ED-T-RECEPTACLE-240", DeviceKind.RECEPTACLE_240,
        "240V appliance receptacle, NEMA 14-50",
        _ROUND_240,
        _ROUND_240_H,
        _P240,
        nema="14-50R",
        model_representation=ModelRepresentation(symbol="receptacle-round-50"),
    ),
    _device(
        "ED-T-RECEPTACLE-520S", DeviceKind.RECEPTACLE,
        "NEMA 5-20R single receptacle, 20A",
        _DECORA,
        _DECORA_H,
        _P120,
        model_representation=ModelRepresentation(symbol="receptacle-single-120"),
    ),
    _device(
        "ED-T-RECEPTACLE-620", DeviceKind.RECEPTACLE_240,
        "NEMA 5-20R/6-20R dual-voltage receptacle",
        _DECORA_2G,
        _DECORA_H,
        (
            ServicePort(tag="power-120", service=Service.POWER_120, position=(ft(0), ft(0), ft(0))),
            ServicePort(tag="power-240", service=Service.POWER_240, position=(ft(0), ft(0), ft(0))),
        ),
        nema="5-20R/6-20R",
        model_representation=ModelRepresentation(symbol="receptacle-combined"),
    ),
    _device(
        "ED-T-RECEPTACLE-QUAD-520", DeviceKind.RECEPTACLE,
        "20A NEMA 5-20R quadruplex receptacle, surface box",
        _DECORA_2G, _DECORA_H, _P120,
        nema="5-20R",
        model_representation=ModelRepresentation(symbol="receptacle-quad"),
    ),
    _device(
        "ED-T-METER", DeviceKind.METER,
        "Class 320 meter-main, 320A continuous, two 200A mains outdoors",
        (inch(20), inch(8)),
        inch(36),
        _P240,
        service_amps=320,
        plan_symbol="meter",
        model_representation=ModelRepresentation(symbol="meter-main-class320"),
        exterior_mount="strut",  # a 36" can hangs on a strut pair, never on a block (#142)
    ),
    _device(
        "ED-T-METER-200", DeviceKind.METER,
        # The service disconnect (2026 NEC 230.70(A)(1) puts it outdoors): a meter-main.
        "200A meter-main, ringless socket with 200A main breaker, NEMA 3R, outdoors",
        (inch(11), inch(4)),
        inch(15),
        _P240,
        service_amps=200,
        plan_symbol="meter",
        exterior_mount="strut",
    ),
    # A specification class: the purchased SPD is marked UL 1449 Type 2, In 10 kA or more
    # (NEC 230.67), and that marking is what the check reads.
    _device(
        "ED-T-SPD-T2", DeviceKind.SPD,
        "Type 2 SPD, 120/240V split phase, UL 1449, In 10 kA min",
        (inch(5), inch(3)),
        inch(6),
        (),
        plan_symbol="spd",
        spd_class="2",
        spd_nominal_discharge_ka=10,
        spd_listing="UL 1449 Type 2",
    ),
    _device(
        "ED-T-DISCONNECT-3R", DeviceKind.DISCONNECT,
        "NEMA 3R disconnect, 240V",
        (inch(6.5), inch(3.25)),
        inch(9.5),
        _P240,
        plan_symbol="disconnect",
    ),
    _device(
        "ED-T-EV-620", DeviceKind.RECEPTACLE_240,
        "EV receptacle, NEMA 6-20R",
        _DECORA,
        _DECORA_H,
        _P240,
        nema="6-20R",
        load_va=3840,
        model_representation=ModelRepresentation(symbol="receptacle-240"),
    ),
    _device(
        "ED-T-EV-1450", DeviceKind.RECEPTACLE_240,
        "EV receptacle, NEMA 14-50R",
        _ROUND_240,
        _ROUND_240_H,
        _P240,
        nema="14-50R",
        load_va=9600,
        model_representation=ModelRepresentation(symbol="receptacle-round-50"),
    ),
    _device(
        "ED-T-RECEPTACLE-1430", DeviceKind.RECEPTACLE_240,
        "Dryer receptacle, NEMA 14-30R",
        _ROUND_240,
        _ROUND_240_H,
        _P240,
        nema="14-30R",
        load_va=5000,
        model_representation=ModelRepresentation(symbol="receptacle-round-30"),
    ),
    _device(
        "ED-T-PV-JB", DeviceKind.JUNCTION_BOX,
        "PV junction box, NEMA 3R",
        (inch(6), inch(6)),
        inch(4),
        _P240,
        plan_symbol="junction-box",
        model_representation=ModelRepresentation(symbol="pv-junction-box"),
    ),
    _device(
        "ED-T-FLOOR-STAT", DeviceKind.SWITCH, "Radiant floor thermostat, 120V",
        (inch(4), inch(2)), inch(4), _P120,
        model_representation=ModelRepresentation(symbol="thermostat"),
    ),
    _device(
        "ED-T-NET-ENCLOSURE", DeviceKind.DATA_OUTLET,
        "Structured media enclosure, 28in (router + PoE switch + patch)",
        (inch(15), inch(4)),
        inch(28),
        (
            ServicePort(tag="power", service=Service.POWER_120, position=(ft(0), ft(0), ft(0))),
            ServicePort(tag="data", service=Service.DATA, position=(ft(0), ft(0), ft(0))),
        ),
        ifc_entity="IfcCommunicationsAppliance",
        ifc_predefined_type="NETWORKHUB",
    ),
    *ACCESS_POINT_DEVICE_TYPES,
    _device(
        "ED-T-DATA-JACK", DeviceKind.DATA_OUTLET,
        "Data outlet, single-gang RJ45 (Cat 6A)",
        _DECORA,
        _DECORA_H,
        (ServicePort(tag="data", service=Service.DATA, position=(ft(0), ft(0), ft(0))),),
        device_box=True,
        model_representation=ModelRepresentation(symbol="device-blank"),
        ifc_entity="IfcCommunicationsAppliance",
        ifc_predefined_type="NETWORKAPPLIANCE",
    ),
    _device(
        "ED-T-SWITCH-DIM", DeviceKind.SWITCH,
        "Wall dimmer, 120V LED-rated",
        _DECORA,
        _DECORA_H,
        _P120,
        control="dimmer",
        model_representation=ModelRepresentation(symbol="wall-switch-dimmer"),
    ),
    _device(
        "ED-T-SWITCH-TIMER", DeviceKind.SWITCH,
        "Wall timer switch, smart, 120V",
        _DECORA,
        _DECORA_H,
        _P120,
        control="timer",
        model_representation=ModelRepresentation(symbol="wall-switch-timer"),
    ),
)


# --- panelboards ---------------------------------------------------------------------------
#
# A ladder of load centres by bus rating, deliberately NOT in ALL_ELECTRICAL_DEVICE_TYPES: a
# house opts in to the one it installs (``*PANEL_TYPES`` or a single row), because a panel
# nobody placed has no business in a catalog. ``service_amps`` is the panel's OWN main —
# ``code.NEC_705_12_interconnection`` reads it before the service size, so a feeder panel
# must state it. ``bus_amps`` is stated only where it exceeds the main (a backfed bus).
_PANEL_SOURCE = (f"UL 67 panelboard / load centre class ({cite(NEC.PANELBOARDS)}); spaces "
                 "and bus rating per the selected product's label")
# Square D datasheets (Schneider Electric product data sheets): HOM2040M200PC Oct 2020, QO154M200P
# Jul 2025 (its p.4 drawing: 3.75" box). The QO cover is ordered separately; the 54-space
# surface cover is the QOCMF54UC (1.04" deep, 40.52 x 15.52), so the modelled front is box +
# cover. Width and height stay the box's: the cover's flange overhangs them by about 5/8".
_HOM_SOURCE = ("Square D Homeline HOM2040M200PC, box 9, 29.84 x 14.25 x 3.74 in: "
               "media.distributordatasolutions.com/schneider2/2020q4/documents/"
               "697d8684e4e82cb187f72cbf4195e8da2353500a.pdf")
_QO_SOURCE = ("Square D QO154M200P, box 12, 39.37 x 14.25 x 3.75 in (data sheet p.4 drawing): "
              "media.distributordatasolutions.com/schneider_synd/2023q3/documents/"
              "058cd7d643227d93951a735234764cda7597a89b.pdf; plus QOCMF54UC surface cover, "
              "1.04 in deep: se.com/us/en/product/QOCMF54UC")
_QO_DEPTH = inch(3.75 + 1.04)
_PANEL_DEPTH = inch(4)


def _panel(tag: str, name: str, width, height, *, spaces: int, main: int,
           bus: int | None = None, depth=_PANEL_DEPTH,
           source: str = _PANEL_SOURCE) -> ElectricalDeviceType:
    return ElectricalDeviceType(
        tag=tag, kind=DeviceKind.PANEL, name=name, footprint=(width, depth), height=height,
        plan_symbol="panel",
        spaces=spaces, service_amps=main, bus_amps=bus, source=source,
        ports=(ServicePort(tag="service", service=Service.POWER_240,
                           position=(ft(0), ft(0), ft(0))),))


PANEL_TYPES = (
    _panel("ED-T-PANEL-100A", "100A load centre, 20 spaces", inch(14), ft(2),
           spaces=20, main=100),
    _panel("ED-T-PANEL-200A", "200A main, 200A bus, 20 spaces", inch(14.25), inch(29.84),
           spaces=20, main=200, bus=200, depth=inch(3.74), source=_HOM_SOURCE),
    _panel("ED-T-PANEL-225A", "225A bus, 200A main, 54 spaces", inch(14.25), inch(39.37),
           spaces=54, main=200, bus=225, depth=_QO_DEPTH, source=_QO_SOURCE),
)

_PANEL_BY_TAG = {t.tag: t for t in PANEL_TYPES}


def panel_type(row: str, /, **update) -> ElectricalDeviceType:
    """The library panel row ``row``, with ``update`` (a house's own tag, name, ports)
    applied — keyword arguments because the editable dialect has no dict or ``model_copy``."""
    return _PANEL_BY_TAG[row].model_copy(update=update)
