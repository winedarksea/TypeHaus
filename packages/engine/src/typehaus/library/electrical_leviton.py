"""Opt-in Leviton devices: products, their device types and the two face materials.

Name ``LEVITON_PRODUCTS``, ``LEVITON_DEVICE_TYPES`` and ``LEVITON_MATERIALS`` in the plan's
``Library``, or pick rows. Geometry is read off the maker's drawings; no price, no decision.

``footprint`` is (face width, projection past the plate), ``height`` the face height; the plate
and box are derived (BoxStandard). ``rear_projection`` is behind the strap, graded against box
depth (NEC 314.24(B)); unauthored where no drawing states it.
"""

from __future__ import annotations

from typehaus.model import (
    DeviceKind,
    ElectricalDeviceType,
    Material,
    ModelRepresentation,
    Product,
    Service,
    ServicePort,
)
from typehaus.quantities import ft, inch

_PRODUCTS_URL = "https://leviton.com/products/"
_PAGE = "Leviton product page."
_DRAWING = "Leviton device drawings."

_ORIGIN = (ft(0), ft(0), ft(0))
P120 = (ServicePort(tag="power", service=Service.POWER_120, position=_ORIGIN),)
P240 = (ServicePort(tag="power", service=Service.POWER_240, position=_ORIGIN),)
PBOTH = (
    ServicePort(tag="power-120", service=Service.POWER_120, position=_ORIGIN),
    ServicePort(tag="power-240", service=Service.POWER_240, position=_ORIGIN),
)
FACE = (inch(1.29), inch(0.05))  # Lever Edge Decora face, 0.30" past strap less a 1/4" plate
FACE_H = inch(2.61)
_WHITE = {"device-face": "device-white"}
_BLACK = {"device-face": "device-black"}

LEVITON_MATERIALS = (
    Material(tag="device-white", name="Wiring device / nylon wall plate, white",
             color="#f2f1ec", source="Leviton white (-W / -WH) devices and plates."),
    Material(tag="device-black", name="Wiring device face, black",
             color="#1c1c1c", source="Leviton 1450R and 278 power receptacles ship black."),
)


def product(model: str, name: str, url: str | None = None, *, brand: str = "Leviton",
            source: str = _PAGE) -> Product:
    return Product(tag=f"PROD-{brand.upper()}-{model}", brand=brand, model=model, name=name,
                   url=url or _PRODUCTS_URL + model.lower(), source=source)


def device_type(tag, name, prod, *, ports=P120, symbol="receptacle-duplex", footprint=FACE,
                height=FACE_H, colour=_WHITE, source=_DRAWING, **facts) -> ElectricalDeviceType:
    """``prod`` is a Product, or its tag."""
    rep = ModelRepresentation(symbol=symbol, material_refs=colour) if symbol else None
    return ElectricalDeviceType(
        tag=tag, name=name, footprint=footprint, height=height, ports=ports,
        product_ref=getattr(prod, "tag", prod), model_representation=rep, source=source,
        **facts)


# --- receptacles -----------------------------------------------------------------------
E5825 = product("E5825-W", "Lever Edge duplex, 20 A, tamper-resistant, white")
E5325 = product("E5325-W", "Lever Edge duplex, 15 A, tamper-resistant, white")
GFTR2 = product("GFTR2-W", "Lever Edge SmartlockPro GFCI, 20 A, TR, white")
GFTR1 = product("GFTR1-W", "Lever Edge SmartlockPro GFCI, 15 A, TR, white")
GFTA2 = product("GFTA2-W", "SmartlockPro GFCI with audible alarm, 20 A, TR, white")
GFWT2 = product("GFWT2-W", "SmartlockPro GFCI, weather-resistant, 20 A, TR, white")
GFWT1 = product("GFWT1-W", "SmartlockPro GFCI, weather-resistant, 15 A, TR, white")
GFRBF = product("GFRBF-W", "SmartlockPro Slim blank-face GFCI, 20 A feed-through, white")
T5836 = product("T5836-W", "Decora duplex with 60 W USB-C PD, 20 A TR, white")
T5380 = product("T5380-W", "Decora surge duplex, 20 A TR, white", _PRODUCTS_URL + "t5380")
T6525 = product("T6525-W", "Decora guide-light duplex, 15 A TR, white")
GFNL2 = product("GFNL2-W", "SmartlockPro GFCI with dusk-sensing LED guide light, 20 A TR, white")
T5020 = product("T5020-W", "Single receptacle 5-20R, smooth face, TR, white",
                "https://leviton.com/")
