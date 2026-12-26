"""``Stair.layout="spiral"`` against the hand figures in houses/catlin/notes/spiral_stair_basis.md.

The fixture is the note's kit in a 9' storey (rise 108"), so its platform-edge headroom is
worked here: 9 risers less the 2" plate is 79 with 12 risers and 72.77 with 13.
"""

from __future__ import annotations

import dataclasses
import math

import pytest
from _floor_opening_fixtures import _deck_plan
from _helpers import check_context

from typehaus.checks.registry import run_checks
from typehaus.findings import Result
from typehaus.model import (
    DeckLayer,
    FloorOpening,
    FloorOpeningEdgeInterval,
    FloorOpeningPocketClosure,
    FloorOpeningPurpose,
    FloorSystem,
    JoistReinforcement,
    JoistSpec,
    Railing,
    SpiralDetail,
    SpiralRailSpec,
    SpiralSpec,
    Stair,
)
from typehaus.quantities import deg, ft, inch, pt
from typehaus.resolve import resolve
from typehaus.resolve.framing.roof_lines import extra_rafter_lines
from typehaus.resolve.stairs.spiral_geometry import resolve_spiral
from typehaus.takeoff.bom import bill_of_materials
from typehaus.takeoff.stair_kits import UNNAMED_KIT

RULE = "code.R311_7_10_1_spiral_stair"
BEARING = "structural.spiral_column_bearing"
CX, CY = 206, 72
_SHEET = DeckLayer(material_ref="wood", thickness=inch(0.75))


def _spec(treads=11, quadrant="nw", **fields) -> SpiralSpec:
    return SpiralSpec(**{**dict(
        center=pt(inch(CX), inch(CY)), diameter=inch(60), tread_count=treads,
        tread_angle=deg(30), column_diameter=inch(3.5), platform_quadrant=quadrant,
        platform_size=(inch(31), inch(31)), platform_thickness=inch(2),
        rail=SpiralRailSpec(baluster_gap=inch(3.9), ends="newel", platform_sides=("east",))),
        **fields})


def _plan(spec=None, *, second=(), main=(), **stair_fields):
    plan = _deck_plan()
    box = [(168, 38), (252, 38), (252, 104), (168, 104)]
    out = [e.model_copy(update={"outline": tuple(pt(inch(x), inch(y)) for x, y in box),
                                "purpose": FloorOpeningPurpose.STAIR})
           if isinstance(e, FloorOpening) else e.model_copy(update={"subfloor": _SHEET})
           for e in plan.elements["second"]]
    stair = Stair(**{**dict(
        uid="STSPIRAL01", tag="ST-1", floor_opening="FO-1", from_storey="main",
        to_storey="second", width=inch(26), layout="spiral", turn_direction="right",
        tread_thickness=inch(2), spiral=spec or _spec()), **stair_fields})
    return plan.model_copy(update={"elements": {
        **plan.elements, "main": (*plan.elements["main"], *main, stair),
        "second": (*out, *second)}})


def _errors(plan) -> list[str]:
    return [f.check_id for f in resolve(plan)[1] if f.severity.value == "error"]


def _found(ctx, *only):
    return run_checks(ctx, only=only).findings


@pytest.fixture(scope="module")
def ctx():
    return check_context(plan=_plan())


@pytest.mark.parametrize(("treads", "centre", "riser", "under"),
                         [(13, 278, 8.571, 75.14), (12, 277, 9.231, 81.08)])
def test_the_record_measures_the_notes_figures(treads, centre, riser, under):
    spiral = resolve_spiral(_spec(treads, center=pt(inch(centre), inch(74))), "right",
                            inch(26).meters, inch(121.5).meters, inch(241.5).meters)
    assert 120 / (treads + 1) == pytest.approx(riser, abs=1e-3)
    assert spiral.walkline_radius_m / .0254 == pytest.approx(13.75)
    assert spiral.walkline_depth_m / .0254 == pytest.approx(7.12, abs=0.005)
    assert spiral.walkline_square_depth_m / .0254 == pytest.approx(6.875)
    assert spiral.drawn_width_m / .0254 == pytest.approx(26.75)
    # The platform's free edge (90 degrees) stands over the nosing nine risers down.
    tread = next(n for n in range(1, treads + 1) if math.isclose(
        spiral.nosing_angle(n), 2.5 * math.pi, abs_tol=1e-9))
    assert treads + 1 - tread == 9
    assert 9 * riser - 2 == pytest.approx(under, abs=0.01)


