"""A two-storey house for the rules every house must keep, whatever it designs.

A 24' x 16' rainscreen shell (``HOUSE_WALL_2X6_WITH_ZIPR``) stacked twice. On the ground
floor the east wall is face-fastened lap siding and one north wall has an air gap behind its
furring; a partition splits two rooms, each with a floor-heat zone. A toilet and a vanity
hosted on walls, a window, a raised-sill door and a cased opening.
"""

from __future__ import annotations

from functools import cache

from _box_plan import box_library, box_project, box_storey, resolved

import typehaus.library as catalog
from typehaus.library.placeables.fixtures import TOILET, VANITY
from typehaus.model import (
    Door,
    Fixture,
    FloorHeat,
    Layer,
    LayerFunction,
    Location,
    Mount,
    Node,
    Occupancy,
    OpeningPosition,
    PlanModel,
    Room,
    RoughOpening,
    Wall,
    WallAttachment,
    Window,
    ft,
    inch,
    pt,
)

EXT, INT = "HOUSE_WALL_2X6_WITH_ZIPR", "INT_2X4_PARTITION_HALF"
#: Lap siding straight on the sheathing: cladding, but no cavity behind it.
DIRECT = "HOUSE_WALL_2X6_ZIP_VINYL"
#: The ZIP-R wall with 1/2" of air behind its furring: the cavity is both.
GAPPED = "EXT_GAPPED"


def _hosted(wall: str, along, face: str = "left") -> Location:
    return Location(attachment=WallAttachment(wall_ref=wall, face=face,
                                              distance_from_start=along))


def _at(node: str, offset) -> OpeningPosition:
    return OpeningPosition(mode="from_node", node=node, offset=offset)


def _gapped():
    base = catalog.HOUSE_WALL_2X6_WITH_ZIPR
    stud, sheathing, furring, cladding = base.layers
    gap = Layer(name="vent-gap", material_ref="air-barrier", thickness=inch(0.5),
                function=LayerFunction.AIRGAP)
    return base.model_copy(update={"tag": GAPPED,
                                   "layers": (stud, sheathing, gap, furring, cladding)})


def invariant_library():
    return box_library(
        materials=catalog.ALL_MATERIALS,
        assemblies=(catalog.HOUSE_WALL_2X6_WITH_ZIPR, catalog.HOUSE_WALL_2X6_ZIP_VINYL,
                    catalog.INT_2X4_PARTITION_HALF, _gapped()),
        fixture_types=(TOILET, VANITY), door_types=catalog.ALL_DOOR_TYPES,
        window_types=catalog.WINDOW_TYPES_16_INCH_MODULE)


def _shell(storey: str, swap: dict[str, str] | None = None) -> list:
    """The ring, its south and north walls split where the partition tees in."""
    corners = {"SW": (0, 0), "MS": (14, 0), "SE": (24, 0), "NE": (24, 16), "MN": (14, 16),
               "NW": (0, 16)}
    sides = (("S1", "SW", "MS"), ("S2", "MS", "SE"), ("E", "SE", "NE"), ("N1", "NE", "MN"),
             ("N2", "MN", "NW"), ("W", "NW", "SW"))
    below = {"upper": "main"}.get(storey)
    return [
        *(Node(uid=f"N{key}{storey:X<7}"[:10].upper(), tag=f"N-{key}-{storey}",
               position=pt(ft(x), ft(y))) for key, (x, y) in corners.items()),
        *(Wall(uid=f"W{side}{storey:X<7}"[:10].upper(), tag=f"W-{side}-{storey}",
               start_node=f"N-{a}-{storey}", end_node=f"N-{b}-{storey}", top=ft(9),
               assembly=(swap or {}).get(side, EXT),
               stacks_on=f"W-{side}-{below}" if below else None)
          for side, a, b in sides)]


@cache
def invariant_model():
    """Resolved once per worker; read only."""
    partition = Wall(uid="WMID000001", tag="W-MID", start_node="N-MS-main",
                     end_node="N-MN-main", assembly=INT, top=ft(9))
    openings = (
        Window(uid="WIN0000001", tag="WIN-1", host="W-S1-main", type_ref="WT-3048",
               position=_at("N-SW-main", ft(4)), sill_height=ft(3)),
        Door(uid="DOOR000001", tag="D-RAISED", host="W-N2-main", type_ref="DT-INT-SWING36",
             position=_at("N-MN-main", ft(4)), sill_height=ft(1)),
        RoughOpening(uid="CASED00001", tag="CO-1", host="W-MID", width=ft(3), height=ft(7),
                     position=_at("N-MS-main", ft(6))),
    )
    rooms = (
        Room(uid="RMWEST0001", tag="RM-W", seed=pt(ft(6), ft(8)),
             occupancy=Occupancy.BATHROOM),
        Room(uid="RMEAST0001", tag="RM-E", seed=pt(ft(19), ft(8)), occupancy=Occupancy.LIVING),
    )
    items = (
        Fixture(uid="FXTOIL0001", tag="FX-WC", type_ref=TOILET.tag, room="RM-W",
                location=_hosted("W-W-main", ft(4)), mount=Mount()),
        Fixture(uid="FXVAN00001", tag="FX-VAN", type_ref=VANITY.tag, room="RM-E",
                location=_hosted("W-MID", ft(10), "right"), mount=Mount()),
        FloorHeat(uid="FHWEST0001", tag="FH-W", room_ref="RM-W"),
        FloorHeat(uid="FHEAST0001", tag="FH-E", room_ref="RM-E"),
    )
    plan = PlanModel(project=box_project(), library=invariant_library(),
                     storeys=(box_storey("main"), box_storey("upper", elevation=ft(10))))
    ground = _shell("main", swap={"E": DIRECT, "N1": GAPPED})
    plan = plan.with_elements("main", (*ground, partition, *openings, *rooms, *items))
    return resolved(plan.with_elements("upper", _shell("upper")))