T5461 = product("T5461-W", "Single receptacle 6-20R, smooth face, 20 A 250 V, TR, white")
R278 = product("278", "30 A dryer receptacle 14-30R", _PRODUCTS_URL + "278")
IN_USE = product("5980-UCL", "Extra-duty clear in-use cover")
R1450 = Product(
    tag="PROD-LEVITON-1450R", brand="Leviton", model="1450R",
    name="50 A heavy-duty EV charging receptacle, NEMA 14-50R",
    url=_PRODUCTS_URL + "1450r",
    source="Leviton specification sheet, catalog 1450R: 50 A, 125/250 VAC, 3-pole 4-wire, "
           "flush mount, black, cULus listed (UL 498). Terminals take #4, #6 or #8 AWG copper "
           "only (#10 solid permitted for the ground).")

# The in-use cover rides with the WR GFCI: its own product so a schedule prints both.
_GFCI20 = dict(symbol="receptacle-gfci", footprint=(inch(1.29), inch(0.10)), height=inch(2.70),
               rear_projection=inch(1.03))  # SLIM GFCI drawing: 0.35" front, 1.03" rear
_SINGLE = dict(footprint=(inch(1.4), inch(0.07)), height=inch(1.4), plate="standard",
               plate_openings=("single",))  # round smooth-face body (not Decora), 80704-W
_COMBINED = dict(ports=PBOTH, footprint=(inch(3.10), inch(0.07)), height=FACE_H,
                 nema="5-20R/6-20R", symbol="receptacle-combined", gangs=2, plate="standard",
                 plate_openings=("single", "decora"), rear_projection=inch(0.88))

# E5825 has no drawing of its own: the E5325's 0.88" rear stands in (verify).
DUPLEX_20 = device_type("ED-T-LEV-DUPLEX-20", "Lever Edge duplex 20 A TR (E5825-W)", E5825,
                        nema="5-20R", rear_projection=inch(0.88))
# The body is the trim plate; its 1/4" proud of the gypsum is not published.
DUPLEX_20_RECESSED = device_type(
    "ED-T-LEV-DUPLEX-20-REC", "Lever Edge duplex 20 A TR (E5825-W), recessed IN BOX", E5825,
    footprint=(inch(4.2), inch(0.25)), height=inch(6.698), nema="5-20R", box_use="recessed")
DUPLEX_20_HANDY = device_type(
    "ED-T-LEV-DUPLEX-20-HANDY", "Lever Edge duplex 20 A TR (E5825-W), handy box and cover",
    E5825, nema="5-20R", rear_projection=inch(0.88), box_use="handy")
DUPLEX_15 = device_type("ED-T-LEV-DUPLEX-15", "Lever Edge duplex 15 A TR (E5325-W)", E5325,
                        nema="5-15R", rear_projection=inch(0.88))
GFCI_20 = device_type("ED-T-LEV-GFCI-20", "GFCI 20 A TR at the device (GFTR2-W)", GFTR2,
                      nema="5-20R", **_GFCI20)
GFCI_15 = device_type("ED-T-LEV-GFCI-15", "GFCI 15 A TR at the device (GFTR1-W)", GFTR1,
                      nema="5-15R", **{**_GFCI20, "footprint": (inch(1.29), inch(0.04))})
GFCI_ALARM = device_type(
    "ED-T-LEV-GFCI-ALARM", "GFCI 20 A TR, audible alarm (GFTA2-W)", GFTA2, nema="5-20R",
    **{**_GFCI20, "footprint": (inch(1.29), inch(0.11)), "height": inch(2.71),
       "rear_projection": inch(1.07)})
# NEC 406.9: leviton.com GFWT2-W / GFWT1-W "Weather Resistant" (read 2026-11-14); 5980-UCL
# "Extra Duty Weatherproof While-In-Use Cover", NEMA 3R. No 'controlled' marking on either.
GFCI_WR = device_type(
    "ED-T-LEV-GFCI-WR", "WR GFCI 20 A TR (GFWT2-W), 5980-UCL in-use cover, non-metallic "
    "gasketed box", GFWT2, footprint=(inch(3.63), inch(3.08)), height=inch(6.69),
    nema="5-20R", symbol="receptacle-gfci-in-use-cover", rear_projection=inch(1.03),
    device_box=True, weather_resistant=True, in_use_cover=True)
