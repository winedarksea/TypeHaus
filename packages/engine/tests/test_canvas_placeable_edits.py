"""Stage-1 furniture editing macros: room lookup without a resolve, followers and impacts,
slide along a wall, place with rotation/kind, delete with reference guards.

Beside ``test_canvas_placeables.py``, which is past the 500-line guideline.
"""

from __future__ import annotations

import math
from pathlib import Path
from types import SimpleNamespace

import pytest
from _helpers import copy_house

from typehaus.edit.macros import (
    MacroError,
    _containing_room,
    attach_placeable,
    delete_placeable,
    detach_placeable,
    duplicate_canvas_object,
    move_placeable,
    place_placeable,
    rotate_placeable,
    slide_placeable,
)
from typehaus.model import ft, inch
from typehaus.source import load_plan


@pytest.fixture
def starter_plan(tmp_path: Path, starter_dir: Path):
    dst = tmp_path / "starter"
    copy_house(starter_dir, dst)
    plan = load_plan(dst).plan
    assert plan is not None
    return plan


def test_containing_room_uses_supplied_rooms_without_resolving(starter_plan, monkeypatch):
    import typehaus.resolve as resolve_pkg

    def refuse(_plan):
        raise AssertionError("resolved despite supplied rooms")

    monkeypatch.setattr(resolve_pkg, "resolve", refuse)
    monkeypatch.setattr(resolve_pkg, "resolve_preview", refuse)
    square = [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)]
    rooms = [SimpleNamespace(tag="RM-Other", storey="upper", clear_face=square),
             SimpleNamespace(tag="RM-Here", storey="main", clear_face=square)]
    assert _containing_room(starter_plan, "main", (1.0, 1.0), rooms=rooms) == "RM-Here"
    assert _containing_room(starter_plan, "main", (5.0, 1.0), rooms=rooms) is None


def _stamped(result, storey: str):
    from typehaus.server.macros_api import _stamp_storey

    return _stamp_storey(result, storey).ops


def _apply(plan, result, storey: str = "main"):
    """Apply as the API does: an add with no storey lands on the request's storey."""
    from typehaus.source.inmemory import apply_ops_to_plan

    return apply_ops_to_plan(plan, _stamped(result, storey))[0]


def _attached_chair(plan):
    placed = place_placeable(plan, "main", type_ref="FURN-ARMCHAIR-35", position=(3.0, 3.0),
                             tag="F-CHAIR")
    plan = _apply(plan, placed)
    return _apply(plan, attach_placeable(plan, "main", tag="F-CHAIR", wall="W-101",
                                         face="left", distance="4'", gap="2\"",
                                         rotation_offset=90))


def test_move_reports_wall_ref_left_behind(catlin_plan):
    # A free fixture naming a wall_ref; a hosted one has no authored point to measure from.
    fixture = next(e for e in catlin_plan.all_elements() if e.tag == "FX-S-BATH1-LAV")
    x, y = fixture.position.xy_m
    near = move_placeable(catlin_plan, "second", tag="FX-S-BATH1-LAV", position=(x, y + 0.05))
    assert not [i for i in near.impacts if i.kind == "left_behind"]
    far = move_placeable(catlin_plan, "second", tag="FX-S-BATH1-LAV", position=(x + 4, y + 4))
    left = [i for i in far.impacts if i.kind == "left_behind"]
    assert len(left) == 1 and "W-S-BA-E1B" in left[0].reason
    assert left[0].reason in far.warnings


def test_free_move_of_attached_item_reports_attachment_dropped(starter_plan):
    plan = _attached_chair(starter_plan)
    moved = move_placeable(plan, "main", tag="F-CHAIR", position=(4.0, 4.0))
    assert [(i.tag, i.kind) for i in moved.impacts] == [("F-CHAIR", "left_behind")]
    assert "W-101" in moved.impacts[0].reason
    detached = detach_placeable(plan, "main", tag="F-CHAIR", position=(4.0, 4.0))
    assert detached.impacts == ()


