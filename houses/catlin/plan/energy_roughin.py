# haus: editable
# The house as drawn only (no solar, no battery): the pull box standing in for the inverter and
# the space held for it and the battery. plan/energy.py composes it; notes/backup_power.md.
from typehaus import ClearZone, DeviceKind, ElectricalDevice, Mount, MountKind, deg, inch, pt
from typehaus.model import Location, WallAttachment

# Where the inverter will hang: the backup panel's 50 A feeder comes in on CD-B-INV-PANEL,
# is spliced with insulated connectors, slack left, and leaves on CD-B-INV-BACKUP. Adding the
# inverter lands those conductors on its grid and load ports.
BASEMENT_DEVICES = [
    ElectricalDevice(uid="AAJA7CDTWE", tag="ED-B-INV-PB", kind=DeviceKind.JUNCTION_BOX, type_ref="ED-T-JBOX-8X8",
                     room="RM-B-WORKSHOP", mount=Mount(kind=MountKind.WALL, elevation=inch(33)),
                     location=Location(attachment=WallAttachment(
                         wall_ref="W-B-N4", face="left", distance_from_start=inch(19.5),
                         normal_gap=inch(0), rotation_offset=deg(-180)))),
]

# Held for later: the inverter's case and the space in front of it (to 68", its top; the drain and
# ERV duct pass above), and the battery's corner with 36" in front of it.
HELD_SPACE = [
    ClearZone(uid="KYJH9XRHC8", tag="CZ-B-HELD-INV",
              outline=(pt(inch(39.5), inch(376)), pt(inch(69.5), inch(376)),
                       pt(inch(69.5), inch(423.9375)), pt(inch(39.5), inch(423.9375))),
              bottom=inch(0), top=inch(68),
              purpose="held for the future inverter and its working space",
              except_tags=("ED-B-INV-PB", "CD-B-PV-INV", "CD-B-INV-PANEL", "CD-B-INV-BACKUP",
                           "CD-B-V2H-SPARE")),
    ClearZone(uid="VG5Q94MEJ6", tag="CZ-B-HELD-BATT",
              outline=(pt(inch(72.0625), inch(376)), pt(inch(116), inch(376)),
                       pt(inch(116), inch(423.9375)), pt(inch(72.0625), inch(423.9375))),
              bottom=inch(0), top=inch(78),
              purpose="held for the future battery and its working space"),
]