GFCI_WR_15 = device_type(
    "ED-T-LEV-GFCI-WR-15", "WR GFCI 15 A TR (GFWT1-W), 5980-UCL in-use cover, non-metallic "
    "gasketed box", GFWT1, footprint=(inch(3.63), inch(3.08)), height=inch(6.69),
    nema="5-15R", symbol="receptacle-gfci-in-use-cover-15a", rear_projection=inch(1.03),
    device_box=True, weather_resistant=True, in_use_cover=True)
GFCI_DEADFRONT = device_type(
    "ED-T-LEV-GFCI-DF", "Blank-face GFCI 20 A, feed-through (GFRBF-W)", GFRBF,
    deadfront=True, **{**_GFCI20, "symbol": "receptacle-blank-gfci"})
USBC = device_type("ED-T-LEV-USBC", "Duplex with 60 W USB-C PD (T5836-W), deep box", T5836,
                   nema="5-20R", footprint=(inch(1.29), inch(0.07)),
                   rear_projection=inch(1.50))
SURGE = device_type("ED-T-LEV-SURGE", "Surge duplex 20 A TR (T5380-W)", T5380, nema="5-20R",
                    footprint=(inch(1.29), inch(0.12)), height=inch(2.72),
                    rear_projection=inch(1.19), kind=DeviceKind.RECEPTACLE)
# T6525: no Leviton drawing; face assumed Lever Edge, rear not stated.
GUIDE = device_type("ED-T-LEV-GUIDE", "Guide-light duplex 15 A TR (T6525-W)", T6525,
                    nema="5-15R", kind=DeviceKind.RECEPTACLE)
GFCI_GUIDE = device_type("ED-T-LEV-GFCI-GUIDE", "GFCI 20 A TR, dusk guide light (GFNL2-W)",
                         GFNL2, nema="5-20R", **_GFCI20)
# Rear scaled off the drawing (0.82"), so not authored.
SINGLE_520 = device_type("ED-T-LEV-SINGLE-520", "Single 5-20R TR, smooth face (T5020-W)",
                         T5020, nema="5-20R", symbol="receptacle-single-120", **_SINGLE)
# A round T5461 beside a Decora E5825: Mulberry 32442, single + Decora (standard size).
COMBINED_620 = device_type(
    "ED-T-LEV-620-DUPLEX", "2-gang: 6-20R (T5461-W) beside a 5-20R duplex (E5825-W)", T5461,
    **_COMBINED, kind=DeviceKind.RECEPTACLE_240)
COMBINED_620_FLUSH = device_type(
    "ED-T-LEV-620-FLUSH",
    "2-gang: 6-20R (T5461-W) beside a 5-20R duplex (E5825-W), flush in drywall", T5461,
    **_COMBINED, kind=DeviceKind.RECEPTACLE_240)
QUAD_520 = device_type(
    "ED-T-LEV-QUAD-520", "2-gang: two TR 5-20R duplexes (E5825-W)", E5825,
    footprint=(inch(3.10), inch(0.05)), nema="5-20R", symbol="receptacle-quad", gangs=2,
    rear_projection=inch(0.88))
SINGLE_620 = device_type("ED-T-LEV-620", "Single 6-20R, 240 V only (T5461-W)", T5461,
                         ports=P240, nema="6-20R", load_va=3840, symbol="receptacle-240",
                         rear_projection=inch(0.79), **_SINGLE)
# Black round faces; the strap is the plate. Rears scaled off the drawings (1.80", ~1.9").
RANGE_1450 = device_type(
    "ED-T-LEV-RANGE-1450", "Range receptacle 14-50R (1450R)", R1450, ports=P240,
    footprint=(inch(2.43), inch(0.45)), height=inch(2.43), nema="14-50R",
    symbol="receptacle-round-50", colour=_BLACK, plate="integral", rear_projection=inch(1.80),
                                                                     kind=DeviceKind.RECEPTACLE_240)
DRYER_1430 = device_type(
    "ED-T-LEV-DRYER-1430", "Dryer receptacle 14-30R (278)", R278, ports=P240,
    footprint=(inch(2.10), inch(0.42)), height=inch(2.10), nema="14-30R", load_va=5000,
    symbol="receptacle-round-30", colour=_BLACK, plate="integral", rear_projection=inch(1.90),
                                                                  kind=DeviceKind.RECEPTACLE_240)

