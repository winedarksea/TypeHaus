"""Every library assembly resolves, checks and takes off, authored once in one small house.

The slot an assembly takes comes from its tag (``_SLOTS``); a new assembly lands in the slot
its prefix names, or fails ``test_every_library_assembly_has_a_slot``. Exterior walls stand
round vented gable boxes (one roof assembly each); everything else stands in rows beside them.
"""

from __future__ import annotations

from functools import cache

import pytest
from _box_plan import box_library, box_plan, box_project, box_roof, box_storey, resolved

import typehaus.library as catalog
from typehaus.findings import Result
from typehaus.jurisdictions.minnesota import MN_2020
from typehaus.library.assemblies import ALL_ASSEMBLIES
from typehaus.library.transitions import GENERIC_TRANSITIONS
from typehaus.model import (
    Assembly,
    Beam,
    CrushedStoneSpec,
    Door,
    DoorType,
    EaveTrim,
    FollowRoof,
    Footing,
    FoundationWall,
    FramingSpec,
    Layer,
    LayerFunction,
    Node,
    Occupancy,
    OpeningPosition,
    PlanModel,
    Post,
    Roof,
    RoofForm,
    Room,
    Slab,
    Wall,
    ft,
    inch,
    pt,
)
from typehaus.quantities import Length, Pitch

#: Tag prefix -> slot, first match wins.
_SLOTS = (
    ("HOUSE_ROOF", "roof"), ("CAPE_ROOF", "roof"), ("GARAGE_ROOF", "roof"),
    ("DORMER_ROOF", "roof"), ("CAPE_ATTIC_FLOOR", "ceiling"),
    ("HOUSE_WALL", "exterior"), ("DORMER_WALL", "exterior"), ("GARAGE_ICF", "exterior"),
    # Free-standing, no door: a lining, a glazed screen and a veneer wythe.
    ("GLAZED_WALL", "screen"), ("BRICK_VENEER", "screen"), ("GARAGE_SEPARATION", "screen"),
    ("INT_", "partition"),
    ("FOUNDATION_WALL", "foundation"), ("GARAGE_FROST_WALL", "foundation"),
    ("RETAINING_BLOCK", "foundation"),
    ("FOOTING", "footing"), ("SLAB", "slab"), ("GARAGE_SLAB", "slab"), ("FROST_WING", "slab"),
    ("POST_", "post"), ("BEAM_", "beam"),
)
_COLD = "an unconditioned attic or garage stack, stood here round a heated room"
_LINING = "the house picks the retarder: a paint or membrane lining on this stack"
#: FAILs that say what the fixture or the house's own choices leave open.
_EXPECTED_FAILS = {
    ("code.energy_prescriptive", "DORMER_WALL_2X4_ZIP_VINYL"): _COLD,
    ("code.energy_prescriptive", "DORMER_ROOF_2X6_COLD"): _COLD,
    ("code.energy_prescriptive", "GARAGE_ROOF_TRUSS"): _COLD,
    # U-0.058 against Minnesota's U-0.057: the stack is for a warmer place.
    ("code.energy_prescriptive", "HOUSE_WALL_2X4_WITH_CI"): "not a zone 6 wall",
    ("code.MN_1309_0702_vapor_retarder", "DORMER_WALL_2X4_ZIP_VINYL"): _COLD,
    ("code.MN_1309_0702_vapor_retarder", "HOUSE_WALL_2X4_WITH_CI"): _LINING,
    # A veneer wythe's lintel is an authored angle.
    ("structural.veneer_lintel", "BRICK_VENEER_4"): "no lintel authored",
    ("code.R807_1_attic_access", "HOUSE_ROOF_TRUSS_VENTED"): "no attic hatch authored",
}


def _slot(tag: str) -> str | None:
    return next((slot for prefix, slot in _SLOTS if tag.startswith(prefix)), None)