def test_drain_followers_are_carried_impacts(catlin_plan):
    fixture = next(e for e in catlin_plan.all_elements() if e.tag == "FX-B-BATH-WC")
    x, y = fixture.position.xy_m
    result = move_placeable(catlin_plan, "basement", tag="FX-B-BATH-WC",
                            position=(x + 0.1, y - 0.05))
    kinds = {(i.tag, i.kind) for i in result.impacts}
    assert {("SP-B-BATH-WC", "carried"), ("PR-B-BATH-WC-DRAIN", "carried")} <= kinds
    assert ("FX-B-BATH-WC", "needs_review") in kinds  # the vent/supply left as routed
    pinned = move_placeable(catlin_plan, "basement", tag="FX-B-BATH-LAV", position=(5.1, 6.2))
    # Ports now move the unpinned lavatory connection and its nearby sleeve together.
    assert any(i.kind == "carried" and i.tag == "SP-B-BATH-LAV" for i in pinned.impacts)
    assert any(i.kind == "needs_review" for i in pinned.impacts)
    assert any("W-B-SA-N" in warning for warning in pinned.warnings)


def test_delete_placeable_refuses_served_fixture(catlin_plan, starter_plan):
    with pytest.raises(MacroError, match="PR-B-BATH-WC-DRAIN"):
        delete_placeable(catlin_plan, "basement", tag="FX-B-BATH-WC")
    result = delete_placeable(starter_plan, "main", tag="ED-Main-RC1")
    assert [(op.op, op.tag) for op in result.ops] == [("delete", "ED-Main-RC1")]


def test_duplicate_copies_no_service_network(catlin_plan):
    result = duplicate_canvas_object(catlin_plan, "basement", tag="FX-B-BATH-WC")
    assert [(op.op, op.type) for op in result.ops] == [("add", "Fixture")]
    add = result.ops[0]
    assert add.tag != "FX-B-BATH-WC" and "uid" not in add.fields
    assert not {"drain_position", "location"} & set(add.fields)


def test_duplicate_keeps_the_mount_the_rotation_and_the_wall(starter_plan, tmp_path):
    """A copy re-placed off its type alone lost its rotation, and a wall-hung one crashed."""
    from typehaus.source.coordinator import ProjectCoordinator

    def by_tag(tag):
        return next(e for e in starter_plan.all_elements() if e.tag == tag)

    panel = duplicate_canvas_object(starter_plan, "basement", tag="ED-PANEL")
    bench = duplicate_canvas_object(starter_plan, "main", tag="FU-Entry-BENCH")
    ops = [*_stamped(panel, "basement"), *_stamped(bench, "main")]
    ProjectCoordinator(tmp_path / "starter").apply_patch(ops, expected_revision=None)
    plan = load_plan(tmp_path / "starter").plan
    copies = {e.tag: e for e in plan.all_elements() if e.tag.endswith("-COPY")}

    source, copy = by_tag("ED-PANEL"), copies["ED-PANEL-COPY"]
    was, now = source.location.attachment, copy.location.attachment
    assert (copy.kind, copy.mount, copy.room) == (source.kind, source.mount, source.room)
    assert (now.wall_ref, now.face, now.rotation_offset) == (
        was.wall_ref, was.face, was.rotation_offset)
    assert abs(now.distance_from_start.meters - was.distance_from_start.meters) == (
        pytest.approx(ft(1).meters))
    source, copy = by_tag("FU-Entry-BENCH"), copies["FU-Entry-BENCH-COPY"]
    assert copy.rotation == source.rotation and copy.position != source.position


def test_slide_placeable_keeps_gap_and_rotation_offset(starter_plan):
    plan = _attached_chair(starter_plan)
    result = slide_placeable(plan, "main", tag="F-CHAIR", distance="6'")
    slid = _apply(plan, result)
    attachment = next(e for e in slid.all_elements() if e.tag == "F-CHAIR").location.attachment
    assert attachment.wall_ref == "W-101" and attachment.face == "left"
    assert attachment.distance_from_start.meters == pytest.approx(ft(6).meters)
    assert attachment.normal_gap.meters == pytest.approx(inch(2).meters)
    assert attachment.rotation_offset.degrees == pytest.approx(90)
    past_end = _apply(plan, slide_placeable(plan, "main", tag="F-CHAIR", distance=99))
    far = next(e for e in past_end.all_elements() if e.tag == "F-CHAIR").location.attachment
    assert far.distance_from_start.meters == pytest.approx(ft(9, 2).meters)  # W-101's length
    free = _apply(plan, place_placeable(plan, "main", type_ref="FURN-ARMCHAIR-35",
                                        position=(3.0, 3.0), tag="F-FREE"))
    with pytest.raises(MacroError, match="not attached"):
        slide_placeable(free, "main", tag="F-FREE", distance=1)


