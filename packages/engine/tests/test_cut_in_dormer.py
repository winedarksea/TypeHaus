"""A cut-in dormer on a rafter roof (decision #160): hole, valleys, junctions, opening, flashing.

The box (``_box_house.py``) takes a 12:12 2x12 rafter roof bearing east and west and a 5'
gable dormer on the west slope, framed as an R802.9 opening in the host's rafters. Its walls
are vinyl-sided, so the cheeks take a roof-line J where they meet the shingles.
"""

from __future__ import annotations

import copy
import math
from dataclasses import replace
from types import SimpleNamespace

import pytest
from _box_house import BOX_MAIN
from _helpers import HOUSES, check_context, copy_house

from typehaus.checks.registry import run_checks
from typehaus.findings import Result
from typehaus.source.loader import load_plan
from typehaus.takeoff.roofing import roofing_rows

_ROOFS = '''
ROOFS = [
    Roof(tag="RF-MAIN", form=RoofForm.GABLE, pitch=Pitch(12, 12), bearing_refs=("W-102", "W-104"),
         assembly="CAPE_ROOF_2X12_VENTED", overhang=inch(12), ridge_direction="y",
         ridge_seat="board"),
    Roof(tag="RF-DM", form=RoofForm.GABLE, pitch=Pitch(12, 12), bearing_refs=("W-DM-S", "W-DM-N"),
         assembly="CAPE_ROOF_2X12_VENTED", overhang=inch(12), ridge_direction="x",
         ridge_seat="board"),
]
DORMERS = [
    Dormer(tag="DM-W", host_roof="RF-MAIN", roof="RF-DM", front_wall=("W-DM-F", "W-DM-FE"),
           cheek_walls=("W-DM-S", "W-DM-N")),
]
ROOFING = [
    RoofingStandard(tag="ROOFING-STANDARD", ice_barrier_material="roof-adhered-asphalt-ht",
                    starter_strip_material="asphalt-starter-strip",
                    ridge_vent_material="shingle-ridge-vent",
                    nail_material="roofing-nail-galvanized", ridge_vent_nfa_in2_per_ft=18.0,
                    baffle_nfa_in2_per_bay=14.3, apron_wall_leg=inch(5), apron_roof_leg=inch(4),
                    flashing_material="aluminum-coil-prefinished",
                    valley_lining_material="steel-valley-24ga-prefinished",
                    valley_lining_metal="galvanized_steel", valley_lining_thickness_in=0.0239,
                    valley_lining_width=inch(24), valley_ice_band_width=inch(36),
                    source="test"),
]
'''
_NODES = '''    Node(tag="N-DM-F1", position=pt(ft(2), ft(7, 6))),
    Node(tag="N-DM-FC", position=pt(ft(2), ft(10))),
    Node(tag="N-DM-F2", position=pt(ft(2), ft(12, 6))),
    Node(tag="N-DM-B1", position=pt(ft(6, 6), ft(7, 6)), open_end=True),
    Node(tag="N-DM-B2", position=pt(ft(6, 6), ft(12, 6)), open_end=True),
]'''
_WALL = 'assembly="HOUSE_WALL_2X6_ZIP_VINYL"'
_WALLS = f'''    Wall(tag="W-DM-F", start_node="N-DM-F1", end_node="N-DM-FC", {_WALL},
         alignment=face("stud-ext"), base_elevation=inch(132), top=ToRoof(roof_ref="RF-DM")),
    Wall(tag="W-DM-FE", start_node="N-DM-FC", end_node="N-DM-F2", {_WALL},
         alignment=face("stud-ext"), base_elevation=inch(132), top=ToRoof(roof_ref="RF-DM")),
    Wall(tag="W-DM-S", start_node="N-DM-F1", end_node="N-DM-B1", {_WALL},
         base_elevation=inch(132), top=inch(48), structural_role=StructuralRole.BEARING),
    Wall(tag="W-DM-N", start_node="N-DM-B2", end_node="N-DM-F2", {_WALL},
         base_elevation=inch(132), top=inch(48), structural_role=StructuralRole.BEARING),
]'''


