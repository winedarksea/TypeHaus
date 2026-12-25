"""The winder house's code dimensions, stack, quantities and drawings share one geometry."""

from dataclasses import replace

import pytest
from _helpers import check_context
from _winder_house import EAST_FACE, HEAD, WINDER_STAIR, winder_plan
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

from typehaus.checks.code.residential.stair_winders import winder_measurements, winder_treads
from typehaus.checks.structural.stair_winders import winder_box_support, winder_support_problems
from typehaus.emit.draw import build_floorplan
from typehaus.emit.draw.framingplan import build_framing_plan
from typehaus.emit.draw.scene import ArchDimension, Polyline, Text
from typehaus.emit.draw.sheets import build_sheet_index
from typehaus.emit.draw.winder_detail import build_winder_detail
from typehaus.emit.gltf.members import _add_member
from typehaus.emit.gltf.mesh import _MeshBuilder
from typehaus.quantities import inch, pt
from typehaus.resolve import resolve
from typehaus.resolve.geometry_ir import GPrism
from typehaus.resolve.geometry_members import member_solid
from typehaus.server.model_json_shared import _member_json
from typehaus.takeoff.framing import framing_takeoff
from typehaus.takeoff.sheet_goods import sheet_goods_takeoff
from typehaus.takeoff.stairs import stair_tread_takeoff, winder_blank_in


@pytest.fixture(scope="module")
def ctx():
    return check_context(plan=winder_plan())


@pytest.fixture(scope="module")
def model(ctx):
    return ctx.model


@pytest.fixture(scope="module")
def stair(model):
    [stair] = model.stairs
    return stair


def test_code_and_support_paths_pass_from_resolved_geometry(stair, model, ctx):
    assert not winder_support_problems(
        stair, model.plan.by_tag(stair.tag), model
    )
    [finding] = winder_treads(ctx)
    assert finding.result.value == "pass"
    # docs/winder-stair-geometry.md, worked by hand.
    measured = winder_measurements(stair)
    assert [d / 0.0254 for d in measured.walkline_depths_m] == pytest.approx(
        [12.594, 12.469, 12.595], abs=1e-3)
    assert [d / 0.0254 for d in measured.narrow_depths_m] == pytest.approx(
        [6.266, 6.270, 6.518], abs=1e-3)
    assert stair.riser_count == 16 and stair.riser_height_m / 0.0254 == pytest.approx(7.5)
    surfaces = sorted(m.z1_m for m in stair.members if m.category in {"winder", "tread"})
    assert surfaces == pytest.approx([(0.0254 * (121.5 + i * 7.5)) for i in range(1, 16)])
    assert not [m for m in stair.members if m.child_key.startswith("landing-post-")]
    assert not [member for member in stair.members if member.category == "newel"]
    [support] = winder_box_support(ctx)
    assert support.result.value == "pass" and "newel" not in support.message


@pytest.mark.parametrize(
    "defect",
    ["missing_plywood", "floating_tier", "missing_block", "missing_floor", "wrong_rim_attachment"],
)
def test_support_check_fails_when_real_support_is_removed(stair, model, defect):
    authored = model.plan.by_tag(stair.tag)
    members = stair.members
    broken_model = model
    if defect == "missing_plywood":
        members = tuple(m for m in members if not m.child_key.startswith("stair-subdeck-001-"))
    elif defect == "floating_tier":
        members = tuple(
            replace(m, z0_m=m.z0_m + 0.02, z1_m=m.z1_m + 0.02)
            if m.child_key.startswith("landing-rim-winder1-")
            else m
            for m in members
        )
    elif defect == "missing_block":
        members = tuple(m for m in members if not m.child_key.startswith("landing-joist-winder0-"))
    elif defect == "missing_floor":
        broken_model = replace(model, floors=[replace(f, members=[]) for f in model.floors])
    else:
        members = tuple(
            replace(m, start_connection="winder-box-rim:adjacent-corner")
            if m.category == "stringer"
            else m
            for m in members
        )
    problems = winder_support_problems(replace(stair, members=members), authored, broken_model)
    assert problems
    if defect == "missing_floor":
        assert "first box is not seated on the modeled structural floor" in problems


