"""Starter panel schedule — every branch circuit in ED-PANEL.

NOT ``# haus: editable``: circuits are schedule data, not geometry. Devices, equipment and
alarms name these tags in ``circuit=``; ``electrical.circuit_refs`` reconciles both ways.

- ``poles=1`` is 120V; ``poles=2`` the 240V loads (dryer, range, EV, heat pump, water heater).
- ``afci=True`` is arc-fault protection at the breaker (NEC 210.12, ``code.E3902_16_afci``).
- ``gfci=True`` where NEC 210.8(A) names the place: kitchen counters, laundry, basement,
  outdoors.
- ``slot``: odd numbers down the left column, even down the right.

NEC 210.11(C) adds two 20A small-appliance circuits for the kitchen and eating area and
one 20A laundry circuit to the general-purpose ones.
"""

from __future__ import annotations

from library.electrical import panel_type

from typehaus import Circuit

_PANEL = "ED-PANEL"

# The panel: the library's 200A-main, 54-space row under this house's own tag, in the
# basement, fed from the outdoor meter-main (plan/electrical_service.py). 54 spaces: the
# 20-space row was full before its SPD. Here, not in the editable electrical.py: that
# dialect has no ``model_copy``.
PANEL_TYPES = (panel_type("ED-T-PANEL-225A", tag="ED-T-PANEL"),)

CIRCUITS = (
    Circuit(tag="CKT-LIGHTS", slot=1, panel_ref=_PANEL, breaker_amps=15, poles=1,
            afci=True, description="Lighting, all storeys"),
    Circuit(tag="CKT-RECEPT", slot=3, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, nema="5-20R", description="Receptacles, living and flex room"),
    Circuit(tag="CKT-RECEPT-2", slot=5, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, nema="5-20R", description="Receptacles, child bedrooms, upper hall, attic"),
    Circuit(tag="CKT-RECEPT-3", slot=25, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, nema="5-20R", description="Receptacles, study and primary bedroom"),
    Circuit(tag="CKT-KITCHEN-1", slot=7, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R",
            description="Small-appliance circuit 1 (NEC 210.11(C)(1))"),
    Circuit(tag="CKT-KITCHEN-2", slot=9, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R",
            description="Small-appliance circuit 2 (NEC 210.11(C)(1))"),
    # The dishwasher off the small-appliance circuits (210.52(B)(2)); GFCI by 210.8(D).
    Circuit(tag="CKT-DW", slot=12, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R", load_va=1200, description="Dishwasher"),
    Circuit(tag="CKT-LAUNDRY", slot=11, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R", description="Laundry (NEC 210.11(C)(2))"),
    Circuit(tag="CKT-BSMT", slot=13, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R", description="Basement receptacles"),
    Circuit(tag="CKT-OUTDOOR", slot=15, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R", description="Outdoor receptacles, front and back"),
    # NEC 210.11(C)(4): the garage's receptacles on their own 20 A circuit; GFCI by
    # 210.8(A)(2). 210.12 names no garage, so no AFCI.
    Circuit(tag="CKT-GARAGE", slot=27, panel_ref=_PANEL, breaker_amps=20, poles=1,
            gfci=True, nema="5-20R", description="Garage receptacles (210.11(C)(4))"),
    # R314.4: the alarms' primary power from the building wiring, on nothing switchable.
    Circuit(tag="CKT-ALARMS", slot=2, panel_ref=_PANEL, breaker_amps=15, poles=1,
            afci=True, description="Smoke/CO alarms (R314.4 building wiring)"),
    # MN 1303.2402 subp. 6's box for a future fan, in the attic beside the riser.
    Circuit(tag="CKT-RADON", slot=4, panel_ref=_PANEL, breaker_amps=15, poles=1,
            afci=True, load_va=100, description="Future radon fan, attic (MN 1303.2402 subp. 6)"),
    # NEC 210.11(C)(3): a 20A circuit for the bathroom receptacles; GFCI by 210.8(A)(1).
    Circuit(tag="CKT-BATH", slot=6, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R", description="Bathroom receptacles (210.11(C)(3))"),
    # NEC 422.12: the central heating equipment on its own branch circuit. MCA 10.3 A x 120 V.
    Circuit(tag="CKT-FURNACE", slot=8, panel_ref=_PANEL, breaker_amps=15, poles=1,
            load_va=1236, description="Furnace and its coil (422.12)"),
    # Broan B160E75RT: 2.4 A x 120 V.
    Circuit(tag="CKT-MECH", slot=10, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R", load_va=288,
            description="ERV, basement"),
    Circuit(tag="CKT-DRYER", slot=17, panel_ref=_PANEL, breaker_amps=30, poles=2,
            afci=True, gfci=True, nema="14-30R", description="Clothes dryer"),
    Circuit(tag="CKT-RANGE", slot=14, panel_ref=_PANEL, breaker_amps=40, poles=2,
            afci=True, gfci=True, nema="14-50R", load_va=12000, description="Electric range"),
    # 625.40: the EV outlet's own circuit; a 16 A charger x 125% = 20 A (625.41). GFCI by 625.54.
    Circuit(tag="CKT-EV", slot=26, panel_ref=_PANEL, breaker_amps=20, poles=2, gfci=True,
            nema="6-20R", load_va=3840, conductor_awg="12", egc_awg="12",
            description="EV charging, garage 6-20R (16 A)"),
    # The house's one SPD: a 2-pole plug-on Type 2 in this feeder panel (215.18), which is
    # also 230.67(B) Ex.'s SPD, the meter-main feeding nothing else. Neither load nor source.
    Circuit(tag="CKT-SPD", slot=21, panel_ref=_PANEL, breaker_amps=20, poles=2,
            load_va=0, spd=True, spd_type_ref="ED-T-SPD-T2",
            description="Type 2 surge protective device (NEC 215.18, 230.67(B) Ex.)"),
    # GLZS5BA2410A: MCA 13.8 A x 240 V, MOCP 20 A (library row's source); 12 AWG is a 20 A
    # breaker's least copper (240.4(D)). 210.8(F): an outdoor outlet, so GFCI.
    Circuit(tag="CKT-HP", slot=18, panel_ref=_PANEL, breaker_amps=20, poles=2, gfci=True,
            load_va=3312, conductor_awg="12", egc_awg="12",
            description="Heat pump outdoor unit"),
    # Rheem PROPH65 (notes/p0_reads.md): max 21 A; 422.13 x 1.25 = 26.3 A, so 30 A and 10 AWG,
    # the sheet's own breaker. Hardwired; the breaker is its 422.31(B) lockable disconnect.
    Circuit(tag="CKT-WH", slot=22, panel_ref=_PANEL, breaker_amps=30, poles=2,
            load_va=4500, conductor_awg="10", egc_awg="10", breaker_lock_off=True,
            description="Heat-pump water heater EQ-B-WH (422.13)"),
)
