"""Receptacle, switch and control types: the owner's device schedule (2026-10-27).

Selection and reasons: ``notes/workshop_receptacles.md`` (heavy-duty toggles: its
"Heavy-duty toggles" section). NOT editable (types are never
written back by a UI drag). Each type names its Leviton/Lutron ``Product``; the shared
``ED-T-*`` catalog cannot, so a house retypes its instances to these tags.
"""

from functools import partial

from typehaus import DeviceKind, ElectricalDeviceType, Product, inch
from typehaus.library import electrical_leviton as lev
from typehaus.model import ModelRepresentation

_DECISION = "Owner decision 2026-10-27, notes/workshop_receptacles.md."


def _mine(row, **update):
    """A library row, filed under the owner's decision."""
    return row.model_copy(update={"source": _DECISION, **update})


_prod = partial(lev.product, source=_DECISION)
_dev = partial(lev.device_type, source=_DECISION)

# Geometry: notes/wiring_device_geometry.md; the Leviton rows are
# library/electrical_leviton.py.

# --- receptacles -----------------------------------------------------------------------
E5825, E5325, GFTR2, GFTR1, GFTA2, GFWT2, GFWT1, GFRBF = map(_mine, (
    lev.E5825, lev.E5325, lev.GFTR2, lev.GFTR1, lev.GFTA2, lev.GFWT2, lev.GFWT1, lev.GFRBF))
T5836, T5380, T6525, GFNL2, T5020, T5461, R278, IN_USE = map(_mine, (
    lev.T5836, lev.T5380, lev.T6525, lev.GFNL2, lev.T5020, lev.T5461, lev.R278, lev.IN_USE))

# Boxes and covers are not on the types: the house's BoxStandard derives them from the face a
# device lands on (plan/device_boxes.py, decision #93), so one type serves drywall and concrete.
# The recessed duplex is behind the fridge and freezer: the plug sits inside the wall. The handy
# one is for the fireplace pocket's 2 3/8" strip. The guide-light GFCI is a bath's night light
# (owner, 2026-11-03). The 6-20R beside a duplex is ED-M-LIVING-KET1's (owner, 2026-11-16).
# The radon fan's WR outlet is in the gasketed box its type names, so no box is derived.
RECEPTACLE_TYPES = tuple(
    _mine(t, device_box=False) if t is lev.GFCI_WR_15 else _mine(t)
    for t in lev.LEVITON_RECEPTACLE_TYPES)

# --- switches and controls ---------------------------------------------------------------
E5601, E5603 = _mine(lev.E5601), _mine(lev.E5603)
# Workshop, garage and attic study (owner, 2026-11-20): feel and glove-proof, not amps.
_HBL = "https://hubbellcdn.com/specsheet/WIRING_{}_spec.pdf"
HBL1221 = _prod("HBL1221BK", "HBL extra-heavy-duty toggle switch, single-pole, 20 A, black",
                _HBL.format("HBL1221BK"), brand="Hubbell")
HBL1223 = _prod("HBL1223BK", "HBL extra-heavy-duty toggle switch, 3-way, 20 A, black",
                _HBL.format("HBL1223BK"), brand="Hubbell")
DIVA = _prod("DVCL-153P", "Diva LED+ dimmer, 150 W LED, single-pole/3-way", brand="Lutron",
             url="https://www.lutron.com/")
# Reverse-phase, for the sauna's OMNIDRIVE X: on Diode LED's recommended-dimmer list.
DIVA_ELV = _prod("DVELV-300P", "Diva ELV dimmer, 300 W, reverse phase, single-pole",
                 brand="Lutron", url="https://www.lutron.com/")
D315S, DOS02, ODS10 = _mine(lev.D315S), _mine(lev.DOS02), _mine(lev.ODS10)
DAWSC = lev.DAWSC.model_copy(update={"source": (
    "Leviton page via owner, 2026-11-09: wire-free RF companion to the D315S (listed "
    "compatible), no hub, 50 ft published range; surface or box mount, battery.")})
MAT51 = _prod("MA-T51", "Maestro countdown timer, 5-60 min", brand="Lutron",
              url="https://www.lutron.com/")
# The lounge's scene keypad (2026-10-31): five buttons on the house's Z-Wave 800 LR stick,
# local in Z-Wave JS; its relay is unused (the loads are on their own D315S switches).
ZEN32 = _prod("ZEN32", "ZEN32 800LR scene controller, 5 buttons, Z-Wave", brand="Zooz",
              url="https://www.getzooz.com/zooz-zen32-scene-controller/")

# PV rapid-shutdown initiator (NEC 690.12(C)(1)(b): outdoors on a dwelling). The 12kPV keeps
# PV on its backup output when the grid drops, so the CL320 main does not initiate it; a switch
# on the inverter's RSD terminals does. EG4 Hybrid RSD Wiring Guide v1.0.3: normally closed,
# opening shuts down (the 12kPV QSG v1.3.2 still says NO; the factory RSD jumper says NC).
# ON = closed: one pole in the RSD loop, OFF initiates. 98 x 180 x 107 mm, -40 C.
RSD_INIT = Product(tag="PROD-IMO-ESS-RSD01", brand="IMO", model="ESS-RSD01",
                   name="Rapid shutdown initiator, 2-pole rotary, 48 VDC 10 A, NEMA 4X, "
                        "lockable, cULus",
                   url="https://www.solar-electric.com/lib/wind-sun/ESS-RSD01_Datasheet.pdf",
                   source="IMO datasheet ESS-RSD01 0426; also Fronius 42,0440,0338 ($93.40, "
                          "solar-electric.com, read 2026-11-13).")