@pytest.mark.parametrize(("turn", "quadrant", "side"), [
    ("right", "nw", "south"), ("left", "nw", "east"), ("right", "se", "north")])
def test_either_hand_climbs_into_its_platform(turn, quadrant, side):
    spiral = resolve_spiral(_spec(quadrant=quadrant), turn, inch(26).meters, 0.0, 3.0)
    assert spiral.arrival_side() == side
    assert spiral.nosing_angle(12) == pytest.approx(spiral.arrival_angle)
    # The last tread lies outside the platform, against its arrival edge.
    from shapely.geometry import Polygon

    assert Polygon(spiral.wedge(11)).intersection(Polygon(spiral.platform)).area < 1e-9


def test_headroom_reads_the_stairs_own_platform():
    def lows(treads):
        ctx = check_context(plan=_plan(_spec(treads)))
        return next(f for f in _found(ctx, RULE) if "headroom" in f.message)

    fail = lows(12)
    assert fail.result is Result.FAIL
    assert '73.29" over the treads under its own platform' in fail.message
    assert "R311.7.2's method" in fail.message
    # 79" passes, and with no roof over the platform the rest is unmeasured, not passed.
    assert lows(11).result is Result.UNKNOWN


def test_size_rail_and_straight_rules(ctx):
    found = _found(ctx, RULE)
    assert [f.result for f in found if "clear width" in f.message] == [Result.PASS]
    assert [f.result for f in found if "kit guard" in f.message] == [Result.PASS]
    for rule in ("code.R311_7_stair_geometry", "code.R311_7_2_stair_headroom",
                 "code.R311_7_1_stair_width"):
        rows = _found(ctx, rule)
        assert {f.result for f in rows} == {Result.NOT_APPLICABLE}
        assert all(RULE in f.message for f in rows)


def test_a_narrow_kit_and_a_wide_gap_fail():
    rail = SpiralRailSpec(baluster_gap=inch(5), platform_sides=("east",))
    ctx = check_context(plan=_plan(_spec(rail=rail), width=inch(24)))
    failed = " ".join(f.message for f in _found(ctx, RULE) if f.result is Result.FAIL)
    assert 'clear width 24.00" < 26"' in failed and "4 3/8\" sphere" in failed


def test_refusals():
    assert _errors(_plan(_spec(center=pt(inch(190), inch(72))))) == ["integrity.stair_opening"]
    assert _errors(_plan(stringer_spacing=inch(12))) == ["integrity.stair_spiral"]
    assert _errors(_plan(layout="straight")) == ["integrity.stair_layout"]


@pytest.mark.parametrize("field", [
    {"tread_depth": inch(11)}, {"nosing_depth": inch(0.5)}, {"winder_count": 2},
    {"carriage": "notched"}, {"bearing_refs": ("W-0",)}])
def test_a_kit_refuses_a_site_built_part(field):
    assert _errors(_plan(**field)) == ["integrity.stair_spiral"]


DETAIL = SpiralDetail(
    hub_diameter=inch(4), hub_height=inch(8.5), bottom_hub_height=inch(5.75),
    spacer_diameter=inch(3.875), flange_depth=inch(4.75), sheet_thickness=inch(0.1875),
    base_plate_diameter=inch(8), base_collar_diameter=inch(4), base_collar_height=inch(2),
    baluster_foot_diameter=inch(3.5), column_cap_height=inch(0.375),
    handrail_overrun=inch(3), guard_post=inch(1.25), guard_bottom_gap=inch(3.5))


def _detailed(quadrant="nw", **fields) -> SpiralSpec:
    return _spec(quadrant=quadrant, detail=DETAIL, cover_material="epdm",
                 cover_thickness=inch(0.125), **fields)


def _kit(model):
    return [s for s in model.solids if s.category.startswith("spiral_stair")]


