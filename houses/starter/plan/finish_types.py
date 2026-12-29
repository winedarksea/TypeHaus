"""Types only the finished basement uses. NOT ``# haus: editable``: type rows."""

from __future__ import annotations

from typehaus import FurnitureType, ShowerEnclosure, inch
from typehaus.library import STANDARD_DOOR_TYPES
from typehaus.library.placeables import SHOWER_60X32_RIGHT

from plan import mep_types

DOOR_TYPES = tuple(
    t.model_copy(update={"tag": "DT-INT-LOUVRE32", "name": "32 in. full-louvre interior door"})
    for t in STANDARD_DOOR_TYPES if t.tag == "DT-INT-SWING32") + tuple(
    # 3/4" under the bedroom door: its one supply has to get out (mep.door_transfer_air).
    t.model_copy(update={"tag": "DT-INT-SWING30-SC-CUT34", "undercut": inch(0.75),
                         "name": "30 in. solid-core door, 3/4 in. undercut"})
    for t in STANDARD_DOOR_TYPES if t.tag == "DT-INT-SWING30-SC")

FURNITURE_TYPES = (
    FurnitureType(tag="FURN-GYM-TREADMILL", name="Folding treadmill",
                  footprint=(inch(34), inch(72)), height=inch(55), plan_symbol="treadmill",
                  source="Generic envelope; not product-specific."),
    FurnitureType(tag="FURN-GYM-BENCH", name="Weight bench and dumbbell rack",
                  footprint=(inch(60), inch(48)), height=inch(36),
                  source="Generic envelope; not product-specific."),
)

# The bath's: a curtain, as every shower in the house.
FIXTURE_TYPES = (
    SHOWER_60X32_RIGHT.model_copy(update={"shower_enclosure": ShowerEnclosure(
        kind="curtain", entry_edge="-y", clear_opening=inch(57))}),
)
REGISTER_TYPES = tuple(
    t.model_copy(update={"tag": "REG-T-ERV-EXH-CEIL-2X10",
                         "name": "ERV stale-air ceiling grille, 2 1/4 x 10, on a 4 in. boot"})
    for t in mep_types.REGISTER_TYPES if t.tag == "REG-T-ERV-EXH-FLOOR-2X10")