def test_complete_plywood_decks_carry_the_next_box_without_hidden_oak(stair):
    previous = None
    previous_top = None
    for tier in range(3):
        plywood = [m for m in stair.members if m.child_key.startswith(f"stair-subdeck-{tier:03d}-")]
        frames = [
            m
            for m in stair.members
            if m.child_key.startswith(
                (f"landing-rim-winder{tier}-", f"landing-joist-winder{tier}-")
            )
        ]
        deck = unary_union([Polygon(m.plan_outline) for m in plywood])
        oak = Polygon(
            next(m for m in stair.members if m.child_key == f"winder-{tier:03d}").plan_outline
        )
        upper = unary_union(
            [
                Polygon(m.plan_outline)
                for m in stair.members
                if m.child_key.startswith(f"stair-subdeck-{tier + 1:03d}-")
            ]
        )
        assert deck.difference(unary_union([oak, upper])).area < 1e-9
        if previous is not None:
            assert all(m.z0_m == pytest.approx(previous_top) for m in frames)
            assert (
                unary_union([Polygon(m.plan_outline) for m in frames])
                .difference(previous.buffer(1e-7))
                .area
                < 1e-9
            )
        for member in plywood:
            assert member.z1_m - member.z0_m == pytest.approx(0.75 * 0.0254)
            assert member.z0_m == pytest.approx(frames[0].z1_m)
            bounds = Polygon(member.plan_outline).bounds
            dims = sorted((bounds[2] - bounds[0], bounds[3] - bounds[1]))
            assert dims[0] <= 48 * 0.0254 and dims[1] <= 96 * 0.0254
        previous, previous_top = deck, plywood[0].z1_m
    stringers = [m for m in stair.members if m.category == "stringer"]
    assert len(stringers) == 3
    assert all(m.start_connection.startswith("winder-box-rim:") for m in stringers)
    assert len([m for m in stair.members if m.child_key.startswith("hanger-winder-")]) == 3


def test_plywood_and_oak_are_counted_once(stair, model):
    decks = [m for m in stair.members if m.category == "stair_subdeck"]
    [row] = [r for r in sheet_goods_takeoff(model) if r["scope"] == "stair subdeck"]
    assert row["net_area_sqft"] == pytest.approx(
        round(sum(Polygon(m.plan_outline).area for m in decks) * 10.7639104167, 1)
    )
    rows = stair_tread_takeoff(model)
    assert sum(r["pieces"] for r in rows if r["stair"] == stair.tag and r["use"] == "winder") == 3
    assert not [r for r in rows if r["use"] == "stair_subdeck"]
    assert not [r for r in framing_takeoff(model) if r.get("category") == "stair_subdeck"]


def test_json_prisms_gltf_and_blanks_match_physical_panels(stair):
    for member in (m for m in stair.members if m.category in {"winder", "stair_subdeck"}):
        data = _member_json(member)
        assert data["plan_outline"] == [list(p) for p in member.plan_outline]
        solid = member_solid(member)
        assert isinstance(solid, GPrism)
        assert Polygon(solid.ring).equals(Polygon(member.plan_outline))
        mb = _MeshBuilder()
        _add_member(mb, member)
        positions = [p for pos, _indices in mb._buckets.values() for p in pos]
        assert min(p[1] for p in positions) == pytest.approx(member.z0_m)
        assert max(p[1] for p in positions) == pytest.approx(member.z1_m)
        assert min(p[0] for p in positions) == pytest.approx(min(p[0] for p in member.plan_outline))
        if member.category == "winder":
            assert data["nosing_line"] == [list(p) for p in member.nosing_line]
            assert (
                Polygon(member.plan_outline)
                .boundary.buffer(1e-7)
                .covers(LineString(member.nosing_line))
            )
            assert winder_blank_in(member, 0) == winder_blank_in(member, 100)


def test_winder_detail_and_framing_sheet_draw_resolved_edges(
    stair, model
):
    scene = build_winder_detail(model, stair.tag)
    dimensions = [node for node in scene.nodes if isinstance(node, ArchDimension)]
    assert len(dimensions) == 3
    assert sorted(__import__("math").dist(n.p0, n.p1) for n in dimensions) == pytest.approx(
        sorted(v / 0.0254 for v in winder_measurements(stair).walkline_depths_m)
    )
    framing = build_framing_plan(model, stair.storey)
    keys = {n.tag for n in framing.nodes if isinstance(n, Polyline)}
    assert {m.child_key for m in stair.members if m.category == "stair_subdeck"} <= keys
    sheets = build_sheet_index(model)
    assert any(s.number == "S-501.1" and "winder" in s.title for s in sheets)


def test_architectural_plan_shows_the_actual_clear_inner_boundary(stair, model):
    # The departure plan: on the arrival plan the upper deck hides the turn outside the well.
    scene = build_floorplan(model, stair.storey)
    opening = model.plan.by_tag(model.plan.by_tag(stair.tag).floor_opening)
    edges = unary_union(
        [
            LineString([(x * 0.0254, y * 0.0254) for x, y in node.points])
            for node in scene.nodes
            if isinstance(node, Polyline)
            and ((node.uid == stair.uid and node.tag.startswith("winder-edge-"))
                 or node.uid == opening.uid)
        ]
    )
    # Drawing unions use the engine's one-micron overlay grid.
    assert edges.buffer(2e-6).covers(LineString(stair.winder_turn.inner_boundary))