@pytest.mark.parametrize(("turn", "quadrant", "side"), [
    ("right", "nw", "east"), ("left", "nw", "south"), ("right", "se", "west"),
    ("left", "ne", "west"), ("right", "sw", "north")])
def test_the_detailed_kit_is_closed_steel_in_any_hand(turn, quadrant, side):
    from collections import Counter

    from typehaus.resolve.geometry_ir import signed_volume

    rail = SpiralRailSpec(baluster_gap=inch(3.9), platform_sides=(side,))
    model, _ = resolve(_plan(_detailed(quadrant, rail=rail), turn_direction=turn))
    assert model.stairs[0].spiral.arrival_side() != side
    kit = _kit(model)
    assert {s.uid.removeprefix("STSPIRAL01-") for s in kit} >= {
        "column", "base-plate", "hubs", "platform", "handrail", "balusters",
        "baluster-foot", f"platform-rail-{side}"}
    for solid in kit:
        if (mesh := solid.body_mesh) is None:
            continue
        at = [tuple(round(v, 7) for v in p) for p in mesh.positions]
        edges = Counter((at[t[i]], at[t[i - 2]]) for t in mesh.triangles for i in range(3))
        assert all(edges[b, a] == n for (a, b), n in edges.items()), solid.uid
        assert signed_volume(mesh.positions, mesh.triangles) > 0, solid.uid


def test_detail_moves_no_finding_and_no_walking_surface(ctx):
    fine = check_context(plan=_plan(_detailed()))
    helix = [next(s for s in _kit(c.model) if s.category == "spiral_stair_rail").sweep.path
             for c in (ctx, fine)]
    assert helix[0] == helix[1]
    for rule in (RULE, BEARING, "code.R312_1_guard"):
        assert [(f.result, f.message) for f in _found(fine, rule)] == [
            (f.result, f.message) for f in _found(ctx, rule)]
    (stair,) = fine.model.stairs
    assert len(stair.finish_parts) == 12
    tread = max(stair.members, key=lambda m: m.z1_m)
    assert tread.z1_m + stair.finish_thickness_m == pytest.approx(11 * stair.riser_height_m)


def test_a_guard_tie_reaches_no_further_than_a_sphere():
    def rail(x):
        return SpiralRailSpec(baluster_gap=inch(3.9), platform_sides=("east",),
                              guard_ties=(pt(inch(x), inch(CY)),))

    model, _ = resolve(_plan(_detailed(rail=rail(CX - 32))))
    assert any(s.uid.endswith("guard-tie-0") for s in _kit(model))
    assert _errors(_plan(_detailed(rail=rail(CX - 36)))) == ["integrity.stair_spiral"]


def test_the_kit_bills_once_and_whole(ctx):
    bom = bill_of_materials(ctx.model)
    (row,) = bom["stair_kits"]
    assert (row["product"], row["count"], row["treads"]) == (UNNAMED_KIT, 1, 11)
    assert bom["stair_treads"] == [] and bom["railings"] == []
    assert not any("tapered" in str(r.get("profile")) for r in bom["framing"])


def _floor(*reinforcements):
    return FloorSystem(uid="FSMAIN0001", tag="FS-M", reinforcements=reinforcements,
                       subfloor=_SHEET,
                       joists=JoistSpec(member="11.875 I-joist", spacing=inch(16),
                                        direction="x", bearing_refs=("W-0", "W-12", "W-24"),
                                        extra_lines=(inch(CY),)))


@pytest.mark.parametrize(("extra", "result"), [
    ({}, Result.PASS), ({"source": None}, Result.UNKNOWN),
    ({"blocking": False}, Result.FAIL), (None, Result.FAIL)])
def test_the_column_needs_a_blocked_joist_line(extra, result):
    packs = () if extra is None else (JoistReinforcement(**{**dict(
        at=pt(inch(CX), inch(CY)), plies=2, source="notes/x.md"), **extra}),)
    (finding,) = _found(check_context(plan=_plan(
        main=(_floor(*packs),), base_elevation=inch(0.75),
        top_elevation=ft(9))), BEARING)
    assert finding.result is result, finding.message


