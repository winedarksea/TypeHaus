# haus: editable
# Solar and battery devices, variant "solar-battery" only (plan/energy.py composes them in).
# Four pieces, positions carry the design: EQ-B-ESS-BATT stands alone in the workshop's NE
# corner, by the Type X on W-B-STR; EQ-B-ESS-INV hangs west of it on the same north concrete
# (W-B-N4), reachable to reset; ED-B-BACKUP-PANEL (plan/electrical.py, both houses) is on the
# inverter's load output; ED-B-BACKUP-ENCL holds the shed-tier relays and 24V bus, no feed of
# its own. notes/backup_power.md.
from typehaus import (
    BondingConductor,
    ClearZone,
    DeviceKind,
    ElectricalDevice,
    Equipment,
    EquipmentKind,
    Mount,
    MountKind,
    deg,
    inch,
    pt,
)
from typehaus.model import Location, WallAttachment

ESS_EQUIPMENT = [
    # On the workshop's north wall, W-B-N3, 22 13/16" along it: the 9 5/8"-deep cabinet's
    # back flat on the wall's inner face at y=35'-4", facing south.
    #
    # **A 282 lb wall load (WallMount Indoor sheet), and the wall matters.** It is on cast
    # concrete — an 8" pour, anchored directly — which is the fixing this load wants.
    #
    # `advisory.ess_capacity` reads `room=` to count this as indoor storage
    # (14.3 of 2021 R328.5's 40 kWh) — a future garage relocation is just this one line.
    #
    # The DC run is short: EQ-B-ESS-INV hangs on W-B-N4 at x 3'-4"..5'-7", about
    # 2' west of the cabinet, both on the same concrete.
    Equipment(uid="CEQ020AAAA", tag="EQ-B-ESS-BATT", kind=EquipmentKind.BATTERY,
              footprint=(inch(18.125), inch(9.625)),
              type_ref="EQ-T-ESS-BATT",
              room="RM-B-WORKSHOP", circuit="CKT-ESS-GRID",
              mount=Mount(kind=MountKind.WALL, elevation=inch(18)),
              location=Location(attachment=WallAttachment(
                  wall_ref="W-B-N3", face="left", distance_from_start=inch(22.8125),
                  normal_gap=inch(0), rotation_offset=deg(-180)))),
    # The inverter, on the north concrete. Not on a branch circuit: its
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

BASEMENT_DEVICES = [
    # circuit= is gone with CKT-BACKUP-FEED (plan/circuits.py): this enclosure's gear lives
    # downstream of the inverter's load output now, and naming a grid-side branch circuit on
    # it said the opposite.
    ElectricalDevice(uid="CEE002AAAA", tag="ED-B-BACKUP-ENCL", kind=DeviceKind.PANEL,
                     type_ref="ED-T-BACKUP-ENCL",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(58)), room="RM-B-WORKSHOP",
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-W1", face="left", distance_from_start=inch(42),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # PV DC SPD at the inverter's DC input (the EG4's own DC surge rating is unpublished).
    # The MNSPD mounts only by its 1/2" nipple: it hangs dome-down from a bottom knockout of
    # EQ-B-ESS-INV (case bottom 33" AFF), centred x=4'-2", 3 1/2" east of CD-B-PV-INV's entry.
    # Confirm that knockout against the EG4 manual before the electrician punches it.
    ElectricalDevice(uid="EJH2340ANK", tag="ED-B-INV-SPD", kind=DeviceKind.SPD, type_ref="ED-T-SPD-PV",
                     room="RM-B-WORKSHOP", mount=Mount(kind=MountKind.WALL, elevation=inch(28.575)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-N4", face="left", distance_from_start=inch(22),
                         normal_gap=inch(0.375), rotation_offset=deg(-180)))),
]

