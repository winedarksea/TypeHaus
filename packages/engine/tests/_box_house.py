"""A 24' x 20' single-room box built from ``houses/empty`` — the old starter's main storey.

N-1..N-4 counter-clockwise from the origin; W-101 south (west→east), W-102 east, W-103 north,
W-104 west; D-101 and WIN-102 on W-101, WIN-103 centred on W-102; RM-Main seeded at
(12', 10') with AL-Main in it; FS-MAIN bears on W-101/W-103. Lap siding over ZIP, so a
window takes the picture-frame casing. For tests whose stations were hand-worked on that
box, now that the starter is a full Cape (AGENTS.md: the ``starter`` marker).
"""

from __future__ import annotations

from pathlib import Path

from _helpers import HOUSES, copy_house

BOX_MAIN = '''# haus: editable
from typehaus import (Alarm, AlarmKind, Door, DoorType, FloorSystem, JoistSpec, Node,
                      Occupancy, Room, Wall, Window, WindowType, centered, from_node, ft, inch,
                      pt, u_us)

DOOR_TYPES = [
    DoorType(tag="DT-EXT36", width=ft(3), height=ft(6, 8), exterior=True,
             u_factor=u_us(0.20)),
]
WINDOW_TYPES = [
    WindowType(tag="WT-3050", width=ft(3), height=ft(5),
               u_factor=u_us(0.25), shgc=0.35, vt=0.5, operation="double_hung"),
]

NODES = [
    Node(tag="N-1", position=pt(ft(0), ft(0))),
    Node(tag="N-2", position=pt(ft(24), ft(0))),
    Node(tag="N-3", position=pt(ft(24), ft(20))),
    Node(tag="N-4", position=pt(ft(0), ft(20))),
]

WALLS = [
    Wall(tag="W-101", start_node="N-1", end_node="N-2", assembly="HOUSE_WALL_2X6_WITH_ZIPR",
         top=ft(9)),
    Wall(tag="W-102", start_node="N-2", end_node="N-3", assembly="HOUSE_WALL_2X6_WITH_ZIPR",
         top=ft(9)),
    Wall(tag="W-103", start_node="N-3", end_node="N-4", assembly="HOUSE_WALL_2X6_WITH_ZIPR",
         top=ft(9)),
    Wall(tag="W-104", start_node="N-4", end_node="N-1", assembly="HOUSE_WALL_2X6_WITH_ZIPR",
         top=ft(9)),
]

OPENINGS = [
    Door(tag="D-101", host="W-101", type_ref="DT-EXT36", position=from_node("N-1", ft(3))),
    Window(tag="WIN-102", host="W-101", type_ref="WT-3050", position=from_node("N-1", ft(16)),
           sill_height=ft(2)),
    Window(tag="WIN-103", host="W-102", type_ref="WT-3050", position=centered(),
           sill_height=ft(2)),
]

ROOMS = [
    Room(tag="RM-Main", seed=pt(ft(12), ft(10)), occupancy=Occupancy.LIVING),
    Alarm(tag="AL-Main", kind=AlarmKind.COMBO, room="RM-Main"),
    FloorSystem(tag="FS-MAIN", joists=JoistSpec(member="11.875 I-joist", spacing=inch(16),
                direction="y", bearing_refs=("W-101", "W-103"))),
]
'''


def box_house(dst: Path) -> Path:
    """Write the box into ``dst`` (a fresh copy of ``houses/empty``), uids minted by fmt."""
    from typehaus.source.fmt import fmt_house

    copy_house(HOUSES / "empty", dst)
    (dst / "plan/storeys/main.py").write_text(BOX_MAIN)
    fmt_house(dst)
    return dst