def _guard(uid, tag, *points):
    return Railing(uid=uid, tag=tag, path=tuple(pt(inch(x), inch(y)) for x, y in points),
                   height=inch(36), post_spacing=ft(6), role="guard", base_elevation=ft(9))


def _well(ctx) -> str:
    return " ".join(f.message for f in _found(ctx, "code.R312_1_guard") if "FO-1" in f.message)


def test_a_guard_closes_a_pocket():
    """A guard set back from the well closes that edge only through the pocket record."""
    guard = _guard("RLPOCKET01", "RL-P", (168, 38), (168, 24), (252, 24), (252, 38))
    pocket = FloorOpeningPocketClosure(
        uid="PC00000001", tag="PC-1", opening_ref="FO-1", wall_refs=(), guard_refs=("RL-P",),
        edge_interval=FloorOpeningEdgeInterval(edge="south", start=inch(0), end=inch(84)),
        pocket_outline=tuple(pt(inch(x), inch(y)) for x, y in (
            (168, 24), (252, 24), (252, 38), (168, 38))), source="test")
    assert "south edge" in _well(check_context(plan=_plan(second=(guard,))))
    closed = _well(check_context(plan=_plan(second=(guard, pocket))))
    assert "south edge" not in closed and "east edge" in closed
    # Leave a side of the pocket open and the claim is refused.
    short = _guard("RLPOCKET01", "RL-P", (168, 38), (168, 24), (252, 24), (252, 30))
    assert "resolve.floor_opening_pocket_closure" in {
        f.check_id for f in resolve(_plan(second=(short, pocket)))[1]
        if f.result is Result.FAIL}


def test_a_rafter_line_off_the_module():
    from typehaus.library import ALL_MATERIALS, CAPE_ROOF_2X12_VENTED
    from typehaus.model import Roof
    from typehaus.model.enums import RoofForm
    from typehaus.quantities import Pitch
    from typehaus.resolve.framing.roof import _roof_rafters

    base = _deck_plan()
    named = {m.tag for m in base.library.materials}
    model, _ = resolve(base.model_copy(update={
        "library": base.library.model_copy(update={
            "assemblies": (*base.library.assemblies, CAPE_ROOF_2X12_VENTED),
            "materials": (*base.library.materials,
                          *(m for m in ALL_MATERIALS if m.tag not in named))}),
        "elements": {**base.elements, "main": (*base.elements["main"], Roof(
            uid="RF00000001", tag="RF-1", form=RoofForm.GABLE, pitch=Pitch(6, 12),
            bearing_refs=("W-0", "W-24"), assembly=CAPE_ROOF_2X12_VENTED.tag,
            ridge_direction="y"))}}))
    [roof] = model.roofs
    before, _ = _roof_rafters(model, roof)
    axis = 0 if roof.ridge_direction == "x" else 1
    lines = sorted({round(m.p0[axis], 6) for m in before})
    at = inch((lines[2] + 0.6 * (lines[3] - lines[2])) / .0254)
    element = model.plan.by_tag(roof.tag).model_copy(update={"extra_lines": (at,)})
    plan = model.plan.model_copy(update={"elements": {
        storey: tuple(element if e.tag == roof.tag else e for e in elements)
        for storey, elements in model.plan.elements.items()}})
    after, findings = _roof_rafters(dataclasses.replace(model, plan=plan), roof)
    assert not findings and after[:len(before)] == before
    assert [m.child_key for m in after[len(before):]] == ["rafter-x00", "rafter-x01"]
    assert all(m.p0[axis] == pytest.approx(at.meters) for m in after[len(before):])
    for refused, trussed in ((inch(lines[2] / .0254 + 3), False), (inch(-900), False),
                             (at, True)):
        bad = element.model_copy(update={"extra_lines": (refused,)})
        kept, why = extra_rafter_lines(bad, lines, trussed=trussed)
        assert not kept and [f.check_id for f in why] == ["integrity.roof_extra_line"]


