# haus: editable
# Catlin electrical service: a Class 320 HDLB meter-main with
# two 200A mains, two basement panels (plan/mep_electrical.py), 240V appliance circuits,
# the garage's 14-50 EVSE outlet and general receptacles, the
# backup subsystem's DIN enclosure, hot tub + heat-pump disconnects, PV junction box.
#
# All-electric: no gas, no furnace. Three Gree heat-pump systems plus electric radiant
# floor zones (FloorHeat in plan/storeys/):
#   System 1  EQ-M-HP1-OD (FLEXX Ultra, NORTH pad) -> EQ-S-HP1-AH, ducted AH on the attic
#             deck over the north hall (since 2026-11-11), dropping into the hallway chase
#             SF-S-DUCT — upstairs + two attic branches.
#   System 2  EQ-M-HP2-OD (Multi Ultra 4-port, -22F) -> EQ-B-HP2-GYM, EQ-M-HP2-BED,
#             EQ-M-HP2-LIVING.
#   System 3  EQ-M-HP3-OD (Sapphire R32, VFD soft start, backup battery circuit) ->
#             EQ-M-HP3-STAIR, stair well NW corner on W-M-N2. Mudroom reached via
#             REG-M-XFER-MUD, a passive louver in W-M-STRW.
# EQ-B-ERV moves *ventilation* air only — its "supply" is fresh air, not heat.
#
# Condensate: each head/AH drains via a collected air-gap line to the mech-room sink —
# planned plumbing, no geometry yet.
#
# Instances only, explicit constructors (UI drags round-trip). Circuit assignments live in
# plan/circuits.py; `circuit=` strings here are the join keys. Uids avoid I/L/O/U
# (Crockford base32, model/ids.py).
#
# A device position is a *face* position: the point sits half the device's
# depth off the finish plane (back on the plane, plate proud of it), `rotation` turns the
# plate along the wall. Nothing in the resolver pulls a device onto its wall, so a box
# authored on the wall axis buries in the studs and one authored a few feet in floats in
# mid-air. Enforced by
# `test_catlin_contract_m3.py::integrity.wall_mount_on_face`,
# except ED-M-LIVING-KGF4 (mounts on the island, not a Wall). ED-M-PORCH-FLOOD is
# ceiling-mounted beneath the balcony front (plan/porch_lighting.py). EXT_2X6's inside
# face is 6 5/8" in from the sheathing datum, cladding face 6 1/2" outboard of that.
#
# Positions worth knowing (project-north frame, house sheathing SW corner at 0,0):
# - Meter: exterior face of west wall (W-M-W1), outside ED-B-PANEL at (2', 29') in the
#   basement — shortest run from the underground POWER entry at (0', 18').
# - Garage south wall W-G-S at y=40'-6 7/8", service door at x=5'-8'; both EV receptacles east
#   of it, clear of the door swing.
# - Court porch: west wall W-SG-W1 axis x=9', inner face x=9.5', north end
#   y=-0.833'. Hot tub disconnect 7' south of that, under the deck — basement storey, so
#   Mount elevation 5' is -4' absolute.
# - PV junction box on the north gable (W-A-N2B) beside the radon riser
#   clamp cluster; at x=11' the 6:12 rake carries siding to 26'-5 3/8", so 25'-6" absolute
#   has cladding to grip.
#
# Grounding, bonding, SPDs and the lightning hooks are modelled in
# plan/electrical_grounding.py (decision #123); basis and pour-deadline items in
# notes/grounding_bonding.md. The anode warning carried here moved there too.

from typehaus import (
    ConduitRun,
    DeviceKind,
    ElectricalDevice,
    ElectricalDeviceType,
    Equipment,
    EquipmentHangers,
    EquipmentKind,
    Mount,
    MountKind,
    Service,
    ServicePort,
    SleevePenetration,
    deg,
    ft,
    inch,
    pt,
)
from typehaus.model import Location, RacewayCable, WallAttachment, m

from .access_point_mounts import KITCHEN_ACCESS_POINT_MOUNT, PORCH_ACCESS_POINT_MOUNT

DEVICE_TYPES = (
    # `service_amps` is the service size as data: it's what 120.82 demand is compared
    # against. Distinct from a panel's `bus_amps` (what NEC 705.12 measures a backfeed
    # against) and from a panel's own `service_amps` (its main breaker, or the breaker ahead of main lugs).
    #
    # ** CLASS 320, decided 2026-09-12 (DESIGN-LOG.md "Electrical service"). ** The 120.82
    # demand is 250.4 A (2026-11-07) with no load management, and every software credit
    # that used to fit it inside 200 A needed a listing the hardware does not carry (2026
    # NEC 130.2 / 625.42(A): a PCS listed to UL 3141). A Class 320 heavy-duty lever-bypass meter-main
    # is the Xcel MN residential socket above 200 A — there is no 225 A or 400 A service
    # class; the trade says "400 A" because 320 / 0.8 = 400. Two 200 A mains live in this
    # enclosure outdoors, which is also how the house meets 2026 NEC 230.70(A).
    # A 60A NEMA 3R safety switch is a small hooded grey can with a lever on its right side,
    # not the yellow slab the domain fallback colour draws — `plan_symbol` gives it both the
    # handle and the steel grey. Sized off the product (6-1/2" x 3-1/4" x 9-1/2"), about a
    # fifth under the placeholder it replaced.
    # The EVSE is hardwired (owner, 2026-10-30): ED-T-EVSE-JB is the surface box its 6-3 / #6
    # feeder lands in, behind the Grizzl-E. load_va is the unmanaged 40 A continuous draw. No
    # charger here is a power control system, so nothing earns a 120.82 credit (2026 NEC
    # 625.42(A) -> Article 130 Part II wants UL 3141).
    ElectricalDeviceType(tag="ED-T-EVSE-JB", name="EVSE hardwire junction box, 240 V",
                          load_va=9600, plan_symbol="junction-box",
                          footprint=(inch(4), inch(4)), height=inch(4),
                          ports=(ServicePort(tag="power", service=Service.POWER_240,
                                             position=(ft(0), ft(0), ft(0))),),
        kind=DeviceKind.JUNCTION_BOX),
    # The backup subsystem's physical presence: one DIN-rail enclosure beside the panel
    # (Shelly Pro 4PM relays, 24V PSUs, DIN UPS). The component list is derived by the
    # backup takeoff from the backup-flagged circuits; only the enclosure is modeled.
    ElectricalDeviceType(tag="ED-T-BACKUP-ENCL",
                          name="Backup control enclosure (DIN rail: relays, 24V PSU, UPS)",
                          footprint=(inch(16), inch(6)), height=inch(20),
                          # specified: order right-hinged (110.26 at W-B-W1 needs it)
                          door_hinge="right",
                          plan_symbol="panel",
                          ports=(ServicePort(tag="power", service=Service.POWER_120,
                                             position=(ft(0), ft(0), ft(0))),)),
    # The workshop pull box: NEC 314.28(A)(1) wants 8x the 1" trunk for a straight pull, so
    # a future subpanel feeder can be pulled through it (owner, 2026-10-29).
    ElectricalDeviceType(tag="ED-T-JBOX-8X8", name="Steel pull box, 8 x 8 x 4 in, blank cover",
                          footprint=(inch(8), inch(8)), height=inch(4),
                          plan_symbol="junction-box",
                          ports=(ServicePort(tag="power", service=Service.POWER_120,
                                             position=(ft(0), ft(0), ft(0))),)),
    # The PV array's wall box: same NEMA 3R shell as ED-T-JBOX but on the 2-pole backfeed
    # circuit, so its port is 240V (circuit_refs reconciles poles against ports).
    # Sauna heaters are hard-wired: a 240V junction box at the heater corner, not a
    # receptacle. CKT-SAUNA feeds the Xenio power unit, then this box and the 10.5 kW heater.
    ElectricalDeviceType(tag="ED-T-SAUNA-JB", name="Sauna heater junction box, 240V",
                          footprint=(inch(6), inch(6)), height=inch(4),
                          plan_symbol="junction-box",
                          ports=(ServicePort(tag="power", service=Service.POWER_240,
                                             position=(ft(0), ft(0), ft(0))),),
        kind=DeviceKind.JUNCTION_BOX),
    # Radiant-floor thermostat: line-voltage control for the mat's cold lead. `DeviceKind`
    # has no THERMOSTAT member (would fall through the IFC map to IfcBuildingElementProxy);
    # SWITCH maps to IfcSwitchingDevice, which is what this really is.
    # No `load_va`: one type serves two zones of different sizes, so a single figure would
    # be wrong. VA is authored per-zone on the circuit in plan/circuits.py instead, which is
    # what `takeoff.electrical._connected_va` prefers anyway.
    # --- structured cabling (PoE) ---------------------------------------------------------
    # All three are DeviceKind.DATA_OUTLET (plan-symbol axis only); `ifc_entity`/
    # `ifc_predefined_type` carry what each one *is*, so they reach Revit as Communication
    # Devices rather than proxies — future PoE cameras are just another entry here.
    # The enclosure (router + PoE switch + patch field, on CKT-HA) is the only one of the
    # three fed from a branch circuit; the APs draw power over their data cables (poe_watts,
    # no `circuit`), so the panel schedule can't see them — E-603 totals them instead.
    # Library APs use a provisional UniFi U6 Pro envelope: diameter 197 x 35 mm, rotated
    # upright for the studio wall. The 15 W design allowance stays conservative against
    # the reference radio's published 13 W maximum. Porch use is sheltered under the soffit
    # (IP54); final radio selection remains open. See notes/access_points.md.
    # A wall jack. The catalog had an enclosure and two access points and no way to say
    # "a cable ends here at a plate", so a hardwired drop could not be modelled at all —
    # which is why RM-M-STUDY-CLOSET and RM-B-PLAY-N had none. Receptacle-sized because it is a
    # single-gang plate in the same box family, and NO ``poe_watts``: a jack is passive, and
    # a number here would land in the PoE budget as load that does not exist.
)