def _box_with_dormer(tmp_path, nodes: str = _NODES):
    from typehaus.source.fmt import fmt_house

    dst = copy_house(HOUSES / "empty", tmp_path / "box")
    main = BOX_MAIN.replace("from typehaus import (", "from typehaus import (Dormer, Pitch, "
                            "Roof, RoofForm, RoofingStandard, StructuralRole, ToRoof, face, ")
    main = main.replace("ft(20))),\n]", "ft(20))),\n" + nodes, 1)
    main = main.replace("top=ft(9)),\n]", "top=ft(9)),\n" + _WALLS, 1)
    (dst / "plan/storeys/main.py").write_text(main + _ROOFS)
    shared = dst / "plan/assemblies.py"  # this house states its own roofing standard
    shared.write_text(shared.read_text().replace(", ROOFING_ASPHALT_SHINGLE]", "]"))
    assemblies = dst / "plan/assemblies.py"
    assemblies.write_text(assemblies.read_text().replace(
        "from library import (", "from library import (CAPE_ROOF_2X12_VENTED, "
        "HOUSE_WALL_2X6_ZIP_VINYL,") + "ASSEMBLIES = [*ASSEMBLIES, CAPE_ROOF_2X12_VENTED, "
        "HOUSE_WALL_2X6_ZIP_VINYL]\n")
    manifest = dst / "plan/manifest.py"
    manifest.write_text(manifest.read_text().replace(
        "*placeables.MAIN_PLACEABLES]",
        "*placeables.MAIN_PLACEABLES, *main.ROOFS, *main.DORMERS, *main.ROOFING]"))
    fmt_house(dst)
    result = load_plan(dst)
    assert result.plan is not None, [f.message for f in result.findings]
    return check_context(plan=result.plan)


@pytest.fixture(scope="module")
def ctx(tmp_path_factory):
    return _box_with_dormer(tmp_path_factory.mktemp("cut_in"))


_IDS = ("integrity.dormer", "structural.roof_opening_framing",
        "code.R905_2_8_2_valley_lining", "code.R903_2_1_wall_roof_flashing",
        "integrity.siding_roof_clearance")


@pytest.fixture(scope="module")
def results(ctx):
    out: dict[str, list] = {}
    for finding in run_checks(ctx, only=_IDS).findings:
        out.setdefault(finding.check_id, []).append(finding)
    return out


def _roof(ctx, tag):
    return next(r for r in ctx.model.roofs if r.tag == tag)


def _with(ctx, **changes):
    model = copy.copy(ctx.model)
    for name, value in changes.items():
        setattr(model, name, value)
    return replace(ctx, model=model)


def test_dormer_cuts_one_hole_and_two_valleys(ctx) -> None:
    host, dormer = _roof(ctx, "RF-MAIN"), _roof(ctx, "RF-DM")
    assert sum(len(p.holes) for p in host.planes) == 1
    assert dormer.host_roof == "RF-MAIN" and dormer.clip_planes
    kinds = sorted(j.kind for j in host.junctions)
    assert kinds == ["headwall", "headwall", "sidewall", "sidewall", "valley", "valley"]
    # Each front-wall half takes its own stretch of the apron.
    assert {j.wall for j in host.junctions if j.kind == "headwall"} == {"W-DM-F", "W-DM-FE"}
    # Both valleys run from the cheek line up to the apex on the dormer ridge.
    apex = {tuple(round(v, 4) for v in max(j.p0, j.p1, key=lambda p: p[2]))
            for j in host.junctions if j.kind == "valley"}
    assert len(apex) == 1 and abs(next(iter(apex))[2] - dormer.ridge_z_m) < 1e-3


def test_opening_is_framed_in_the_rafters(ctx) -> None:
    from typehaus.resolve.framing.roof_opening import _hole

    (record,) = ctx.model.roof_openings
    assert (record.dormer, record.host_roof) == ("DM-W", "RF-MAIN")
    keys = {m.child_key.rsplit("-", 1)[0] for m in _roof(ctx, "RF-MAIN").members
            if m.child_key.startswith("opening-")}
    assert keys == {"opening-DM-W-header", "opening-DM-W-trimmer-lo", "opening-DM-W-trimmer-hi"}
    host = _roof(ctx, "RF-MAIN")
    assert _hole(host, "DM-W")[1] is not None and _hole(host, "DM-OTHER") == (None, None)


def test_the_header_stands_upslope_on_either_side_of_the_ridge(ctx, tmp_path) -> None:
    """On the east slope the eave is the high coordinate; the header used to land there."""
    from typehaus.resolve.framing.roof_opening import _hole

    west = _NODES  # mirrored about the box's middle, x = 10'
    east = _box_with_dormer(tmp_path, west.replace("ft(2)", "ft(18)")
                            .replace("ft(6, 6)", "ft(13, 6)"))
    for house, up in ((ctx, 1), (east, -1)):
        host = _roof(house, "RF-MAIN")
        xs = [p[0] for p in _hole(host, "DM-W")[1]]
        edge = max(xs) if up > 0 else min(xs)
        parts = {m.child_key: m for m in host.members}
        assert up * (parts["opening-DM-W-header-0"].p0[0] - edge) == pytest.approx(0.75 * 0.0254)
        back = edge + up * 3 * 0.0254  # past both plies
        tails = [m for key, m in parts.items() if key.endswith("-tail")]
        assert tails and all(m.p0[0] == pytest.approx(back) for m in tails)
    assert len(_roof(east, "RF-MAIN").members) == len(_roof(ctx, "RF-MAIN").members)


@pytest.mark.parametrize("cid", _IDS)
def test_dormer_lines_pass(results, cid) -> None:
    assert results[cid] and {f.result for f in results[cid]} == {Result.PASS}, \
        [f.message for f in results[cid] if f.result is not Result.PASS]