def test_place_placeable_carries_rotation_and_kind(starter_plan):
    plan = _apply(starter_plan, place_placeable(
        starter_plan, "main", type_ref="FURN-SOFA-84", position=(3.0, 3.0), rotation=90,
        tag="F-SOFA"))
    sofa = next(e for e in plan.all_elements() if e.tag == "F-SOFA")
    assert sofa.rotation.degrees == pytest.approx(90) and sofa.room == "RM-Main"
    switch = place_placeable(starter_plan, "main", type_ref="ED-T-SWITCH", position=(1, 1))
    assert switch.ops[0].fields["kind"].expr == "DeviceKind.SWITCH"
    gfci = place_placeable(starter_plan, "main", type_ref="ED-T-RECEPTACLE", position=(1, 1),
                           kind="gfci")
    assert gfci.ops[0].fields["kind"].expr == "DeviceKind.RECEPTACLE_GFCI"


@pytest.mark.parametrize("wall", ["W-101", "W-102"])
@pytest.mark.parametrize("face", ["left", "right"])
@pytest.mark.parametrize("degrees,free_rotation,expected", [(0, False, 0), (31, False, 30),
                                                          (37, True, 37), (180, False, 180)])
def test_hosted_rotation_reaches_resolved_symbols(
    starter_plan, wall, face, degrees, free_rotation, expected,
):
    from typehaus.model.canvas import resolved_canvas_objects
    from typehaus.resolve import resolve
    from typehaus.resolve.placeables import _transformed_polygon

    plan = _attached_chair(starter_plan)
    plan = _apply(plan, attach_placeable(plan, "main", tag="F-CHAIR", wall=wall,
                                         face=face, distance=1, gap=0.05))
    original = plan.by_tag("F-CHAIR").location.attachment
    plan = _apply(plan, rotate_placeable(plan, "main", tag="F-CHAIR", degrees=degrees,
                                         free_rotation=free_rotation))
    attachment = plan.by_tag("F-CHAIR").location.attachment
    assert attachment.model_dump(exclude={"rotation_offset"}) == original.model_dump(
        exclude={"rotation_offset"})
    model, _ = resolve(plan)
    item = next(obj for obj in model.canvas_objects if obj.tag == "F-CHAIR")
    assert item.rotation_degrees == pytest.approx(expected)
    record = next(obj for obj in resolved_canvas_objects(model) if obj["tag"] == "F-CHAIR")
    assert record["rotation"] == pytest.approx(expected)  # shared by the 2D and 3D viewers
    product = next(t for t in plan.library.furniture_types if t.tag == item.type_ref)
    width, depth = (dimension.meters for dimension in product.footprint)
    expected_footprint = _transformed_polygon(
        [(-width / 2, -depth / 2), (width / 2, -depth / 2),
         (width / 2, depth / 2), (-width / 2, depth / 2)], item.position, expected)
    for actual, point in zip(item.footprint, expected_footprint, strict=True):
        assert actual == pytest.approx(point)
    host = model.wall(wall)
    (x0, y0), (x1, y1) = host.axis
    length = math.hypot(x1 - x0, y1 - y0)
    side = 1 if face == "left" else -1
    nx, ny = -side * (y1 - y0) / length, side * (x1 - x0) / length
    finish_offset = max((x - x0) * nx + (y - y0) * ny
                        for layer in host.layers for x, y in layer.polygon)
    wallward_edge = min((x - x0) * nx + (y - y0) * ny for x, y in item.footprint)
    assert wallward_edge - finish_offset == pytest.approx(attachment.normal_gap.meters)