# HVAC / spa disconnect (owner 2026-11-14: 60 A non-fused, NEMA 3R, lockable). Square D
# DU222RB data sheet (Jun 28 2026): general duty, non-fusible, 2 pole, 240 V AC, 60 A, NEMA 3R,
# 10 hp 1-phase, 7.75 W x 3.75 D x 9.63 H in, UL E2875. Lock OFF: Schneider FAQ FA95934,
# "Provision to padlock the operating handle in the OFF position is standard on all general
# duty safety switches." Check the date code against PRB-207512 (codes 1401-1803).
DU222RB = Product(tag="PROD-SQUARED-DU222RB", brand="Square D", model="DU222RB",
                  name="General duty safety switch, non-fusible, 2-pole, 60 A 240 V AC, NEMA 3R",
                  url="https://www.se.com/us/en/product/DU222RB/",
                  source="Schneider Electric product data sheet DU222RB, Jun 28 2026; "
                         "se.com FAQ FA95934 (padlock OFF)")

DISCONNECT_TYPES = (
    _dev("ED-T-SQD-DU222RB", "60 A non-fused NEMA 3R disconnect, lockable (DU222RB)", DU222RB,
         ports=lev.P240, symbol=None, footprint=(inch(7.75), inch(3.75)), height=inch(9.63),
         plan_symbol="disconnect", disconnect_rating_a=60, lockable=True),
)

# HBL drawing: body face 1.250 x 2.325 (the symbol draws the bat inside it); 1.130" strap to
# back and 1.805" overall, so the bat stands 0.675" past the strap, less a 5/32" SS plate.
_HBL_TOGGLE = dict(symbol="wall-switch-toggle", footprint=(inch(1.25), inch(0.52)),
                   height=inch(2.325), colour={"device-face": "device-black"},
                   plate="stainless", plate_openings=("toggle",), rear_projection=inch(1.13))

SWITCH_TYPES = (
    lev.RF_COMPANION.model_copy(update={"source": DAWSC.source}),
    # Surface NEMA 4X enclosure: its own box (device_box=False), no power port (Class 2 loop).
    ElectricalDeviceType(
        tag="ED-T-RSD-INIT", name="PV rapid-shutdown initiator, NEMA 4X rotary (IMO ESS-RSD01)",
        footprint=(inch(3.875), inch(4.25)), height=inch(7.125), needs=frozenset(), ports=(),
        model_representation=ModelRepresentation(symbol="imo-ess-rsd01"),
        device_box=False, rsd_initiator=True, product_ref=RSD_INIT.tag, source=RSD_INIT.source,
        kind=DeviceKind.JUNCTION_BOX),
    _mine(lev.SWITCH_1P),
    _mine(lev.SWITCH_3W),
    _dev("ED-T-HBL-SW1", "HBL extra-heavy-duty toggle, single-pole (HBL1221BK)", HBL1221,
         **_HBL_TOGGLE, kind=DeviceKind.SWITCH),
    _dev("ED-T-HBL-SW3", "HBL extra-heavy-duty toggle, 3-way (HBL1223BK)", HBL1223,
         **_HBL_TOGGLE, kind=DeviceKind.SWITCH),
    # Diva paddle projection is not published (0.10" assumed); Claro plate is 0.30".
    _dev("ED-T-LUT-DIVA", "Lutron Diva dimmer (DVCL-153P), Claro plate", DIVA,
         symbol="wall-switch-dimmer", footprint=(inch(1.29), inch(0.10)), control="dimmer",
         plate="claro", rear_projection=inch(1.31)),
    _dev("ED-T-LUT-DIVA-ELV", "Lutron Diva ELV dimmer, reverse phase (DVELV-300P)", DIVA_ELV,
         symbol="wall-switch-dimmer", footprint=(inch(1.29), inch(0.10)), control="dimmer"),
    _mine(lev.MATTER_SWITCH),
    _mine(lev.OCCUPANCY_PIR),
    # Pantry: the lens is masked on its south half.
    _mine(lev.OCCUPANCY_NO_NEUTRAL,
          name="PIR-only occupancy sensor, no neutral (ODS10-IDW); lens masked on its "
               "south half"),
    # The MA-T51MNB sheet's 1 1/8" rear is not authored until the wired part is confirmed.
    _dev("ED-T-LUT-COUNTDOWN", "Lutron Maestro countdown timer (MA-T51)", MAT51,
         symbol="wall-switch-timer", footprint=(inch(1.29), inch(0.06)), control="timer",
         kind=DeviceKind.SWITCH),
    # ZEN32 face and projection unpublished (1.16" total depth only).
    _dev("ED-T-ZOOZ-ZEN32", "Scene keypad, 5 buttons (Zooz ZEN32)", ZEN32,
         symbol="wall-switch-keypad", footprint=(inch(1.29), inch(0.10)), control="smart",
         kind=DeviceKind.SWITCH),
)

DEVICE_TYPES = (*RECEPTACLE_TYPES, *SWITCH_TYPES, *DISCONNECT_TYPES)
DEVICE_PRODUCTS = (
    E5825, E5325, GFTR2, GFTR1, GFTA2, GFWT2, GFWT1, GFRBF, T5836, T5380, T6525, GFNL2, T5020,
    T5461, R278, IN_USE, E5601, E5603, HBL1221, HBL1223, DIVA, DIVA_ELV, D315S, DAWSC, DOS02,
    ODS10, MAT51, ZEN32, RSD_INIT, DU222RB,
)