def test_step_flashing_records_why_no_kickout(results) -> None:
    steps = [f for f in results["code.R903_2_1_wall_roof_flashing"] if "step" in f.message]
    assert len(steps) == 2 and all("no kickout" in f.message for f in steps)


def test_every_dormer_wall_faces_outdoors_however_it_is_drawn(ctx) -> None:
    """The front runs clockwise and both cheeks against it; the cladding is outside on all."""
    middle = (4.25 * 0.3048, 10.0 * 0.3048)
    for wall in (w for w in ctx.model.walls if w.tag.startswith("W-DM-")):
        def off(layer, wall=wall):
            return min(math.dist(middle, p) for p in layer.polygon)
        assert off(wall.layers[-1]) > off(wall.layers[0]), wall.tag


def test_cheek_roof_line_j_clears_the_host_roofing(ctx) -> None:
    js = [s for s in ctx.model.solids if s.category == "cladding_trim"
          and "-ROOF-LINE-RF-MAIN" in s.tag and s.tag.startswith("W-DM-")]
    assert {s.tag.split("-ROOF-LINE-")[0] for s in js} >= {"W-DM-S", "W-DM-N"}


def test_dormer_flashing_is_billed(ctx) -> None:
    rows = {r["item"]: r for r in roofing_rows(ctx.model) if r["roof"] == "RF-MAIN"}
    assert rows["valley_lining"]["quantity"] > 0 and rows["valley_ice_band"]["quantity"] > 0
    assert rows["step_flashing"]["quantity"] > 0 and rows["apron_flashing"]["quantity"] > 0


def test_unresolved_junction_is_unknown_naming_the_dormer(ctx) -> None:
    from typehaus.checks.code.residential.roof_flashing import (
        valley_lining,
        wall_roof_flashing,
    )

    bare = _with(ctx, roofs=[replace(r, junctions=()) for r in ctx.model.roofs])
    for found in (valley_lining(bare), wall_roof_flashing(bare)):
        assert [(f.result, f.element_tags) for f in found] == [(Result.UNKNOWN, ("DM-W",))]


def test_header_past_six_feet_hangs_at_each_end(ctx) -> None:
    from typehaus.checks.structural.roof_opening import roof_opening_framing
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG as config
    from typehaus.takeoff.hangers import joist_hanger_rows

    def billed(model):
        return [r["count"] for r in joist_hanger_rows(model, config.hanger_detection)
                if r["size"] == "2-2x12"]

    host = _roof(ctx, "RF-MAIN")
    longer = tuple(replace(m, length_m=2.2) if m.category == "header" else m
                   for m in host.members)
    roofs = [replace(r, members=longer) if r.tag == "RF-MAIN" else r for r in ctx.model.roofs]
    long = _with(ctx, roofs=roofs)
    (found,) = roof_opening_framing(long)
    assert found.result is Result.PASS and "a hanger at each end" in found.message
    assert billed(ctx.model) == [] and sum(billed(long.model)) == 2


def test_cheeks_on_the_rafters_are_not_graded_against_a_floor(ctx) -> None:
    """R502.4 reads a floor's joists; a cheek brought down onto the deck is still graded."""
    from typehaus.checks.structural.roof_opening import parallel_wall_support

    cheeks = {"W-DM-S", "W-DM-N"}
    storey = next(w.storey for w in ctx.model.walls if w.tag in cheeks)
    joist = replace(_roof(ctx, "RF-MAIN").members[0], category="joist", p0=(0.0, 0.0),
                    p1=(6.0, 0.0))
    outline = ((-1.0, -1.0), (8.0, -1.0), (8.0, 8.0), (-1.0, 8.0))

    def graded(joist_z1: float):
        floor = SimpleNamespace(tag="FS-T", storey=storey, direction="x", deck_outline=outline,
                                members=(replace(joist, z1_m=joist_z1),))
        return {t: f.result for f in parallel_wall_support(_with(ctx, floors=[floor]))
                for t in f.element_tags if t in cheeks}
    base = next(w.z0_m for w in ctx.model.walls if w.tag in cheeks)
    assert graded(base - 3.0) == dict.fromkeys(cheeks, Result.NOT_APPLICABLE)
    assert graded(base - 0.03) == dict.fromkeys(cheeks, Result.FAIL)


def test_dormer_adds_no_catchment_its_host_already_holds(ctx) -> None:
    from typehaus.resolve.roof_catchment import roof_catchments
    from typehaus.resolve.roof_planes import own_plan_fraction

    assert not [u for u in roof_catchments(ctx.model).uncounted if u[0] == "RF-DM"]
    assert own_plan_fraction(ctx.model, _roof(ctx, "RF-DM")) < 0.9


def test_dormer_ridge_is_a_board(ctx) -> None:
    board = [m for m in _roof(ctx, "RF-DM").members if m.connection == "ridge:board"]
    assert len(board) == 1 and board[0].category != "rafter"