def test_a_rotation_stated_in_the_location_is_turned_there(starter_plan, tmp_path):
    """A ``rotation=`` beside it is a second authored turn, which the model refuses to load."""
    from typehaus.source.coordinator import ProjectCoordinator
    from typehaus.source.ops import DELETE_FIELD, PatchOp, RawExpr

    house = tmp_path / "starter"
    ProjectCoordinator(house).apply_patch([PatchOp("update", "Furniture", "FU-Entry-BENCH", {
        "position": DELETE_FIELD, "rotation": DELETE_FIELD,
        "location": RawExpr("Location(position=pt(inch(233.5), inch(64)), rotation=deg(90))"),
    })], expected_revision=None)
    turned = rotate_placeable(load_plan(house).plan, "main", tag="FU-Entry-BENCH", degrees=180)
    ProjectCoordinator(house).apply_patch(_stamped(turned, "main"), expected_revision=None)
    bench = load_plan(house).plan.by_tag("FU-Entry-BENCH")
    assert bench.rotation is None and bench.location.rotation.degrees == pytest.approx(180)
    assert bench.location.position.xy_m == pytest.approx((inch(233.5).meters, inch(64).meters))
    # A move or a detach drops the location; the turn it stated stays with the bench.
    plan = load_plan(house).plan
    for edit in (move_placeable, detach_placeable):
        moved = _apply(plan, edit(plan, "main", tag="FU-Entry-BENCH", position=(5.5, 1.5)))
        bench = moved.by_tag("FU-Entry-BENCH")
        assert bench.location is None and bench.rotation.degrees == pytest.approx(180)


def test_equipment_kind_inference_matches_catlin(catlin_solar_plan):
    """Placing equipment from the catalog must not file every machine as a furnace.

    Catlin's authored equipment types are the oracle: each one's authored kind is what a
    person chose for that product, and its stated kind, or the guess from its words, has to
    reproduce all of them. A new product whose name defeats the tokens states its ``kind``.
    """
    from typehaus.edit.macros_placeables import _infer_equipment_kind

    authored = {el.type_ref: el.kind for el in catlin_solar_plan.all_elements()
                if type(el).__name__ == "Equipment"}
    assert len(authored) >= 20
    wrong = {ref: (_infer_equipment_kind(catlin_solar_plan, ref), kind)
             for ref, kind in authored.items()
             if _infer_equipment_kind(catlin_solar_plan, ref) is not kind}
    assert not wrong, f"inferred != authored: {wrong}"


def test_a_product_that_states_its_kind_is_never_guessed(starter_plan):
    from typehaus.edit import macros_placeables as mp
    from typehaus.library.electrical import ALL_ELECTRICAL_DEVICE_TYPES
    from typehaus.library.hvac import REG_T_HP_RET
    from typehaus.library.hvac_gas import GOODMAN_CAPTA2422B3
    from typehaus.library.lighting import luminaire_class
    from typehaus.model.enums import DeviceKind, DuctSystem, EquipmentKind

    # Each name reads as something else: a coil as a furnace, a pendant as a receptacle, a
    # 240 V disconnect as a receptacle, and a return renamed to read as a transfer grille.
    library = starter_plan.library.model_copy(update={
        "equipment_types": (GOODMAN_CAPTA2422B3,),
        "register_types": (REG_T_HP_RET.model_copy(update={"name": "Transfer grille"}),),
        "electrical_device_types": (*ALL_ELECTRICAL_DEVICE_TYPES,
                                    luminaire_class("ED-T-LT-PENDANT"))})
    plan = starter_plan.model_copy(update={"library": library})
    assert mp._infer_equipment_kind(plan, GOODMAN_CAPTA2422B3.tag) is EquipmentKind.AIR_HANDLER
    assert mp._infer_register_kind(plan, REG_T_HP_RET.tag) is DuctSystem.RETURN
    assert mp._infer_device_kind(plan, "ED-T-LT-PENDANT") is DeviceKind.LIGHT
    assert mp._infer_device_kind(plan, "ED-T-DISCONNECT-3R") is DeviceKind.DISCONNECT


def test_register_kind_inference_reads_the_exhaust_products(catlin_plan):
    """A grille's system is a guess — but the clear-cut products must come out right.

    One product serves two systems (catlin files ``REG-T-ERV-EXH`` as both EXHAUST and
    RETURN), so this pins only what the words do settle, and that the fallback is SUPPLY.
    """
    from typehaus.edit.macros_placeables import _infer_register_kind
    from typehaus.model.enums import DuctSystem

    assert _infer_register_kind(catlin_plan, "REG-T-HP-SUP") is DuctSystem.SUPPLY
    assert _infer_register_kind(catlin_plan, "REG-T-HP-RET") is DuctSystem.RETURN
    assert _infer_register_kind(catlin_plan, "REG-T-ERV-EXH") is DuctSystem.EXHAUST
    assert _infer_register_kind(catlin_plan, "REG-T-TRANSFER-1210") is DuctSystem.TRANSFER
    assert _infer_register_kind(catlin_plan, "REG-T-ERV-SUP") is DuctSystem.SUPPLY
