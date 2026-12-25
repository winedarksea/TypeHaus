# haus: editable
# The backup enclosure's switching gear (ED-B-BACKUP-ENCL), declared once. The counts are
# derived from the backup-tiered circuits (takeoff/electrical.backup_component_rows).
#   * A Shelly Pro 4PM switches four circuits at 16 A each on 120 V; a larger or 2-pole
#     surplus circuit takes a contactor the relay drives (notes/backup_power.md).

from typehaus import BackupRelay, BackupStandard, BackupSupply

BACKUP_GEAR = [
    BackupStandard(uid="7ASXHRE29S", tag="BACKUP-STANDARD", relay=BackupRelay(component="Shelly Pro 4PM 4-channel DIN relay", channels=4, channel_amps=16, contactor="DIN contactor (relay-driven)"), supplies=(BackupSupply(component="24V DIN-rail power supply", basis="one 24V bus for LED backup lighting + PoE"), BackupSupply(component="DIN-rail 24V UPS module", basis="backup light/network ride-through"))),
]