def test_a_deck_inside_the_well_moves_the_open_edge():
    """A 10x8 well whose southwest 4x3 is floored: the rim there is carried, its inner L open."""
    from types import SimpleNamespace

    from shapely.geometry import box

    from typehaus.checks.code.residential.inner_decks import (
        carried_intervals,
        decks_inside,
        inner_edges,
    )

    well = box(0, 0, 10, 8)
    ledge = SimpleNamespace(tag="FS-L", deck_outline=[(0, 0), (4, 0), (4, 3), (0, 3)],
                            open_voids=(), deck_top_at=lambda x, y: 3.0)
    decks = decks_inside(SimpleNamespace(floors=[ledge]), "FS-1", well, 3.0)
    assert decks_inside(SimpleNamespace(floors=[ledge]), "FS-1", well, 2.0) == []
    assert carried_intervals(decks, well, (0, 0), (10, 0)) == [pytest.approx((0, 4))]
    assert carried_intervals(decks, well, (10, 0), (10, 8)) == []
    lengths = sorted(round(math.dist(a, b), 1) for _tag, a, b in inner_edges(decks, well))
    assert lengths == [3.0, 4.0]


def _landing_plan(*, drop=21.0, treads=11, guarded=True):
    """The kit ends ``drop`` inches under the floor, at a landing with three steps going west."""
    top = ft(9) + inch(0.75)
    level = top - inch(drop)
    ledge = FloorSystem(
        uid="FSLAND0001", tag="FS-L", top_elevation=level - inch(0.75), subfloor=_SHEET,
        joists=JoistSpec(member="2x6", spacing=inch(16), direction="x",
                         bearing_refs=("W-0", "W-12")),
        outline=tuple(pt(inch(x), inch(y)) for x, y in (
            (168, 72), (206, 72), (206, 108), (168, 108))),
        subfloor_outline=tuple(pt(inch(x), inch(y)) for x, y in (
            (168, 72), (175, 72), (175, 103), (206, 103), (206, 108), (168, 108))))
    steps = Stair(uid="STSTEPS001", tag="ST-2", from_storey="second", to_storey="second",
                  base_elevation=level, top_elevation=top, width=inch(36),
                  start=pt(inch(168), inch(72)), run_direction="x", run_reversed=True,
                  tread_depth=inch(11), nosing_depth=inch(1))
    rail = _guard("RLSTEPS001", "RL-S", (146, 71), (175, 71)).model_copy(
        update={"base_elevation": level, "serves_stair": "ST-2"})
    end = _guard("RLEAST0001", "RL-E", (206, 103), (206, 108)).model_copy(
        update={"base_elevation": level})
    plan = _plan(_spec(treads), second=(ledge, steps, end, *((rail,) if guarded else ())),
                 main=(_floor(),),
                 base_elevation=inch(0.75), top_elevation=level)
    box = tuple(pt(inch(x), inch(y)) for x, y in ((146, 38), (252, 38), (252, 108), (146, 108)))
    return plan.model_copy(update={"elements": {**plan.elements, "second": tuple(
        e.model_copy(update={"outline": box}) if isinstance(e, FloorOpening) else e
        for e in plan.elements["second"])}})


def _landing_findings(rule, words, **how):
    return [f for f in _found(check_context(plan=_landing_plan(**how)), rule)
            if words in f.message]


def test_a_spiral_may_end_at_a_landing_that_goes_on():
    (landing,) = _landing_findings(RULE, "platform keeps")
    assert landing.result is Result.PASS, landing.message
    assert "part of a landing with FS-L" in landing.message and "foot of ST-2" in landing.message


def test_an_open_side_of_the_landing_or_its_steps_fails():
    (landing,) = _landing_findings(RULE, "platform keeps", guarded=False)
    assert landing.result is Result.FAIL and "landing is open over a fall" in landing.message
    steps = _landing_findings("code.R312_1_1_stair_open_side", "ST-2", guarded=False)
    assert [f.result for f in steps] == [Result.FAIL]


def test_each_flight_keeps_its_own_riser_limit():
    """Seven treads leave the kit 10.88" risers, past its 9 1/2"; the three steps still pass."""
    (size,) = _landing_findings(RULE, "clear width", treads=7)
    assert size.result is Result.FAIL and '10.88" > 9.5"' in size.message
    steps = _landing_findings("code.R311_7_stair_geometry", "ST-2", treads=7)
    assert [f.result for f in steps] == [Result.PASS]