def _tags(slot: str) -> list[str]:
    return sorted(a.tag for a in ALL_ASSEMBLIES if _slot(a.tag) == slot)


def _stack(tag: str) -> Length:
    layers = next(a for a in ALL_ASSEMBLIES if a.tag == tag).layers
    return inch(sum(layer.thickness.inches for layer in layers))


def _element_tag(tag: str) -> str:
    return f"E-{tag}"


def _build():
    elements: list = []
    uid = iter(range(1, 10_000))

    def mint(prefix: str) -> str:
        return f"{prefix}{next(uid):0{10 - len(prefix)}d}"

    def node(x: float, y: float, **fields) -> str:
        tag = f"N-{len(elements)}"
        elements.append(Node(uid=mint("ND"), tag=tag, position=pt(ft(x), ft(y)), **fields))
        return tag

    def run(cls, asm: str, x: float, y: float, length: float, **fields) -> None:
        ends = node(x, y, open_end=True), node(x + length, y, open_end=True)
        elements.append(cls(uid=mint("EL"), tag=_element_tag(asm), start_node=ends[0],
                            end_node=ends[1], assembly=asm, **fields))

    exterior, roofs, ceilings = _tags("exterior"), _tags("roof"), _tags("ceiling")
    assert len(exterior) <= 4 * len(roofs), "add a box for the new exterior walls"
    assert len(ceilings) <= len(roofs), "add a box for the new ceiling assemblies"
    boxes = []
    for i, roof_tag in enumerate(roofs):
        x = 24.0 * i
        corners = [node(x, 0), node(x + 16, 0), node(x + 16, 14), node(x, 14)]
        walls = []
        for side in range(4):
            asm = exterior[(4 * i + side) % len(exterior)]
            first = 4 * i + side < len(exterior)
            tag = _element_tag(asm) if first else f"{_element_tag(asm)}#{i}{side}"
            elements.append(Wall(uid=mint("EL"), tag=tag, start_node=corners[side],
                                 end_node=corners[(side + 1) % 4], assembly=asm, top=ft(9)))
            walls.append(tag)
        boxes.append((x, walls, roof_tag))

    openings = []
    for i, asm in enumerate(exterior + _tags("partition")):
        openings.append(Door(uid=mint("OP"), tag=f"D-{i}", host=_element_tag(asm),
                             type_ref="DT-36",
                             position=OpeningPosition(mode="centered")))
    for i, asm in enumerate(_tags("partition") + _tags("screen")):
        run(Wall, asm, 12.0 * (i % 10), -12.0 - 8.0 * (i // 10), 8, top=ft(9))
    for i, asm in enumerate(_tags("foundation")):
        x, y = 12.0 * (i % 8), 30.0 + 10.0 * (i // 8)
        run(FoundationWall, asm, x, y, 8, top_elevation=ft(0), bottom_elevation=ft(-8))
    footings = _tags("footing")
    under = [_element_tag(a) for a in _tags("foundation")]
    assert len(footings) <= len(under)
    for asm, wall in zip(footings, under, strict=False):
        stone = ({"material": "crushed_stone", "stone": CrushedStoneSpec()}
                 if "STONE_" in asm and "POLY" not in asm else {})
        elements.append(Footing(uid=mint("EL"), tag=_element_tag(asm), under=wall,
                                width=inch(20), depth=inch(8), assembly=asm, **stone))
    for i, asm in enumerate(_tags("slab")):
        x = 14.0 * i
        outline = tuple(pt(ft(a), ft(b)) for a, b in ((x, 60), (x + 10, 60), (x + 10, 70), (x, 70)))
        elements.append(Slab(uid=mint("EL"), tag=_element_tag(asm), outline=outline,
                             thickness=_stack(asm), top_elevation=ft(0), assembly=asm))
    for i, asm in enumerate(_tags("post")):
        elements.append(Post(uid=mint("EL"), tag=_element_tag(asm), position=pt(ft(6 * i), ft(80)),
                             height=ft(8), assembly=asm))
    for i, asm in enumerate(_tags("beam")):
        x = 14.0 * i
        ends = node(x, 90, open_end=True), node(x + 10, 90, open_end=True)
        elements.append(Beam(uid=mint("EL"), tag=_element_tag(asm), start_node=ends[0],
                             end_node=ends[1], top_elevation=ft(9), assembly=asm))

    roof_elements = []
    for i, (x, walls, roof_tag) in enumerate(boxes):
        roof_elements.append(Roof(
            uid=mint("RF"), tag=_element_tag(roof_tag), form=RoofForm.GABLE, pitch=Pitch(8, 12),
            bearing_refs=(walls[0], walls[2]), assembly=roof_tag, overhang=ft(1),
            ridge_direction="x", eave_trim=EaveTrim(soffit_vented=True)))
        follow = (FollowRoof(roof_ref=_element_tag(roof_tag), flat_at=ft(10),
                             flat_assembly=ceilings[i]) if i < len(ceilings) else None)
        roof_elements.append(Room(uid=mint("RM"), tag=f"RM-{i}", seed=pt(ft(x + 8), ft(7)),
                                  occupancy=Occupancy.LIVING, ceiling=follow))

    return (*elements, *openings, *roof_elements)


@cache
def _model():
    door = DoorType(tag="DT-36", width=ft(3), height=ft(6, 8))
    library = box_library(materials=catalog.ALL_MATERIALS, assemblies=ALL_ASSEMBLIES,
                          door_types=(door,), transitions=GENERIC_TRANSITIONS,
                          construction_rules=catalog.GENERIC_CONSTRUCTION_RULES)
    plan = PlanModel(project=box_project(), library=library, storeys=(box_storey(),))
    return resolved(plan.with_elements("main", _build()))


@cache
def _report():
    from typehaus.checks import run_from_model

    return run_from_model(_model(), [])


@cache
def _bom():
    from typehaus.takeoff.bom import bill_of_materials

    return bill_of_materials(_model())


def test_every_library_assembly_has_a_slot() -> None:
    assert not [a.tag for a in ALL_ASSEMBLIES if _slot(a.tag) is None]


def test_every_assembly_is_in_the_model() -> None:
    model = _model()
    walls = {w.tag: w for w in model.walls}
    solids = {s.tag for s in model.solids}
    roofs = {r.tag: r for r in model.roofs}
    assert any("ceiling-joist" in m.child_key for r in roofs.values() for m in r.members)
    for asm in ALL_ASSEMBLIES:
        tag, slot = _element_tag(asm.tag), _slot(asm.tag)
        if slot == "roof":
            assert roofs[tag].members, f"{asm.tag}: roof has no framing"
        elif slot in ("exterior", "partition", "screen", "foundation"):
            framed = any(layer.framing for layer in model.plan.library.resolve_assembly(
                asm.tag).layers)
            assert tag in walls and (walls[tag].members or not framed), f"{asm.tag}: unframed"
        elif slot != "ceiling":
            assert any(t == tag or t.startswith(f"{tag}-") for t in solids), \
                f"{asm.tag}: {slot} draws no solid"


def test_every_assembly_is_taken_off() -> None:
    """Pours and solids by their own row; every other layer's material somewhere in the order."""
    bom = _bom()
    by_solid = {row["assembly"] for row in bom["structural_solids"]}
    by_wall = {row["assembly"] for row in bom["wall_structure"]}
    ordered = {row["material"] for section in ("sheet_goods", "envelope_layers", "wall_structure")
               for row in bom[section]}
    framed = {LayerFunction.STRUCTURE, LayerFunction.AIRGAP, LayerFunction.FURRING}
    for asm in ALL_ASSEMBLIES:
        slot = _slot(asm.tag)
        if slot in ("footing", "slab", "post", "beam"):
            assert asm.tag in by_solid, f"{asm.tag}: not in structural_solids"
            continue
        if slot == "foundation":
            assert asm.tag in by_wall, f"{asm.tag}: not in wall_structure"
        layers = _model().plan.library.resolve_assembly(asm.tag).layers
        wanted = {layer.material_ref for layer in layers if layer.function not in framed}
        wanted |= {fill.material_ref for layer in layers for fill in layer.cavity_fills}
        missing = wanted - ordered
        assert not missing, f"{asm.tag}: {sorted(missing)} is in no order section"


def _assemblies_of(finding, openings: dict[str, str]) -> set[str]:
    """The library assemblies a finding's subjects stand for."""
    names = {a.tag for a in ALL_ASSEMBLIES}
    found = set()
    for subject in finding.element_tags:
        subject = openings.get(subject, subject)
        found.add(subject.split("#")[0].removeprefix("E-"))
    return found & names


def test_no_fail_comes_from_an_assembly() -> None:
    openings = {o.tag: o.host for o in _build() if isinstance(o, Door)}
    bad = [f"{asm}: {f.check_id}: {f.message}" for f in _report().findings
           if f.result is Result.FAIL for asm in _assemblies_of(f, openings)
           if (f.check_id, asm) not in _EXPECTED_FAILS]
    assert not bad, "\n".join(sorted(bad))


def _ceiling_fill(model) -> dict:
    from typehaus.takeoff.envelope import envelope_layer_takeoff

    return {(row["material"], row["thickness_in"]): row["net_area_sqft"]
            for row in envelope_layer_takeoff(model) if row["scope"] == "roof ceiling"}


def _capped(roof_assembly: str):
    """The 20' x 14' box in one room, its ceiling flat at 10' under an 8:12 gable."""
    follow = FollowRoof(roof_ref="RF", flat_at=ft(10), flat_assembly="CAPE_ATTIC_FLOOR")
    library = box_library(materials=catalog.ALL_MATERIALS, assemblies=ALL_ASSEMBLIES)
    return resolved(box_plan(
        box_roof(assembly=roof_assembly, pitch=Pitch(8, 12)),
        Room(uid="RM00000001", tag="RM-1", seed=pt(ft(10), ft(7)), occupancy=Occupancy.LIVING,
             ceiling=follow), library=library, assembly="HOUSE_WALL_2X6_WITH_ZIPR"))


def test_a_flat_ceiling_orders_its_insulation_once() -> None:
    cape = _capped("CAPE_ROOF_2X12_VENTED")
    fill = _ceiling_fill(cape)
    # The finished slope is (11.25 + 3.75) x sqrt(1 + (8/12)^2) = 18.03" under the deck, so it
    # clears 10' for (177.29 - 138.03) / (8/12) = 58.9" each side of the ridge, over a room
    # 231.56" long: 189.4 sf, in the joist bays and again over them.
    assert fill["blown-fiberglass", 5.5] == fill["blown-fiberglass", 9.5] == 189.4
    # Rafter batts only on the slopes below the flat: 168" - 2 x 58.9" = 50.2" of run on 20',
    # 83.7 sf x sqrt(1 + (8/12)^2) = 100.6 sf (336.5 sf over the whole slope before).
    assert fill["fiberglass-r38c-kraft", 9.75] == pytest.approx(100.6, abs=0.2)
    # Drawn the same: no batt's top above the flat's 10' and the 11 1/4" rafter's plumb depth.
    (batt,) = (s for s in cape.solids if s.tag.startswith("INSUL-RF"))
    assert batt.z1_m < ft(10).meters + inch(11.25 * 1.2019 + 4).meters
    # A truss's own fill already lies over the flat.
    assert {material for material, _ in _ceiling_fill(_capped("HOUSE_ROOF_TRUSS_VENTED"))} \
        == {"blown-cellulose"}


def test_house_roof_is_vented_when_authored_as_its_docstring_says() -> None:
    from typehaus.checks import run_from_model

    trim = EaveTrim(soffit_vented=True, soffit_material="vinyl-soffit-vented",
                    soffit_thickness=inch(0.25), ridge_vent_nfva_in2_per_ft=18.0)
    room = Room(uid="RM00000001", tag="RM-1", seed=pt(ft(10), ft(7)), occupancy=Occupancy.LIVING,
                ceiling=FollowRoof(roof_ref="RF"))
    library = box_library(materials=catalog.ALL_MATERIALS, assemblies=ALL_ASSEMBLIES)
    model = resolved(box_plan(box_roof(assembly="HOUSE_ROOF", eave_trim=trim), room,
                              library=library, assembly="HOUSE_WALL_2X6_WITH_ZIPR"))
    checks = ("code.R806_2_attic_ventilation", "code.R806_3_vent_space",
              "code.R806_5_unvented_roof", "code.energy_prescriptive")
    found = [(f.check_id, f.result, f.message) for f in
             run_from_model(model, [], only=checks).findings if "HOUSE_WALL" not in f.message]
    assert not [row for row in found if row[1] in (Result.FAIL, Result.UNKNOWN)], found
    assert {cid for cid, result, _ in found if result is Result.PASS} >= set(checks[:2])


def _cold_attic(assembly: str = "CAPE_ATTIC_FLOOR", flat_ft: float = 9.0):
    """The box under bare 2x10 rafters at 9:12, its flat ceiling at the plates or 10' up."""
    rafters = Assembly(tag="COLD", layers=(
        Layer(name="rafter", material_ref="spf", thickness=inch(9.25),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x10")),
        Layer(name="roofing", material_ref="asphalt-shingle", thickness=inch(0.25),
              function=LayerFunction.CLADDING)))
    follow = FollowRoof(roof_ref="RF", flat_at=ft(flat_ft), flat_assembly=assembly or None)
    library = box_library(materials=catalog.ALL_MATERIALS, assemblies=(*ALL_ASSEMBLIES, rafters))
    return resolved(box_plan(
        box_roof(assembly="COLD", pitch=Pitch(9, 12)),
        Room(uid="RM00000001", tag="RM-1", seed=pt(ft(10), ft(7)), occupancy=Occupancy.LIVING,
             ceiling=follow), library=library, assembly="HOUSE_WALL_2X6_WITH_ZIPR"))


@pytest.mark.parametrize(("assembly", "flat_ft", "rows"), [
    ("CAPE_ATTIC_FLOOR", 9.0, {("CAPE_ATTIC_FLOOR", "pass")}),
    ("CAPE_ATTIC_FLOOR", 10.0, {("CAPE_ATTIC_FLOOR", "pass"), ("COLD", "fail")}),
    ("", 9.0, {("COLD", "fail")}),
])
def test_a_cold_attics_roof_is_graded_only_where_no_insulated_flat_closes_the_room(
        assembly: str, flat_ft: float, rows: set) -> None:
    from typehaus.checks.building_science.roof_parts import roof_parts
    from typehaus.checks.code.mn_energy import evaluate_envelope

    model = _cold_attic(assembly, flat_ft)
    lid = {(r.component, r.verdict)
           for r in evaluate_envelope(model, model.plan, MN_2020.climate) if r.role == "roof"}
    assert lid == rows
    # The heat load is charged across the same surfaces.
    assert {part.assembly for part in roof_parts(model, model.roofs, None)} \
        == {component for component, _ in rows}
    if rows == {("CAPE_ATTIC_FLOOR", "pass")}:  # 231.56" x 159.56", less 2.1" a side at the seats
        (part,) = roof_parts(model, model.roofs, None)
        assert part.area_ft2 == pytest.approx(249.8, abs=0.1)
        assert sum(_ceiling_fill(model).values()) == pytest.approx(2 * part.area_ft2, abs=0.2)