LEVITON_RECEPTACLE_TYPES = (
    DUPLEX_20, DUPLEX_20_RECESSED, DUPLEX_20_HANDY, DUPLEX_15, GFCI_20, GFCI_15, GFCI_ALARM,
    GFCI_WR, GFCI_WR_15, GFCI_DEADFRONT, USBC, SURGE, GUIDE, GFCI_GUIDE, SINGLE_520,
    COMBINED_620, COMBINED_620_FLUSH, QUAD_520, SINGLE_620, RANGE_1450, DRYER_1430,
)

# --- switches and controls ---------------------------------------------------------------
E5601 = product("E5601-W", "Lever Edge single-pole switch, white")
E5603 = product("E5603-W", "Lever Edge 3-way switch, white")
# The D215S's successor (D215S discontinued): Matter out of the box.
D315S = product("D315S-1BW", "Decora Smart Wi-Fi switch, Matter, 15 A / 3 A LED",
                "https://www.leviton.com/products/d315s-1bw")
# Wire-free (battery, RF) companion: no hub, no wiring, no branch circuit; 50 ft range.
DAWSC = Product(tag="PROD-LEVITON-DAWSC-1BW", brand="Leviton", model="DAWSC-1BW",
                name="Decora Smart wire-free companion switch, RF, battery",
                url=_PRODUCTS_URL + "dawsc-1bw",
                source="Leviton product page: wire-free RF companion, listed compatible with "
                       "the D315S, no hub, 50 ft published range; surface or box mount, "
                       "battery.")
DOS02 = product("DOS02-LW", "Decora PIR occupancy sensor, 150 W LED, neutral optional")
ODS10 = product("ODS10-IDW", "PIR occupancy sensor, 10 A, LED-rated, no neutral",
                _PRODUCTS_URL + "ODS10-IDW")

# No power port and no box: a companion draws nothing from a circuit (device_box=False).
RF_COMPANION = ElectricalDeviceType(
    tag="ED-T-LEV-RF-COMPANION", name="Wire-free RF companion (DAWSC-1BW)",
    footprint=(inch(1.75), inch(0.6)), height=inch(2.9), needs=frozenset(), ports=(),
    device_box=False, control="smart", product_ref=DAWSC.tag, source=DAWSC.source,
    kind=DeviceKind.SWITCH)
SWITCH_1P = device_type("ED-T-LEV-SW1", "Lever Edge single-pole switch (E5601-W)", E5601,
                        symbol="wall-switch-rocker", rear_projection=inch(1.01))
SWITCH_3W = device_type("ED-T-LEV-SW3", "Lever Edge 3-way switch (E5603-W)", E5603,
                        symbol="wall-switch-rocker", rear_projection=inch(1.01))
MATTER_SWITCH = device_type(
    "ED-T-LEV-MATTER", "Matter switch, 15 A relay (D315S-1BW)", D315S,
    symbol="wall-switch-rocker", footprint=(inch(1.29), inch(0.04)), control="smart",
    rear_projection=inch(1.09))
OCCUPANCY_PIR = device_type(
    "ED-T-LEV-OCC-PIR", "PIR occupancy sensor, same gang as a switch (DOS02-LW)", DOS02,
    symbol="wall-switch-occupancy", footprint=(inch(1.29), inch(0.18)), control="occupancy",
    rear_projection=inch(0.95))
OCCUPANCY_NO_NEUTRAL = device_type(
    "ED-T-LEV-OCC-PANTRY", "PIR-only occupancy sensor, no neutral (ODS10-IDW)", ODS10,
    symbol="wall-switch-occupancy", footprint=(inch(1.30), inch(0.23)), control="occupancy",
    rear_projection=inch(1.35), kind=DeviceKind.SWITCH)

LEVITON_SWITCH_TYPES = (RF_COMPANION, SWITCH_1P, SWITCH_3W, MATTER_SWITCH, OCCUPANCY_PIR,
                        OCCUPANCY_NO_NEUTRAL)
LEVITON_DEVICE_TYPES = (*LEVITON_RECEPTACLE_TYPES, *LEVITON_SWITCH_TYPES)
LEVITON_PRODUCTS = (
    E5825, E5325, GFTR2, GFTR1, GFTA2, GFWT2, GFWT1, GFRBF, T5836, T5380, T6525, GFNL2, T5020,
    T5461, R278, IN_USE, R1450, E5601, E5603, D315S, DAWSC, DOS02, ODS10,
)
