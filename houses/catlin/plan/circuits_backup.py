"""Catlin's backup-microgrid circuits — every circuit homed to ED-B-BACKUP-PANEL.

Split out of plan/circuits.py (AGENTS.md, files under 500 lines), which splices this tuple
into ``CIRCUITS`` at the same place, so the schedule's order is unchanged. Same conventions
as that file's docstring. NOT ``# haus: editable``: circuits are schedule data.
"""

from __future__ import annotations

from params.energy import SOLAR_BATTERY
from typehaus import BackupTier, Circuit

# The backup subpanel on the EG4 12kPV's dedicated load output (plan/electrical.py) — a
# separate bus that stays energized when the grid does not, which is why tiered circuits
# live here rather than in ED-B-PANEL. Slot numbering: same convention, odd left/even right.
_BACKUP_PANEL = "ED-B-BACKUP-PANEL"

_TIERED = (
    # --- the backup microgrid (notes/backup_power.md) ---------------------------------
    # Every circuit below is homed to ED-B-BACKUP-PANEL, the 12-space subpanel on the
    # EG4 12kPV's dedicated load output. Two tiers: ALWAYS_ON rides the whole outage
    # (food, network, two basement cans + the kitchen tape, the alarms, the sump); SURPLUS
    # runs on battery only on solar surplus, through a relay (or a relay-driven contactor for
    # 2-pole/over-16A loads) that Home Assistant commands (notes/backup_power.md §5).
    #
    # ``duty_cycle`` on each is an ESTIMATE with its basis stated per circuit — the numbers
    # the bridge verdict is most sensitive to; revise against real metering.
    #
    # CKT-BACKUP-FEED (retired): its DIN gear is downstream of the inverter's load output like
    # everything else on this bus, so a circuit feeding it from the grid side was backwards.

    # -- ALWAYS_ON --
    # One dedicated always-on branch per cold appliance since 2026-11-19 (design review §6):
    # Frigidaire requires each receptacle of a paired column installation on its own circuit,
    # and one trip no longer takes out all the cold storage. 20 A to match the DVFR1W
    # receptacles; the service calc sums load_va, not breakers. load_va is an allowance, not
    # the draw — duty_cycle is the average: the fridge ~60 W of 460 VA = 0.13.
    Circuit(uid="CKT016AAAA", tag="CKT-FRIDGE", slot=12, panel_ref=_BACKUP_PANEL,
            breaker_amps=20, poles=1, backup_tier=BackupTier.ALWAYS_ON, afci=True,
            conductor_awg="12", egc_awg="12",
            load_va=460, duty_cycle=0.13,
            description="Refrigerator column"),
    # The upright freezer column beside it, ~45 W of 340 VA = 0.13. Slots balance the
    # EG4's 4 kW legs: A (5) with the water heater, B (12, the fridge) with the sump.
    Circuit(tag="CKT-FREEZER", slot=5, panel_ref=_BACKUP_PANEL,
            breaker_amps=20, poles=1, backup_tier=BackupTier.ALWAYS_ON, afci=True,
            conductor_awg="12", egc_awg="12",
            load_va=340, duty_cycle=0.13,
            description="Freezer column"),
    # 300 VA is an outlet allowance; the real load is a router (~12W), an always-on HA server
    # (~28W), and a PoE switch feeding 3 APs, the doorbell and 2 cameras (E-603, through an
    # 88% supply) — ~133W of 300VA = 0.44. Per-device PoE draw is scheduled on E-603
    # (→ takeoff/data.py) since a PoE device names no circuit of its own.
    # On battery HA turns off the doorbell's, the cameras' (owner, 2026-10-30) and two of the
    # three APs' ports (2026-11-02): backup_shed_poe subtracts their E-603 watts / 0.88.
    # ED-M-KITCH-AP, the central main-floor AP, stays live. ED-B-UTIL-RC1's spare half on
    # this circuit is the outage charging point (plan/electrical.py).
    Circuit(uid="CKT017AAAA", tag="CKT-HA", slot=4, panel_ref=_BACKUP_PANEL,
            breaker_amps=15, poles=1, backup_tier=BackupTier.ALWAYS_ON, gfci=True,
            conductor_awg="14", egc_awg="14",
            load_va=300, duty_cycle=0.44,
            backup_shed_poe=("ED-M-DOORBELL", "ED-M-CAM-PORCH", "ED-BW-CAM-CANOPY",
                             "ED-M-PORCH-AP", "ED-A-STUDIO-AP"),
            description="Network equipment (server, router, PoE switch) + basement outlet for outage charging"),
    # The kitchen under-cabinet tape, the basement stair night light and every alarm; every
    # other light is on CKT-LT-BSMT / CKT-LT-MAIN (the old furnace room and ESS closet left
    # 2026-11-24: a flashlight serves). The alarms stay on one unswitched branch (Kidde
    # interconnect, R314.4) that rides the outage (the ESS closet's two). load_va is None: the
    # takeoff sums the devices (75 VA, the alarms at 0). duty_cycle 0.49 is a blend, ~37 W:
    # - lights: the tape's two 30 VA TRADFRIs (their rating, errs heavy; the tape draws 25 W)
    #   for ~5 h of 24 = 12.5 W; the 2 W night light taken as left on, 2.0 W;
    # - the two interconnect relays at their 13.2 VA rating, always energised;
    # - 12 alarms' standby, ~0.75 W each = 9.0 W. AN ESTIMATE: Kidde publishes only a 120 V /
    #   80 mA maximum. Meter it. (AL-G-HEAT left for the garage subpanel, 2026-11-14.)
    Circuit(uid="CKT018AAAA", tag="CKT-LT-BACKUP", slot=6, panel_ref=_BACKUP_PANEL,
            breaker_amps=15, poles=1, backup_tier=BackupTier.ALWAYS_ON, afci=True,
            conductor_awg="14", egc_awg="14",
            duty_cycle=0.49,
            description="Kitchen task light, basement stair night light, interconnected alarms"),

    # The sump rides ALWAYS_ON since 2026-10-30: the long stormy night is exactly when it
    # must run. One pump, SM-B-RADON's Zoeller M53 (plan/mep_drainage.py; SM-B-SOUTH retired
    # 2026-11-02): 9.7 A running, so load_va = 9.7 x 120 = 1,164; x0.025 is a minute or two
    # an hour in wet weather (29 W). start_va 3,500 is the M98 (1/2 hp)'s published 29.2 A, so
    # an upsize stays covered (the M53's own is 25.9 A).
    # Published starts run ~3x running, not 6x.
    # GFCI at the DEVICE (2026-10-27): ED-B-SUMP-RC is an audible-alarm GFCI, so a trip is
    # heard (2026 NEC 210.8(A)(6) basements; (D)(6) accepts GFCI at the outlet); the breaker
    # is not GFCI.
    Circuit(uid="CKT015AAAA", tag="CKT-SUMP", slot=7, panel_ref=_BACKUP_PANEL,
            breaker_amps=20, poles=1, backup_tier=BackupTier.ALWAYS_ON,
            conductor_awg="12", egc_awg="12",
            load_va=1164, start_va=3500, duty_cycle=0.025,
            description="Sump pump"),

    # -- SURPLUS --
    # Never counted against battery autonomy; on battery it runs only on PV surplus with the
    # battery near full (notes/backup_power.md §5). duty_cycle feeds only the surplus-hours
    # figure.
    # HP2 (2026-12-26, was on ED-B-PANEL 40/42): basement + main floor heat. load_va 3,400 is
    # the MUL24's "Rated Input 3.4 kW" (Gree Multi R32 service manual 05112026 p.10); the
    # MUL30's 5 kW overran the inverter. start_va = load_va: an inverter compressor has no
    # inrush. duty 0.30, an ESTIMATE: ~1.0 kW, one head at part load. 2-pole, so a relay-driven
    # contactor switches it (plan/backup_gear.py), after HA turns the heads off. #10 keeps the
    # old pull; 25 A is the submittal's MOCP. GFCI for 210.8(F), as CKT-HP1.
    Circuit(uid="CKT037AAAA", tag="CKT-HP2", slot=1, panel_ref=_BACKUP_PANEL,
            breaker_amps=25, poles=2, gfci=True, backup_tier=BackupTier.SURPLUS, load_va=3400,
            conductor_awg="10", egc_awg="10",
            start_va=3400, duty_cycle=0.30,
            description="Heat pump 2 outdoor, Multi R32 24k 3-port, feeds 3 heads (surplus tier)"),
    # The element-free 120 V plug-in HPWH (EQ-B-WH, Rheem PROPH80 T0 RH120-M, owner
    # 2026-10-31). Retagged from CKT-WH-240 (uid kept). load_va 1,440 = ENERGY STAR's 12.0 A
    # maximum x 120 V; 15 A is Rheem's minimum breaker. A Shelly Pro 4PM channel switches it.
    # duty 0.05: the 395 W average compressor draw for ~4.5 h a day (12 GPH recovery) =
    # 74 W. DEDICATED, not the unit's shared-circuit feature: on the backup panel there is
    # no second load to share with. Slot 9, 1-pole. AFCI since 2026-12-21:
    # its receptacle is in the hall (IRC E3902.16).
    Circuit(uid="CKT007AAAA", tag="CKT-WH", slot=9, panel_ref=_BACKUP_PANEL,
            breaker_amps=15, poles=1, afci=True, backup_tier=BackupTier.SURPLUS, load_va=1440,
            conductor_awg="14", egc_awg="14",
            duty_cycle=0.05,
            description="Water heater, Rheem ProTerra Plug-in 80 gal heat pump, 120 V, no element "
                        "(surplus tier)"),

    # The backup panel's SPD (2026 NEC 215.18(B): fed from the inverter's load-output feeder,
    # it holds branch OCPDs; see CKT-SPD in plan/circuits.py). Slots 8/10; 2 and 11 stay spare.
    # Not a backup load, so no tier and no duty cycle.
    Circuit(tag="CKT-SPD-BACKUP", slot=8, panel_ref=_BACKUP_PANEL, breaker_amps=20, poles=2,
            load_va=0, spd=True, spd_type_ref="ED-T-SPD-QO2175SB",
            description="Type 2 surge protective device, backup panel (NEC 215.18)"),
)

# As drawn there is no inverter or battery: an ordinary subpanel, nothing sheds.
_AS_DRAWN = {
    "CKT-HA": "Network equipment (server, router, PoE switch) + basement outlet",
    "CKT-HP2": "Heat pump 2 outdoor, Multi R32 24k 3-port, feeds 3 heads",
    "CKT-WH": "Water heater, Rheem ProTerra Plug-in 80 gal heat pump, 120 V, no element",
}
BACKUP_CIRCUITS = _TIERED if SOLAR_BATTERY else tuple(
    c.model_copy(update={"backup_tier": None, "backup_shed_poe": (),
                         "description": _AS_DRAWN.get(c.tag, c.description)})
    for c in _TIERED)