BASEMENT_LIGHTING = [
    # The strips stop short of this corner: one keyless lampholder in front of the battery (NEC
    # 210.70(C), equipment needing service), on the workshop's 3-way pair.
    ElectricalDevice(uid="38Y8Y71C9D", tag="ED-B-ESS-LT", kind=DeviceKind.LIGHT,
                     position=pt(inch(88), inch(382)), type_ref="ED-T-LT-KEYLESS",
                     circuit="CKT-LT-BSMT", room="RM-B-WORKSHOP",
                     controlled_by=("ED-B-WORKSHOP-SW", "ED-B-FURNACE-SW2"),
                     mount=Mount(kind=MountKind.CEILING, drop=inch(5.5))),
]

WORKING_SPACE = [
    ClearZone(uid="CBWDYWN9AK", tag="CZ-B-WS-BACKUP-ENCL",
              outline=(pt(inch(14.0625), inch(368)), pt(inch(50), inch(368)),
                       pt(inch(50), inch(398)), pt(inch(14.0625), inch(398))),
              bottom=inch(0), top=inch(78),
              purpose="NEC 110.26(A) working space, ED-B-BACKUP-ENCL"),
    ClearZone(uid="2DKXS1S95A", tag="CZ-B-DS-BACKUP-ENCL",
              outline=(pt(inch(8), inch(379.625)), pt(inch(14), inch(379.625)),
                       pt(inch(14), inch(398)), pt(inch(8), inch(398))),
              bottom=inch(0), top=inch(96.875),
              purpose="NEC 110.26(E) dedicated space, ED-B-BACKUP-ENCL",
              except_tags=("ED-B-BACKUP-ENCL", "CD-B-DATA-CHASE", "CD-B-INV-BACKUP",
                           "CD-B-INV-PANEL", "CD-B-SPARE-CHASE", "ED-B-ALARM-RELAY-CO",
                           "ED-B-ALARM-RELAY-SMOKE", "CD-M-DATA-ENTRY")),
]

# PV rapid shutdown, outdoors on the main storey.
MAIN_DEVICES = [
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
]

# PV dc SPD at the array box and the array's down-lead.
ATTIC_GROUNDING = [
    # Hung dome-down from ED-A-PV-JB's bottom knockout, centred under the box (the MNSPD
    # mounts only by its 1/2" nipple): nipple tip at the box's 263 3/4" underside, dome to
    # 259 5/16". It shares the box's derived block (overlapping blocks merge, #142).
    ElectricalDevice(uid="XQ69SAWHP0", tag="ED-A-PV-SPD", kind=DeviceKind.SPD, type_ref="ED-T-SPD-PV",
                     mount=Mount(kind=MountKind.WALL, elevation=inch(19.325)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-A-N2B", face="right", distance_from_start=inch(94),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
    # Aluminium (never copper on the Galvalume skin) on seam clips from SP-A-PV-W9 north to
    # the rake, down the rake and the NW corner trim to 18" above grade. On the panel face
    # (342"), over the gable top: it never crosses the wall (decision #142), and over the radon strap's block. Confirm the PVKIT's
    # UL 2703 module-to-rail bonding before relying on the array as one conductor.
    BondingConductor(uid="BA06162ZG0", tag="BC-A-PV-DOWN", role="down_lead", from_ref="SP-A-PV-W9",
                     to_ref="BC-B-PV-TAIL", size="1/0", material="aluminum",
                     path=(pt(inch(168), inch(401)), pt(inch(168), inch(438)),
                           pt(inch(-6), inch(438)), pt(inch(-6), inch(438))),
                     elevations=(inch(342), inch(342), inch(252.5), inch(-16))),
    # Bimetallic transition at -16" (18" above grade), then bare Cu to GE-B-ROD-1.
    BondingConductor(uid="4W5T38PB50", tag="BC-B-PV-TAIL", role="down_lead", from_ref="BC-A-PV-DOWN",
                     to_ref="GE-B-ROD-1", size="2",
                     path=(pt(inch(-6), inch(438)), pt(inch(-6), inch(438)),
                           pt(inch(-31), inch(412))),
                     elevations=(inch(-16), inch(-58), inch(-58))),
]
