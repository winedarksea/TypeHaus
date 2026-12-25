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
from _helpers import check_context

from typehaus.checks.building_science.condensation import (
    assess_surface,
    conditioned_envelope_surfaces,
)
from typehaus.checks.building_science.roof_parts import roof_parts
from typehaus.checks.code.mn_energy import evaluate_envelope
from typehaus.checks.code.unvented_roof import unvented_roof_insulation
from typehaus.emit.draw.detail_layers import layer_callouts
from typehaus.emit.draw.section import build_section
from typehaus.emit.draw.section_cuts import _slice
from typehaus.library import ALL_MATERIALS
from typehaus.library.assemblies import ALL_ASSEMBLIES
from typehaus.model import (
    FollowRoof,
    JoistSpec,
    Layer,
    LayerFunction,
    Node,
    Occupancy,
    PlanModel,
    Room,
    Wall,
    ft,
    inch,
    pt,
)
from typehaus.quantities import Pitch
from typehaus.resolve.roof_lid import built_assemblies, rafter_fill_share, slope_share
from typehaus.takeoff.envelope import envelope_layer_takeoff
from typehaus.takeoff.sheet_goods import sheet_goods_takeoff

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


def _house(great: Room, *upstairs, deck=_WEST, cuts=(20.0,), wing: bool = False,
           assembly: str = "EXT", ceiling_below=()):
    library = box_library(materials=(*ALL_MATERIALS, WOOD), assemblies=(*ALL_ASSEMBLIES, STUD_WALL))
    plan = PlanModel(project=box_project(), library=library,
                     storeys=(box_storey("main"), box_storey("upper", ft(10))))
    own = [box_roof(uid="RFW0000001", tag="RF-WING", bearing_refs=("W-M2", "W-MP0"),
                    ridge_direction="y")] if wing else []
    plan = plan.with_elements("main", (*_long("A", "M", 20.0), _room(1, 10), great, *own))
    floor = box_floor(outline=deck, ceiling_below=ceiling_below,
                      joists=JoistSpec(direction="y", bearing_refs=("W-M1", "W-M3")))
    shell = [e for part in box_shell(prefix="U", key="U") for e in part] if wing \
        else _long("B", "U", *cuts)
    roof = box_roof(bearing_refs=("W-U1", "W-U3"), pitch=Pitch(9, 12), assembly=assembly)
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


def test_rafters_over_an_insulated_attic_floor_get_no_batts_and_sound_batts_stay() -> None:
    """Owner, 2026-12-25: attic insulation on the main ceiling means none in the rafters."""
    sound = Layer(name="sound", material_ref="fiberglass", thickness=inch(5.5),
                  function=LayerFunction.INSULATION)
    model = _house(_room(2, 30), _room(4, 30, _FLAT), deck=_WHOLE, ceiling_below=(sound,),
                   assembly="CAPE_ROOF_2X12_VENTED")
    over = {row["material"] for row in envelope_layer_takeoff(model)
            if row["scope"] == "roof ceiling"}
    assert over == {"blown-fiberglass"}
    assert not [s.tag for s in model.solids if s.tag.startswith("INSUL-RF")]
    (batts,) = [row for row in sheet_goods_takeoff(model) if row["material"] == "fiberglass"]
    assert batts["net_area_sqft"] > 400.0


def test_rafters_over_sound_batts_alone_keep_theirs() -> None:
    sound = Layer(name="sound", material_ref="fiberglass", thickness=inch(5.5),
                  function=LayerFunction.INSULATION)
    model = _house(_room(2, 30), _room(4, 30), deck=_WHOLE, ceiling_below=(sound,),
                   assembly="CAPE_ROOF_2X12_VENTED")
    roof = next(r for r in model.roofs if r.tag == "RF")
    # The east half, which has only sound batts under its floor, and the strip along the west
    # half's eaves where the finished slope is still below its flat.
    assert rafter_fill_share(model, roof) == pytest.approx(0.53, abs=0.01)


#: A flat of bare joists: it closes the room and insulates nothing.
_BARE = FollowRoof(roof_ref="RF", flat_at=ft(9), flat_assembly="EXT")


def _two_flats(other: FollowRoof):
    """Two bedrooms upstairs under one roof: the west flat insulated, the east ``other``."""
    model = _house(_room(2, 30), _room(4, 30, other), deck=_WHOLE,
                   assembly="CAPE_ROOF_2X12_VENTED")
    return model, next(r for r in model.roofs if r.tag == "RF")


def _leader(model, x_ft: float):
    """The rafters' label on a section across the ridge."""
    scene = build_section(model, _slice(9, "X", "y", ft(x_ft).meters))
    (found,) = [c for c in layer_callouts(model, scene.nodes, None) if "rafters" in c.text]
    return found


def test_every_reader_empties_the_rafters_only_over_the_insulated_flat() -> None:
    model, roof = _two_flats(_BARE)
    # The east half keeps its fill, and the strip along the west eaves below its flat.
    assert rafter_fill_share(model, roof) == pytest.approx(0.53, abs=0.01)
    (batts,) = [s for s in model.solids if s.tag.startswith("INSUL-RF")]
    assert max(x for x, _y in batts.outline) > ft(39).meters
    west, east = _leader(model, 10), _leader(model, 30)
    assert "batt" in west.text and "batt" in east.text
    assert west.shape.area < 0.2 * east.shape.area  # the west label points at the eaves alone
    # the rafters are the east room's lid, its bare flat nobody's
    lids = {"CAPE_ROOF_2X12_VENTED", "CAPE_ATTIC_FLOOR"}
    assert {r.component for r in evaluate_envelope(model, model.plan, None)
            if r.role == "roof"} == lids
    assert {p.assembly for p in roof_parts(model, [roof], None)} == lids


def test_every_reader_empties_a_roof_its_insulated_flats_close() -> None:
    model, roof = _two_flats(_FLAT)
    assert rafter_fill_share(model, roof) == 0.0
    (built,) = built_assemblies(model, roof)
    assert not any(layer.cavity_fills for layer in built.layers)
    assert not [s for s in model.solids if s.tag.startswith("INSUL-RF")]
    assert "batt" not in _leader(model, 30).text
    ctx = check_context(model=model, profile="mn-2020")
    walked = {s.assembly_tag: assess_surface(ctx, s) for s in conditioned_envelope_surfaces(ctx)}
    assert "CAPE_ATTIC_FLOOR" in walked and "CAPE_ROOF_2X12_VENTED" not in walked
    (finding,) = unvented_roof_insulation(ctx)  # this roof has no vent, and now no foam either
    assert finding.result.value == "fail" and "over an insulated flat" in finding.message