# --- Service entrance + backup enclosure ---------------------------------------------
SERVICE_DEVICES = [
    # Exterior west wall at y=29'. x moved 1" further out with the Class 320 retype: the
    # enclosure is 8" deep where the old socket was 6", and it is the BACK that stays put
    # against the cladding it is surface-mounted on.
    #
    # Height: the elevation is the *base* of the enclosure and the project datum is the
    # main floor, so a 36" meter-main based at the datum runs grade + 2'-10" to grade +
    # 5'-10" (SITE_GRADE is -2'-10"). The register sits about 8" below the top of an HDLB
    # combination enclosure, so the glass lands at roughly grade + 5'-2" — inside the
    # utility's 4'-0"..6'-0" window, which the old 16" socket met from a 1'-6" base.
    ElectricalDevice(uid="CEE001AAAA", tag="ED-M-METER", kind=DeviceKind.METER,
                     type_ref="ED-T-METER",
                     mount=Mount(kind=MountKind.WALL, elevation=ft(0)), room=None,
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-W1", face="right", distance_from_start=inch(42.875),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # PV rapid-shutdown initiator (NEC 690.12(C)(1)(b), outdoors), 3" south of the meter-main
    # where first responders look; handle ~grade + 4'-9", raised 7" so its block screws into
    # the 24" girt course (the courses below and above miss it). Opening the meter-main does NOT
    # shut the array down: the 12kPV islands and keeps PV on (plan/device_types.py RSD_INIT).
    ElectricalDevice(uid="DNVG0ZFWXE", tag="ED-M-RSD-INIT", kind=DeviceKind.JUNCTION_BOX,
                     type_ref="ED-T-RSD-INIT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(19)), room=None,
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-W1C", face="right", distance_from_start=inch(13.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # Stub through the wall into the stud bay behind the box (y=28'-6"); the Class 2 pair
    # (16 AWG) to the inverter's RSD terminals is fished from there, the electrician's route.
    ConduitRun(uid="NT48FAA2B8", tag="CD-M-RSD-INIT", cables=(RacewayCable(outside_diameter=inch(0.328), cable_type="CL3", wet_location=True, role="RSD initiator loop, 16/2", source="Belden 5200F2 techdata: 16-2c shielded, CL3/FPL/PLTC, Wet Location, Direct Burial, 300 V, 90 C, nom. dia. 0.328 in"),),
               trade_size=inch(0.5),
               service=Service.POWER_24, from_ref="ED-M-RSD-INIT", to_ref="EQ-B-ESS-INV",
               path=(pt(inch(-9.375), inch(342)), pt(inch(3), inch(342))),
               elevations=(inch(22.5), inch(22.5))),
]

# --- the backup microgrid (notes/backup_power.md) -------------------------------------
# Four pieces, positions carry the design: EQ-B-ESS-BATT is the only thing in the RM-B-ESS
# Type X closet, in RM-B-WORKSHOP's NE corner; EQ-B-ESS-INV sits outside it on the north
# concrete (W-B-N4), west of the closet (not a fire risk, needs to be reachable to reset);
# ED-B-BACKUP-PANEL is on the west wall on the inverter's dedicated load output;
# ED-B-BACKUP-ENCL stays in place but demoted to shed-tier relays + 24V bus only, no feed of
# its own. The DC run between the battery and the inverter is flagged on the battery below.
BACKUP_ENCLOSURE = [
    # circuit= is gone with CKT-BACKUP-FEED (plan/circuits.py): this enclosure's gear lives
    # downstream of the inverter's load output now, and naming a grid-side branch circuit on
    # it said the opposite.
    ElectricalDevice(uid="CEE002AAAA", tag="ED-B-BACKUP-ENCL", kind=DeviceKind.PANEL,
                     type_ref="ED-T-BACKUP-ENCL",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(58)), room="RM-B-WORKSHOP",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W1", face="left", distance_from_start=inch(42),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # The subpanel the two backup tiers are homed to (plan/circuits.py). On the west wall
    # 2'-0" south of ED-B-PANEL, so the inverter's grid conductors and its load conductors
    # run to two enclosures a person can stand between. 107 1/2" (was 108"): 1/2" further
    # from ED-B-PANEL-2 so both doors open at once with 24 1/2" clear (110.26 access).
    ElectricalDevice(uid="CEE060AAAA", tag="ED-B-BACKUP-PANEL", kind=DeviceKind.PANEL,
                     type_ref="ED-T-BACKUP-PANEL",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(60.1)), room="RM-B-WORKSHOP",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W1", face="left", distance_from_start=inch(107.5),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
]

ESS_EQUIPMENT = [
    # On the NE closet's north wall, W-B-N3, 22 13/16" along it: the 9 5/8"-deep cabinet's
    # back flat on the wall's inner face at y=35'-4", north of D-B-ESS.
    #
    # **A 282 lb wall load (WallMount Indoor sheet), and the wall matters.** It is on cast
    # concrete — an 8" pour, anchored directly — which is the fixing this load wants.
    #
    # `advisory.ess_capacity` reads `room="RM-B-ESS"` to count this as indoor storage
    # (14.3 of 2021 R328.5's 40 kWh) — a future garage relocation is just this one line.
    #
    # The DC run is short: EQ-B-ESS-INV hangs on W-B-N4 at x 3'-4"..5'-7", 2'-6" west of the
    # closet, so the battery cable crosses W-B-ESS-W (sealed) in about 5 ft.
    Equipment(uid="CEQ020AAAA", tag="EQ-B-ESS-BATT", kind=EquipmentKind.BATTERY,
              footprint=(inch(18.125), inch(9.625)),
              type_ref="EQ-T-ESS-BATT",
              room="RM-B-ESS", circuit="CKT-ESS-GRID",
              mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-B-N3", face="left", distance_from_start=inch(22.8125),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    # The inverter, outside the closet on the north concrete. Not on a branch circuit: its
    # grid port IS CKT-ESS-GRID, which is a source, and its load output feeds
    # ED-B-BACKUP-PANEL.
    Equipment(uid="CEQ021AAAA", tag="EQ-B-ESS-INV", kind=EquipmentKind.INVERTER,
              footprint=(inch(27), inch(12)),
              type_ref="EQ-T-EG4-12KPV",
              room="RM-B-WORKSHOP", circuit="CKT-ESS-GRID",
              # Base 2'-9", not 4'-0": at 4'-0" the 35" case stood through DU-ERV-EA (bottom
              # 71.6" AFF) and PR-B-KITCH-DRAIN (structural.placeable_interference).
              mount=Mount(kind=MountKind.WALL, elevation=inch(33)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-B-N4", face="left", distance_from_start=inch(18.625),
                  normal_gap=inch(0.375), rotation_offset=deg(-180)))),
]

# --- Basement: backup outlets, sauna, spa (sunken garden files on this storey) --------
# Face-mounted devices on the perimeter concrete: the walls align on their EXTERIOR face, so
# the inside face is west x=0'-8", north y=35'-4", south y=0'-8" —
# `integrity.wall_mount_on_face` reads exactly this.
BASEMENT_DEVICES = [
    # HA server + router (backup). Beside the panel in RM-B-WORKSHOP. Its spare half is
    # the OUTAGE CHARGING POINT (2026-11-02): CKT-HA rides the always-on tier, so no new
    # circuit (notes/backup_power.md §5).
    ElectricalDevice(uid="CEE003AAAA", tag="ED-B-UTIL-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-15", circuit="CKT-HA",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W1", face="left", distance_from_start=inch(96),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Sump pump (backup; ~1000W start). Alarmed GFCI at the device (2026 NEC 210.8(A)(6)):
    # a trip must be heard. The breaker is not GFCI (2026-10-27).
    # x=1'-2", west of DU-ERV-EA's wall leg (owner, 2026-10-29): at x=4'-6" its NM sleeve
    # stopped 2'-4" short under the duct; here it runs to the ceiling, and the cord is a
    # foot from SM-B-RADON.
    ElectricalDevice(uid="CEE004AAAA", tag="ED-B-SUMP-RC", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-ALARM", circuit="CKT-SUMP",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-N4", face="left", distance_from_start=inch(58),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # EQ-B-WH's factory cord (Rheem: a grounded standard outlet, not shared past half its
    # breaker). Dedicated CKT-WH, GFCI at the device as the sump's (210.8(A)(5)). On
    # W-B-BA-N's niche face behind the tank (x=12'-1"), 3 13/16" above its 74 3/16" top:
    # reached over the tank's shoulder with it in place.
    ElectricalDevice(uid="4KWVWZGFP6", tag="ED-B-WH-RC", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-15", circuit="CKT-WH", room="RM-B-STAIR",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(78)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-BA-N", face="right", distance_from_start=inch(25),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # EQ-B-ERV's 6' factory cord (120 V, 3.6 A). On W-B-STR3B's workshop face at 48",
    # 23" off its north end (y 23'-7"), beside the case's south box side (2026-11-21, with
    # the machine). Dedicated CKT-ERV, GFCI at the breaker.
    ElectricalDevice(uid="5882M6YXNX", tag="ED-B-ERV-RC", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-15", circuit="CKT-ERV", room="RM-B-WORKSHOP",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-STR3B", face="right", distance_from_start=inch(23),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # On the sauna's SOUTH liner immediately WEST of EQ-B-SAUNA-HTR, low like the heater
    # terminals. It followed the heater onto the garden wall when the room rotated on
    # 2026-09-05, into the south-east corner when the room shrank, and 2'-0" further east
    # (x 15'-5 3/4"..15'-11 3/4") when the heater turned onto the east liner: it butts the
    # heater's west face, which is what "immediately west" has meant throughout.
    #
    # Box base remains 18" AFF. The 24" south reading deck ends 4" west of its body;
    # keep cover/tool access open, including when the heater fence is fabricated.
    ElectricalDevice(uid="CEE005AAAA", tag="ED-B-SAUNA-JB", kind=DeviceKind.JUNCTION_BOX,
                     type_ref="ED-T-SAUNA-JB",
                     circuit="CKT-SAUNA", mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-S2-FR", face="left", distance_from_start=inch(70.75),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # Hot tub in the sunken garden: disconnect on the west porch wall, 7' from its north
    # end, under the porch deck (see header). NEC 680.22 convenience receptacle beside it.
    # x is 1 7/8" off W-SG-W1's east face (x=9'-6" since the court narrowed, 2026-09-22), not
    # 2": the DU222RB can is 3 3/4" deep, and the 2" standoff the four disconnect boxes were
    # authored with dates from when the type carried a placeholder 4" depth. Its back now sits
    # on the concrete.
    ElectricalDevice(uid="CEE010AAAA", tag="ED-B-SPA-DISC", kind=DeviceKind.DISCONNECT,
                     type_ref="ED-T-SQD-DU222RB", circuit="CKT-SPA",
                     mount=Mount(kind=MountKind.WALL, elevation=ft(5)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-SG-W1", face="left", distance_from_start=inch(87.3125),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Weather-resistant GFCI in its own gasketed box under an in-use cover (owner, 2026-10-29):
    # it is outdoors on the sunken-garden concrete, so it takes no BoxStandard surface box.
    ElectricalDevice(uid="CEE011AAAA", tag="ED-B-SPA-RC", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-WR", circuit="CKT-RC-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=ft(4)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-SG-W1", face="left", distance_from_start=inch(59.3125),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # RM-B-BATH's NEC 210.52(D) receptacle: GFCI within 3'-0" of the basin's edge, on
    # W-B-BT-W's bath face at y=10'-4", 6" north of the vanity's end (2026-12-21), with no
    # wall between plate and basin. On CKT-BATH-RC since 2026-11-07
    # (210.11(C)(3): bathroom receptacles only), whose breaker is not GFCI, so it is the GFCI
    # guide-light device the other bath vanities use rather than the plain guide duplex.
    ElectricalDevice(uid="CEE040AAAA", tag="ED-B-BATH-RC1", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-GUIDE",
                     circuit="CKT-BATH-RC", room="RM-B-BATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-BT-W", face="right", distance_from_start=inch(28.625),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

BASEMENT_EQUIPMENT = [
    # There is one water heater, an 80-gal Rheem ProTerra Plug-in 120 V HPWH
    # (plan/mep_hvac.py::EQ-T-WATER-HEATER) — one 120 V compressor, no element; its cord
    # plugs into ED-B-WH-RC above.
    # The ventilator is a Broan B210E75RT, four 6" round top ports. Everything downstream of
    # it — the manifolds, the four chase risers, the outdoor side, the radials — is in
    # plan/mep_erv_l1.py and its siblings, and `pan_drain_ref` names the condensate line a cold-climate core
    # makes water into (plan/mep_drainage.py). The footprint on the element is
    # documentation; the TYPE's 24.8" x 21" is what resolves.
    #
    # Position (6'-8 7/16", 28'-8 3/4"), east of the dry-fire lane (west face 1.94" out of
    # CZ-B-DRYFIRE). Every ERV branch is authored off the two manifolds (plan/mep_erv_l1.py).
    Equipment(uid="CEE016AAAA", tag="EQ-B-ERV", kind=EquipmentKind.ERV,
              position=pt(inch(93.375), inch(301)), footprint=(inch(24.8), inch(21)),
              room="RM-B-WORKSHOP", type_ref="EQ-T-BROAN-B210E75RT", circuit="CKT-ERV",
              rotation=deg(90),  # electrical box south, door east: the collars follow
              # ** BY THE SINK SINCE 2026-11-21 (owner; notes/erv_static_budget.md §10.31). **
              # South of D-B-CLOSET's swing (case y 24'-0 5/8"..26'-1 3/8"), door 13" off
              # W-B-STR3B's face, box south. Rotation 90 is the one where the outdoor pair
              # stands in a north-south line on the east half: DU-ERV-EA drops straight down
              # the strip onto the north port, DU-ERV-OA comes in from the west onto the
              # south one, and the two never cross. Supply and return are on the west half:
              # the supply trunk rises straight into EQ-B-ERV-MAN-SUP overhead, the return
              # bends south under OA's row into EQ-B-ERV-MAN-EXH.
              #
              # HUNG at 40" to the case bottom, ports at 61.6": the lead tops (port + 19")
              # are set by DU-ERV-EA, whose high point is now its riser foot (§10.31).
              # PR-B-ERV-COND falls along W-B-STR3B to FX-B-UTIL-SINK. Strut trapeze: two
              # P1000s under the short sides on four 3/8" rods, each from a strut bridge
              # lagged into two FS-M-MECH TJI flanges (`structural.equipment_hangers`).
              # 2" overhang (2026-11-21): at 1 1/2" the north-west rod grazed EQ-B-ERV-MAN-SUP.
              #
              # SERVICE ACCESS (notes/erv_service_access.md): exposed, 13" clear between the
              # east door and W-B-STR3B, 3" on the south box side. Filter/core from the floor.
              mount=Mount(kind=MountKind.CEILING, elevation=inch(40)),
              hangers=EquipmentHangers(count=4, rod_product_ref="PROD-BLINE-ATR-3-8", strut_product_ref="PROD-UNISTRUT-P1000-PG", top_fixing_product_ref="PROD-LAG-1-4X1-1-2-ZN", overhang=inch(2), source="owner, 2026-11-12: strut trapeze on 3/8 in. rod"),
              pan_drain_ref="PR-B-ERV-COND",
              # Its fresh air reaches the second storey through EQ-S-ERV-MIX and this AH's
              # ducts, so the ERV's furnace/air-handler interlock contacts (Broan
              # B210E75RT installation manual, interlock wiring) call EQ-S-HP1-AH's fan
              # whenever it runs. Design decision closing the TODO in plan/mep_erv_l3.py.
              blower_interlock_ref="EQ-S-HP1-AH"),
    # Sauna heater: back to the SOUTH liner at x 8'-6"..10'-0", 2" off the face, diagonally
    # opposite the shower pan in the room's north-east corner and 2'-1" west of
    # WIN-B-SAUNA's west jamb. It moved onto the garden wall with the room on 2026-09-05.
    # EQ-B-HP2-GYM (System 2's basement head). On W-B-CS's gym face, the wall shared with
    # RM-B-SAUNA (owner, 2026-11-14: no condensate pump), high and south: 14" off the south
    # wall (y 20 1/2"..53 3/8"), its north end 3 1/2" over D-B-SAUNA's opening. Moved 10" north
    # (owner, 2026-12-23): D-B-SUNKEN's west leaf now opens to ~84 degrees, not 75, against it
    # (that leaf takes a stop), and the lineset still orders the 25 ft kit;
    # top 92 13/16" over the 3/4" mats, 3 3/8" under the gypsum (Gree's top and side
    # clearances are not in the repo: FIELD HOLD). Backs west, throws east across the gym.
    # Plate on BK-B-CS-HP2-GYM; drain PR-B-COND-HP2-GYM; lineset PR-B-RFG-HP2-GYM. Rotation
    # -180 like the other heads, so its back (local +y, the lineset ports) is on the wall.
    # zone_rooms is the whole conditioned basement; RM-B-ESS is claimed for its load only.
    Equipment(uid="CEE031AAAA", tag="EQ-B-HP2-GYM", kind=EquipmentKind.INDOOR_HEAD,
              footprint=(inch(32), inch(8)),
              room="RM-B-GYM", type_ref="EQ-T-GREE-HEAD-9", outdoor_ref="EQ-M-HP2-OD",
              mount=Mount(kind=MountKind.WALL, elevation=inch(82)),
              zone_rooms=("RM-B-GYM", "RM-B-PLAY-N", "RM-B-STAIR", "RM-B-WORKSHOP",
                          "RM-B-SAUNA", "RM-B-BATH", "RM-B-ESS"),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-B-CS", face="left", distance_from_start=inch(58.4375),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Existing US PC110E remains on the east liner. Resolved body (type dimensions govern):
    # x192.25..207.25, y12.5..28.5, 45" tall. Lower deck ends at x179.25: 13" gap.
    # US manual Figure 5 and the fence/service requirements: notes/sauna_seating.md.
    Equipment(uid="CEE020AAAA", tag="EQ-B-SAUNA-HTR", kind=EquipmentKind.SAUNA_HEATER,
              position=pt(inch(199.75), inch(20.5)), footprint=(inch(18), inch(16)),
              room="RM-B-SAUNA", type_ref="EQ-T-SAUNA-HEATER", rotation=deg(270),
              circuit="CKT-SAUNA"),
    # Dry gym face on D-B-SAUNA's latch side (y=7'-2", 2026-11-25), directly above the light
    # dimmer. The panel's data cable terminates at the power unit; no branch circuit.
    ElectricalDevice(uid="CSACTR0001", tag="ED-B-SAUNA-CONTROL", kind=DeviceKind.SWITCH,
                     type_ref="ED-T-SAUNA-CONTROL", room="RM-B-GYM",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(56)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CS", face="left", distance_from_start=inch(9.375),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Same dry face, on W-B-CS3 north of the panel and above the towel bar. Surface mounting
    # preserves the power unit's cooling; do not recess it into the sauna partition.
    ElectricalDevice(uid="CSAPWR0001", tag="ED-B-SAUNA-POWER", kind=DeviceKind.JUNCTION_BOX,
                     type_ref="ED-T-SAUNA-POWER", room="RM-B-GYM", circuit="CKT-SAUNA",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(60)),
                     controlled_by=("ED-B-SAUNA-CONTROL",),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CS3", face="left", distance_from_start=inch(36),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
]

# --- Main storey: dryer, freezer, heat-pump condensers/heads + disconnects ------------
MAIN_DEVICES = [
    # Laundry pair, in the south partition (W-M-CLN) directly behind the tower (x 11'-1 1/2"
    # and 11'-9 1/2", in the bay between the north-row studs, since the tower moved east
    # 2026-11-07): FX-M-LAUNDRY
    # is 40" deep x 80" tall, so a surface box there is unreachable and covered by the
    # machine; recessed lets it sit flat with the plug behind it. 43" AFF splits the
    # difference between washer and dryer tops. Both boxes here are
    # `recessed_into_host_surface`, so a stale y does not merely float — it resolves inside
    # the studs; ED-M-LAUNDRY-RC1 below shares this wall for the same reason.
    # The LG WKHC252HBA heat-pump dryer is 830 W and requires 15A/240V protection. LG calls
    # for its separate 4-wire dryer cord; retain the 14-30R receptacle, but size the breaker
    # to the appliance's 15A requirement (circuits.py). A future conventional dryer would
    # need its own 30A circuit protection review.
    ElectricalDevice(uid="CEE007AAAA", tag="ED-M-LAUNDRY-DR1", kind=DeviceKind.RECEPTACLE_240,
                     type_ref="ED-T-LEV-DRYER-1430",
                     circuit="CKT-DRYER",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(43),
                                 recessed_into_host_surface=True),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-CLN", face="left", distance_from_start=inch(35.5),
                         normal_gap=inch(-4), rotation_offset=deg(180)))),
    # CKT-LAUNDRY (circuits.py slot 36, 20A) was scheduled but the outlet never drawn — this
    # is it: washer half of the stack, 8" east of the dryer box, same 43" band. NEC 210.52(F),
    # the room's only 120V outlet.
    ElectricalDevice(uid="QBSRR1MWVB", tag="ED-M-LAUNDRY-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-LAUNDRY",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(43),
                                 recessed_into_host_surface=True), room="RM-M-LAUNDRY",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-CLN", face="left",
                         distance_from_start=inch(43.5), normal_gap=inch(-2.46875),
                         rotation_offset=deg(180)))),
    # Freezer beside the fridge (KRF1 at (18'-4 3/8", 29'-9 1/4")) on the centre wall's east
    # face; its own always-on CKT-FREEZER since 2026-11-19 (Frigidaire: one circuit each).
    # This box stays behind its own appliance (freezer y 30'-1 9/16"..32'-10 7/16", north slot
    # since 2026-11-24) — the
    # same constraint that decided which end of the bay the retired filler went to. Recessed
    # (Arlington IN BOX): the units stand 1" off the wall, less than a plug (C5-E2).
    ElectricalDevice(uid="CEE006AAAA", tag="ED-M-LIVING-KFZ1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20-REC", circuit="CKT-FREEZER",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-C5", face="right", distance_from_start=inch(66.625),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # NEC 440.14 disconnects for the two ground-mounted condensers, on W-M-S2's exterior
    # face, side by side east of WIN-M-LIV-S1's rough opening (x 31'-5"..33'-11") and within
    # sight of both units — 440.14 asks for sight, not reach.
    #
    # ** TWO THINGS MOVED THEM ON 2026-09-03, and both are code, not taste. ** They stood at
    # x=30'-0" and x=35'-0" at ft(5).
    #
    #   * NEC 110.26(A) working space cannot be a stairway, and ST-SG-PORCH ran straight
    #     under the old x=30' station while the flight was in the pocket's north strip.
    #   * NEC 404.10(A)(2) caps an operating handle at 6'-7" above the standing surface. These
    #     are on a MAIN-floor wall but are operated from grade at -2'-10", so ft(5) put the
    #     handles 7'-10" up — nearly a foot past the limit, and nothing was measuring it
    #     because the mount elevation is storey-relative. 3'-6" reads 6'-4" from grade.
    #
    # ** AND THEY LEFT THE HOUSE ALTOGETHER ON 2026-09-04. ** They went to W-SG-E1's EAST
    # face, at (28'-7 5/8", -3'-6") and (28'-7 5/8", -4'-6") — HP2's is at (27'-7 7/8", -4'-6")
    # since the court narrowed (2026-09-22) — 1 7/8" off the concrete for
    # the can's 3 3/4" depth and turned `deg(90)` so the depth runs in x against an east face
    # (the ED-M-LIVING-KFZ1 convention). HP1's can then followed its unit to the north face
    # later the same day (see its own block below); ED-M-HP2-DISC is the one that stayed,
    # and everything argued here is now argued for it alone.
    #
    # **The row is what evicted them, and 110.26(A)(3) is why there was no appeal.** With the
    # condensers tucked against the house (HP2 from x 28'-0" today) — the owner's call on
    # 2026-09-04, buying a quieter east side yard at the price of a louder living room —
    # W-M-S2's exterior face is cabinet from the porch wall to past the corner, and the 6"
    # left at x 27'-6"..28'-0" is not the 30" 110.26(A)(2) wants. Height does not rescue it:
    # (A)(3) measures the clear space **from the grade up**, so a 3'-4" cabinet standing 6"
    # off the wall consumes the whole working space however high the handle is hung.
    #
    # ** THE 42" BETWEEN THE CABINETS AND THE FLIGHT IS THE ONLY PLACE LEFT, AND IT FITS. **
    # W-SG-E1's east face is clear from HP2's south face at y -2'-6" to ST-SG-PORCH's north
    # side at -6'-0". Two 12" cans at -3'-6" and -4'-6" are 24" of equipment; the 30" space
    # they share spans y -3'-0"..-5'-6", which leaves 6" to the cabinets and 6" to the stair,
    # over 36" of depth (x 27'-6"..30'-6") with nothing in it. Within sight of both units,
    # 1'-9" away — 440.14 asks for sight, and here it is nearly reach as well.
    # 2026-10-30: the flight widened north to -5'-3". Only HP2's can (y -4'-6") is left here,
    # and its 30" space spans y -5'-3"..-2'-9": flush with the stair, 3" off HP2's cabinet.
    #
    # ** THE MOUNT DROPS TO -0'-8", AND ACCESS IS FINE. ** This wall tops out at 0'-0", so
    # there is no 3'-6" to hang from; -0'-8" puts the handles 2'-2" above grade, against
    # 404.10(A)(2)'s 6'-7" ceiling and well inside it. Readily accessible standing on the pocket
    # grade beside the units, which is the access 440.14 turns on, and reachable a second way
    # over the porch guard from the deck 8" above them (owner, 2026-09-04) — a convenience,
    # not the compliance path.
    #
    # What the low mount does cost is exposure: these 3R cans now sit in the splash and the
    # plough line where the W-M-S2 position had them at 6'-4" and dry. Specify them
    # stainless-hinged and gasketed, and take the knockouts on the BOTTOM so nothing drains
    # into the enclosure.
    #
    # ED-T-SQD-DU222RB is a 3 3/4"-deep can, so its centre belongs 1 7/8" off the
    # cladding face. Same correction on ED-M-HP3-DISC below and on ED-B-SPA-DISC.
    #
    # These were on the SECOND storey until 2026-09-02, beside condensers that stood on the
    # balcony (notes/heat_pump_ground_pad.md). The units came down; the disconnects came
    # down with them, because a disconnect one storey above the machine it kills is not
    # within sight of it in any sense 440.14 means.
    # ** ED-M-HP1-DISC LEFT THIS WALL WITH ITS UNIT (2026-09-04, later the same day). **
    # Everything above is now HP2's story alone; only ED-M-HP2-DISC stays on W-SG-E1.
    # HP1's can remains on the house's NORTH face, east of its relocated cabinet, at (32'-5",
    # 36'-8 7/8") — 1 7/8" off the cladding for the can's 3 3/4" depth, and with NO
    # `rotation`, because a north face wants the depth in y where the pocket's east face
    # wanted it in x.
    # elevation 3'-6" reads 6'-4" above the -2'-10" grade it is operated from — inside NEC
    # 404.10(A)(2)'s 6'-7" — and it is dry, at standing height, not in the plough line.
    #
    # The 2026-10-02 west move clears its former 14" slot. A 30" wide working strip
    # x 31'-2"..33'-8", extending 36" north from the can, is clear of the relocated pad
    # and both canopy piers; the unit remains in sight about 7'-8" west of the can.
    # Its wall attachment stays between the two kitchen windows' framing bumpers.
    ElectricalDevice(uid="CEE012AAAA", tag="ED-M-HP1-DISC", kind=DeviceKind.DISCONNECT,
                     type_ref="ED-T-SQD-DU222RB", circuit="CKT-HP1", room=None,
                     mount=Mount(kind=MountKind.WALL, elevation=ft(3, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-N1", face="right", distance_from_start=inch(43),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # -0'-10": at -0'-8" the 9 1/2" can stood 1 1/2" above W-SG-E1's cap.
    ElectricalDevice(uid="CEE013AAAA", tag="ED-M-HP2-DISC", kind=DeviceKind.DISCONNECT,
                     type_ref="ED-T-SQD-DU222RB", circuit="CKT-HP2", room=None,
                     mount=Mount(kind=MountKind.WALL, elevation=ft(0, -10)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-SG-E1", face="right", distance_from_start=inch(78),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # HP3's west-yard position puts this disconnect beside the cabinet, with a 30" clear
    # working band x=3'-1"..5'-7" between its pad and the connector screen. The 3'-6"
    # main-relative mount is 6'-4" above grade. CKT-HP3 remains on the backup supply.
    ElectricalDevice(uid="CEE026AAAA", tag="ED-M-HP3-DISC", kind=DeviceKind.DISCONNECT,
                     type_ref="ED-T-SQD-DU222RB", circuit="CKT-HP3",
                     mount=Mount(kind=MountKind.WALL, elevation=ft(3, 6)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-N3B", face="right", distance_from_start=inch(20),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # FH-M-BATH2's thermostat: inside the room on its south wall (W-M-BDN1, interior face
    # y=13'-2 3/8"). Floor sensor is FH-M-BATH2's `stat` point.
    #
    # x=0'-11 3/4" is WEST of D-M-BATH2's opening (x 1'-6 1/2"..4'-0 1/2"), beside
    # FX-M-BATH2-SINK rather than the wall you reach as the door closes behind you.
    #
    # y=13'-3 3/8" is the value that puts the plate's back ON the wall face —
    # `integrity.wall_mount_on_face` grades the resolved body, not
    # the authored point, so a value even 9/16" off reads as buried in the finish.
    ElectricalDevice(uid="CEE021AAAA", tag="ED-M-BATH2-FH-STAT", kind=DeviceKind.SWITCH,
                     type_ref="ED-T-FLOOR-STAT-WARMUP",
                     circuit="CKT-FH-BATH2", room="RM-M-BATH2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-BDN1", face="left", distance_from_start=inch(11.75),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # FX-M-BATH2-TUB's Bask outlet. Kohler: "A qualified electrician must
    # install a GFCI-protected, 120 V, 15 A, grounded outlet. Locate the outlet BEHIND THE
    # BATH and WITHIN 24 in. of the power supply." The bath ships cord-and-plug with its
    # supply factory-wired to a board on the shell, so this is the whole electrical scope —
    # there is no hardwired junction box to place, and CKT-BATH2-TUB is the dedicated
    # circuit the spec sheet requires.
    #
    # ** AT THE HEAD, BESIDE THE HEATER (2026-10-22). ** Inside SL-M-TUBDK's deck box, on
    # W-M-HS1's bath face at x=5'-6 1/2", 8" up, facing south. The K-1130-W1's heater pad and
    # power supply are on the lumbar (north) end, and that end's 34-degree slope leaves ~11"
    # of void between shell and wall at this height, so a plug fits. Reached from
    # the hall through FURN-M-BATH2-TUBDK-AP-N. Until this date it sat in the SOUTH foot bay, 40"+ from a
    # head-end supply, against Kohler's 24".
    #
    # RECEPTACLE, not RECEPTACLE_GFCI: the protection is at the breaker (CKT-BATH2-TUB's
    # `gfci=True`), which is what the house does everywhere and is the only thing that works
    # here — a GFCI device sealed inside a knee-wall box cannot be tested or reset.
    ElectricalDevice(uid="CEE041AAAA", tag="ED-M-BATH2-TUB-RC", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-15",
                     circuit="CKT-BATH2-TUB", room="RM-M-BATH2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(8)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-HS1", face="right", distance_from_start=inch(66.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

MAIN_EQUIPMENT = [
    # --- Outdoor units. `zone_rooms` is empty on all three — a condenser's zone is the union
    # of its indoor units' rooms, named via each head's `outdoor_ref`. Linesets are
    # refrigerant PipeRuns in plan/mep_linesets.py.
    # ** SYSTEMS 1 AND 2 STAND ON THE GROUND, NOT ON THE BALCONY. ** Moved 2026-09-02
    # (notes/heat_pump_ground_pad.md, which carries the clearances, the line-set routes and
    # the sound reasoning). They stood on FS-SG-BALCONY at +10' — the watertight aluminium roof
    # of an occupied porch — on a lagged aluminium stand that cost eight through-plank
    # penetrations, sixteen sacrificial blocks, two traced condensate runs, and a standing
    # "never soffit this deck" constraint, all of it over the master bedroom's south
    # windows and reachable for replacement only by a French door or a crane.
    #
    # The pocket east of the porch is the site: bounded west by W-SG-E1 (face x=27'-6"),
    # north by the house, south by the W-RG-EAST-BALCONY apron, and open east to the yard.
    #
    # ** THEY FACE SOUTH, SIDE BY SIDE, ALONG THE HOUSE (2026-09-04). ** They stood in a
    # north-south row against the porch wall facing EAST until 2026-09-03, then for one day
    # in an east-west row across the pocket's SOUTH half. Both earlier layouts are dead for
    # the same reason: ST-SG-PORCH springs from W-SG-E1's top, that top is walkable only
    # between its two 12" round columns (y -9'-9"..-3'-0"), and a row anywhere in the
    # pocket's south half stands inside exactly that window.
    #
    # So the row and the flight swapped halves. `rotation=deg(0)` is unchanged and still
    # right — the long axis runs in x, both discharge faces read SOUTH into open yard rather
    # than east into the pocket's own faces (which returned it up at WIN-M-LIV-S1 and
    # WIN-S-STUDY2) — and the whole change is the two centres.
    #
    # ** WHAT THE SWAP COSTS AND WHAT IT BUYS. ** It buys the flight: 3'-8" of clear yard
    # between HP2's discharge face and the stair's north rail, against a published 24", and
    # HP1's 40" zone is east of the flight entirely. It buys the line sets, which now run
    # 1'-6" north into the band penetration instead of 5' west along a pad. It costs the
    # backs: both cabinets sit at 6" off the cladding — HP2's published minimum, HP1's is 4"
    # — directly under WIN-M-LIV-S1, which is the objection that ruled a row here out on
    # 2026-09-02 and is now simply taken. It is a sound judgement, not a code one, and
    # notes/heat_pump_ground_pad.md argues it rather than burying it.
    #
    # ** THE ROW IS TUCKED AS FAR WEST AS IT GOES (owner, 2026-09-04). ** It sat at x 31'-0"
    # for part of that day, which left a 30" band of house wall for the disconnects and put
    # HP1's east end 2'-10" past the SE corner. The owner traded it: tucking the row behind
    # the corner shadows the whole east side yard with the house's own mass, at the price of
    # a noisier living room, and that is the elevation people stand on. **It cannot tuck all
    # the way** — 40 5/32" + 12" + 39" is 7'-7 1/6" and the porch wall to the corner is
    # 7'-6" — so HP1 still oversails by 7 1/6", with 19'-5" to the setback beyond it.
    #
    # Two figures are now at their minimum and neither cabinet moves in x alone: the 12"
    # service gap between them, and HP2's 6" to W-SG-E1. The eight stand legs in
    # params/sunken_garden.py are derived from these centres and move with them.
    #
    # ** THE PAD AND THE STANDS ARE IN params/sunken_garden.py (SL-SG-HPPAD, PT-SG-HP*,
    # CN-SG-HP*), AND THE TWO FILES CANNOT IMPORT EACH OTHER. ** The leg positions there are
    # these two centres plus each unit's published foot pattern, so a unit that moves must
    # move in both files. `mount.elevation` is the other half of the coupling: a FLOOR mount
    # measures from the storey datum, `main` is 0'-0", the pad tops out at -2'-8" and the
    # stands are 18", so the cabinets' base is at -1'-2". `test_catlin_outdoor_structures.py`
    # holds all of it together now that `mep.deck_equipment_support_coverage` — which used
    # to — sees no deck equipment at all.
    #
    # No `drain_pan` / `pan_drain_ref` on either, matching EQ-M-HP3-OD below: defrost
    # meltwater drips onto each pad. HP2 runs east onto gravel; HP1's pad joins walk C, which
    # carries its northward drainage. The piped, heat-traced condensate runs the balcony
    # needed are deleted.
    # ** SYSTEM 1'S UNIT LEFT THE POCKET ON 2026-09-04 AND STANDS ON THE NORTH FACE. **
    # It followed its air handler to the north end of the house (in the attic over the north
    # hall since 2026-11-11); the whole argument is in `params/hp1_north_pad.py`, which carries
    # SL-M-HP1PAD, PT-M-HP1-L1..4 and CN-M-HP1-A1..4. The centre here and the centre there
    # are the same literal, written twice on purpose — the two files cannot import each
    # other — and `test_catlin_outdoor_structures.py` holds them together.
    #
    # Owner decision, 2026-10-02: move 7'-10" WEST under the open-ended canopy, assuming
    # Gree accepts that configuration. Cabinet x 24'-10 5/8"..28'-1 5/8" (3 3/8" west since
    # PT-BW-PE followed BM-BW-RE onto the garage truss line, 2026-10-31), with 12" service space
    # to PT-BW-PE, 6" rear gap and 57 15/16" north discharge distance to the garage.
    # The stand/pad and its drainage outline move together; SL-WK-C meets the pad on its
    # west, north and east edges in one continuous pour. The unchanged disconnect is east
    # of the pier, with its working area cleared by this move. The acceptance assumption is
    # recorded in the siting study.
    #
    # `mount.elevation` is UNCHANGED at -14": the pad tops out at the same -2'-8" under the
    # same 18" stand, so all three cabinets keep one base plane at -1'-2".
    Equipment(uid="CEE017AAAA", tag="EQ-M-HP1-OD", kind=EquipmentKind.HEAT_PUMP,
              position=pt(ft(26, 6.125), ft(37, 8.03125)), footprint=(inch(39), inch(14.5625)),
              rotation=deg(180), mount=Mount(kind=MountKind.FLOOR, elevation=inch(-14)),
              type_ref="EQ-T-GREE-FLEXX-ULTRA-24-OD", circuit="CKT-HP1", room=None),
    Equipment(uid="CEE018AAAA", tag="EQ-M-HP2-OD", kind=EquipmentKind.HEAT_PUMP,
              position=pt(ft(29, 8.08), ft(-1, -9.655)), footprint=(inch(40.16), inch(16.81)),
              rotation=deg(0), mount=Mount(kind=MountKind.FLOOR, elevation=inch(-14)),
              type_ref="EQ-T-GREE-MULTI-U30", circuit="CKT-HP2", room=None),
    # HP3 is west of the connector roof/screen, discharging NORTH into open yard.
    # Rear clearance is 12" to north cladding; cabinet x=0..2'-10 3/8". Pad and 18" stand
    # are in params/hp3_pad.py. Their shared base remains -1'-2" (20" above site grade).
    # Its lineset (PR-M-RFG-HP3-STAIR, plan/mep_linesets.py) runs below the cabinet's base and
    # enters through the rim west of the screen. Defrost drains to the west-yard
    # gravel, off the walk.
    Equipment(uid="CEE027AAAA", tag="EQ-M-HP3-OD", kind=EquipmentKind.HEAT_PUMP,
              position=pt(ft(1, 5.1875), ft(38, 2.1484375)),
              footprint=(inch(34.375), inch(14.796875)), rotation=deg(180),
              mount=Mount(kind=MountKind.FLOOR, elevation=inch(-14)),
              type_ref="EQ-T-GREE-SAPPHIRE-9-OD", circuit="CKT-HP3", room=None),
    # --- System 2's main-floor heads: high on the south wall either side of the centre wall
    # at x=18', backs south, blowing north. Neither carries `circuit` — power comes off the
    # multi's outdoor unit (CKT-HP2 feeds EQ-M-HP2-OD, interconnects run from there).
    #
    # ** y MOVED 0'-6" -> 0'-11 1/8" ON 2026-09-06, AND IT IS A CORRECTION. ** W-M-S2's
    # interior face is y=6 5/8" (EXT_2X6 aligned on the 0'-0" sheathing plane), and a
    # 9" body centred at y=6" spans y 1 1/2"..10 1/2" — ** 5 1/8" of both heads was drawn
    # inside the studs. ** 6 5/8" + 4 1/2" puts each case's BACK on the finish face, which is
    # where a surface-mounted head hangs. Nothing grades this: the wall-face test in
    # `test_catlin_contract_m3.py` walks ElectricalDevices only, so Equipment floats or buries
    # in silence. Same class of error as the fireplace's own 35'-11 3/8" erratum below, found
    # and fixed in the same pass.
    Equipment(uid="CEE028AAAA", tag="EQ-M-HP2-BED", kind=EquipmentKind.INDOOR_HEAD,
              footprint=(inch(35), inch(9)),
              room="RM-M-BED", type_ref="EQ-T-GREE-HEAD-12", outdoor_ref="EQ-M-HP2-OD",
              mount=Mount(kind=MountKind.WALL, elevation=ft(7, 6)),
              # The west half of the main floor: the suite bedroom and everything off it.
              zone_rooms=("RM-M-BED", "RM-M-BATH1", "RM-M-BATH2", "RM-M-CLOSET",
                          "RM-M-LAUNDRY", "RM-M-STUDY-CLOSET"),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-S1", face="left", distance_from_start=inch(192),
                  normal_gap=inch(0.5625), rotation_offset=deg(-180)))),
    Equipment(uid="CEE029AAAA", tag="EQ-M-HP2-LIVING", kind=EquipmentKind.INDOOR_HEAD,
              footprint=(inch(35), inch(9)),
              room="RM-M-LIVING", type_ref="EQ-T-GREE-HEAD-12", outdoor_ref="EQ-M-HP2-OD",
              mount=Mount(kind=MountKind.WALL, elevation=ft(7, 6)),
              # One 768 sf open room (kitchen/dining/living/hall, and the stair well too,
              # are all inside this claim).
              # RM-M-PANTRY: a reach-in off the kitchen (D-M-PANTRY), no terminal of its own.
              zone_rooms=("RM-M-LIVING", "RM-M-PANTRY"),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-S2", face="left", distance_from_start=inch(24),
                  normal_gap=inch(0.5625), rotation_offset=deg(-180)))),
    # --- System 3's head: stair well NW corner, on the north wall (W-M-N2), surface-mounted
    # since an 8" unit won't fit the 5 1/2" insulated cavity. The mudroom is served instead
    # by REG-M-XFER-MUD, a passive louver in the same wall (plan/mep_registers_main.py).
    # Position: y=35'-1 3/8" (8" body, back on W-M-N2's face); x=11'-10 1/2" (33" case runs
    # 10'-6"..13'-3", tight into the corner, square over the stair lane, 2 5/8" clear of
    # W-M-STRW); rotation 0 (back north, blowing south down the well — contrast 180 on the
    # System 2 heads, -90 on EQ-M-FIREPLACE). Hangs over open well either way (FO-M-STAIR
    # stops at y=35').
    # ** 3'-0" BASE, UNDER ST-M2S's UPPER LANDING (2026-09-24; was 7'-0"). ** At 7' it sat
    # 15" above that landing's deck; lowered so it blows down ST-B2M's well to the basement
    # corner. 35 1/2" since 2026-11-02: the 13.65" body's top had met ST-M2S's landing ledger
    # on W-M-N2 (bottom 50.51" absolute) once the plank rose to +1.0256"; it clears by 1/3".
    # Base is 7'-2" above ST-B2M's upper landing, over R311.7.2's 6'-8".
    # `room` is RM-M-LIVING, which the stair well is part of. `zone_rooms` is not — it's the
    # mudroom, the mech closet and the mudroom closet; the stair volume it blows into
    # belongs to EQ-M-HP2-LIVING's 768 sf claim, not counted twice here.
    #
    # ** RM-M-MUD-CLOSET JOINED THIS ZONE 2026-09-18. ** It was one of three conditioned
    # rooms `mep.heating_capacity` reported as claimed by nobody. It opens off the mudroom,
    # shares its air and is on the wrong side of the house for System 2's heads to reach, so
    # this is where it belongs — and it is the head already nearest it.
    #
    # ** THE MODELLED LOAD FOR THIS ZONE IS AN UNDER-COUNT, AND THE REASON IS THE FRONT
    # ** DOOR. `estimate_block_load` apportions the house's blower-door infiltration by
    # CONDITIONED VOLUME SHARE (its own docstring says so and calls it approximate), which
    # is a whole-house average. These two-and-a-bit rooms are the entry vestibule: on a
    # moving day, a delivery afternoon, or any evening with people coming and going, the
    # air changes here are several times the house average and the real load is
    # correspondingly higher than the 932 Btu/h the model reports. Nothing in the engine can
    # see a door being held open — there is no occupancy or door-use input anywhere — so
    # this is recorded rather than modelled, and it is the one argument that cuts AGAINST
    # `notes/heat_pump_turndown.md` §6's case for deleting System 3 outright: the zone this
    # unit is over-sized for is measured on a day nobody is using the front door.
    Equipment(uid="CEE030AAAA", tag="EQ-M-HP3-STAIR", kind=EquipmentKind.INDOOR_HEAD,
              footprint=(inch(33), inch(8)),
              room="RM-M-LIVING", type_ref="EQ-T-GREE-SAPPHIRE-9", outdoor_ref="EQ-M-HP3-OD",
              pan_drain_ref="PR-M-COND-HP3",
              mount=Mount(kind=MountKind.WALL, elevation=inch(35.5)),
              zone_rooms=("RM-M-MUDROOM", "RM-M-MECH", "RM-M-MUD-CLOSET"),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-N2", face="left", distance_from_start=inch(71.75),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    # --- the fire, moved out of the SE corner 2026-09-06 --------------------------------
    #
    # ** IT WAS TOO LOW, NOTHING FACED IT, AND IT COULD NOT BE RAISED WHERE IT STOOD. **
    # (READ THE ELEVATION PARAGRAPH BELOW BEFORE THIS ONE: the owner reversed the height half
    # of this argument on 2026-09-11 and the sill is back at 24" AFF. The MOVE, which is what
    # this paragraph is really about, stands.) In the
    # SE corner the 7" mount existed precisely to duck under WIN-M-LIV-E1's rough opening,
    # which sits directly over it — so the flame sat a foot below the seated eye and there was
    # no lifting it in place. the pattern-language review C9/C10 asked for it at seated
    # eye level, reading as fire at 11 feet, with a dark surround and the seats turned onto it.
    #
    # It now sits in the pier between WIN-M-LIV-E1 and WIN-M-LIV-E2, centred on y=8'-8", in a
    # 45 1/2" facebrick surround, laid in the court's brown blend and WASHED WHITE since
    # 2026-09-13 (it was a white face brick until then) — W-M-FIRE-* in
    # plan/storeys/main.py carries the pier arithmetic and the whole elevation ladder, and
    # SB-M-FIRE-MANTEL in plan/millwork.py is the shelf. Since 2026-10-20 no casework meets
    # it (the SEKTION line stops at the slat partition, plan/living_east_run.py); the two
    # armchairs flank it (plan/placeables.py).
    #
    # ** POSITION. ** x=35'-1 7/8" stands the 4 1/2"-deep body's FACE 1/4" PROUD of the brick
    # at x=34'-11 5/8", with its back at 35'-4 1/8" — 5/8" through the wythe's back face and
    # into the 1 7/8" of framing behind it, which is where a 4 1/2" appliance in a 3 5/8"
    # wythe has to go. ** The 1/4" is a real dimension, not a drafting fudge. ** The
    # XtraSlim is TRIMLESS and its face is published 3/8" wider than the body: there is a
    # thin face flange that laps whatever the finish is, so on brick the glass plane sits
    # proud of the brick plane by about the flange, not flush with it. Flush was authored
    # first and it was wrong twice over — wrong about the product, and it put two coplanar
    # faces in the viewer, which z-fights and reads as a torn hole in the surround.
    # y=8'-8" is the pier centre.
    #
    # ** HOW IT ACTUALLY SITS IN THE WYTHE, measured off the resolved bodies. ** The jambs are
    # 8" of brick each side — ONE WHOLE BRICK AND ONE HEAD JOINT (7 5/8" + 3/8"), ZERO CUT
    # CLOSERS. The masonry opening is 29 1/2" and 45 1/2" less 29 1/2" is 16", exactly two
    # modules. W-M-FIRE-JAMB-S/-N are authored at that 8" (plan/storeys/main.py).
    #
    # ** ERRATUM (2026-09-06). ** This paragraph used to say "8 1/4" of brick as a jamb… a fat
    # head joint or a lightly cut closer, every course". That measured to the APPLIANCE's 29",
    # not to the masonry opening, and it contradicted the whole reason the panel is 45 1/2" —
    # `plan/storeys/main.py`'s derivation of 29 1/2" + 8" + 8", whose entire point is that no
    # closer is cut anywhere on this panel. Nothing was ever wrong but the sentence.
    #
    # The opening's HEAD is a cut course and that one IS unavoidable: 44 5/8" AFF is 16.7
    # courses of 2 2/3", so the brick is CUT along the head. That is normal for a trimless
    # unit — the brick is being cut to the opening anyway, there being no flange to hide a
    # joint under — and it is why the lintel here is a steel angle rather than a rowlock.
    # Below the opening the coursing is exact: 24" AFF is 9 courses off the floor line.
    #
    # ** THE DATUM, ESTABLISHED RATHER THAN ASSUMED (2026-09-11). ** `Mount.elevation` is
    # measured from the ROOM'S FINISHED FLOOR, not the subfloor. `resolve/placeables.py`'s
    # `_floor_elevation` returns `room_finished_floor_elevation(...)` and hands it to
    # `resolved_mount_elevation` as `floor_m`, which adds the mount to it. RM-M-LIVING's
    # finished floor was +15/16" (+3/4" since the main floor went to wood, so the mount is
    # authored 24 3/16" now), so an authored 24" resolved to 24 15/16" absolute — which is
    # exactly W-M-FIRE-PLINTH's top, the brick sill, to the thousandth. That agreement is the
    # check on the claim, and the resolved model confirms it: `canvas_objects` carries this
    # unit at z=0.8366125 m = 32 15/16" absolute at the old authored 32". ** THE MANTEL WAS
    # FIXED THE SAME DAY ON THIS READING. ** FURN-M-FIRE-MANTEL had been authored 64 15/16"
    # against the old framing-floor reading, which applied the 15/16" twice and floated the
    # shelf off the brick; plan/placeables.py now authors `inch(64)`, resolving to 64 15/16"
    # absolute — the top of W-M-FIRE-HEAD — and its comment block states this datum.
    #
    # ** THE SILL IS BACK AT 24" AFF, AND THIS PARAGRAPH USED TO ARGUE THE OPPOSITE. ** It read:
    # "`elevation` is the BASE of the opening at 32" — the east row's own sill line, so one
    # datum serves four openings — which puts the opening top at 52 3/8" and the flame centre
    # at 42 3/16" against a seated eye of ~46-48". That is a 14" RISE on the old unit's 28"
    # top." Every number in it was right. The owner has seen it built to that height and
    # REVERSED IT on 2026-09-11: 32" reads as a picture hung on a wall rather than as a
    # hearth, and 32" of blank plinth under a 20 5/8" hole makes the 45 1/2" panel top-heavy.
    # What the reversal costs is stated plainly: the opening top drops to 44 3/8" AFF and the
    # flame centre to 34 3/16", which is ~12" BELOW a seated eye rather than ~5" below it, and
    # the shared sill line with WIN-M-LIV-E1/-E2 at 32" is given up — the fire no longer
    # datums with the east window row. ** THAT IS A PREFERENCE DECISION OVERRULING A DESIGN
    # ARGUMENT, NOT A CORRECTION OF ONE, ** and nothing in `haus check` grades it either way
    # (`jurisdictions/minnesota/coverage.py` disclaims IRC R1001-R1004). Do not "restore"
    # 32" off the strength of the quoted sentences without asking the owner.
    #
    # The MOVE out of the SE corner stands on its own and is untouched by the reversal: there
    # the 7" mount was ducking WIN-M-LIV-E1's rough opening directly above it, so 28" was a
    # ceiling and not a choice. Here 24" is a choice, and 32" remains available.
    #
    # rotation -90 backs it to the wall and opens it west into the room.
    #
    # ** THE BODY IS 9 1/2" DEEP AND SITS IN A FRAMED POCKET, NOT IN THE BRICK. ** The unit is
    # a ClassicFlame 28II042FGL infrared (see EQ-T-FIREPLACE-EL); the recess behind the panel
    # is AO-M-FIRE-NICHE, a BLIND RoughOpening 6" into W-M-E1. Since 2026-11-05 the brick lies
    # tight on the gwb over a 10" pour, so the pocket is 3 5/8" brick + 1/2" gwb + 5 1/2"
    # cavity = 9 5/8" from the brick face to the sheathing. The footprint is the 9 1/2" BODY,
    # back on the sheathing (x 431 1/2"), face 1/8" behind the brick face (x 422"):
    # `normal_gap=-6` is the 6" let into the wall behind the gwb face. No pocket is left behind
    # the unit; confirm the cutout against the delivered body before the jamb piers go up.
    #
    # ** `recessed_into_host_surface=True` IS THE HONEST FLAG AND IT MATTERS. ** The body is
    # let INTO the panel and the wall behind it, not stood in front, so its depth is a cavity
    # behind the face rather than a protrusion into the room — which is what
    # `resolve/placeable_clear_floor_obstruction` needs to know. Without it the model reads a
    # 29" x 4 1/2" box lapping 105 sq in of the wythe, i.e. two solids in the same air, and
    # nothing in `haus check` catches that on its own.
    #
    # ** ED-M-FIRE-RC IS IN THE POCKET BESIDE THE HARDWIRE BOX. ** Owner's call, 2026-09-20:
    # the cavity gets a recessed receptacle AND a junction box on the one dedicated 20 A
    # circuit, so a hardwire unit and a cord-and-plug unit are both installable in this hole
    # for the life of the house without a rewire. It is NOT GFCI — 210.8(A) does not list
    # living rooms and 210.8(D)'s appliance list does not name room heaters (plan/circuits.py
    # carried the opposite claim until this pass). It is also NOT a 210.52 wall-space outlet
    # and must never be credited as one: it is inside a firebox pocket behind a brick panel
    # and is not readily accessible. `electrical.receptacle_spacing` accepts a device within
    # 0.5 m of a room's clear face REGARDLESS OF SIDE, so this is checked by hand — the
    # nearest ring outlets are ED-M-LIV-RC* and none of them depends on this one.
    #
    # ** ERRATUM, AND IT PREDATES THIS CHANGE: the east wall's interior face is 35'-5 3/8",
    # NOT 35'-11 3/8". ** The comment this replaces claimed the latter — the gwb had been
    # subtracted from the wrong side — and plan/placeables.py and plan/millwork.py
    # both say 35'-5 3/8". The consequence was live: the
    # old unit at x=35'-8" with a 7" body had its BACK at 35'-11 1/2", so ** the fireplace has
    # been buried 6 1/8" inside the studs for as long as that comment has existed. **
    Equipment(uid="CEE022AAAA", tag="EQ-M-FIREPLACE", kind=EquipmentKind.SPACE_HEATER,
              footprint=(inch(29.25), inch(9.5)),
              room="RM-M-LIVING", type_ref="EQ-T-FIREPLACE-EL", circuit="CKT-FIREPLACE",
              # 24 3/16" AFF off the subfloor LVP (decision #111/#112) = the plinth top, 24 15/16" absolute.
              mount=Mount(kind=MountKind.WALL, elevation=inch(24.1875),
                          recessed_into_host_surface=True),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-M-E1", face="left", distance_from_start=inch(88),
                  normal_gap=inch(-6), rotation_offset=deg(-180)))),
    # The pocket's receptacle. ** THE HARDWIRE SIDE IS NOT A SECOND ELEMENT: ** the J-box is
    # EQ-M-FIREPLACE's own `circuit=` and its type's POWER_120 ServicePort, which is how every
    # hard-wired appliance in this house is said. This is the OTHER half the owner asked for —
    # a real outlet in the same cavity, so a cord-and-plug appliance (ClassicFlame's Safer Plug
    # unit, most of the infrared tier) can be set in the hole without a rewire, and a hardwire
    # unit can be set in it without an unused outlet being a problem. Both on CKT-FIREPLACE,
    # which may legally serve nothing else (NEC 210.23(B)(2), plan/circuits.py) and is
    # therefore not at risk of carrying two appliances: ONE of the two connections is used.
    #
    # ** IT IS BESIDE THE APPLIANCE, NOT BEHIND IT, AND THAT IS WHAT THE POCKET'S EXTRA WIDTH
    # IS FOR. ** Behind leaves 1 3/4" once the unit's 9 3/4" rough opening is in a 11 1/2"
    # pocket, which is not a box. AO-M-FIRE-NICHE is 34" wide against the appliance's 29 1/4",
    # so there is a 2 3/8" strip of clear cavity down each side; this box is in the SOUTH one,
    # on the pocket's back face, at y=6'-0 1/4" (since the 2026-10-16 move) and x=35'-11" (the recess's back, not the
    # wall's room face — the pocket runs from the finish face at ~35'-5 3/8" east to
    # ~35'-11 3/8"). At 26" AFF, low in a pocket whose floor is 23 1/2" AFF, so the cord drops
    # to it rather than looping. ** The masonry aperture in front is 29 1/2", so the brick laps
    # 2 1/4" past this box on each side and it is not visible from the room. **
    #
    # RECEPTACLE, not RECEPTACLE_GFCI, and not on a GFCI breaker either: NEC 210.8(A) does not
    # list living rooms and 210.8(D)'s appliance list does not name room heaters. ** It is also
    # NOT a 210.52 wall-space outlet ** — a box inside a firebox pocket behind a brick panel is
    # not readily accessible — and `electrical.receptacle_spacing` cannot tell: it counts any
    # receptacle on the room's side within 0.5 m of its clear face, accessible or not.
    # RM-M-LIVING's ring does not depend on it; check by hand if the ring ever changes.
    # ** NO WALL PLATE FITS THE 2 3/8" STRIP ** (midway 3.13", standard 2.75"), and the pocket
    # cannot widen: at 34" its kings already butt WIN-M-LIV-E1/E2's, and a wider header takes
    # FO-A-STAIR's trimmer point. So a RACO 674 handy box screws to the pocket's back under a
    # RACO 862 cover, nominal 2 5/16" wide (owner, 2026-11-16). Measure the cover on delivery.
    # normal_gap is the pocket's 6" depth (AO-M-FIRE-NICHE), so the box is drawn on its back
    # and the device on the box's cover, 2 1/8" proud of it.
    ElectricalDevice(uid="XT154MCCPT", tag="ED-M-FIRE-RC", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20-HANDY",
                     circuit="CKT-FIREPLACE", room="RM-M-LIVING",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(26),
                                 recessed_into_host_surface=True),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-E1", face="left",
                         distance_from_start=inch(72.25), normal_gap=inch(-6),
                         rotation_offset=deg(-180)))),
]

# --- Second storey: the NW bathroom's floor-heat control -------------------------------
SECOND_DEVICES = [
    # FH-S-BATH1's thermostat, inside the room on its south wall (W-S-BD-N1B, interior
    # face y=26'-4 11/16"), 6" west of D-S-BATH1's opening (x 6'-10"..9'-6"). Same
    # reach-as-the-door-shuts position as ED-M-BATH2-FH-STAT, and clear of the fixture
    # cluster, which all sits north of y=29'-9".
    ElectricalDevice(uid="CEE025AAAA", tag="ED-S-BATH1-FH-STAT", kind=DeviceKind.SWITCH,
                     type_ref="ED-T-FLOOR-STAT-WARMUP",
                     circuit="CKT-FH-BATH1", room="RM-S-BATH1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-BD-N1B", face="left", distance_from_start=inch(5.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # ** RM-S-SUITEBATH AND RM-S-VANITY EACH GET THIS RECEPTACLE FOR NEC 210.52(D). ** Both
    # were authored when nothing in the engine encoded 210.52(D), so the note here used to
    # say the gap was one "the engine cannot see". ** THAT IS NO LONGER TRUE (checked
    # 2026-09-06): ** checks/mep/electrical_receptacles.py implements the rule and
    # code.E3901_6_bathroom_receptacle now PASSES both bowls of RM-S-VANITY off
    # ED-S-VANITY-RC1 below, and every other lavatory in the house besides. The outlets
    # stay for the reason they were always right; only the claim that nothing grades them
    # is retired.
    #
    # SUITEBATH (2026-12-26): on W-S-C2C over the counter's south wing, on the stud at y=208",
    # ~16" from the basin's edge.
    ElectricalDevice(uid="ZQBJ03VGYD", tag="ED-S-SUITEBATH-RC1", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-GUIDE",
                     circuit="CKT-BATH-RC", room="RM-S-SUITEBATH",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(44)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-C2C", face="left", distance_from_start=inch(18.875),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # ** ONE OUTLET SERVES BOTH BOWLS IN THE ALCOVE, AND THAT IS DELIBERATE. ** 210.52(D)
    # asks for one within 36" of EACH sink, not one per sink. At x=5'-4 1/2", east of
    # ED-S-VANITY-SW and past MIRROR2's end, it is 8.9" from the east bowl's edge and 33.2"
    # from the west bowl's -- inside 36" for both, with 2.8" to spare on the far one. ** That
    # margin is the thing to re-check if either cabinet moves **: the 60" run is already at
    # the code minimum for bowl spacing, so there is no slack to absorb a shift. A second
    # receptacle between the mirrors is the fallback, and it does not fit today (the gap
    # there is 3" and a plate needs 4").
    ElectricalDevice(uid="J9JPM7DWDS", tag="ED-S-VANITY-RC1", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-GUIDE",
                     circuit="CKT-BATH-RC", room="RM-S-VANITY",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(44)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-BD-N", face="right", distance_from_start=inch(65.88),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

# System 1's air handler EQ-S-HP1-AH and its internal heat kit EQ-S-HP1-STRIP moved to the
# attic (RM-A-EAST-UNFIN) on 2026-11-11 and are authored in plan/mep_hvac.py
# (EQUIPMENT_HVAC_ATTIC): SF-S-HP1 had no room for Gree's 24" front service space.
SECOND_EQUIPMENT = []

# --- Garage: south-wall EV feed and bench group, west-bay outlet ------------------
# Offsets are from each wall's start node (W-G-W: NW corner, y = 67'-2 5/8" - d; W-G-S: SW
# corner, x = 6'-0" - d/12 + ...). Studs are 24" o.c., so a device at 12 + 24n sits mid-bay.
# Interior faces are not on the node line: W-G-S's is -1/2" off the sheathing plane (3/8" node
# move less the 7/8" wall depth), W-G-W's 7/8".
#
# ** TWO CARS FIT (owner, 2026-12-26). ** The bench, its heater and the 6-20R left W-G-W, where
# they took the west car's door swing, for the head of the east bay on W-G-S: 44" clear in
# front of a 196" car. Only the west bay's own outlet stays on W-G-W.
#
# ** EVSE HARDWIRED. ** The Grizzl-E Smart's manual documents removing the 14-50P for a
# hardwired install. With no receptacle, NEC 210.8(A)(2) and 625.54 do not reach it and the
# charger's own CCID protects: CKT-EV-1450 is a plain 50 A 2-pole (125% of 40 A). ED-G-EV-1450
# is the surface box behind the unit, not an outlet, fed from ED-G-PANEL beside it.
#
# ** NEC 210.52(G)(1) / 210.11(C)(4). ** One counting receptacle per bay (door width 16' =
# two): ED-G-RC-W on the west wall (west bay), ED-G-RC-E over the bench (east bay), both on
# CKT-RC-GARAGE (120 V, 20 A, GFCI, receptacle outlets only: these two).
# The 6-20R is alone on the 2-pole CKT-GAR-240: no neutral, no 120 V device, not counted.
#
# ** ONE FEEDER, ONE SUBPANEL (owner, 2026-11-14). ** Every garage circuit, the EV's too, is
# in ED-G-PANEL (plan/circuits_garage.py), fed by CKT-GAR-FEEDER up through the slab beside it.
GARAGE_DEVICES = [
    # The west bay's 210.52(G) outlet.
    ElectricalDevice(uid="RKGTAV787W", tag="ED-G-RC-W", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20", circuit="CKT-RC-GARAGE",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)), room="RM-GARAGE",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-G-W", face="left", distance_from_start=inch(142),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Just off the bench's east end, in reach from the floor (backup EV charging, tools).
    ElectricalDevice(uid="CEE008AAAA", tag="ED-G-RC-240", kind=DeviceKind.RECEPTACLE_240,
                     type_ref="ED-T-LEV-620", circuit="CKT-GAR-240",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)), room="RM-GARAGE",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-G-S", face="left", distance_from_start=inch(262),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="CEE009AAAA", tag="ED-G-EV-1450", kind=DeviceKind.JUNCTION_BOX,
                     type_ref="ED-T-EVSE-JB", circuit="CKT-EV-1450",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)), room="RM-GARAGE",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-G-S", face="left", distance_from_start=inch(167.375),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The garage subpanel (Square D HOM1224M100PRB), centred at x=15'-0", 1'-0" west of the
    # feeder's stub-up at x=16'-0" (CD-B-GAP-EV) so its 110.26(A) space can slide west clear of
    # that stub and the V2H one. Its 100 A main is the 225.31 disconnect: inside, beside where
    # the conductors enter. Neutral isolated; the EGC bar takes BC-G-GEC (250.32(B)(1)).
    # On a 3/4" plywood backboard (BK-G-S-PANEL behind): the ICF stem's face stands 5" proud of
    # this wall's gypsum, and the can's 4.5" would otherwise stop short of it.
    # 48" AFF puts the top at 5'-6.9", under 240.24(A)'s 6'-7" handle cap.
    ElectricalDevice(uid="3XQM2WFSBM", tag="ED-G-PANEL", kind=DeviceKind.PANEL,
                     type_ref="ED-T-PANEL-GARAGE", circuit="CKT-GAR-FEEDER",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)), room="RM-GARAGE",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-G-S", face="left", distance_from_start=inch(108),
                         normal_gap=inch(0.75), rotation_offset=deg(180)))),
    # East bay, over the bench, on the stud at x 26'-0".
    ElectricalDevice(uid="D8QHKRB3HB", tag="ED-G-RC-E", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20", circuit="CKT-RC-GARAGE",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)), room="RM-GARAGE",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-G-S", face="left", distance_from_start=inch(228),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Dedicated outlet beside and below the DR-238; the factory cord stays behind the bar.
    ElectricalDevice(uid="DR238RC001", tag="ED-G-HEATER-RC", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20", circuit="CKT-GAR-HEAT", room="RM-GARAGE",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(90)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-G-S", face="left", distance_from_start=inch(194),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
]

GARAGE_EQUIPMENT = [
    # South wall, centred over the bench at x 25'-0". The radiant bar aims 45deg down into the work
    # area. The floor is at its high end here, so the ceiling is only 118 1/2in AFF: 94 5/8in is
    # the one height that keeps both manual minimums (94.5in floor, 15.8in ceiling).
    # BK-G-S-HEATER fills one stud bay behind the DR-238 brackets (98 5/8in AFF).
    # Cord-and-plug on dedicated GFCI CKT-GAR-HEAT; retain its factory cord and plug.
    # FX-G-HYDRANT left this corner for the SW stair foot on 2026-09-16.
    Equipment(uid="CEE023AAAA", tag="EQ-G-HEATER", kind=EquipmentKind.SPACE_HEATER,
              footprint=(inch(34.6), inch(14)),
              room="RM-GARAGE", type_ref="EQ-T-GARAGE-HEATER", circuit="CKT-GAR-HEAT",
              mount=Mount(kind=MountKind.WALL, elevation=inch(94.625)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-G-S", face="left", distance_from_start=inch(228),
                  normal_gap=inch(0), rotation_offset=deg(180)))),
]

# --- Attic: PV junction box beside the radon riser -----------------------------------
PV_JBOX = [
    # Offset per the can's true 3 1/4" depth (see ED-M-HP1-DISC's note on this convention).
    #
    # ** THE STATION HAS TO CLEAR BOTH THE RAKE AND A WINDOW, AND THE BAND IS NARROW. **
    # The rake wants x >= 9'-3 1/4" (the gable plane is 20'-10 3/8" + x/2, and this box
    # needs 25'-6" of cladding to grip); WIN-A-N1's rough opening (x 10'-9"..13'-3",
    # framing bumper 10'-7"..13'-5", sill +22'-0", head +25'-0") wants x <= 10'-7" or
    # x >= 13'-5". ** THE 2026-09-06 MOVE WEST CLOSED THE EASTWARD BAND AGAIN. ** The
    # 2026-09-03 move east had opened 10'-10"..11'-11" between the roof underside's
    # x >= 10'-10" (20'-1 1/2" + x/2, the plane `integrity.element_above_roof` reads, a foot
    # below the cladding) and the old bumper at 11'-11"; the window has since come back a
    # bay west and that band is inside the glass. None of it matters, because the box was
    # LEFT at x=10'-2" through both moves: elevation 25'-0" where the underside is 25'-4",
    # 4" of clearance, and 5" west of the bumper — wholly west of the window on the facade,
    # which is the better elevation anyway. It is a tighter 5" than it was, and it is the
    # number to re-check if this window is ever asked to move again.
    #
    # Going east instead (x >= 14'-11") clears the window at 25'-6" and costs 2'-6" of
    # 1 1/2" EMT to reach a worse station: further from VR-M-STACK's riser, and out
    # over the stair void's bay.
    #
    # ** IT SITS ON W-A-N2B, NOT W-A-N2 ** — the north gable splits at x=10'-0", and
    # 10'-2" is 2" east of that. test_catlin_outdoor_structures.py names the wall it must
    # ride below; that assertion follows the box.
    #
    # ** DROPPED TO THE 22'-0" GIRT COURSE ON 2026-11-12. ** At 25'-0" it hung in panel
    # alone, between courses, and inside the radon fan's 24" circle once the radon leg took
    # 9'-7 1/2" (MN 1303.2402 subp. 5.D). On a PVC block centred on 264"-267 1/2"
    # (plan/mep_electrical.py, GABLE ENCLOSURE MOUNTING); ED-A-PV-SPD hangs from its bottom
    # knockout, and ED-A-RADON-RC is
    # west of it on the same course. The window notes above still hold.
    ElectricalDevice(uid="CEE014AAAA", tag="ED-A-PV-JB", kind=DeviceKind.JUNCTION_BOX,
                     type_ref="ED-T-PV-JB", circuit="CKT-ESS-GRID",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(23.75)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-N2B", face="right", distance_from_start=inch(94),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
]
# ** THERE IS NO CN-A-PV-CLAMP. ** W-A-N2 is BBD75 board-and-batten, with no seam to
# clamp, so a seam clamp there is uninstallable. The box screws to a PVC block that
# is screwed through a panel flat into the 22'-0" girt course, inside the field-grid count.
#
# NOT to be confused with the 72 S-5-PVKIT clamps in params/solar.py: those are on the
# mechanically seamed ROOF, which is untouched, and they stay exactly as they are.
PV_JBOX_CLAMP = []

# --- Conduit trunks (owner: make it easy to run new lines) ---------------------------
# EMT trunks from ED-B-PANEL / -PANEL-2, elevations project-frame absolute (they cross
# storeys). ** SINCE 2026-10-31 EACH LEAVES ITS PANEL'S TOP (78" AFF, -31 7/16") INSIDE
# THE PANEL'S PLAN FOOTPRINT ** and stays out of the 110.26(A) working spaces
# (plan/panel_working_space.py): over 78" in front of the panels, or along the wall strip. Each run travels its plan polyline flat at start_elevation and rises
# vertically at its last point to end_elevation; the takeoff bills the developed length.
# The hot tub feed's southward leg, shared by the run and all three of its sleeves: 9'-0", the
# centre of W-SG-W1's 12" pour (x 8'-6"..9'-6"), 5 3/8" of concrete either side.
_SPA_CHASE_X = ft(9)
# The shared PV chase station (x 1'-8", y 33'-8"): the riser's head, CD-A-PV-EAST's start and
# CD-B-PV-INV's start. They chain only on an exact match (conduit_pulls, 1/16" tolerance), and
# 20" holds 0.28" off the ERV supply elbow where 19.6" held 0.
_PV_CHASE_X = inch(20)
# The V2H spare's station through the three CD-GAR sleeves: 2 7/16" east of CD-B-GARAGE's x=16'.
_V2H_X = inch(194.4375)
# The three CD-GAR sleeves are re-struck on the pair's centroid, 1 7/16" east of x=16'-0".
_V2H_SLEEVE_X = inch(193.4375)

CONDUIT_TRUNKS = [
    # Up the mechanical chase beside the radon vent to the PV junction box, at
    # (1'-6", 34'-2 3/8") — inside the enclosure, not out on the open mudroom floor.
    # ** THE RISER STOPS AT THE ATTIC DECK, AND CD-A-PV-EAST FINISHES IT. ** At 6:12 off a
    # 20'-10 3/8" eave the roof plane at x=1'-6" is 21'-7 3/8", so a riser continuing to
    # 25'-6" there would run outside the building. The chase does NOT move — moving it would
    # drag the mechanical-room penetration through every storey below, which is the same
    # reason VR-M-STACK jogs in the attic instead of relocating (mep_venting.py). A
    # ConduitRun travels flat at `start_elevation` and rises only at its LAST point, so
    # "up, then over" is two runs, not one polyline.
    ConduitRun(uid="CDT001AAAA", tag="CD-B-ATTIC-RISER", cables=(RacewayCable(count=4, outside_diameter=inch(0.263), cable_type="PV", wet_location=True, role="PV wire, two strings + and -", source="Southwire 10 AWG CU PV XLP 2000V, stock 57996211 (UL 4703, UL 44; 90 C wet and dry): approx. OD 0.263 in; size is the engine proposal inside EG4 12kPV 10-6 AWG, pending electrician review"),
                       RacewayCable(size_awg="10", insulation="THHN/THWN-2", role="PV EGC (proposal pending electrician review)")),
               trade_size=inch(1.5),
               # Stations re-packed 2026-09-23 with the NW chase: the three chase conduits
               # stand in its south band between the ERV supply and exhaust risers, each on
               # its own -4'-0" basement lane.
               # PV dc runs to the inverter, never into ED-B-PANEL (2026-11-14, TODO Q6): the
               # riser starts where CD-B-PV-INV leaves the chase foot, 80" AFF, under
               # DU-B-ERV-R-SAUNA-SUP (86 1/2"); its old leg from the panel top is gone.
               path=(pt(_PV_CHASE_X, inch(404)), pt(_PV_CHASE_X, inch(404))),
               start_elevation=inch(-29.4375), end_elevation=ft(20, 6),
               elevations=(inch(-29.4375), ft(20, 6)),
               service=Service.POWER_DC,  # PV source circuits (decision #123)
               from_ref="CD-B-PV-INV", to_ref="ED-A-PV-JB"),
    # The over-and-up leg: east along the attic deck under the north rake, into the north
    # gable wall, and up it to ED-A-PV-JB at 21'-11 3/4". 6" above the deck for the flat part,
    # which is what CD-A-DATA-NE does on the same storey and for the same reason.
    #
    # It turns north at x=9'-0 1/2", 7" east of VR-M-STACK's rise, and west of
    # FS-ATTIC's deck void (x 10'-0"..18'-0"), and finishes inside the gable wall. y=35'-10" is 4" into W-A-N2/W-A-N2B's 5 1/2"
    # stud cavity (which runs y 35'-6"..35'-11 1/2"), so the run straps to gable studs for
    # its last 1'-6" and stands up between them, directly behind the box. There is no third
    # option: FS-ATTIC's void stops at y=35'-5 3/8" and W-A-N2B's gwb face starts at
    # y=35'-5 3/8" too, so between the hole and the wall there is nothing at all. It is
    # 1 1/2" EMT in a 5 1/2" stud — a 2" bore, 36% of the depth, inside R502.8's 40% for a
    # bored hole.
    #
    # The riser follows ED-A-PV-JB to x=10'-2" and 21'-11 3/4"; the box's own note
    # carries why that station.
    ConduitRun(uid="XJR4KE400J", tag="CD-A-PV-EAST", cables=(RacewayCable(count=4, outside_diameter=inch(0.263), cable_type="PV", wet_location=True, role="PV wire, two strings + and -", source="Southwire 10 AWG CU PV XLP 2000V, stock 57996211 (UL 4703, UL 44; 90 C wet and dry): approx. OD 0.263 in; size is the engine proposal inside EG4 12kPV 10-6 AWG, pending electrician review"),
                       RacewayCable(size_awg="10", insulation="THHN/THWN-2", role="PV EGC (proposal pending electrician review)")),
               trade_size=inch(1.5),
               # Up 3" off the riser head first: DU-ERV-RISER-EXH's top leg runs east at 20'-4",
               # and 20'-9" clears it under the roof, whose underside at x=1'-8" is 20'-10.8"
               # since the heel-anchored plane (decision #109; 21'-1" stood 3.3" through it).
               # Then 4" south onto the chase's south trimmer (y=33'-4"), where it can be
               # strapped: 20'-9" is under a foot over the deck, so a leg east across the chase
               # void would hang over nothing (`mep.run_over_void`).
               path=(pt(_PV_CHASE_X, inch(404)), pt(_PV_CHASE_X, inch(404)),
                     pt(_PV_CHASE_X, inch(400)),
                     pt(inch(108.5), inch(400)), pt(inch(108.5), ft(35, 10)),
                     pt(ft(10, 2), ft(35, 10)), pt(ft(10, 2), ft(35, 10))),
               start_elevation=ft(20, 6), end_elevation=inch(263.75),
               elevations=(ft(20, 6), ft(20, 9), ft(20, 9), ft(20, 9), ft(20, 9), ft(20, 9),
                           inch(263.75)),
               # Pull box at 3 (9'-0 1/2", 33'-4"), attic deck in RM-A-POCKET: the riser
               # chains in. Since 2026-11-12 the stack's rises stand at 8'-5" (vent) and
               # 9'-7 1/2" (radon), and this leg runs between them. The trimmer jog's extra
               # quarter bend takes a conduit body at 1, the riser head, to stay within 360°.
               pull_points=(1, 3),
               service=Service.POWER_DC,  # PV source circuits (decision #123)
               from_ref="CD-B-ATTIC-RISER", to_ref="ED-A-PV-JB"),
    # --- the backup microgrid's three raceways ----------------------------------------
    #
    # Re-laid 2026-10-30 onto the inverter where it actually hangs (W-B-N4, case x 39.9"..
    # 66.9", bottom 33" AFF; they used to stop at x=2' mid-room). Each rises into the case
    # bottom from its own height — PV 30", grid 26", load 22" AFF, so they cross 4" apart —
    # north of CZ-B-DRYFIRE's y=411.6" end, and the two panel runs turn south either side of
    # PR-B-KITCH-DRAIN's x=32.5" drop, short of the NW corner's VR-M-STACK and sump risers,
    # to reach W-B-W1 at y~400" under its boxes. One conduit body each splits the bends. PV comes from the attic riser's chase station (1'-8", 33'-8").
    ConduitRun(uid="CDT005AAAA", tag="CD-B-PV-INV", cables=(RacewayCable(count=4, outside_diameter=inch(0.263), cable_type="PV", wet_location=True, role="PV wire, two strings + and -", source="Southwire 10 AWG CU PV XLP 2000V, stock 57996211 (UL 4703, UL 44; 90 C wet and dry): approx. OD 0.263 in; size is the engine proposal inside EG4 12kPV 10-6 AWG, pending electrician review"),
                       RacewayCable(size_awg="10", insulation="THHN/THWN-2", role="PV EGC (proposal pending electrician review)")),
               trade_size=inch(1),
               # Drawn inverter -> chase (2026-11-14) so its end meets CD-B-ATTIC-RISER's start
               # and conduit_pulls chains the PV raceway as one: inverter, riser, attic leg.
               path=(pt(inch(45), inch(416)), pt(inch(45), inch(416)),
                     pt(_PV_CHASE_X, inch(416)), pt(_PV_CHASE_X, inch(404)),
                     pt(_PV_CHASE_X, inch(404))),
               start_elevation=inch(-76.4375), end_elevation=inch(-29.4375),
               elevations=(inch(-76.4375), inch(-79.4375), inch(-79.4375), inch(-79.4375),
                           inch(-29.4375)),
               service=Service.POWER_DC,  # PV source circuits (decision #123)
               from_ref="ED-A-PV-JB", to_ref="EQ-B-ESS-INV"),
    # Grid port to ED-B-PANEL's CKT-ESS-GRID breaker: the run that carries the backfeed.
    ConduitRun(uid="CDT006AAAA", tag="CD-B-INV-PANEL", trade_size=inch(1),
               # South along the wall strip at x=9 1/2" under the enclosures (dedicated space),
               # up into ED-B-PANEL's bottom at 38.63" AFF.
               path=(pt(inch(50), inch(418)), pt(inch(50), inch(418)),
                     pt(inch(30), inch(418)), pt(inch(30), inch(400)),
                     pt(inch(9.5), inch(400)), pt(inch(9.5), inch(348)),
                     pt(inch(9.5), inch(348))),
               start_elevation=inch(-76.4375), end_elevation=inch(-70.8075),
               elevations=(inch(-76.4375), inch(-83.4375), inch(-83.4375), inch(-83.4375),
                           inch(-83.4375), inch(-83.4375), inch(-70.8075)),
               pull_points=(3,),
               circuits=("CKT-ESS-GRID",),
               from_ref="EQ-B-ESS-INV", to_ref="ED-B-PANEL"),
    # Load output to ED-B-BACKUP-PANEL — the conductors that stay live when the grid does not.
    ConduitRun(uid="CDT007AAAA", tag="CD-B-INV-BACKUP", trade_size=inch(1),
               # West at y=33'-3" (north of CZ-B-WS-BACKUP-ENCL), then 4" under CD-B-INV-PANEL
               # on the x=9 1/2" strip, up into ED-B-BACKUP-PANEL's bottom at 58" AFF.
               path=(pt(inch(55), inch(420)), pt(inch(55), inch(420)),
                     pt(inch(35.5), inch(420)), pt(inch(35.5), inch(399)),
                     pt(inch(9.5), inch(399)), pt(inch(9.5), inch(324)),
                     pt(inch(9.5), inch(324))),
               start_elevation=inch(-76.4375), end_elevation=inch(-51.4375),
               elevations=(inch(-76.4375), inch(-87.4375), inch(-87.4375), inch(-87.4375),
                           inch(-87.4375), inch(-87.4375), inch(-51.4375)),
               pull_points=(4,),
               from_ref="EQ-B-ESS-INV", to_ref="ED-B-BACKUP-PANEL"),
    # ** ONE FEEDER, TWO RUNS SINCE 2026-09-09, AND THE SPLIT IS THE POINT. ** The whole
    # thing used to sit at -4'-0" — the burial depth it wants in the house/garage gap —
    # which inside the house is five feet off the slab: 6'-1" of it crossed RM-B-STAIR at
    # head height and `mep.run_in_finished_volume` called it at 36.1". A `ConduitRun` changes
    # elevation only at its LAST vertex, so a run that has to be high indoors and low
    # outdoors cannot be one run. CD-B-GARAGE is now the indoor leg, held at the basement
    # ceiling and turning DOWN at the wall it leaves through; CD-B-GAP-EV below is the
    # buried leg. Both name the same panel and the same end, because that is what they are —
    # the conduit schedule and the BOM read one feeder in two rows. Since 2026-11-14 that is
    # literally the garage feeder CKT-GAR-FEEDER to ED-G-PANEL, the EV circuit having moved
    # into the subpanel (plan/circuits_garage.py): the trench and sleeves are unchanged.
    #
    # THE INDOOR LEG is level at -17.6" from the feeder's panel to the wall it leaves through.
    # y=35'-1 5/8" is the clear gap between the two end studs of W-B-ESS-W (35'-0 3/4"..35'-2 1/2")
    # and is south of W-B-STR's; on 35'-3" it went through both walls' corner studs. The kitchen
    # drain runs at y=34'-7" west of x=11'-8" (since 2026-12-25) and hugs the wall east of
    # x=12'-5", where the conduit passes under it and turns into its sleeve.
    ConduitRun(uid="CDT002AAAA", tag="CD-B-GARAGE", trade_size=inch(1.25),
               # ** ITS OWN LANE AT x=4'-11 1/2" SINCE 2026-09-24. ** North on x=2'-0" it ran
               # through the chase foot — DU-ERV-EA's and DU-ERV-RISER-EXH's risers and the
               # sauna vent's last leg. Now north off ED-B-PANEL-2 on the wall strip, east at
               # 27'-10" (under the kitchen drain, which has fallen far enough there), north
               # under CD-B-KITCHEN and the sauna vent, north between the cold trunk's dip and the supply plenum, and
               # east along the north wall under the kitchen drain and the cold riser.
               # Since 2026-10-31 from ED-B-PANEL-2 (the feeder's panel): up its top at x=9",
               # north on the wall strip to y=27'-10", then east as before. x=4'-6 1/2" since
               # 2026-11-12 (was 4'-11 1/2"), west of the cold trunk: DU-M-ERV-SUP-FEED takes
               # the lane between the trunk and the kitchen drain (erv_static_budget.md §10.25).
               path=(pt(inch(9), inch(304)), pt(inch(9), inch(304)), pt(inch(9), inch(334)),
                     pt(inch(54.5), inch(334)), pt(inch(54.5), inch(421.625)),
                     pt(ft(16), inch(421.625)),
                     pt(ft(16), ft(35, 5)), pt(ft(16), ft(35, 5))),
               start_elevation=inch(-31.4375), end_elevation=inch(-53.25), elevations=(inch(-31.4375), inch(-17.6), inch(-17.6), inch(-17.6), inch(-17.6), inch(-17.6), inch(-17.6), inch(-53.25)),
               # Low-profile LB at 4 (16'-0", 35'-1 5/8"), RM-B-STAIR ceiling: ~7/16" under the drain.
               pull_points=(5,),
               circuits=("CKT-GAR-FEEDER",),
               from_ref="ED-B-PANEL-2", to_ref="ED-G-PANEL"),
    # The buried leg: out through SP-B-N2-CD-GAR2, north under the house/garage gap, and up
    # through the garage slab 1'-0" east of ED-G-PANEL. Same station the feeder always used.
    # ** -4'-5 1/4" AND SCHEDULE 80 PVC SINCE 2026-11-14 (TODO-nec Q9a/b). ** Table 300.7(A)
    # Column 3 wants 18" everywhere; SL-WK-C's west edge misses the 6" the slab row needs.
    # Cover is to the walk's top (-2'-9") and to the gravel drip strip between it and the
    # cladding, which meets the site plane (-2'-10") at the house: 18.4" there at -4'-5 1/4",
    # the shallowest depth CD-B-V2H-GAP's 2" also clears (18.1"; the owner's -4'-4" leaves
    # 17.2" and 16.9"). Buried EMT would need approved corrosion
    # protection (358.10(B)(1)); Sch 80 PVC needs none and is a (D)(4) method where it rises.
    # EMT-to-PVC adapter at the wall; duct seal at CD-B-GARAGE's LB (its pull point 5), the
    # first accessible fitting on the warm side of this start. Stub tops out at 16.9" abs, the
    # panel's bottom (48" AFF; was 5'-10", 34" over its top).
    ConduitRun(uid="5PEMG38MHJ", tag="CD-B-GAP-EV", trade_size=inch(1.25), material="pvc",
               pvc_schedule=80, sealed_ends=("start",),
               sealant="Polywater FST foam duct sealant (TDS: compatible with common cable jacket materials; complies with NEC raceway-seal articles; UL Classified R39313)",
               path=(pt(ft(16), ft(35, 5)), pt(ft(16), ft(44, 3.375)), pt(ft(16), ft(44, 3.375))),
               start_elevation=inch(-53.25), end_elevation=inch(16.9), elevations=(inch(-53.25), inch(-53.25), inch(16.9)),
               circuits=("CKT-GAR-FEEDER",),
               from_ref="ED-B-PANEL-2", to_ref="ED-G-PANEL"),
    # ** V2H SPARE, ROUTED (backup_power.md section 10). ** One empty 2" Sch 80 PVC, pull string
    # in, capped: the owner's "see how the tech develops". It leaves EQ-B-ESS-INV's case top
    # (-3'-5 7/16") and rises 1'-6" to the ceiling lane, then runs straight east on y=34'-9" at
    # -1'-11" (haus route --alternatives 3: A, 12.8 ft, 3 bends, no new finding; B and C add
    # 3 and 8 more bends). That lane is 4 5/8" south of CD-B-GARAGE's y=35'-1 5/8" and 5 3/8" below
    # it, so the two never meet. It turns north at x=16'-2 7/16", 2 7/16" east of CD-B-GARAGE's
    # drop, and CD-B-V2H-GAP below carries it down, through the three CD-GAR sleeves and up.
    ConduitRun(uid="37TTJ40QC7", tag="CD-B-V2H-SPARE", trade_size=inch(2), material="pvc",
               pvc_schedule=80, service=None,
               path=(pt(ft(5, 2), ft(34, 9)), pt(ft(5, 6.3125), ft(34, 9)),
                     pt(ft(5, 6.3125), ft(34, 9)), pt(_V2H_X, ft(34, 9)),
                     pt(_V2H_X, ft(35))),
               start_elevation=inch(-41.4375), end_elevation=inch(-23),
               elevations=(inch(-41.4375), inch(-41.4375), inch(-23), inch(-23), inch(-23)),
               from_ref="EQ-B-ESS-INV", to_ref="ED-G-EV-1450"),
    # The V2H buried leg, beside CD-B-GAP-EV: down at y=35'-0" to -4'-5 1/4" (a pull body at the foot
    # of the drop splits the 540 deg of bends the two runs carry), north through the sleeves
    # SP-B-N2-CD-GAR2 / SP-GF-CD-GAR at x=16'-2 7/16" (the EMT is 2 7/16" west of it), and up
    # through SP-G-CD-GAR to a capped stub 2'-0" over the slab beside ED-G-EV-1450, clear of
    # the box (48" AFF). A bidirectional charger would stand here and extend it.
    # Duct seal in that indoor pull body (300.9(A)(1)); the stub's cap plugs the cold end.
    ConduitRun(uid="EY0KXSAK8Q", tag="CD-B-V2H-GAP", trade_size=inch(2), material="pvc", service=None,
               pvc_schedule=80, sealed_ends=("start",),
               sealant="Polywater FST foam duct sealant (TDS: compatible with common cable jacket materials; complies with NEC raceway-seal articles; UL Classified R39313)",
               path=(pt(_V2H_X, ft(35)), pt(_V2H_X, ft(35)),
                     pt(_V2H_X, ft(44, 3.375)), pt(_V2H_X, ft(44, 3.375))),
               start_elevation=inch(-23), end_elevation=inch(-10),
               elevations=(inch(-23), inch(-53.25), inch(-53.25), inch(-10)),
               pull_points=(1,),
               from_ref="EQ-B-ESS-INV", to_ref="ED-G-EV-1450"),
    # Across the basement ceiling to the kitchen's east counter wall, where KGF3 (the device
    # this feeds) is.
    #
    # ** OVER THE THEATER CEILING, NOT UNDER IT (2026-11-02, decision #112). ** The hall leg
    # keeps its 2026-09-22 lane around ST-B2M (x=9'-6 5/8" strip, W-B-STR2, the old bath's footprint, up the
    # hall at x=16'-5 1/2"), but stops at y=23'-4", south of FO-M-STAIR (y>26'-0 3/8" is open
    # well). A conduit body there (accessible, covers down) takes the turn: a ramp rises into
    # FS-M-WEST's bay and crosses the x=18' plate OVER it, not through the framed W-B-CN (a
    # bearing 2x6 bores 2.20" at most, R602.6, and the old under-plate lane now lies in its
    # double top plate). East of the wall it rides FS-M-NE's truss bay y=23'-4" (between the
    # 284" and 263 1/2" lines, clear of both chords and FS-M-STAIR's joists) at -3 1/2", the top of the web window: over
    # PR-B-CW-TRUNK (x=29'-9.6") and PR-B-HW-KITCH, which it must cross to reach the kitchen.
    # It turns north at x=28'-10 1/2" (web pocket D10, clear of PR-B-CW-TRUNK in D11) through
    # each truss to y=29'-6", east in that bay, and rises through the deck 4 3/4" south of
    # KGF3 (y=29'-1 1/4"), in the open bay between the 29' and 30' trusses. Nothing hangs in
    # RM-B-PLAY-N's volume. 0.75" EMT, 314 degrees between pull points: ramp 46, north 90,
    # east 90, riser 90.
    ConduitRun(uid="CDT003AAAA", tag="CD-B-KITCHEN", trade_size=inch(0.75),
               # Up out of ED-B-PANEL's top at x=9 1/2" to the ceiling band, east to x=2'-9 5/8", 6"
               # north there (2026-11-27: clear of DU-ERV-OA's drop; four bends, 360 degrees to
               # the first body), then east.
               path=(pt(inch(9.5), ft(29)), pt(inch(9.5), ft(29)), pt(inch(33.6), ft(29)),
                     pt(inch(33.6), ft(29, 6)), pt(ft(9, 6.625), ft(29, 6)),
                     pt(ft(9, 6.625), ft(19, 11)), pt(ft(13, 3.5), ft(19, 11)),
                     pt(ft(13, 3.5), ft(18, 11.75)), pt(ft(16, 5.5), ft(18, 11.75)),
                     pt(ft(16, 5.5), inch(280)), pt(inch(209), inch(280)),
                     pt(inch(346.5), inch(280)), pt(inch(346.5), ft(29, 6)),
                     pt(ft(34, 11), ft(29, 6)), pt(ft(34, 11), ft(29, 6))),
               start_elevation=inch(-31.4375), end_elevation=ft(3, 6),
               elevations=(inch(-31.4375), ft(-1, -4.25), ft(-1, -4.25), ft(-1, -4.25),
                           ft(-1, -4.25), ft(-1, -4.25), ft(-1, -4.25), ft(-1, -4.25),
                           ft(-1, -4.25), ft(-1, -4.25), inch(-3.5), inch(-3.5), inch(-3.5),
                           inch(-3.5), ft(3, 6)),
               # NEC 358.26 conduit bodies, covers down: 5 = RM-B-WORKSHOP (9'-6 5/8", 19'-11");
               # 9 = the hall, at the foot of the ramp (16'-5 1/2", 23'-4").
               pull_points=(5, 9),
               circuits=("CKT-KITCH-SA2",),
               from_ref="ED-B-PANEL", to_ref="ED-M-LIVING-KGF3"),
    # The hot tub feed, indoor leg: EMT from ED-B-PANEL-2 (CKT-SPA's panel), up its top to 79 1/4"
    # AFF, 3/8" under DU-B-ERV-R-SAUNA-EXH and over the 78" working spaces, south on x=1'-5"
    # (west of DU-B-ERV-R-BENCH), rising to 81.9" by the south wall. East along it, exposed in
    # the workshop, and down at x=9'-0" to the LB that CD-B-SPA leaves from.
    ConduitRun(uid="PMHVNWSDSE", tag="CD-B-SPA-IN", trade_size=inch(1),
               path=(pt(inch(11), inch(296)), pt(inch(11), inch(296)), pt(inch(17), inch(296)),
                     pt(inch(17), inch(40)), pt(inch(17), ft(1)), pt(_SPA_CHASE_X, ft(1)),
                     pt(_SPA_CHASE_X, ft(1)), pt(_SPA_CHASE_X, inch(9))),
               start_elevation=inch(-31.4375), end_elevation=ft(-4),
               elevations=(inch(-31.4375), inch(-30.1875), inch(-30.1875), inch(-30.1875),
                           inch(-27.5), inch(-27.5), ft(-4), ft(-4)),
               # 4 = pull box at the south-west corner (1'-5", 1'-0"), outside the dry-fire
               # lane's x 40.5"..68" band. 6 = the LB at the wall.
               pull_points=(4, 6),
               circuits=("CKT-SPA",),
               from_ref="ED-B-PANEL-2", to_ref="ED-B-SPA-DISC"),
    # The cast leg: 1" Sch 40 PVC tied to the steel at mid-wall before the pour, through W-B-S1,
    # down the middle of W-SG-W1, and out of the court face into ED-B-SPA-DISC's back.
    # PVC, not EMT: cast EMT needs approved corrosion protection (358.10(B)(1)).
    # ** A MOVEMENT JOINT AT THE FOAM GAP. ** House and court are separate pours with 6 11/16"
    # of foam and joint between them (y 0 to -6 11/16"). Set a PVC expansion-deflection fitting
    # there, free of both pours, so settlement cannot shear the pipe (300.6(H)).
    # The elbow at y=-7'-10" is a 5 3/4" radius sweep, so its end stands at the court face.
    ConduitRun(uid="CDT004AAAA", tag="CD-B-SPA", trade_size=inch(1), material="pvc",
               pvc_schedule=40,
               path=(pt(_SPA_CHASE_X, inch(9)), pt(_SPA_CHASE_X, ft(-7.833)),
                     pt(ft(9, 6), ft(-7.833))),
               start_elevation=ft(-4), end_elevation=ft(-4),
               elevations=(ft(-4), ft(-4), ft(-4)),
               # Duct seal in the indoor LB, the warm side of the wall (300.9(A)(1)).
               sealed_ends=("start",),
               sealant="Polywater FST foam duct sealant (TDS: compatible with common cable jacket materials; complies with NEC raceway-seal articles; UL Classified R39313)",
               circuits=("CKT-SPA",),
               from_ref="ED-B-PANEL-2", to_ref="ED-B-SPA-DISC"),
]

# --- Structured cabling: the head end, three access points, and the spine trunk ---------
# Rides the existing full-height radon/plumbing chase at (1', 35'-1.3") in its own raceways
# (NEC 800.133/725 forbids comms sharing a raceway with power). Four risers 6" apart
# (>=5" so mep.sleeve_coverage's matcher doesn't confuse their sleeves):
# x=1'-0" radon/vent, x=1'-6" CD-B-ATTIC-RISER (PV DC), x=2'-0" CD-B-DATA-CHASE, x=2'-6"
# CD-B-SPARE-CHASE (capped, pull string). The three conduits stand on y=34'-2 3/8", not the
# vent bundle's 34'-6" (2026-09-23): that line put them in FS-S-WEST's y=34'-8" truss and
# in FO-M-ERV-OA's north trimmer pack (face 34'-3 5/8"). 34'-2 3/8" is mid-bay upstairs,
# 1/8" clear of the pack and 1/4" clear of DU-ERV-RISER-EXH and DU-M-ERV-EXH-FEED.
# Star topology, not daisy chain: every run is a home run from ED-B-NET-PATCH, which is
# what `electrical.data_reachability`'s from_ref/to_ref graph walk needs to mean anything.
DATA_HEAD_END = [
    # Router, PoE switch and patch field in the workshop, 2' north of
    # ED-B-PANEL (29') and clear of the ERV duct crossing at 31'-4". It is the only
    # low-voltage device on a branch circuit: CKT-HA, with the HA server it sits beside.
    ElectricalDevice(uid="CND001AAAA", tag="ED-B-NET-PATCH", kind=DeviceKind.DATA_OUTLET,
                     type_ref="ED-T-NET-ENCLOSURE",
                     circuit="CKT-HA", room="RM-B-WORKSHOP",
                     mount=Mount(kind=MountKind.WALL, elevation=ft(5)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W1", face="left", distance_from_start=inch(60),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
]

DATA_TRUNKS = [
    # The spine riser: workshop to the attic floor, 6" east of the
    # radon/vent bundle. Every upstairs pull goes through this one pipe.
    ConduitRun(uid="CDT008AAAA", tag="CD-B-DATA-CHASE", cables=(RacewayCable(count=3, outside_diameter=inch(0.287), cable_type="CMR", role="indoor Cat 6A: kitchen AP, doorbell, studio AP", source="trueCABLE Cat6A Riser U/UTP 23AWG CMR spec sheet rev 3: OD 7.30 mm"),
                       RacewayCable(count=4, outside_diameter=inch(0.26), cable_type="CMP", wet_location=True, role="outdoor Cat 6A: porch AP, backyard camera, canopy camera, spare to the porch door", source="Prysmian GenSPEED 10 UTP Indoor/Outdoor Plenum Cat 6A 7141007, REV 09/25: OD 0.260 in, CMP, Wet Location rated per UL 83, SUN RES")),
               trade_size=inch(1.25),
               service=Service.DATA,
               # Out of the patch's north side at 85" AFF, north on the wall strip over
               # ED-B-BACKUP-ENCL (clear of its working space) and under DU-ERV-RISER-SUP.
               path=(pt(inch(10), inch(379.5)), pt(inch(10), inch(406.2)),
                     pt(inch(22), inch(406.2)), pt(inch(22), inch(406.2))),
               start_elevation=inch(-24.4375), end_elevation=ft(20, 6),
               elevations=(inch(-24.4375), inch(-24.4375), inch(-24.4375), ft(20, 6)),
               from_ref="ED-B-NET-PATCH"),
    # The capped spare, another 6" east. No service and no conductors — a pull string and
    # 2" of room, which is the whole of what the owner's "conduit, make it easy to run new
    # lines" asks for. It is where the PoE cameras go.
    ConduitRun(uid="CDT009AAAA", tag="CD-B-SPARE-CHASE", trade_size=inch(2),
               service=None,
               # Down out of the patch bottom to 50" AFF, north on the wall strip under
               # ED-B-BACKUP-ENCL, east at y=33'-5 1/2" (north of its working space); it must
               # stay under DU-ERV-RISER-EXH's 78.9" north leg. Pull body at 3 (2'-6").
               path=(pt(inch(11), inch(377.5)), pt(inch(11), inch(377.5)),
                     pt(inch(11), inch(401.5)), pt(ft(2, 6), inch(401.5)),
                     pt(ft(2, 6), inch(409.4)),
                     pt(inch(19.9), inch(409.4)), pt(inch(19.9), inch(409.4))),
               start_elevation=inch(-49.4375), end_elevation=ft(20, 6),
               elevations=(inch(-49.4375), inch(-59.4375), inch(-59.4375), inch(-59.4375),
                           inch(-59.4375), inch(-59.4375), ft(20, 6)),
               pull_points=(3,),
               from_ref="ED-B-NET-PATCH"),
]

MAIN_DATA_TRUNKS = [
    # ** NEITHER RUN CROSSES THE STAIRWELL. ** Routed straight east at +9'-2" from the
    # chase at y=34'-6", they would be inside FS-S-WEST — the SECOND storey's floor, whose
    # joists run 9'-0 1/8" to 10'-0" — and FS-S-WEST's deck void is x 10'-3 1/8"..17'-8 5/8",
    # y 26'-0 3/8"..35'-5 3/8". KITCH would span **7.27 ft** of that opening and PORCH
    # **15.52 ft**, because PORCH's south leg would run down x=17'-6", which is 2 5/8"
    # INSIDE the second floor's trimmer even though it is exactly ON the main floor's —
    # eight more feet of raceway over a two-storey stairwell with nothing to strap it to.
    # Both figures are measured by `mep.run_over_void` (checks/mep/routing.py); reading
    # them by eye against FS-M-STAIR's slightly narrower opening under-counts both. A
    # ConduitRun carries no floor_ref, so nothing else grades it, and `duct_joist_bay`
    # only fires on JOIST_BAY routing.
    #
    # KITCH goes SOUTH of the well instead (2026-09-23). The north bay it used at y=35'-6"
    # is not a bay: FO-S-STAIR's truss trimmer fills y 35'-6"..35'-9 1/2" and the
    # floor ends at 36'-0" (`mep.run_through_floor_member`). So it drops down x=2'-2" (2" off
    # CD-M-DATA-PORCH's x=2'-0" lane at the same z), crosses east through the open webs in
    # the bay at y=22'-0", between trusses 018 and 019, then north to the AP. ~+11.6 LF.
    # y=24'-8" was tried and runs through BM-M-HALL's flush LVL. (19', 29') is unchanged:
    # east of the FO-M-STAIR well, one radio for the kitchen, the stair and RM-M-STUDY-CLOSET.
    # 1" EMT from the data riser to the pull box, where `CD-M-DATA-DOORBELL` leaves: three
    # Cat 6A (AP, doorbell, canopy camera) are 25% full at 0.30" OD, 33% at 0.35" (Table 4:
    # 0.864 in^2, 40%). Two go on in the 3/4" `CD-M-DATA-KITCH`.
    ConduitRun(uid="0KME23GB35", tag="CD-M-DATA-KITCH-TRUNK", cables=(RacewayCable(count=2, outside_diameter=inch(0.287), cable_type="CMR", role="indoor Cat 6A: kitchen AP, doorbell", source="trueCABLE Cat6A Riser U/UTP 23AWG CMR spec sheet rev 3: OD 7.30 mm"),
                       RacewayCable(count=1, outside_diameter=inch(0.26), cable_type="CMP", wet_location=True, role="outdoor Cat 6A: canopy camera", source="Prysmian GenSPEED 10 UTP Indoor/Outdoor Plenum Cat 6A 7141007, REV 09/25: OD 0.260 in, CMP, Wet Location rated per UL 83, SUN RES")),
               trade_size=inch(1),
               service=Service.DATA,
               path=(pt(inch(22), inch(406.2)), pt(inch(22), inch(410.6)),
                     pt(inch(32), inch(410.6)), pt(inch(32), inch(411.5)),
                     pt(ft(6), inch(411.5)), pt(ft(6), inch(411.5))),
               start_elevation=inch(106.5), end_elevation=inch(110.5),
               elevations=(inch(106.5), inch(106.5), inch(106.5), inch(106.5), inch(106.5),
                           inch(110.5)),
               # Pull box at 4 (6'-0", 34'-3 1/2", in RM-M-MECH's open ceiling): 270 deg. The
               # run ends where the doorbell and the 3/4" continuation start, 4" above it.
               pull_points=(4,),
               from_ref="ED-B-NET-PATCH"),
    ConduitRun(uid="CDT010AAAA", tag="CD-M-DATA-KITCH", cables=(RacewayCable(count=1, outside_diameter=inch(0.287), cable_type="CMR", role="indoor Cat 6A: kitchen AP", source="trueCABLE Cat6A Riser U/UTP 23AWG CMR spec sheet rev 3: OD 7.30 mm"),
                       RacewayCable(count=1, outside_diameter=inch(0.26), cable_type="CMP", wet_location=True, role="outdoor Cat 6A: canopy camera", source="Prysmian GenSPEED 10 UTP Indoor/Outdoor Plenum Cat 6A 7141007, REV 09/25: OD 0.260 in, CMP, Wet Location rated per UL 83, SUN RES")),
               trade_size=inch(0.75),
               service=Service.DATA,
               # ** IT CROSSES DU-M-ERV-EXH-TRUNK'S LINE UNDER THE BAND SINCE 2026-09-24. ** The
               # 8" trunk fills FS-S-WEST's web window from y=7'-4" to 35'-0", with the chase
               # west of it and this AP east, so no raceway crosses it inside the field. The 1"
               # TRUNK leaves the data riser at +8'-10 1/2" in RM-M-MECH's ceiling (exposed by
               # design), north between the extract riser and DU-ERV-EA, east over the supply
               # plenum to its pull box; from there this run goes up inside
               # W-M-MECH-E, south in the 5'-5 1/2"..6'-6 1/2" opening at x=6'-6" on the lower tier (under the
               # BATH1 lav drain and the WC vent), on down that lane to y=22'-2", east in the
               # 21'-5 3/4".. 22'-6 1/4" bay on the lower tier, under the suite's pipes, north of
               # DU-M-ERV-R-KITCH, south of P-S-SN3-SQUASH and BM-M-HALL's end at x=18', and north at
               # x=19'-0" in FS-S-EAST's I-joist webs. 2026-11-08: off the y=256" truss's
               # pocket D14, which PR-B-CW-SUITE needs; it now crosses no truss under W-S-SN3.
               path=(pt(ft(6), inch(411.5)), pt(inch(78), inch(411.5)), pt(inch(78), inch(266)),
                     pt(ft(19), inch(266)), pt(ft(19), ft(29)), pt(ft(19), ft(29))),
               start_elevation=inch(110.5), end_elevation=ft(9, 2.25),
               elevations=(inch(110.5), inch(110.5), inch(110.5), inch(110.5), inch(110.5),
                           ft(9, 2.25)),
               from_ref="ED-B-NET-PATCH", to_ref="ED-M-KITCH-AP"),
    # PORCH goes SOUTH first and turns east at y=1'-0", well below the void, then out under
    # the balcony deck to the porch soffit, exiting at x=17'-6" through the framed south wall
    # (no deck penetration, no sleeve; see "No porch deck penetration" below). **This costs
    # nothing extra**: 33'-6" + 15'-6" + 5'-10" south-then-east-then-south is the same
    # 54'-10" of plan run as the void-crossing alternative's 15'-6" + 39'-4", so 55.33 LF
    # developed either way, at identical cost. The long x=2'-0" leg rides FS-S-WEST, which
    # is open-web:
    #
    # ** THE +9'-2" CLAIM WAS MEASURED AT THE NOMINAL SIZE AND IT WAS 0.086" WRONG. ** The
    # comment here used to read "3/4" EMT passes between the 8 7/8" chords without a hole in
    # anything". 3/4" EMT is a nominal BORE: the real outside is **0.922"**
    # (NEC ch. 9 Table 4, `resolve/pipe_sections.py`), so at +9'-2" = 110.000" the invert sat
    # at 109.539 against the web's 109.625 floor — 0.086" INTO the bottom chord, on every
    # truss line it crossed. +9'-2 1/4" clears by 0.164" and leaves 7.79" under the top
    # chord. It is the cheapest edit in the house, and nothing graded it until
    # `mep.run_member_crossing`.
    #
    # ** AND THE DROP HAD TO WAIT FOR THE RIM. ** A ConduitRun rises at its LAST vertex only
    # (`takeoff/runs.conduit_vertex_z`), so the old three-point path started falling to
    # +8'-8" at y=1'-0" and was 1.115" into the rim by the time it reached y=0 — six times
    # the trunk's own error, and invisible for the same reason. The fourth point at y=-2"
    # holds the elevation through the rim and turns down OUTSIDE the deck, which is also how
    # it gets built.
    ConduitRun(uid="CDT011AAAA", tag="CD-M-DATA-PORCH", cables=(RacewayCable(count=3, outside_diameter=inch(0.26), cable_type="CMP", wet_location=True, role="outdoor Cat 6A: porch AP, backyard camera, spare to the porch door", source="Prysmian GenSPEED 10 UTP Indoor/Outdoor Plenum Cat 6A 7141007, REV 09/25: OD 0.260 in, CMP, Wet Location rated per UL 83, SUN RES"),),
               trade_size=inch(0.75),
               service=Service.DATA,
               # Out of the chase along its south trimmer and south in the 1'-4 1/2" truss
               # opening on the upper tier, over PR-M-S-BATH1-TUB-DRAIN and DU-M-ERV-R-BATH1, to
               # the 1'-0" bay south of DU-M-ERV-EXH-TRUNK's end (2026-09-24).
               # 2026-11-06 (TrimJoist pockets): south on x=2'-7 1/2" through the clipped trusses and
               # x=2'-5 1/2" below them (pocket D2, T; REG-S-EXH4's boot, gone 2026-11-20, stood at 30"), across the
               # y=0 truss on one diagonal leg, through pocket D14 at ~16'-1" (x=17'-6" is the
               # TrimEnd), so the tail turns less than the old square one did.
               # 2026-11-08: out of the chase through the trimmers' D0 at x=1'-3 1/2", east high in the
               # 384"..394 3/4" bay over LIVING and the ERV neck, then south on x=5'-7" in the R1 and
               # D4 pockets, 7" up, over the ERV takeoffs (D1-D3 are the trunk's and LIVING's).
               # 2026-11-18: the y=0 line is an LSL rim; the leg bores it centred (TJ-8000 p.4) at
               # x~15'-2", under WIN-S-PLANT4's RO, clear of its jamb pack (x 15'-11"..16'-2").
               path=(pt(inch(22), inch(406.2)), pt(inch(22), inch(401)), pt(inch(15.5), inch(401)),
                     pt(inch(15.5), inch(389.5)), pt(inch(21), inch(389.5)), pt(inch(64), inch(389.5)),
                     pt(inch(67), inch(389.5)), pt(inch(67), ft(1)), pt(inch(100), ft(1)),
                     pt(inch(139), ft(1)), pt(ft(17, 6), inch(-6)),
                     pt(ft(17, 6), inch(-6)), pt(ft(17, 6), ft(-4.833)),
                     pt(ft(17, 6), ft(-4.833))),
               start_elevation=inch(118), end_elevation=ft(8, 8),
               # The tier drop is spread along the y=1'-0" bay leg rather than taken plumb.
               elevations=(inch(118), inch(118), inch(114.125), inch(114.125), inch(119.125), inch(119.125),
                           inch(115.125), inch(115.125), inch(118),
                           inch(114.0625), inch(114.0625), ft(8, 10.25),
                           ft(8, 10.25), ft(8, 8)),
               # Pull box at 5 (2'-5 1/2", 1'-0"), the foot of the drop to the south bay, behind
               # a ceiling access cover (360 deg before it since the J12 jogs, 2026-11-06). Re-index
               # it if the head is re-laid again.
               pull_points=(5, 8),
               from_ref="ED-B-NET-PATCH", to_ref="ED-M-PORCH-AP"),
    # The spare Cat 6A for a doorbell on the street side, wherever the lot puts the street: it
    # rides CD-M-DATA-PORCH to its pull box at 8 (8'-4", 1'-0"), then east in the same truss
    # bay and down W-M-S1's last bay to ED-M-PORCH-DATA beside D-M-PORCH.
    ConduitRun(uid="8VR7PGZWGT", tag="CD-M-DATA-PORCH-SPARE", cables=(RacewayCable(count=1, outside_diameter=inch(0.26), cable_type="CMP", wet_location=True, role="outdoor Cat 6A: spare to the porch door", source="Prysmian GenSPEED 10 UTP Indoor/Outdoor Plenum Cat 6A 7141007, REV 09/25: OD 0.260 in, CMP, Wet Location rated per UL 83, SUN RES"),),
               trade_size=inch(0.75), service=Service.DATA,
               path=(pt(inch(100), ft(1)), pt(inch(100), inch(10)), pt(inch(212), inch(10)),
                     pt(inch(212), inch(3.25)), pt(inch(212), inch(3.25))),
               start_elevation=inch(118), end_elevation=inch(49),
               elevations=(inch(118), inch(118), inch(118), inch(118), inch(49)),
               from_ref="ED-B-NET-PATCH", to_ref="ED-M-PORCH-DATA"),
]

ATTIC_DATA_TRUNKS = [
    # Out of the chase at (2'-0", 34'-6") on the attic deck at +20'-6", straight down the
    # RM-A-POCKET side of the wall line at x=2'-0" to y=22'-6", then into W-A-STU-N's sole
    # plate and up its 3 1/2" cavity to the AP at +23'-0".
    #
    # The x=2'-0" lane is clear of both FS-ATTIC deck voids (x 22'-5 3/8"..35'-5 3/8" / y 5'-4"
    # ..8'-9 5/8", and x 10'-0"..18'-0" / y 22'-6 3/8"..35'-5 3/8"), and it parallels
    # DU-A-ERV-R-ATTIC and -STUBATH, which take x=1'-0" at +20'-4" — 1'-0" of plan separation
    # and 2" of elevation. A 3/4" EMT in a 2x4 stud is a 1" bore, 29% of depth, inside R602.6
    # either way, and the cavity is mineral wool with no other service in it.
    # The deck leg runs at 22'-6 7/8", clear of the wall's pocket-side face (on 22'-6" it
    # stood 0.21" in the stud plane), and steps 2 7/8" south into the cavity to rise.
    ConduitRun(uid="CDT012AAAA", tag="CD-A-DATA-NE", cables=(RacewayCable(count=1, outside_diameter=inch(0.287), cable_type="CMR", role="indoor Cat 6A: studio AP", source="trueCABLE Cat6A Riser U/UTP 23AWG CMR spec sheet rev 3: OD 7.30 mm"),),
               trade_size=inch(0.75),
               service=Service.DATA,
               # Up 1" off the chase riser's head first: at +20'-6" the deck leg sat in the
               # crowns of the three radials it crosses (2026-09-24).
               path=(pt(inch(22), inch(406.2)), pt(inch(22), inch(406.2)), pt(inch(22), ft(22, 6.875)), pt(ft(6, 6), ft(22, 6.875)), pt(ft(6, 6), ft(22, 4)), pt(ft(6, 6), ft(22, 4))),
               start_elevation=ft(20, 6), end_elevation=ft(23), elevations=(ft(20, 6), ft(20, 7), ft(20, 7), ft(20, 7), ft(20, 7), ft(23)),
               # Pull box at 3 (6'-6", 22'-6 7/8"), RM-A-POCKET deck at W-A-STU-N, before the
               # wall. Not 2: DU-A-ERV-R-STUBATH's lane. DATA-CHASE chains in.
               pull_points=(3,),
               from_ref="ED-B-NET-PATCH", to_ref="ED-A-STUDIO-AP"),
]

MAIN_DATA_DEVICES = [
    ElectricalDevice(uid="CND002AAAA", tag="ED-M-KITCH-AP", kind=DeviceKind.DATA_OUTLET,
                     position=pt(ft(19), ft(29)), type_ref="ED-T-AP-CEILING",
                     room="RM-M-LIVING",
                     mount=KITCHEN_ACCESS_POINT_MOUNT),
    # No `room=`, deliberately — the same reason ED-M-PORCH-FAN carries none, so the wet/
    # exterior classifiers place it geometrically instead of believing a label. 1' west of
    # the fan, in the same soffit bay and through the same deck penetration.
    ElectricalDevice(uid="CND003AAAA", tag="ED-M-PORCH-AP", kind=DeviceKind.DATA_OUTLET,
                     position=pt(ft(17), ft(-4.833)), type_ref="ED-T-AP-OUTDOOR",
                     # Mount elevation is the body base; its back meets the 8'-6" soffit.
                     mount=PORCH_ACCESS_POINT_MOUNT),
    # Latch side of D-M-PORCH at doorbell height, between the batten at x 17'-6" and the door
    # trim. A blank cover until the lot decides which door faces the street.
    ElectricalDevice(uid="HMMYGRSS1H", tag="ED-M-PORCH-DATA", kind=DeviceKind.DATA_OUTLET,
                     type_ref="ED-T-DATA-BOX-WP",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(47)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-S1", face="right", distance_from_start=inch(214.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

# --- The three hardwired drops (owner) ----------------------------------------------------
#
# The owner's brief: "run through joists and down; all come together at a switch and router
# in the mechanical room, powered by backup power." That IS the topology already here —
# ED-B-NET-PATCH stands in RM-B-WORKSHOP on CKT-HA, which is homed to ED-B-BACKUP-PANEL at
# BackupTier.ALWAYS_ON — so nothing new is needed at the head end. These are three more home
# runs off it.
#
# ** WHY NOT THE SPA CONDUIT. ** The brief said the workshop drop could "likely share the spa
# conduit", and the route is right — CD-B-SPA-IN runs 1" EMT south down x=1'-5", a
# foot clear of the workshop's west wall. The PIPE is not shareable: NEC 800.133(A)(1)(c) and
# 725.136 forbid communications and Class 2 circuits sharing a raceway with power conductors,
# and the model already encodes it — ``ConduitRun.service`` is one value, never a set. So
# CD-B-DATA-SHOP runs beside the west wall, in its own pipe. The E-603 sheet's own note
# draws the same line: shared *penetrations* are permitted, shared raceways are not.
#
# No ``circuit=`` on any of the three: a passive jack names no circuit, which is the
# documented pattern (takeoff/data.py) and what keeps the PoE budget honest.
BASEMENT_DATA_DEVICES = [
    # At the workbenches on the west wall, between ED-B-WORKSHOP-RC1 (y=6') and RC2 (y=11'),
    # at the same 42" the receptacles use — 8" above a 34" bench top.
    ElectricalDevice(uid="C75K1P71SX", tag="ED-B-WORKSHOP-DATA1", kind=DeviceKind.DATA_OUTLET,
                     type_ref="ED-T-DATA-JACK",
                     room="RM-B-WORKSHOP", mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W2", face="left", distance_from_start=inch(114),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Behind the television on the media room's north wall, 1'-9 3/4" east of ED-B-PLAY-N-RC1 so
    # the two plates do not share a box location. Both sit inside the panel's 85.3" width
    # (x 23'-2" to 30'-3"), so neither is visible with the TV hung.
    ElectricalDevice(uid="N99QMTQDK6", tag="ED-B-PLAY-N-DATA1", kind=DeviceKind.DATA_OUTLET,
                     type_ref="ED-T-DATA-JACK",
                     room="RM-B-PLAY-N", mount=Mount(kind=MountKind.WALL, elevation=inch(30)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-N1", face="left", distance_from_start=inch(99),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

MAIN_DATA_DEVICES_STUDY = [
    # RM-M-STUDY-CLOSET's east wall is nearly all door, so the south wall is where anything goes —
    # beside ED-M-STUDY-RC1, the pairing a desk actually wants. 1'-1 3/4" west of it, at 32" AFF
    # — 2 1/2" over FURN-M-STUDY-DESK's top (16" deep, top at 29 1/2"), in the last course of
    # WP-M-STUDY-WAINSCOT, at hand height beside the laptop. A plate cut into a wainscot is
    # ordinary joinery.
    ElectricalDevice(uid="V51Z24K1AA", tag="ED-M-STUDY-DATA1", kind=DeviceKind.DATA_OUTLET,
                     type_ref="ED-T-DATA-JACK",
                     room="RM-M-STUDY-CLOSET",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(32)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-CLN2", face="left", distance_from_start=inch(29.25),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

BASEMENT_DATA_TRUNKS = [
    # Workshop: south beside the west wall at x=10", clear of the spa feed and the two
    # north risers at x=1'-7 3/5" and x=2'-6". The last inch turns into the jack before
    # dropping to 42" over the slab. Stays inside the basement box — no sleeve.
    ConduitRun(uid="F2D3CT89ZV", tag="CD-B-DATA-SHOP", cables=(RacewayCable(count=1, outside_diameter=inch(0.287), cable_type="CMR", role="indoor Cat 6A: workshop jack", source="trueCABLE Cat6A Riser U/UTP 23AWG CMR spec sheet rev 3: OD 7.30 mm"),),
               trade_size=inch(0.75), service=Service.DATA,
               # Since 2026-10-31 under the panels: out of the patch bottom down to 32" AFF on
               # x=11" (it ran through their bodies at 61"), back up to 61" at y=23'-8".
               path=(pt(inch(11), ft(31)), pt(inch(11), ft(31)), pt(inch(11), inch(284)),
                     pt(inch(11), inch(284)), pt(inch(11), ft(8, 6)),
                     pt(inch(9), ft(8, 6)), pt(inch(9), ft(8, 6))),
               start_elevation=inch(-49.4375), end_elevation=ft(-5, -10),
               elevations=(inch(-49.4375), inch(-77.4375), inch(-77.4375), ft(-4), ft(-4),
                           ft(-4), ft(-5, -10)),
               pull_points=(3,),
               from_ref="ED-B-NET-PATCH", to_ref="ED-B-WORKSHOP-DATA1"),
    # Media room jack behind the television. Hall leg as before (around ST-B2M, held at y=30'
    # west so its holes stay a clear foot from CD-B-KITCHEN's), then ** OVER the theater
    # ceiling, not under it (2026-11-02, decision #112). ** A body in the hall at y=24'-8 1/2"
    # (south of FO-M-STAIR, clear of FS-M-STAIR's y=24'-5 3/8" joist flange) takes a ramp into
    # its bay, over the x=18' plate and into FS-M-NE's bay y=24'-8 1/2" at -8 3/4". It runs
    # east to x=27'-9" (inside the 13" web opening centred on 28'-0"), north through every
    # truss to y=35'-3" under PR-B-KITCH-DRAIN's y=31'-6" leg, and drops against the wall
    # (1" off the face, as RC1's drop did) through the ceiling's 1/4" caulked gap to the jack.
    # Data and power never share a raceway, so this is its own lane.
    ConduitRun(uid="D606MFGTEG", tag="CD-B-DATA-MEDIA", cables=(RacewayCable(count=1, outside_diameter=inch(0.287), cable_type="CMR", role="indoor Cat 6A: media jack", source="trueCABLE Cat6A Riser U/UTP 23AWG CMR spec sheet rev 3: OD 7.30 mm"),),
               trade_size=inch(0.75), service=Service.DATA,
               path=(pt(inch(10), ft(31)), pt(ft(2), ft(30)), pt(ft(9, 7.75), ft(30)),
                     pt(ft(9, 7.75), ft(20, 0.5)), pt(ft(13, 4.75), ft(20, 0.5)),
                     # y=19'-2 5/8" is one side of W-B-BA-E's stud at 19'-1 3/8", not through it.
                     pt(ft(13, 4.75), inch(230.65)), pt(ft(16, 4.25), inch(230.65)),
                     pt(ft(16, 4.25), inch(296.5)), pt(inch(208.5), inch(296.5)),
                     pt(inch(333), inch(296.5)), pt(inch(333), ft(35, 3)),
                     pt(inch(333), ft(35, 3))),
               start_elevation=ft(-1, -4.25), end_elevation=ft(-6, -10),
               elevations=(ft(-1, -4.25), ft(-1, -4.25), ft(-1, -4.25), ft(-1, -4.25),
                           ft(-1, -4.25), ft(-1, -4.25), ft(-1, -4.25), ft(-1, -4.25),
                           inch(-8.75), inch(-8.75), inch(-8.75), ft(-6, -10)),
               # Bodies at 2 = RM-B-WORKSHOP (9'-7 3/4", 30'-0") and 7 = RM-B-STAIR hall
               # (16'-4 1/4", 24'-8 1/2"), at the foot of the ramp; 206 degrees after it.
               pull_points=(2, 7),
               from_ref="ED-B-NET-PATCH", to_ref="ED-B-PLAY-N-DATA1"),
    # Study: south and east strapped to the basement ceiling at -1'-0 1/2", then up the
    # study's south wall to the jack.
    #
    # ** -1'-0 1/2" IS SWEPT, NOT PICKED. ** The basement ceiling is the busiest plane in the
    # house and the obvious answers are all occupied: CD-B-DATA-MEDIA's -1'-6" line puts this
    # run 3/8" INTO PR-B-SAUNA-VENT where that vent crosses (9'-0", 19'-0"), and -1'-4" put
    # it 7/8" into the old furnace-room PR-B-HW-TRUNK (gone 2026-11-09). Sweeping the whole -3'-4"..-0'-11" band against every other
    # run in the model, interpolating each neighbour's elevation at the actual crossing, the
    # only clear lane is the one tight to the joists.
    #
    # -1'-0 1/2" puts the raceway's top at -1'-0 1/8", a quarter inch under FS-M-WEST's joist
    # bottoms at -0'-11 7/8" — strapped to the underside, which is what the trade does — with
    # 1 1/4" to PR-B-CW-TRUNK, the nearest service.
    #
    # Nothing in the engine grades run against run: `mep.run_proximity` does not exist,
    # because it would surface a long tail across 111 runs. So this clearance was measured
    # by hand and is written down here, because the next person to move this line will not
    # be told by anything.
    #
    # ** THE y=19'-0" LEG IS 18'-8 1/2" (2026-10-08). ** It sat 1 3/8" off PR-B-LSINK-DRAIN's
    # 2" line at y=18'-10 5/8" (x 6'..12'), too close in plan. y=19'-3" hit PR-B-WASH-DRAIN
    # and y=21'-0" hit PR-B-HW-WASH and PR-B-WC2-DRAIN, so the 3 1/2" step SOUTH is the one that
    # clears. Same elevation; it clears the drain by 2 1/8" in plan.
    # West leg shifts 4 in. west to clear the relocated WC drop without adding bends.
    ConduitRun(uid="Z9TXYSYKWG", tag="CD-B-DATA-STUDY", cables=(RacewayCable(count=1, outside_diameter=inch(0.287), cable_type="CMR", role="indoor Cat 6A: study jack", source="trueCABLE Cat6A Riser U/UTP 23AWG CMR spec sheet rev 3: OD 7.30 mm"),),
               trade_size=inch(0.75), service=Service.DATA,
               # Strapped under the workshop's board (never in it); offsets under
               # CD-B-PLAY-SPARE where it crosses at y=29'-1 3/8".
               path=(pt(inch(10), ft(31)), pt(inch(20), ft(31)),
                     pt(inch(20), inch(353)), pt(inch(20), inch(351.5)),
                     pt(inch(20), inch(347.25)), pt(inch(20), inch(345.75)),
                     pt(inch(20), ft(18, 8.5)), pt(ft(16), ft(18, 8.5)),
                     pt(ft(16), ft(18, 5)), pt(ft(16), ft(18, 5))),
               start_elevation=inch(-13), end_elevation=ft(2, 8),
               elevations=(inch(-13), inch(-13), inch(-13), inch(-14.5), inch(-14.5),
                           inch(-13), inch(-13), inch(-13), inch(-13), ft(2, 8)),
               # Body at 6, RM-B-WORKSHOP's corner (1'-8", 18'-8 1/2"): the dodge left 540°.
               pull_points=(6,),
               from_ref="ED-B-NET-PATCH", to_ref="ED-M-STUDY-DATA1"),
]

DATA_SLEEVES = [
    # CD-B-DATA-MEDIA's concrete crossing. `mep.sleeve_coverage` is a CODE-tier check and
    # an unsleeved crossing of a pour FAILs it. There is only one sleeve here, not two:
    # W-B-STR3 (x=10', y=30') is 2x6 bearing studs, not concrete, so its crossing is a
    # bored hole on the day, not a sleeve set before a pour — the raceway still crosses the
    # wall at that station, there is simply no pour to cast into.
]

ATTIC_DATA_DEVICES = [
    # On W-A-STU-N, between RM-A-STUDIO and RM-A-STUDY — the two rooms in this attic that
    # hold people, both west of the stair void.
    #
    # x=6'-6" AT A 3'-0" MOUNT is set by the rake and was measured against
    # `integrity.element_above_roof`, not derived: the ROOF UNDERSIDE here is 20'-1 1/2" + x/2,
    # so a 4'-0" mount needs x >= 7'-9" — and x 7'-0"..9'-0" is D-A-POCKET's rough opening,
    # x 9'-4 3/4"..9'-10 1/4" W-A-STU-W's tee studs. **There is no 4'-0" station on this wall.**
    # 3'-0" at x=6'-6" leaves 4 1/2" under the rake and clears the door by 6". (Do not use the
    # wall-top formula at attic_studio.py:241 here — a `ToRoof` top is not the rake underside
    # and the two differ by about a foot.) y=22'-0 5/8" is 1" off the gwb face on the STUDIO
    # side, the station ED-A-POCKET-SW already uses.
    # ** 2'-2", NOT 3'-0" (2026-09-25). ** `integrity.wall_mount_below_ceiling` graded the
    # BODY: the 8" AP at 3'-0" topped out 2.7" into RF-HOUSE's underside (the 4 1/2" above
    # was measured to the mount, the base). At 2'-2" it tops out 34", clear of the switch.
    # ** x=6'-4 1/2" SINCE 2026-10-31: ** the 8" body at 6'-6" ran 1.2" onto the D-A-POCKET
    # casing leg (80.81"); it now stops 0.31" short of it.
    ElectricalDevice(uid="CND004AAAA", tag="ED-A-STUDIO-AP", kind=DeviceKind.DATA_OUTLET,
                     type_ref="ED-T-AP-WALL",
                     room="RM-A-STUDIO", mount=Mount(kind=MountKind.WALL, elevation=ft(2, 2)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-STU-N", face="right", distance_from_start=inch(76.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]

# No porch deck penetration, deliberately: everything on the porch (elev <=9'-2") is
# *under* the balcony deck (SL-SG-DECK at 10'-0"..10'-1 1/2"), not through it — raceways
# exit via the framed south wall (drilled hole) into the soffit. A sleeve tried on
# SL-SG-DECK modelled a penetration that doesn't exist and graded UNKNOWN forever.
# ED-M-PORCH-FAN's undrawn supply is the ordinary "last leg" branch-wiring gap, not a
# penetration gap.

# --- Raceway penetrations through cast concrete ---------------------------------------
# Fifteen holes existed in the concrete and nothing in the model — `concrete_crossings`
# walked only pipe runs. Positions are resolver-computed crossing points, not hand-measured
# (`mep.sleeve_coverage` matches on them). Wall/footing crossings are horizontal, carry the
# run's elevation; deck/slab crossings are vertical.
CONDUIT_SLEEVES = [
    # CD-B-GARAGE / CD-B-GAP-EV: the indoor leg runs west to east at the basement ceiling
    # on y=35'-1 5/8", 1 1/2" clear of W-B-N3/W-B-N2's inside face (35'-4"), and turns down at
    # x=16' where it meets that wall; the buried leg goes on north under the house/garage
    # gap and up through the garage slab. The 2026-09-09 split moved no sleeve: the turn
    # lands on the same x=16' station the punch always used. W-B-STR at x=10' is framed, so
    # its crossing is bored, not cast. Only the genuine north punch at x=16'
    # (SP-B-N2-CD-GAR2) is a hole in concrete.
    #
    # ** ALL THREE ARE 6" SINCE 2026-11-07 (V2H spare). ** Each carries CD-B-GAP-EV's 1.510" EMT
    # (1.660" Sch 80 PVC since 2026-11-14: 0.42" between the pair, still inside the 6" ID)
    # at x=16'-0" and CD-B-V2H-GAP's 2.375" PVC 2 7/16" east of it: 3.885" side by side, 0.495"
    # apart, spanning x 191.245"..195.625". A 4" ID (4.026") leaves 0.14"; a 6" ID (6.065") holds
    # the pair centred on x=16'-1 7/16" with 0.84" each side. (At the EMT's axis the PVC's far
    # edge is 3.13" out against a 3.03" radius, hence the 1 7/16" shift.) backup_power.md s.10.
    SleevePenetration(uid="CNS008AAAA", tag="SP-B-N2-CD-GAR2", host_ref="W-B-N2",
                      position=pt(_V2H_SLEEVE_X, ft(35, 6)), pipe_diameter=inch(2),
                      sleeve_diameter=inch(6), purpose=Service.POWER_240,
                      axis="horizontal", center_elevation=inch(-53.25)),
    # Through the ICF *stem*, not the footing under it. The run holds -4'-5 1/4" the whole way
    # (Table 300.7(A) cover, 2026-11-14), and the garage foundation followed grade
    # down with the soil: FT-GF-S2 bears at -6'-8" and its top is -6'-0", 18 3/4" clear
    # below this crossing, while W-GF-S2 spans -6'-0" to -0'-8" and is what the conduit
    # actually passes through.
    #
    # `integrity.sleeve_in_opening` tests the centre against the STRUCTURE layer — the 6"
    # concrete core, not the 11" stem — and the core's south face is GARAGE_Y_SOUTH + 2 1/2"
    # of EPS. The run crosses the whole stem, so the y here is free; it sits on the core's
    # mid-depth — 3" of concrete either side — and no future move of the wall line at this
    # scale can reach it.
    SleevePenetration(uid="CNS009AAAA", tag="SP-GF-CD-GAR", host_ref="W-GF-S2",
                      position=pt(_V2H_SLEEVE_X, ft(43, 8.125)), pipe_diameter=inch(2),
                      sleeve_diameter=inch(6), purpose=Service.POWER_240,
                      axis="horizontal", center_elevation=inch(-53.25)),
    # The stub-up, 3 3/8" north of the stem's inside face, at 41'-9" — 2 3/8" of concrete
    # around the bore. `integrity.sleeve_in_opening` tests the sleeve's CENTRE, so the full
    # 2 3/8" margin is what protects it, not half the bore's clearance to the slab edge. The
    # conduit runs up the inside face of W-G-S from here to ED-G-EV-1450.
    SleevePenetration(uid="CNS010AAAA", tag="SP-G-CD-GAR", host_ref="SL-G-FLOOR",
                      position=pt(_V2H_SLEEVE_X, ft(44, 3.375)), pipe_diameter=inch(2),
                      sleeve_diameter=inch(6), purpose=Service.POWER_240),
    # (CD-B-KITCHEN, CD-B-DATA-MEDIA and CD-B-PLAY-SPARE cross no concrete since decision #112:
    # they ride the truss bays over the framed x=18' plate, so none carries a sleeve.)
    # CD-B-SPA, cast in: through W-B-S1, along W-SG-W1, and the turn-out to the court face.
    SleevePenetration(uid="CNS015AAAA", tag="SP-B-S1-CD-SPA", host_ref="W-B-S1",
                      position=pt(_SPA_CHASE_X, ft(0, 6)), pipe_diameter=inch(1),
                      sleeve_diameter=inch(1.75), purpose=Service.POWER_240,
                      axis="horizontal", center_elevation=ft(-4)),
    SleevePenetration(uid="CNS016AAAA", tag="SP-SG-W1-CD-SPA", host_ref="W-SG-W1",
                      position=pt(_SPA_CHASE_X, ft(-4.3332)), pipe_diameter=inch(1),
                      sleeve_diameter=inch(1.75), purpose=Service.POWER_240,
                      axis="horizontal", center_elevation=ft(-4)),
    SleevePenetration(uid="WMCTZ1WA6J", tag="SP-SG-W1-CD-SPA-OUT", host_ref="W-SG-W1",
                      position=pt(ft(9, 3), ft(-7.833)), pipe_diameter=inch(1),
                      sleeve_diameter=inch(1.75), purpose=Service.POWER_240,
                      axis="horizontal", center_elevation=ft(-4)),
]

# --- NEC 210.52 fill (generated positions, hand-authored constructors) ---------------
# electrical.receptacle_spacing walks each habitable room clear-face ring; these
# receptacles close every wall-space gap the 6-foot rule found. Positions sit on the
# room boundary and are draggable like any other device.
NEC_FILL_BASEMENT = [
    # ** RC1/RC2 HUNG ON THE WRONG SIDE OF THE x=18' LINE UNTIL 2026-09-05. ** They were
    # authored at x=17'-4 3/4", 1" WEST of W-B-CS's west face — which is inside the sauna,
    # not the gym: a 120V convenience receptacle in a 190 F room. `receptacle_spacing`
    # accepts any device within 0.5 m of a room's clear face regardless of which side it is
    # drawn on, so nothing said so. All three now sit 1" EAST of the line's gym face
    # (18'-3 3/8" on the framed segments), which is the setback this whole file uses, with
    # the plate turned east into the room.
    #
    # Three, not two, because the line is broken by two doors now: D-B-SAUNA at y 2'-10"..
    # 4'-10" and D-B-GYM at y 9'-11"..12'-7". NEC 210.52(A)(2) measures wall space between
    # doorways, so each of the three stretches needs its own — south of the sauna door,
    # between the two, and north of D-B-GYM. RC8 sits on W-B-CS, SOUTH of that door. The
    # stretch north of it is W-B-CS2, now a framed bearing wall, so
    # RC3 on W-B-CE covers it: 25 7/8" off the corner, not 31", since D-B-GYM became a passage
    # (2026-11-01) and RC8 stopped reaching across the void.
    ElectricalDevice(uid="NEC001AAAA", tag="ED-B-GYM-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-GYM",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CS", face="left", distance_from_start=inch(77.5),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC002AAAA", tag="ED-B-GYM-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-GYM",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CS", face="left", distance_from_start=inch(9.375),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # RC8 is on W-B-CS's north end (2026-11-16), box against the y=9'-4" stud: on W-B-CS3 it
    # straddled the two walls' seam at y=10'-0" and its plate ran 0.6" past that wall's end.
    ElectricalDevice(uid="WSTK6T5E4K", tag="ED-B-GYM-RC8", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-GYM",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CS3", face="left", distance_from_start=inch(42.125),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # RC3/RC4 are on the gym side of W-B-CE, a 6 3/4" staggered partition on the y=18'-0"
    # centreline: gym face at 17'-8 5/8", play face at 18'-3 3/8". y=17'-7.615" is the gym
    # face less the 1" body setback this file sets everywhere, and `rotation=deg(180)` turns
    # the plate south into the gym. `room=` is authored so the two rooms can never trade one
    # box between them — `electrical.receptacle_spacing` accepts any device within
    # `_NEAR_WALL_M` (0.5 m) of a room's clear face regardless of which side it's drawn on.
    ElectricalDevice(uid="NEC003AAAA", tag="ED-B-GYM-RC3", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-GYM",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CE", face="right", distance_from_start=inch(22),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEC004AAAA", tag="ED-B-GYM-RC4", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-GYM",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CE", face="right", distance_from_start=inch(182.125),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEC005AAAA", tag="ED-B-GYM-RC5", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-E1", face="left", distance_from_start=inch(137.5),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC006AAAA", tag="ED-B-GYM-RC6", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-E1", face="left", distance_from_start=inch(26.5),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC007AAAA", tag="ED-B-GYM-RC7", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-S4", face="left", distance_from_start=inch(33.5),
                         normal_gap=inch(0), rotation_offset=deg(180)))),

    # RM-B-WORKSHOP has zero receptacles otherwise — `electrical.receptacle_spacing`
    # walks {BEDROOM, LIVING, KITCHEN, DINING, OFFICE} and a UTILITY room is outside it, so
    # nothing ever asked. These are the two over the new benches
    # (FURN-B-WORKSHOP-BENCH-N/S, plan/placeables.py), one apiece, at their centres.
    #
    # The attachment puts each surface box against the west wall's finish face and turns
    # its front toward the room. Elevation 42" is the house's counter idiom, 8" above a
    # 34" bench top.
    #
    # RC1: 5842 basis, two hot legs + neutral + equipment ground from the 2-pole
    # GFCI workshop branch on panel 2; both halves share its 20 A capacity. RC2: a
    # 21254-W-style quadruplex on the existing protected basement branch. The selected
    # devices' tamper-resistant listing is unresolved: see notes/workshop_receptacles.md.
    ElectricalDevice(uid="17M93C11P3", tag="ED-B-WORKSHOP-RC1", kind=DeviceKind.RECEPTACLE_240,
                     type_ref="ED-T-LEV-620-DUPLEX",
                     circuit="CKT-WORKSHOP-240", room="RM-B-WORKSHOP",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W2", face="left", distance_from_start=inch(144),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="Z8RBX115XH", tag="ED-B-WORKSHOP-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-QUAD-520",
                     circuit="CKT-RC-BSMT", room="RM-B-WORKSHOP",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W2", face="left", distance_from_start=inch(84),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),

    # RM-B-PLAY-N had no receptacle of its own either, and a wall-hung 98" panel needs one
    # behind it. Behind FURN-B-PLAY-TV at x=25'-11 1/4" (under ED-B-PLAY-N-JB; 9 3/4" west of the
    # panel's centre), on the north wall's 35'-4" face
    # (1" south of it — half the 2" body, the face convention above), plate turned south into
    # the room. Elevation 30" puts it behind the panel's lower edge rather than below it.
    #
    # ED-B-GYM-RC3/RC4 resolve on the gym face, not this room (see the NEC fill above); this
    # receptacle was never a duplicate of them — it is on the north wall behind the
    # television, 17' away.
    ElectricalDevice(uid="GQCPVT59F6", tag="ED-B-PLAY-N-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-SURGE",
                     circuit="CKT-RC-BSMT", room="RM-B-PLAY-N",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(30)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-N1", face="left", distance_from_start=inch(120.75),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # 210.52(A) recreation room (2026-11-13): the side walls, clear of the sconces and
    # tapestries (y 22'-6", 27', 31'-6"; tapestry 25'-2"..33'-2"), one each side of the band.
    ElectricalDevice(uid="SMZVGSZT3A", tag="ED-B-PLAY-N-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-PLAY-N",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CN", face="right", distance_from_start=inch(32.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="ZKBCK4BT2E", tag="ED-B-PLAY-N-RC3", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-PLAY-N",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CN", face="right", distance_from_start=inch(146.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="EN5HM0TYVY", tag="ED-B-PLAY-N-RC4", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-PLAY-N",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-E2", face="left", distance_from_start=inch(78),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="XS61VWV0BH", tag="ED-B-PLAY-N-RC5", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-PLAY-N",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-E2", face="left", distance_from_start=inch(192),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The south wall's two spaces either side of D-B-PLAY (2026-11-14): ED-B-GYM-RC3/RC4 are
    # on W-B-CE's gym face and serve the gym, not this room (210.52(A)(1)).
    ElectricalDevice(uid="9N2GS8A8VT", tag="ED-B-PLAY-N-RC6", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-PLAY-N",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CE", face="left", distance_from_start=inch(38),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="358QVY1D6R", tag="ED-B-PLAY-N-RC7", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-BSMT", room="RM-B-PLAY-N",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-CE", face="left", distance_from_start=inch(173),
                         normal_gap=inch(0), rotation_offset=deg(180)))),

    # ** THE HALL, AND NOTHING IN THIS ENGINE ASKED FOR IT (2026-09-07). ** The basement
    # hall runs 15'-6" from the stair foot to the sauna wall now, which is NEC 210.52(H)
    # territory — a hallway 10 ft or more in length takes at least one receptacle. Like the
    # workshop benches above, `electrical.receptacle_spacing` walks
    # {BEDROOM, LIVING, KITCHEN, DINING, OFFICE} and STAIR is outside it, so no check will
    # ever call this gap. It is authored because the code says so, not because the model
    # noticed.
    #
    # On W-B-HALL-W's hall face (x=10'-3 1/4" since 2026-12-21), y=17'-3", in the bay north of
    # D-B-SHOP's king. Elevation
    # 16", the house's standard. CKT-RC-BSMT is already `gfci=True, afci=True`
    # (plan/circuits.py), which is what 210.8(A)(6) wants of any basement outlet.
    ElectricalDevice(uid="KYE6QTF5VS", tag="ED-B-HALL-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-GUIDE",
                     circuit="CKT-RC-BSMT", room="RM-B-STAIR",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-HALL-W", face="left", distance_from_start=inch(9),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
]
NEC_FILL_MAIN = [
    ElectricalDevice(uid="NEC008AAAA", tag="ED-M-LIVING-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-C1", face="right", distance_from_start=inch(53.625),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEC009AAAA", tag="ED-M-LIVING-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-KITCH-SA2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-C2", face="right", distance_from_start=inch(22),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # ** THE EAST WALL'S RECEPTACLES (2026-10-20). ** South of the slat partition (y 154 1/4")
    # is open wall space, split by the fireplace brick (65 1/4"..110 3/4"); RC13 (22") and RC3
    # (152") cover its two segments at the room's 16". A box on the brick jambs is gone (RC14,
    # RC17; uids retired): 3/4" of gwb between each window's jamb pack and the brick cannot
    # hold one. RC3 sits in the 144"-160" bay, south of the partition.
    # North of it the 36" counter (slab 156 3/4"..271 3/8") at 42", 6" over the slab, either
    # side of WIN-M-DINING-E's triad (RO 173 3/4"..258 1/4", sill 34" AFF, under the counter
    # top). Its double-jack packs leave two 8 1/2" strips between stud and king: RC15 + RC18,
    # one 2-gang bank at y=165", south; RC16 (267"), north (2026-11-16).
    # ** THE GLASS TAKES THE WALL, SO THIS SPACE IS GRADED UNDER 210.52(C)(1) EX 2, "AS CLOSE AS
    # PRACTICABLE". ** 84 1/2" of slab has no wall for a box. Ex 2 keeps the count (115" at 24"
    # reach is three outlets) and wants each on or within 20" above the slab, beside the glass
    # edges. Ex 2 never names windows; reading "cannot be installed" to cover a picture window
    # is the owner's (2026-11-09) and the AHJ must agree. If the AHJ refuses, the answer is a
    # listed countertop pop-up in the slab.
    ElectricalDevice(uid="VHY1DXBHG2", tag="ED-M-LIVING-RC13", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-USBC",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-E1", face="left", distance_from_start=inch(22),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC010AAAA", tag="ED-M-LIVING-RC3", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-USBC",
                     circuit="CKT-KITCH-SA2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-E1", face="left", distance_from_start=inch(152),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="HGFDJH852Y", tag="ED-M-LIVING-RC15", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-KITCH-SA1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-E1", face="left", distance_from_start=inch(164.09375),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="XGD2FAK54W", tag="ED-M-LIVING-RC18", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-KITCH-SA1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-E1", face="left", distance_from_start=inch(165.90625),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="RB8M3Y2Q4N", tag="ED-M-LIVING-RC16", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-RECEPTACLE-SINGLE-GANG",
                     circuit="CKT-KITCH-SA1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(42)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-E1", face="left", distance_from_start=inch(267),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # RC5 is the only receptacle covering BOTH ends of the south run — D-M-PORCH's east jamb
    # at 23'-10" and the far end near the SE corner, where RC13's coverage comes round the
    # east wall to meet it — and the two ends together pin it to a ~5" window, about
    # 29'-5"..29'-10". 29'-7" splits it: 5'-9" to the jamb, 5'-9 3/4" to the far point. No
    # stud line falls in that window (28'-8" and 30'-0" are the neighbours), so unlike its
    # neighbours this box is not 3/8" off a stud — it lands mid-bay, 3" east of the 29'-4"
    # bay centre.
    ElectricalDevice(uid="NEC012AAAA", tag="ED-M-LIVING-RC5", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-S2", face="left", distance_from_start=inch(139),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # ED-M-LIVING-RC6 (uid NEC061AAAA) stood at (35'-4 3/8", 23'-8 3/8") on the east wall
    # at 16" and is DELETED: FURN-M-KIT-PANTRY-S2, a 96" tall cabinet, occupies y
    # 21'-2 3/8"..23'-2 3/8" and S1 23'-2 3/8"..25'-2 3/8", so that station is behind a
    # floor-to-ceiling carcass. A receptacle behind a fixed cabinet is not wall space under
    # 210.52(A) and is not reachable under any reading of it. The tombstone is here rather
    # than a silent removal because the uid is an IFC GlobalId that has shipped.
    # RM-M-PANTRY's reach-in outlet and the pantry MICROWAVE trial outlet (x=21'-6 3/4",
    # inside the 36" door mouth; the plate clears FURN-M-PANTRY-STRUT by 9/16").
    # NEC 210.52(B)(1) puts a pantry receptacle on a small-appliance branch circuit; SA2
    # (2026-10-25) so the microwave never shares with the coffee machine on SA1. NOT GFCI:
    # 210.8(A) keys on room occupancy (STORAGE is not in the map) and on the 6' sink reach, and
    # FX-M-KITCH-SINK is 8'-1" away.
    #
    # The NORTH wall at 48" — over the second shelf, which is what "reach-in height" means.
    # Not the south wall (3 1/2"/4 1/8" of jamb pack is all there is), not the west (KRF1
    # and KFZ1 already sit in that band on the far face of the same 2x6), not the east
    # (4 3/4" of 2x4 with the door pack in it).
    ElectricalDevice(uid="ZC14VSGCST", tag="ED-M-PANTRY-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-KITCH-SA2", room="RM-M-PANTRY",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(48)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-N1B", face="left", distance_from_start=inch(36.25),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Fills the >6' gap electrical.receptacle_spacing flags on the centre bearing wall
    # between RC2 (y=15.87) and the wall's south end, on the LIVING face.
    ElectricalDevice(uid="NEC064AAAA", tag="ED-M-LIVING-RC7", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-KITCH-SA2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-C3", face="right", distance_from_start=inch(45.375),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The hall band: merging RM-M-HALL into this room via BM-M-HALL lost its 210.52(A)
    # hallway exemption, and the band had zero receptacles. Positions are the four gaps
    # `electrical.receptacle_spacing` measured on the merged clear face.
    #
    # Storey-circuit outlets inside 210.8(A)(9)'s 6' sink reach are GFCI *devices*, not
    # breakers (code.E3902_gfci_locations): CKT-RC-MAIN/CKT-RC-SECOND span a whole storey
    # non-GFCI, so one splashed outlet can't take the floor down with it.
    #
    # This one is the hall's receptacle, on W-M-HS3 since 2026-12-26: the tub's service panel took
    # its place on W-M-HS2. ED-M-BATH2-RC1 below is RM-M-BATH2's vanity outlet.
    ElectricalDevice(uid="NEC066AAAA", tag="ED-M-LIVING-RC8", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-HS3", face="left", distance_from_start=inch(10),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # RM-M-BATH2's vanity outlet, and the room's only usable one. NEC 210.52(D) wants a
    # receptacle within 36" of the outside edge of EACH BASIN. ** THE ENGINE
    # NOW HAS THAT RULE ** — code.E3901_6_bathroom_receptacle, in
    # checks/mep/electrical_receptacles.py — and every lavatory in this house passes it,
    # including the two that were written up in plans/TODO.md as outside the 36" and have
    # since been served. The paragraph that stood here saying no such rule existed predates
    # the check.
    #
    # It is on W-M-W3's finish face over the counter: x=7 5/8" is the face at 6 5/8" plus the
    # device's own 1" half-depth. y=17'-8" since 2026-10-22, NORTH of the 42" halo mirror
    # (ED-M-BATH2-MIRROR-HALO, y 13'-5 3/8"..16'-11 3/8", 42"..78"), whose glass would
    # otherwise bury it — the BATH1 lesson. 44" puts it 8" above the 36" counter, which is
    # where a backsplash outlet goes; the stall fan's timer is 6" further north.
    #
    # ** ED-M-BATH2-TUB-RC IS NOT AN ANSWER TO 210.52(D) AND MUST NEVER BE READ AS ONE. **
    # It measures 32" from this basin's east edge, so a naive check would call the rule
    # satisfied — but it is sealed inside SL-M-TUBDK's deck box behind FURN-M-BATH2-TUBDK-AP-N,
    # serving the bath's Bask heater, and nobody plugs a razor into it.
    #
    # GFCI at the DEVICE, not the breaker: a bathroom outlet under 210.8(A)(1) outright, on
    # CKT-BATH-RC (2026-11-07, 210.11(C)(3)), which serves seven bathrooms — one splashed outlet
    # must not take the other six down, and the reset belongs in the room. Contrast
    # ED-M-BATH2-TUB-RC, which is breaker-protected because it is sealed inside the deck box
    # and could never be reset.
    ElectricalDevice(uid="N7TTYA9RV6", tag="ED-M-BATH2-RC1", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-GUIDE", box_use="bracket",
                     circuit="CKT-BATH-RC", room="RM-M-BATH2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(44)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-W3", face="left", distance_from_start=inch(56),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # RM-M-BATH1's only receptacle. NEC 210.52(D) requires at least one within 36" of the
    # sink's outside edge, and
    # (D)(2) requires it on a wall or partition ADJACENT to the sink, on the countertop, or
    # on the cabinet itself. An outlet in the next room does not satisfy it however close it
    # measures, which is why the two entries in plans/TODO.md that quoted 42.9" and 37.2" to
    # receptacles in RM-S-SUITE were understating the problem rather than describing it.
    #
    # East wall (adjacent to the basin, (D)(2)), under ED-M-BATH1-SW at its station, 40" AFF.
    # Not the south wall: FURN-M-BATH1-MIRROR covers it from 43" to 75" (2026-10-31).
    ElectricalDevice(uid="4KMFZPRJPX", tag="ED-M-BATH1-RC1", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-GUIDE",
                     circuit="CKT-BATH-RC", room="RM-M-BATH1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(40)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-BAE", face="right", distance_from_start=inch(42.365),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # ------------------------------------------------------------------------------------
    # THE TWO WASHLET OUTLETS (2026-09-06) — one stud bay, both baths.
    # ------------------------------------------------------------------------------------
    # `[allowances] plumbing-bidet-seats` buys two TOTO WASHLET S5 seats for the two
    # main-floor showpieces and had bought them for a fortnight with no receptacle anywhere
    # near either bowl. The requirement is written in three places (fixture_types_wc.py's
    # FX-TOTO-CARLYLE-II source, prices.toml, notes/interior_selections.md): a GFCI outlet
    # 6-12" AFF at each toilet, on its own 20 A circuit, NOT ganged. See plan/circuits.py.
    #
    # ** BOTH LIVE IN ONE STUD BAY OF W-M-HS1 — x 8 1/8" to 15", the wall's west bay — and
    # that bay is the only place either of them could go. ** W-M-HS1 is the wet wall between
    # the two baths and carries BOTH bowls: FX-M-BATH1-WC hangs on its north face, on the
    # DuoFit carrier, and FX-M-BATH2-WC's tank stands against its south face. The resolved
    # framing leaves exactly one clear bay beside them: stud-000 at x=7.39" against
    # carrier-0-stud-0 at x=15.78", 6 7/8" of clear cavity, full 5 1/2" deep (both are 2x6 —
    # the staggered run does not start until x=40"). Everything east of it is spoken for —
    # the 19 3/4" carrier bay, then 1 1/2" of clear before FX-M-BATH1-LAV's cabinet at
    # x=41 1/2" on the north face and the tub deck on the south.
    #
    # It is provably free of MEP: no pipe run, conduit, duct, sleeve or pipe accessory has a
    # vertex anywhere in x 4"..22", y 258"..278" on this storey. Confirm that again before
    # putting anything else in it — a wet wall's west end is exactly where a plumber would
    # reach for a spare bay.
    #
    # ** THE TWO BOXES ARE BACK TO BACK AND THAT IS DELIBERATE. ** A 4" device in a 6 7/8"
    # bay can only be roughly centred, so two of them cannot both be offset; they are on
    # OPPOSITE FACES of a 5 1/2" cavity with about 1 1/2" of air between the box backs, and
    # the wall either side of the bay is bathroom-to-bathroom, so nothing is being shorted
    # acoustically that the room next door does not already hear. Do not "fix" this by
    # sliding one east into the carrier bay: that bay is purpose-framed around an 880 lb
    # point load and a header, and there is no cavity in it to put a box in.
    #
    # 8" AFF is the base (Mount.elevation is the BASE, and the type is 2" tall), so the body
    # sits 8"..10" — inside the 6-12" band with room either side, and matching
    # ED-M-BATH2-TUB-RC's height. y is the wall's own finish face plus the device's 1"
    # half-depth, the same arithmetic as ED-M-BATH2-RC1 above; rotation 0 runs the 4" box
    # along an east-west wall.
    #
    # ** CORD REACH IS WHAT MAKES THIS WORK AND NOTHING GRADES IT. ** A WASHLET's cord exits
    # the seat's rear-left (viewed facing the fixture, i.e. the west side of both of these
    # bowls) on about 4 ft of lead. From the SP's west china edge at x=18.91" the run is
    # ~7"; from FX-M-BATH2-WC's at x=33.75" (the bowl moved 12" east, 2026-12-26) it is ~23",
    # so confirm it on TOTO's template. No closer spot exists: the carrier bay is x 13"..36", then
    # 1.8" between studs, then the bowl's own vent behind a tank 1 1/4" off the wall. Move either bowl east and re-measure
    # rather than assuming — no check in this engine compares a device to the fixture it
    # feeds, and an out-of-reach outlet builds and checks clean.
    ElectricalDevice(uid="FZ7A2MC93E", tag="ED-M-BATH1-WC-RC", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-WASHLET-BATH1", room="RM-M-BATH1",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(8)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-HS1", face="left", distance_from_start=inch(11.5),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="90BE5BHPAX", tag="ED-M-BATH2-WC-RC", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-WASHLET-BATH2", room="RM-M-BATH2",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(8)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-HS1", face="right", distance_from_start=inch(11.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # y is on W-M-STOS's north face. It's inside RM-M-MUD-CLOSET, kept on purpose: NEC
    # 410.16 restricts closet luminaires, not receptacles, and RM-M-MUDROOM is
    # Occupancy.FOYER so `electrical.receptacle_spacing` never walks it anyway. Stays GFCI
    # for its 210.8(A)(9) sink-reach location (RM-M-BATH1's lav, through W-M-STOS).
    ElectricalDevice(uid="NEC067AAAA", tag="ED-M-LIVING-RC9", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-STOS", face="left", distance_from_start=inch(54.125),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The pier south of D-M-BATH1 clears its casing and framing; the former 6 13/32"
    # station was inside the doorway. Retain GFCI protection near the bath lavatory.
    ElectricalDevice(uid="NEC068AAAA", tag="ED-M-LIVING-RC10", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)), room="RM-M-LIVING",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-BAE", face="left", distance_from_start=inch(43),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # ED-M-LIVING-RC11 stood on the 10 3/16" pier at W-M-STRS's east end. That wall was
    # removed with D-M-STAIR (main.py WALLS) and the receptacle went with its host — there
    # is no wall on that face any more to mount it to.
    # Fills the >6' gap electrical.receptacle_spacing opened on the hall band between RC7/
    # STUDY-RC3 and the door into RM-M-STOS: N-M-W2/N-M-C2 sit 6" north of where the BATH2
    # wall move put them, stretching this door-to-door wall space past the 6' rule.
    # East of D-M-LAUN's pocket frame (x=17'-2 1/2", 2026-11-07): the pocket moved 11 1/2"
    # east over the old station and `mep.pocket_occupancy` refuses a box in it. Its box
    # stands 2 1/2" east of ED-M-STUDY-RC3's on the other face, west of stud-000.
    # RC3 (decision #149): nailed to stud-000's west face too, so raised to 21" above
    # LIVING-RC12's box; the pocket frame leaves no other stud in this short wall.
    ElectricalDevice(uid="NEC070AAAA", tag="ED-M-LIVING-RC12", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-HS4", face="left", distance_from_start=inch(45.5),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # ** THIS ONE STAYS AT 8'-6 1/4", AND IT WAS TRIED THE OTHER WAY. ** It is behind
    # FURN-M-BED's headboard (the king now runs x 6'-9 7/8"..13'-5 7/8") and unreachable,
    # which reads like a mistake to fix — but it is the box that holds the NEC ring. The north
    # wall's middle space runs x 54 5/8"..170" between D-M-BATH2's and D-M-BED's rough
    # openings: 115 3/8", so the ONE receptacle that keeps every point within 6' of an outlet
    # has to stand between x=98" and x=126 5/8", and the bed covers all of that. Moving it to
    # the new bedside zone on 2026-09-15 opened a `electrical.receptacle_spacing` FAIL at
    # (4.6', 12.9') within the hour. 210.52(A) measures wall, not furniture; the answer is a
    # SECOND box for the nightstand (ED-M-BED-RC8 below), not a relocation of this one.
    ElectricalDevice(uid="NEC013AAAA", tag="ED-M-BED-RC2", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-BDN2", face="right", distance_from_start=inch(4.25),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The nightstand's own outlet, moved with FURN-M-BED-NIGHTSTAND-W on 2026-10-03. It sits
    # behind the 16"-deep, 26"-tall carcass with a cord gap, not behind the 80" headboard that
    # makes RC2 above unusable. Centered at x=5'-9 7/8" on W-M-BDN1.
    # ** THE ONLY BOX BEHIND THE NIGHTSTAND (owner, 2026-10-29). ** RC9, 5 7/8" west of it,
    # was deleted and this one took its device GFCI: the bedroom side of D-M-BATH2 is
    # reachable from the bath sink, on the storey's non-GFCI general receptacle circuit.
    ElectricalDevice(uid="M6KEXK18GY", tag="ED-M-BED-RC8", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-BDN1", face="right", distance_from_start=inch(69.875),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEC014AAAA", tag="ED-M-BED-RC3", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-C1", face="left", distance_from_start=inch(129.875),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC015AAAA", tag="ED-M-BED-RC4", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-SURGE",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-C1", face="left", distance_from_start=inch(13.5),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # The 2'-7" wall space between the two built-ins on W-M-C1 (2026-11-14): ED-M-LIVING-RC1,
    # on the wall's living-room face, had been read as serving it (210.52(A)(1)).
    ElectricalDevice(uid="NZH6KSPMNF", tag="ED-M-BED-RC10", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-C1", face="left", distance_from_start=inch(37.5),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC016AAAA", tag="ED-M-BED-RC5", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-S1", face="left", distance_from_start=inch(113.875),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="NEC017AAAA", tag="ED-M-BED-RC6", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-W4", face="left", distance_from_start=inch(146),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # GFCI since 2026-10-29: D-M-BATH2's wider RO brings the bath sink within 6' (210.8(A)(9)).
    ElectricalDevice(uid="NEC018AAAA", tag="ED-M-BED-RC7", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-W4", face="left", distance_from_start=inch(36.5),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # RC1 and RC3 are on the study's south/north walls (east wall nearly all door), 5'-2"/
    # 5'-10" from FX-M-LAUNDRY-SINK — inside 210.8(A)(9)'s 6', so both are GFCI at the device.
    # 32" is 2 1/2" over FURN-M-STUDY-DESK's top, still well under NEC 210.52(A)'s 5'-6".
    # Paired with ED-M-STUDY-DATA1 at the same height 1'-0" west.
    #
    # ** ED-M-STUDY-RC2 WAS DELETED HERE AND CAME BACK THE SAME DAY. READ WHY. ** It sat at
    # 16" on the west wall. The first booth layout ran FURN-M-STUDY-BENCH down that whole
    # wall, and `_fixed_cabinet_intervals` breaks a counterless fixed cabinet OUT of the
    # receptacle ring — so the west wall stopped being wall space, the RC1 -> RC3 span
    # walked 11.46' against 12', and the outlet was redundant. Then the owner turned the
    # booth 90 degrees, the bench went to the north wall, and the west wall became 3'-8" of
    # bare wall again: `electrical.receptacle_spacing` FAILed at (13.4', 20.7') within one
    # build. It is restored below, on its original uid so the IFC GlobalId survives the
    # round trip, at the desk's height rather than its old 16".
    #
    # ** THE MARGIN ON THE RC1 -> RC3 SPAN IS STILL ONLY 6 1/2", ** and this outlet does not
    # widen it — it covers a different wall space. Anything that lengthens this room's ring
    # or pushes RC1 and RC3 apart flips that to a FAIL. Re-read the finding, do not assume.
    #
    # ** AND THE THING THIS PAIR TEACHES: a fixed built-in is load-bearing on an ELECTRICAL
    # check. ** Moving furniture in this house can delete or create a code finding with no
    # device touched at all. `haus check` after a placeable move, every time.
    ElectricalDevice(uid="NEC019AAAA", tag="ED-M-STUDY-RC1", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(32)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-CLN2", face="left", distance_from_start=inch(43),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Fills the >6' gap electrical.receptacle_spacing flags on the centre bearing wall,
    # on the STUDY face opposite ED-M-LIVING-RC7.
    # x = 13'-9 1/2" is W-M-LS's resolved study face plus half this type's 1" depth — W-M-LS
    # moved +1" east 2026-09-09 (funding part of the BATH2 jog realignment), and this offset
    # moved the same 1" to stay on the wall's new face;
    # y = 19'-2 1/8", beside a stud (M3-106) near FURN-M-STUDY-DESK's centre; its top is
    # 29 1/2" — so 32" puts the box
    # 2 1/2" clear of the desk exactly as ED-M-STUDY-RC1 does, and the two outlets a seated
    # person reaches are at one height on two walls. It is 4'-0" south of REG-M-SUP4's riser
    # bay (y=20'-8"), so the box and the 3" duct in that cavity never meet.
    ElectricalDevice(uid="NEC020AAAA", tag="ED-M-STUDY-RC2", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(32)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-LS", face="right", distance_from_start=inch(14.125),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEC065AAAA", tag="ED-M-STUDY-RC3", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20",
                     circuit="CKT-RC-MAIN",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(21)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-M-HS4", face="right", distance_from_start=inch(46),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]
# NEC 210.52(A) fill for the second storey, re-snapped after the partitions moved onto the
# survey (storeys/second.py). Positions are the *resolved room boundaries*, walked with the
# same arc-length maths `electrical.receptacle_spacing` uses, 1 1/2" inside each finished
# face: none of these devices carries `room=`, so a stale coordinate more than 19 5/8"
# (`_NEAR_WALL_M`) off simply stops counting toward the room and nothing reports it.
NEC_FILL_SECOND = [
    # RM-S-PLANT's five outlets are all ED-T-RECEPTACLE-WR-GFCI: WR-listed
    # bodies, GFCI at the device, in-use covers, non-metallic gasketed boxes. The NEC makes
    # the room a damp location throughout and a wet one wherever it is misted or hosed, and
    # everything that plugs in here — pumps, heat mats, the humidifier — stays plugged in,
    # which is what makes an in-use cover the right one rather than a flip lid.
    #
    # All five moved off the old finished face at the same time: the liner is 1 1/4" thicker
    # than the painted gypsum it replaced, so the south and west faces came in to y/x 7 9/32"
    # and the north partitions' faces went out to y 8'-9 9/32". The south and west faces came
    # in 5/8" more with R316.4's gypsum behind the membrane (2026-09-24), to 7 29/32", and
    # RC1-RC3 moved with them. Each device sits ~1 1/2"
    # inside its new face, the same station `electrical.receptacle_spacing` measures, and
    # `integrity.wall_mount_on_face` is what caught them buried.
    #
    # GFCI at the DEVICE and not at CKT-RC-SECOND's breaker, per the convention in
    # plan/circuits.py, and that is also what keeps the plants alive: the grow tubes are on
    # CKT-LT-UPPER, a separate, non-GFCI lighting circuit, so a nuisance trip from a pump
    # cannot take the photoperiod down with it — and grow-light drivers' own leakage current
    # is exactly why the lighting side must not sit behind a 5 mA trip either.
    # RC1 is on the 11'-4" bay centre, 6'-3 3/4" from RC2 (electrical.receptacle_spacing).
    # It was placed there as the *west* jamb of D-S-DECK-W's rough opening (x 12'-2"..17'-2"),
    # which closed the wall space west of that door. The door is gone (2026-09-03) and
    # WIN-S-PLANT4 stands in its place, so this is now an ordinary station on a continuous
    # wall: a window sill 2'-8" up breaks no wall space, and 210.52(A) is satisfied by RC1/RC2
    # on their own spacing. The bay is still the right one — it stays.
    # FX-S-BALCONY-HYD stands one bay east at 12'-8" (2026-11-03, plan/fixtures.py).
    ElectricalDevice(uid="NEC021AAAA", tag="ED-S-PLANT-RC1", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-WR",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-S1", face="left", distance_from_start=inch(136),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # Neither RC1 (1'-4" from FX-S-BALCONY-HYD in plan) nor RC2 is the power for the room's
    # drip-irrigation timer: the hydrant's thread is outdoors, so a
    # cord from here would cross W-S-S1's Class I liner and 4" of continuous exterior foam
    # for a device that ships as a battery unit. Nothing is authored on the balcony either.
    # See notes/plant_room.md, open item 2.
    ElectricalDevice(uid="NEC022AAAA", tag="ED-S-PLANT-RC2", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-WR",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-S1", face="left", distance_from_start=inch(70.25),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="NEC023AAAA", tag="ED-S-PLANT-RC3", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-WR",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)), room="RM-S-PLANT",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-W4", face="left", distance_from_start=inch(65.25),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC024AAAA", tag="ED-S-PLANT-RC4", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-WR",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-PS1", face="right", distance_from_start=inch(71.125),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEC025AAAA", tag="ED-S-PLANT-RC5", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-WR",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-PS2", face="right", distance_from_start=inch(84.125),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEC026AAAA", tag="ED-S-STUDY2-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-C1", face="right", distance_from_start=inch(10.4375),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # NEC 210.52(H): RM-S-HALL is far over 10 ft, so it takes a receptacle (a vacuum's).
    # The hall face of W-S-BW1, between ED-S-HALL-SW and D-S-BED1.
    ElectricalDevice(uid="0R6RFYHNZY", tag="ED-S-HALL-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND", room="RM-S-HALL",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-BW1", face="left", distance_from_start=inch(49.875),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC027AAAA", tag="ED-S-STUDY2-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-C1", face="right", distance_from_start=inch(93.375),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # A guide-light duplex under ST-S2A's landing: the night light on the way in to the foot, clear
    # of the kit rail behind the first treads.
    ElectricalDevice(uid="NEC028AAAA", tag="ED-S-STUDY2-RC3", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-GUIDE",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-SS2", face="right", distance_from_start=inch(34.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEC029AAAA", tag="ED-S-STUDY2-RC4", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-SS2", face="right", distance_from_start=inch(158.125),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # The southeast corner shelf covers the old south-wall station. The east wall under
    # WIN-S-STUDY3 keeps the box accessible, 20" below the sill since the 2026-11-08 move.
    # Centred under the window (2026-11-21): at 40" #149 seated it on the south jack, 4" off
    # the bookcase; here it nails to the sill cripple's south face.
    ElectricalDevice(uid="NEC062AAAA", tag="ED-S-STUDY2-RC5", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-E1", face="left", distance_from_start=inch(48),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="NEC063AAAA", tag="ED-S-STUDY2-RC6", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-S2", face="left", distance_from_start=inch(112.5),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    ElectricalDevice(uid="NEC030AAAA", tag="ED-S-BED1-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(wall_ref="W-S-E2", face="left", distance_from_start=inch(82), normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC031AAAA", tag="ED-S-BED1-RC3", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-SS2", face="left", distance_from_start=inch(135.875),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # x 28'-0": 5 5/8" clear to the plate west edge from the new east PAX frame (2026-10-03).
    ElectricalDevice(uid="NEC032AAAA", tag="ED-S-BED1-RC4", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-SS2", face="left", distance_from_start=inch(73),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # ED-S-BED1-RC5 (BW1, y 11'-0") was deleted 2026-10-02: it stood behind the PAX corner
    # set. The west wall south of D-S-BED1 is now all fixed cabinet (work_surface=False), so
    # `electrical.receptacle_spacing` breaks the wall space there. If that wall ever loses
    # the PAX, the 6 ft gap to the south jamb comes back and RC5 with it.
    ElectricalDevice(uid="NEC034AAAA", tag="ED-S-BED2-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(wall_ref="W-S-E3", face="left", distance_from_start=m(2.0189), normal_gap=inch(0), rotation_offset=deg(-180)))),
    ElectricalDevice(uid="NEC035AAAA", tag="ED-S-BED2-RC3", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-BD1", face="left", distance_from_start=inch(136.875),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # x 28'-0", as BED1: clear of the east PAX frame (2026-10-03).
    ElectricalDevice(uid="NEC036AAAA", tag="ED-S-BED2-RC4", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-BD1", face="left", distance_from_start=inch(73),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # ED-S-BED2-RC5 (BW2, y 25'-6") was deleted 2026-10-02: D-S-BED2's shift north for the
    # PAX (plan/storeys/second.py) put it inside the rough opening (y 23'-3 1/2"..25'-9 1/2").
    # It closed a 6'-2 5/8" run from an older, more southerly north jamb; from today's jamb the
    # wall runs ~4'-4" round the NW corner to ED-S-BED2-RC1, inside 210.52(A)(1)'s 6 ft. Move
    # the door south again and that run, and RC5, come back.
    ElectricalDevice(uid="NEC038AAAA", tag="ED-S-BED3-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-N1", face="left", distance_from_start=inch(44),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # y 29'-9", between the PAX sliders' face (29'-0 3/8") and the bed (2026-10-02); at
    # 28'-8 5/8" it was behind the east frame's side panel.
    ElectricalDevice(uid="NEC039AAAA", tag="ED-S-BED3-RC3", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-E4", face="left", distance_from_start=inch(37),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # x 22'-8 1/2", W-S-BD2's west end bay, west of the PAX run (x 27'-2 3/8"..35'-4 3/4",
    # plan/bedroom_wardrobes.py). At 25'-6" it shared a stud bay with ED-S-BED2-SW/-RC1 on
    # the other face, 4"-10" off (`advisory.acoustic_box_spacing`, 2026-10-25). At 29'-2" it
    # was behind the shelf frame.
    ElectricalDevice(uid="NEC040AAAA", tag="ED-S-BED3-RC4", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-BD2", face="left", distance_from_start=inch(9.5),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # The linen closet's vacuum charger, under the light switch and a full stud bay south of
    # ED-S-BED3-RC5's: clear of the shelves on the north wall, and 3 ft under the LED drivers.
    ElectricalDevice(uid="4D7RC4W7WG", tag="ED-S-NCLOSET-RC1", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20", room="RM-S-NCLOSET",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-BW4", face="left", distance_from_start=inch(18),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # RM-S-BED3's west wall, y 34'-0", behind FURN-S-DESK3 (2026-10-02). ED-S-BED3-RC1 left
    # the NW corner for x 35'-0", so the run from D-S-BED3's north jamb round to
    # ED-S-BED3-RC2 grew past 210.52(A)(1)'s 12'. Here: 3'-10" to the jamb, 11'-8" to RC2.
    ElectricalDevice(uid="1T4JDXFVH6", tag="ED-S-BED3-RC5", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-BW4", face="right", distance_from_start=inch(38),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
    # RC2 is on the suite's east wall, not the arm's south wall — x=13'-1" there is inside
    # O-S-CLOSET's 4'-8" cased opening (x 11'-5 1/2"..16'-1 1/2"), a box in a doorway. Here it
    # also closes the 8'-5" run 210.52 measured from the opening's west jamb round to RC3.
    ElectricalDevice(uid="NEC042AAAA", tag="ED-S-SUITE-RC2", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20", plate="reggio-sungold",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-DC1", face="left", distance_from_start=inch(30),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # The 2'-2" of wall between D-S-SUITE's east jamb and O-S-CLOSET's east jamb. Short, but
    # 210.52(A)(2) counts any unbroken run of 2'-0" or more as wall space, and this one had
    # nothing on it.
    ElectricalDevice(uid="NEC047AAAA", tag="ED-S-SUITE-RC7", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20", box_use="bracket", plate="reggio-sungold",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-CLN", face="left", distance_from_start=inch(90.875),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # x 8'-8", the 96"-112" stud bay: at 6'-5" it shared a bay with ED-S-PLANT-RC4 on the
    # plant face, 5.9" off (`advisory.acoustic_box_spacing`, 2026-10-25).
    ElectricalDevice(uid="NEC043AAAA", tag="ED-S-SUITE-RC3", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20", plate="reggio-sungold",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-PS1", face="left", distance_from_start=inch(104),
                         normal_gap=inch(0), rotation_offset=deg(180)))),
    # RC4's box sits against the stud at y=12'-1 1/2" (2026-11-16): at y=12'-11 7/8" box and
    # plate stood inside P-S-TUDOR1 (advisory.wall_plate_clearance reads columns now).
    ElectricalDevice(uid="NEC044AAAA", tag="ED-S-SUITE-RC4", kind=DeviceKind.RECEPTACLE,
                     type_ref="ED-T-LEV-DUPLEX-20", plate="reggio-sungold",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-W3", face="left", distance_from_start=inch(120.625),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # y follows W-S-SN1's south face: the suite's north wall is the 8" staggered sound wall,
    # not the 4 3/4" INT_2X4_PARTITION. The receptacle sits in a clear MDF bay:
    # extend the box/plate 1/4" to the new finished face, without moving its station.
    ElectricalDevice(uid="NEC045AAAA", tag="ED-S-SUITE-RC5", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20", plate="reggio-sungold",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-SN1", face="right", distance_from_start=inch(12.75),
                         normal_gap=inch(0.25), rotation_offset=deg(0)))),
    ElectricalDevice(uid="NEC046AAAA", tag="ED-S-SUITE-RC6", kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20", plate="reggio-sungold",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-DC2", face="left", distance_from_start=inch(54.125),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # RC8: W-S-SN3 is INT_2X6_STAGGERED_PLUMBING (plan/storeys/second.py — the suite bath's
    # WC backs onto it), and this room's boundary opens a >6' gap on the
    # L-arm's south wall, W-S-SBS. RC1 farther east stops short of the corner.
    # Set this box 5 1/2" from the wall start, on the 3 1/2" stud; the switch stays beyond the door on
    # the other side.
    #
    # Retain GFCI protection near the suite-bath vanity. This box and RC1 follow the
    # suite-facing finish of W-S-SBS; the wet-wall duty belongs to SN3.
    ElectricalDevice(uid="N0F72WZE2H", tag="ED-S-SUITE-RC8",
                     kind=DeviceKind.RECEPTACLE_GFCI,
                     type_ref="ED-T-LEV-GFCI-20", plate="reggio-sungold",
                     circuit="CKT-RC-SECOND",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(16)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-S-SBS", face="right", distance_from_start=inch(5.5),
                         normal_gap=inch(0), rotation_offset=deg(0)))),
]
# Storage lofts are outside habitable-room receptacle spacing. The studio and study
# retain known-wall coverage, with their roof-to-floor rafter plates explicitly UNKNOWN
# pending an electrical wall-space interpretation; see electrical_attic.py.
ATTIC_ELEMENTS = [*PV_JBOX, *PV_JBOX_CLAMP, *ATTIC_DATA_DEVICES, *ATTIC_DATA_TRUNKS]
BASEMENT_ELEMENTS = [*BACKUP_ENCLOSURE, *ESS_EQUIPMENT, *BASEMENT_DEVICES,
                     *BASEMENT_EQUIPMENT, *CONDUIT_TRUNKS, *DATA_HEAD_END, *DATA_TRUNKS,
                     *BASEMENT_DATA_DEVICES, *BASEMENT_DATA_TRUNKS, *DATA_SLEEVES,
                     *NEC_FILL_BASEMENT]
MAIN_ELEMENTS = [*SERVICE_DEVICES, *MAIN_DEVICES, *MAIN_EQUIPMENT, *MAIN_DATA_DEVICES,
                 *MAIN_DATA_DEVICES_STUDY,
                 *MAIN_DATA_TRUNKS, *CONDUIT_SLEEVES, *NEC_FILL_MAIN]
GARAGE_ELEMENTS = [*GARAGE_DEVICES, *GARAGE_EQUIPMENT]
SECOND_ELEMENTS = [*SECOND_DEVICES, *SECOND_EQUIPMENT, *NEC_FILL_SECOND]
