"""Features no reference house uses, each on one small house: resolved, checked, taken off.

A raftered and a trussed shed, an insulated-form garage, an arched opening and knee braces.
The winder stair has its own house (``_winder_house``); the arch advisory on a framed wall
is ``test_shape_refusals``.
"""

from __future__ import annotations

import math
from functools import cache
from types import SimpleNamespace

import pytest
from _box_plan import (
    box_library,
    box_plan,
    box_project,
    box_roof,
    box_shell,
    box_storey,
    resolved,
)

import typehaus.library as catalog
from typehaus.checks import run_from_model
from typehaus.findings import Result
from typehaus.library.assemblies import ALL_ASSEMBLIES
from typehaus.library.transitions import GENERIC_TRANSITIONS
from typehaus.model import (
    Arch,
    Beam,
    Door,
    DoorType,
    EaveTrim,
    Fascia,
    FloorSystem,
    JoistSpec,
    KneeBrace,
    Node,
    PlanModel,
    Post,
    RoofForm,
    RoughOpening,
    Slab,
    ToRoof,
    from_node,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import StructuralRole, TrimKind
from typehaus.quantities import Pitch
from typehaus.resolve import resolve
from typehaus.resolve.roof_geometry import roof_height_at
from typehaus.takeoff.bom import bill_of_materials

_FRAMED = "HOUSE_WALL_2X6_WITH_ZIPR"


def _library(**fields):
    return box_library(materials=catalog.ALL_MATERIALS, assemblies=ALL_ASSEMBLIES,
                       transitions=GENERIC_TRANSITIONS,
                       construction_rules=catalog.GENERIC_CONSTRUCTION_RULES, **fields)


def _fails(model, *check_ids: str) -> list[str]:
    report = run_from_model(model, [], only=check_ids or None)
    return [f"{f.check_id} {f.element_tags}: {f.message}" for f in report.findings
            if f.result is Result.FAIL]


# --- shed roofs ---------------------------------------------------------------------------


def _shed_plan(assembly: str, overhang_ft: int = 1) -> PlanModel:
    """The 20' x 14' box under one 3:12 plane rising south to north."""
    roof = box_roof(form=RoofForm.SHED, pitch=Pitch(3, 12), assembly=assembly,
                    overhang=ft(overhang_ft), eave_trim=EaveTrim(soffit_vented=True))
    raked = {"top": ToRoof(roof_ref="RF")}
    return box_plan(roof, library=_library(), assembly=_FRAMED,
                    each={f"W-{i}": raked for i in (1, 2, 3, 4)})


@cache
def _shed(overhang_ft: int = 1):
    return resolved(_shed_plan("CAPE_ROOF_2X12_VENTED", overhang_ft))


def test_a_raftered_shed_is_framed_billed_and_drawn() -> None:
    from typehaus.emit.draw import build_roof_plan

    model = _shed()
    (roof,) = model.roofs
    (plane,) = roof.planes
    rafters = [m for m in roof.members if m.category == "rafter"]
    # Each rafter runs eave to eave, 14' plus two 1' overhangs, on the slope.
    assert [m.length_m for m in rafters] == pytest.approx(
        [ft(16).meters * (1 + 0.25 ** 2) ** 0.5] * len(rafters))
    assert len(rafters) == 16  # 20' at 16" o.c.
    walls = {w.tag: w for w in model.walls}
    depth = rafters[0].z1_m - rafters[0].z0_m
    _, rise, base = plane.equation
    for tag, y in (("W-1", ft(0)), ("W-3", ft(14))):  # each plate meets the rafter underside
        assert walls[tag].z1_m + depth == pytest.approx(rise * y.meters + base, abs=0.02)
    for tag in ("W-2", "W-4"):
        assert any(m.category == "raked_plate" for m in walls[tag].members), tag
    [row] = [r for r in bill_of_materials(model)["framing"] if r["category"] == "rafter"]
    assert (row["profile"], row["pieces"]) == ("2x12", 16)
    assert "A-ROOF" in {node.layer for node in build_roof_plan(model).nodes}


def _split_gable() -> PlanModel:
    """The box under a 6:12 gable, each end wall split at the ridge."""
    nodes, walls = box_shell(assembly=_FRAMED)
    raked = {"top": ToRoof(roof_ref="RF")}
    apexes = (Node(uid="N000000005", tag="N-E", position=pt(ft(20), ft(7))),
              Node(uid="N000000006", tag="N-W", position=pt(ft(0), ft(7))))
    halves = [wall.model_copy(update={**raked, "uid": f"W00000001{i}{j}", "tag": f"{wall.tag}{j}",
                                      "start_node": a, "end_node": b})
              for i, wall, apex in ((2, walls[1], "N-E"), (4, walls[3], "N-W"))
              for j, a, b in ((0, wall.start_node, apex), (1, apex, wall.end_node))]
    roof = box_roof(assembly="CAPE_ROOF_2X12_VENTED", eave_trim=EaveTrim(soffit_vented=True))
    plan = PlanModel(project=box_project(), library=_library(), storeys=(box_storey(),))
    return plan.with_elements("main", (*nodes, *apexes, walls[0], walls[2], *halves, roof))


@pytest.mark.parametrize(("house", "slope"), [(_shed, 3 / 12),
                                              (lambda: resolved(_split_gable()), 6 / 12)])
def test_the_walls_under_end_rafters_stop_below_them(house, slope) -> None:
    model = house()
    assert _fails(model, "structural.member_interference") == []
    plumb = inch(11.25).meters * (1 + slope ** 2) ** 0.5
    ends = [w for w in model.walls if w.top_z0_m is not None]
    assert ends
    for wall in ends:  # the top plate's high end lies on the rafter's underside
        plate = next(m for m in wall.members if m.category == "raked_plate")
        _, y = max((plate.z1_m, plate.p0), (plate.z1_end_m, plate.p1))[1]
        deck = roof_height_at(model.roofs[0], (plate.p0[0], y))
        assert max(plate.z1_m, plate.z1_end_m) == pytest.approx(deck - plumb), wall.tag


def _with_ends(assembly: str, *holes) -> PlanModel:
    """The split gable with bearing end walls of ``assembly``."""
    plan = _split_gable()
    ends = {"assembly": assembly, "structural_role": StructuralRole.BEARING}
    return plan.with_elements("main", (*(
        e.model_copy(update=ends) if e.tag in ("W-20", "W-21", "W-40", "W-41") else e
        for e in plan.elements["main"]), *holes))


def test_an_end_wall_standing_on_the_plates_starts_its_rake_clear_of_its_sole() -> None:
    """The same gable, its end walls an attic's: no knee wall, their base at 9' on the plates."""
    plan = _split_gable()
    on_plates = {"base_elevation": ft(9)}
    model = resolved(plan.with_elements("main", tuple(
        e.model_copy(update=on_plates) if e.tag in ("W-20", "W-21", "W-40", "W-41") else e
        for e in plan.elements["main"])))
    assert _fails(model, "structural.member_interference") == []
    for tag in ("W-20", "W-21", "W-40", "W-41"):
        wall = model.wall(tag)
        assert min(m.z0_m for m in wall.members) == pytest.approx(ft(9).meters), tag
        starts = sorted((min((m.z0_m, m.p0[1]), (m.z0_end_m, m.p1[1])) for m in wall.members
                         if m.category == "raked_plate"), key=lambda s: abs(s[1] - ft(7).meters))
        # Undersides 106.205" and 104.705" at the side wall, rising 1/2" an inch, meet the sole
        # plate's top (109.5") 6.59" and 9.59" in.
        assert [z for z, _ in starts] == pytest.approx([inch(109.5).meters] * 2), tag
        assert [ft(7).meters - abs(y - ft(7).meters) for _, y in starts] == pytest.approx(
            [inch(9.59).meters, inch(6.59).meters], abs=inch(0.01).meters), tag


@pytest.mark.parametrize("assembly", ["FOUNDATION_WALL_CMU_8", "GARAGE_ICF"])
def test_an_unframed_end_wall_has_no_plates_to_set_down(assembly) -> None:
    # Low jamb 54" in, the deck there at 147.28": a 140" head clears it. Framed, the plates are
    # at 134.70".
    hole = RoughOpening(uid="R000000001", tag="RO-1", host="W-20", width=ft(2), height=ft(3),
                        sill_height=inch(104), position=from_node("N-2", inch(54)))
    model = resolved(_with_ends(assembly, hole))
    assert [model.wall(t).rake_plate_drop_m for t in ("W-20", "W-21")] == [0.0, 0.0]
    assert _fails(model, "integrity.opening_fits") == []
    framed, _ = resolve(_with_ends(_FRAMED, hole))
    assert any("above the top of W-20" in line for line in _fails(framed, "integrity.opening_fits"))


def test_a_gable_tie_stands_on_the_plate_it_ties() -> None:
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.gable import gable_end_ties

    model = resolved(_split_gable())
    ends = gable_end_ties(model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.gable_end_ties)
    assert {end.wall_tag for end in ends} == {"W-20", "W-21", "W-40", "W-41"}
    for end in ends:  # the apex plate is at 149.70", the deck at 162.28"
        assert max(end.station_z_m) == pytest.approx(inch(149.703).meters, abs=1e-4)
    rows = bill_of_materials(model)["hardware"]
    located = sum(len(end.stations_m) for end in ends)
    assert sum(r["count"] for r in rows if r["role"] == "gable_end_tie") == located


def test_a_shed_is_tied_down_at_both_bearing_walls() -> None:
    assert _fails(_shed(), "structural.uplift_path_coverage") == []
    rows = bill_of_materials(_shed())["hardware"]
    assert sum(r["count"] for r in rows if r["role"] == "hurricane_tie") == 32


def test_a_shed_is_tied_down_without_an_overhang() -> None:
    assert _fails(_shed(0), "structural.uplift_path_coverage") == []


def test_a_trussed_shed_is_refused_not_framed_as_a_gable() -> None:
    _, findings = resolve(_shed_plan("HOUSE_ROOF_TRUSS_VENTED"))
    [error] = [f for f in findings if f.severity.value == "error"]
    assert "shed framed in trusses" in error.message


# --- an insulated-form garage -------------------------------------------------------------


@cache
def _icf_garage():
    """ICF walls on a thickened slab, one overhead door, a truss roof."""
    door = DoorType(tag="DT-OH", width=ft(10), height=ft(7), operation="overhead")
    outline = tuple(pt(ft(x), ft(y)) for x, y in ((0, 0), (20, 0), (20, 14), (0, 14)))
    return resolved(box_plan(
        box_roof(assembly="GARAGE_ROOF_TRUSS"),
        Door(uid="D000000001", tag="D-G", host="W-1", type_ref="DT-OH",
             position=from_node("N-1", ft(5))),
        Slab(uid="SL00000001", tag="SL-G", outline=outline, thickness=inch(8),
             top_elevation=ft(0), assembly="GARAGE_SLAB_4_STONE4"),
        library=_library(door_types=(door,)), assembly="GARAGE_ICF"))


def test_an_icf_garage_s_joints_match_the_generic_rows() -> None:
    model = _icf_garage()
    assert {c.key for c in model.conditions} == {
        "opening_perimeter:GARAGE_ICF", "wall_roof:GARAGE_ICF|GARAGE_ROOF_TRUSS"}
    assert _fails(model, "integrity.condition_coverage") == []


def test_an_icf_garage_is_poured_and_trussed() -> None:
    bom = bill_of_materials(_icf_garage())
    [pour] = bom["wall_structure"]
    # 68' of wall 9' high on a 6" core, less the 10' x 7' door.
    assert (pour["assembly"], pour["material"]) == ("GARAGE_ICF", "concrete")
    assert pour["net_area_sqft"] == pytest.approx(68 * 9 - 70, rel=0.05)
    assert any(r["category"] == "roof_truss" for r in bom["framing"])
    assert [(r["host_structure"], r["count"]) for r in bom["openings"]] == [("concrete", 1)]


def test_an_icf_garage_on_a_slab_faults_no_catalog_row() -> None:
    assert _fails(_icf_garage(), "integrity.transition_shadowed") == []


# --- an arched opening in a poured wall ---------------------------------------------------


@cache
def _holed(arched: bool):
    hole = RoughOpening(uid="R000000001", tag="RO-1", host="W-1", width=ft(3), height=ft(7),
                        position=from_node("N-1", ft(4)),
                        arch=Arch(rise=inch(8)) if arched else None)
    return resolved(box_plan(hole, library=_library(), assembly="FOUNDATION_WALL_8_INT"))


def test_an_arched_opening_is_drawn_and_ordered_as_arched() -> None:
    from typehaus.server.model_json import model_to_dict

    model = _holed(True)
    [drawn] = model_to_dict(model)["openings"]
    assert drawn["arch_rise_m"] == pytest.approx(inch(8).meters)
    [row] = bill_of_materials(model)["openings"]
    assert row["arched"] and "arched" in row["product"]
    assert _fails(model, "integrity.condition_coverage") == []


def test_the_concrete_over_an_arch_s_haunches_is_ordered() -> None:
    [arched] = bill_of_materials(_holed(True))["wall_structure"]
    [square] = bill_of_materials(_holed(False))["wall_structure"]
    # 8" rise on 36": radius (18^2 + 8^2) / 16 = 24.25", so the arch is 199.4 of its 288 in2
    # box. The other 88.6 in2 (0.6 sf, 0.4 cf in an 8" wall) is concrete.
    assert arched["net_area_sqft"] - square["net_area_sqft"] == pytest.approx(0.6)
    assert arched["volume_cuft"] - square["volume_cuft"] == pytest.approx(0.4)


def test_an_arch_s_haunches_split_over_the_bands_that_cross_it() -> None:
    from typehaus.resolve.geometry_prims import arch_haunches_m2

    hole = SimpleNamespace(width_m=2.0, height_m=5.0, arch_rise_m=1.0)  # a semicircular head
    assert arch_haunches_m2(hole) == pytest.approx(2.0 - math.pi / 2.0)
    assert arch_haunches_m2(hole, 0.0, 4.0) == 0.0  # the straight jambs
    assert (arch_haunches_m2(hole, 1.0, 4.5) + arch_haunches_m2(hole, 4.5, 9.0)
            == pytest.approx(2.0 - math.pi / 2.0))


def test_a_sheet_siding_orders_the_haunches_too() -> None:
    from typehaus.takeoff.sheet_goods import _cut_area_m2

    [hole] = _holed(True).openings
    sill = _holed(True).wall("W-1").base_ref_z_m + hole.sill_m
    pieces = [SimpleNamespace(opening_cuts=("RO-1",))]

    def cut(low_in: float, high_in: float) -> float:
        return _cut_area_m2(_holed(True), SimpleNamespace(
            pieces=pieces, z0=sill + inch(low_in).meters, z1=sill + inch(high_in).meters))

    # 36" x 84" less the 88.6 in2 beside the arc, which stands in the top 8".
    assert cut(0, 120) == pytest.approx((36 * 84 - 88.6) * 0.0254 ** 2, rel=1e-4)
    assert cut(0, 76) == pytest.approx(36 * 76 * 0.0254 ** 2)
    assert cut(90, 120) == 0.0


# --- knee braces --------------------------------------------------------------------------


@cache
def _braced_deck():
    """A 12' x 10' deck on two beams and four posts, each post kneed in along its beam."""
    corners = ((0, 0), (12, 0), (0, 10), (12, 10))
    at = [pt(ft(x), ft(y)) for x, y in corners]
    nodes = [Node(uid=f"N{i:09d}", tag=f"N-{i}", position=p, open_end=True)
             for i, p in enumerate(at)]
    posts = [Post(uid=f"PT{i:08d}", tag=f"PT-{i}", position=p, height=ft(9, 3),
                  assembly="POST_KDAT") for i, p in enumerate(at)]
    beams = [Beam(uid=f"BM{i:08d}", tag=f"BM-{i}", start_node=f"N-{2 * i}",
                  end_node=f"N-{2 * i + 1}", size="2x10", top_elevation=ft(9, 4.75),
                  bearing_refs=(f"PT-{2 * i}", f"PT-{2 * i + 1}")) for i in (0, 1)]
    ring = tuple(pt(ft(x), inch(y)) for x, y in ((0, -0.75), (12, -0.75), (12, 120.75),
                                                  (0, 120.75)))
    deck = FloorSystem(uid="FS00000001", tag="FS-DECK", service="deck", outline=ring,
                       top_elevation=ft(10), joists=JoistSpec(
                           member="2x8", direction="y", bearing_refs=("BM-0", "BM-1")))
    fascia = Fascia(uid="FC00000001", tag="TR-FASCIA", kind=TrimKind.FASCIA, path=ring,
                    top_elevation=ft(10), depth=inch(9), thickness=inch(1), material="PVC",
                    host_ref="FS-DECK")
    braces = [KneeBrace(uid=f"KB{i:08d}", tag=f"KB-{i}", position=p,
                        soffit_elevation=ft(8, 5.5), leg=ft(2), axis="x", member="2x6",
                        post_size="6x6", connector="KBS1Z",
                        connects=(f"PT-{i}", f"BM-{i // 2}")) for i, p in enumerate(at)]
    site = box_project(design_wind_speed_mph=115.0, wind_exposure="B", risk_category="II",
                       grade=ft(0))
    plan = PlanModel(project=site, library=_library(), storeys=(box_storey(),))
    return resolved(plan.with_elements("main", (*nodes, *posts, *beams, deck, fascia, *braces)))


def test_knee_braces_are_built_and_billed() -> None:
    from typehaus.server.model_json import model_to_dict

    model = _braced_deck()
    assert len(model_to_dict(model)["braces"]) == 4
    bom = bill_of_materials(model)
    [lumber] = [r for r in bom["framing"] if r["category"] == "brace"]
    assert (lumber["profile"], lumber["pieces"]) == ("2x6", 4)
    hardware = {r["role"]: r["count"] for r in bom["hardware"]}
    assert hardware["knee_brace"] == 8  # one at each end of each brace
    assert hardware["brace_through_bolt"] > 0


def test_knee_braces_are_graded() -> None:
    [finding] = [f for f in run_from_model(_braced_deck(), [],
                                           only="structural.lateral_racking").findings
                 if "KB-0" in f.element_tags]
    assert "FS-DECK" in finding.message and finding.result is not Result.FAIL
