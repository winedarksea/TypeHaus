# haus: editable
from typehaus import Connector, ConnectorKind
from typehaus.model import inch, pt

# ST-SG-PORCH's 2x8 head ledger (z -6.79..-14.04, `Stair.head_ledger`) on W-SG-E1's east face,
# by the porch ledger's own Simpson letter (params/sunken_garden.py `_LEDGER_ROW`): mid-bay,
# clear of the stringer connectors, 17 5/8" apart, 2" off the board's edges, 6 7/8" off its ends.
# notes/outside_stair_ends.md.
PORCH_STAIR_ANCHORS = [
    Connector(uid="XR27MMQ3KZ", tag="CN-SG-STLDG-1", kind=ConnectorKind.ANCHOR_BOLT, size="THD50600H6SS",
              position=pt(inch(330.75), inch(-103.125)), elevation=inch(-8.79),
              connects=("ST-SG-PORCH", "W-SG-E1")),
    Connector(uid="N1C1WJQWJH", tag="CN-SG-STLDG-2", kind=ConnectorKind.ANCHOR_BOLT, size="THD50600H6SS",
              position=pt(inch(330.75), inch(-85.5)), elevation=inch(-12.04),
              connects=("ST-SG-PORCH", "W-SG-E1")),
    Connector(uid="KS4WANWQKM", tag="CN-SG-STLDG-3", kind=ConnectorKind.ANCHOR_BOLT, size="THD50600H6SS",
              position=pt(inch(330.75), inch(-67.875)), elevation=inch(-8.79),
              connects=("ST-SG-PORCH", "W-SG-E1")),
]