def test_wall_rail_surface_meets_every_winder_nose_across_its_width(stair):
    from typehaus.resolve.stairs.walkline import winder_surface_z_at

    for member in (m for m in stair.members if m.category == "winder"):
        a, b = member.nosing_line
        for fraction in (0.1, 0.5, 0.9):
            point = tuple(x + fraction * (y - x) for x, y in zip(a, b, strict=True))
            assert winder_surface_z_at(stair, point) == pytest.approx(member.z1_m)


def test_malformed_authored_turn_reports_an_integrity_finding():
    turn = WINDER_STAIR.winder_turn
    bad = turn.model_copy(update={"riser_lines": turn.riser_lines[:-1]})
    model, findings = resolve(winder_plan(
        stair=WINDER_STAIR.model_copy(update={"winder_turn": bad})))
    assert not model.stairs
    assert any(f.check_id == "integrity.stair_winders" and "n + 1" in f.message for f in findings)


def test_an_opening_too_short_for_the_turn_says_what_the_turn_takes():
    """An opening the length of the straight flight alone; it used to blame the going."""
    opening = winder_plan().by_tag("FO-W")
    short = opening.model_copy(update={"outline": tuple(
        pt(inch(min(p.x.inches, HEAD + 120)), p.y) for p in opening.outline)})
    _model, findings = resolve(winder_plan(replace=(short,)))
    (message,) = [f.message for f in findings if f.check_id == "integrity.stair_geometry"]
    assert "12 treads at 10.0\" going plus its winder turn's 48.2\"" in message
    assert "needs 168.2\" along its run" in message and "FO-W is 120.0\" in x" in message


def test_stringer_attachment_is_hardware_and_is_not_ordered_as_lumber(model):
    from typehaus.hardware.catalog import ROLE_STAIR_STRINGER_CONNECTOR
    from typehaus.hardware.config import HangerDetectionRules
    from typehaus.takeoff.hangers import joist_hanger_rows

    rows = framing_takeoff(model)
    assert not [row for row in rows if row["category"] == "hanger" and row["material"] == "steel"]
    hardware = [
        r
        for r in joist_hanger_rows(model, HangerDetectionRules())
        if r["role"] == ROLE_STAIR_STRINGER_CONNECTOR and "landing-rim-winder" in r["basis"]
    ]
    assert sum(r["count"] for r in hardware) == 3


def test_the_turn_sits_under_intact_deck_and_headroom_is_graded_there(stair, model,
                                                                     ctx):
    """Only the straight flight is in FO-W; R311.7.2 measures the turn under FS-UPPER."""
    from typehaus.checks.code.residential.stairs import stair_headroom

    opening = model.plan.by_tag("FO-W")
    hole = Polygon([p.xy_m for p in opening.outline]).buffer(1e-7)
    winders = [m for m in stair.members if m.category == "winder"]
    assert any(not hole.covers(Polygon(m.plan_outline)) for m in winders)
    [finding] = [f for f in stair_headroom(ctx) if f.message.startswith("ST-W ")]
    assert finding.result.value == "pass" and "7.05' plumb under FS-UPPER" in finding.message


def test_a_straight_tread_under_intact_deck_is_still_refused():
    # 2" south: the straight flight's south edge runs under the deck past FO-W.
    moved = WINDER_STAIR.model_copy(update={"start": pt(inch(EAST_FACE), inch(55.5))})
    model, findings = resolve(winder_plan(stair=moved))
    assert not model.stairs
    assert any(f.check_id == "integrity.stair_opening" and "ST-W" in f.message
               for f in findings)


def test_a_turn_under_a_low_deck_fails_headroom(model):
    """Drop FS-UPPER 12": the turn under it loses R311.7.2, and the void keeps the flight."""
    from types import SimpleNamespace

    from typehaus.checks.code.residential.stairs import stair_headroom

    drop = 0.3048
    floors = [
        replace(f, deck_z0_m=f.deck_z0_m - drop,
                members=[replace(m, z0_m=m.z0_m - drop, z1_m=m.z1_m - drop) for m in f.members])
        if f.tag == "FS-UPPER" else f
        for f in model.floors
    ]
    ctx = SimpleNamespace(model=replace(model, floors=floors), plan=model.plan,
                          preferences=None)
    [finding] = [f for f in stair_headroom(ctx) if f.message.startswith("ST-W ")]
    assert finding.result.value == "fail" and "FS-UPPER" in finding.message


def test_winder_detail_states_the_construction_the_model_carries(stair, model):
    def words(model):
        return " | ".join(n.content for n in build_winder_detail(model, stair.tag).nodes
                          if isinstance(n, Text))

    drawn = words(model)
    assert "OAK TREAD" in drawn and "REINFORCED FLOOR" in drawn and "NEWEL" not in drawn
    bare = replace(stair, members=tuple(
        replace(m, material=None) if m.category == "winder" else m for m in stair.members))
    assert "OAK" not in words(replace(model, stairs=[bare]))
    assert "MATERIAL TO BE CONFIRMED" in words(replace(model, stairs=[bare]))
