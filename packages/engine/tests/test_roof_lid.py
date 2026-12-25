"""Which heated plan has a roof for its lid (``resolve/roof_lid.py``), over two storeys.

A 40' x 14' house: a bedroom upstairs in the west half under a cold attic's flat ceiling, and
the east half open to the rafters or not.
"""

from __future__ import annotations

import pytest
from _box_plan import (
    STUD_WALL,
    WOOD,
    box_floor,
    box_library,
    box_project,
    box_roof,
    box_shell,
    box_storey,
    resolved,
)

from typehaus.library import ALL_MATERIALS
from typehaus.library.assemblies import ALL_ASSEMBLIES
from typehaus.model import (
    FollowRoof,
    JoistSpec,
    Node,
    Occupancy,
    PlanModel,
    Room,
    Wall,
    ft,
    pt,
)
from typehaus.quantities import Pitch
from typehaus.resolve.roof_lid import slope_share

_WEST = tuple(pt(ft(x), ft(y)) for x, y in ((0, 0), (20, 0), (20, 14), (0, 14)))
_WHOLE = tuple(pt(ft(x), ft(y)) for x, y in ((0, 0), (40, 0), (40, 14), (0, 14)))
_FLAT = FollowRoof(roof_ref="RF", flat_at=ft(9), flat_assembly="CAPE_ATTIC_FLOOR")


def _room(n: int, x: float, ceiling=None) -> Room:
    return Room(uid=f"RM{n:08d}", tag=f"RM-{n}", seed=pt(ft(x), ft(7)),
                occupancy=Occupancy.LIVING, **({"ceiling": ceiling} if ceiling else {}))


def _long(key: str, prefix: str, *cuts: float) -> list:
    """The storey's 40' shell with a partition across it at each of ``cuts``."""
    out = [e for part in box_shell(prefix=prefix, key=key, width=ft(40),
                                       assembly="HOUSE_WALL_2X6_WITH_ZIPR") for e in part]
    for i, x in enumerate(cuts):
        ends = [Node(uid=f"NP{key}{i}{j:06d}", tag=f"N-{prefix}P{i}{j}", position=pt(ft(x), ft(y)),
                     open_end=True)
                for j, y in enumerate((0, 14))]
        out += [*ends, Wall(uid=f"WP{key}{i:07d}", tag=f"W-{prefix}P{i}", start_node=ends[0].tag,
                            end_node=ends[1].tag, top=ft(9), assembly="EXT")]
    return out


def _house(great: Room, *upstairs, deck=_WEST, cuts=(20.0,), wing: bool = False):
    library = box_library(materials=(*ALL_MATERIALS, WOOD), assemblies=(*ALL_ASSEMBLIES, STUD_WALL))
    plan = PlanModel(project=box_project(), library=library,
                     storeys=(box_storey("main"), box_storey("upper", ft(10))))
    own = [box_roof(uid="RFW0000001", tag="RF-WING", bearing_refs=("W-M2", "W-MP0"),
                    ridge_direction="y")] if wing else []
    plan = plan.with_elements("main", (*_long("A", "M", 20.0), _room(1, 10), great, *own))
    floor = box_floor(outline=deck, joists=JoistSpec(direction="y", bearing_refs=("W-M1", "W-M3")))
    shell = [e for part in box_shell(prefix="U", key="U") for e in part] if wing \
        else _long("B", "U", *cuts)
    roof = box_roof(bearing_refs=("W-U1", "W-U3"), pitch=Pitch(9, 12))
    return resolved(plan.with_elements("upper", (*shell, floor, roof, _room(3, 10, _FLAT),
                                                 *upstairs)))


def _share(model) -> float:
    return slope_share(model, next(r for r in model.roofs if r.tag == "RF"))


@pytest.mark.parametrize("ceiling", [FollowRoof(roof_ref="RF"), None])
def test_a_great_room_below_the_roofs_storey_is_lidded_by_the_rafters(ceiling) -> None:
    # two like halves, one closed by its flat
    assert _share(_house(_room(2, 30, ceiling))) == pytest.approx(0.5, abs=0.02)


def test_a_deck_or_a_flat_over_the_great_room_closes_it() -> None:
    assert _share(_house(_room(2, 30), _room(4, 30, _FLAT), deck=_WHOLE)) == 0.0


def test_a_loft_no_room_claims_between_two_heated_rooms_is_open_to_the_rafters() -> None:
    # clear of the walls, 11.54' between two rooms of 13.4'
    house = _house(_room(2, 30), _room(4, 30, _FLAT), deck=_WHOLE, cuts=(14.0, 26.0))
    assert _share(house) == pytest.approx(11.54 / 38.34, abs=0.01)


def test_a_wings_own_roof_is_the_lid_under_the_main_eave() -> None:
    assert _share(_house(_room(2, 30), wing=True)) == 0.0
