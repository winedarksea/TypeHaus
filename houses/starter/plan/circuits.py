"""Starter panel schedule — every branch circuit in ED-PANEL.

NOT ``# haus: editable``: circuits are schedule data, not geometry. Devices, equipment and
alarms name these tags in ``circuit=``; ``electrical.circuit_refs`` reconciles both ways.

- ``poles=1`` is 120V; this house has no 240V load yet (P6 brings the mechanicals).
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

# The panel: the library's 200A main row under this house's own tag (decision 47's
# service), in the basement. Here, not in the editable electrical.py: that dialect has no
# ``model_copy``.
PANEL_TYPES = (panel_type("ED-T-PANEL-200A", tag="ED-T-PANEL"),)

CIRCUITS = (
    Circuit(tag="CKT-LIGHTS", slot=1, panel_ref=_PANEL, breaker_amps=15, poles=1,
            afci=True, description="Lighting, all storeys"),
    Circuit(tag="CKT-RECEPT", slot=3, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, nema="5-20R", description="Receptacles, main living and bedroom"),
    Circuit(tag="CKT-RECEPT-2", slot=5, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, nema="5-20R", description="Receptacles, upper storey"),
    Circuit(tag="CKT-KITCHEN-1", slot=7, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R",
            description="Small-appliance circuit 1 (NEC 210.11(C)(1))"),
    Circuit(tag="CKT-KITCHEN-2", slot=9, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R",
            description="Small-appliance circuit 2 (NEC 210.11(C)(1))"),
    Circuit(tag="CKT-LAUNDRY", slot=11, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R", description="Laundry (NEC 210.11(C)(2))"),
    Circuit(tag="CKT-BSMT", slot=13, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R", description="Basement receptacles"),
    Circuit(tag="CKT-OUTDOOR", slot=15, panel_ref=_PANEL, breaker_amps=20, poles=1,
            afci=True, gfci=True, nema="5-20R", description="Outdoor receptacles, front and back"),
    # R314.4: the alarms' primary power from the building wiring, on nothing switchable.
    Circuit(tag="CKT-ALARMS", slot=2, panel_ref=_PANEL, breaker_amps=15, poles=1,
            afci=True, description="Smoke/CO alarms (R314.4 building wiring)"),
    # MN 1303.2402 subp. 6's box for a future fan; an outdoor outlet, so GFCI (210.8(F)).
    Circuit(tag="CKT-RADON", slot=4, panel_ref=_PANEL, breaker_amps=15, poles=1,
            afci=True, gfci=True, description="Future radon fan (MN 1303.2402 subp. 6)"),
)
