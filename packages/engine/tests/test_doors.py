"""Door operation → plan symbol + framing pattern.

Covers the operations that are not a plain hinged leaf — overhead sectional, bifold,
sliding and pocket — each of which used to fall through to the 90° swing glyph (and, for
the sectional, to swing-door framing), which is wrong in plan *and* in the takeoff. It
also pins the swing arc's handedness, and the writers' coverage of the whole plan symbol
vocabulary: an unstyled name is not a missing glyph but a wrong one.
"""

from __future__ import annotations

import math
from dataclasses import replace
from types import SimpleNamespace

import pytest

from typehaus.emit.draw import write_dxf, write_raster
from typehaus.emit.draw.door_symbols import (
    DOOR_BIFOLD,
    DOOR_OVERHEAD,
    DOOR_PASSAGE,
    DOOR_POCKET,
    DOOR_SLIDING,
    DOOR_SWING,
    DOOR_SWING_DOUBLE,
    SymbolArc,
    door_symbol_geometry,
    door_symbol_params,
    symbol_name_for_operation,
)
from typehaus.emit.draw.scene import Symbol
from typehaus.library import POCKET_DOOR_TYPES
from typehaus.model.assembly import FramingSpec, Layer
from typehaus.model.enums import DoorOperation, LayerFunction
from typehaus.model.types import DoorType
from typehaus.quantities import ft, inch
from typehaus.resolve.framing.openings import WallOpening
from typehaus.resolve.framing.pockets import pocket_segments
from typehaus.resolve.framing.solver import frame_wall
from typehaus.resolve.framing.tables import (
    ENGINEERED_LVL,
    header_depth,
    header_size,
    pocket_run,
)
from typehaus.resolve.geometry_door_products import lever_solids
from typehaus.resolve.model import ResolvedWall

GARAGE_DOOR_WIDTH = ft(16)
GARAGE_DOOR_HEIGHT = ft(7)


# --- the enum ---------------------------------------------------------------------


def test_door_operation_accepts_the_legacy_string_form():
    # Authored plan sources and stored model JSON both carry bare strings.
    assert DoorType(tag="DT-X", width=ft(3), height=ft(6, 8),
                    operation="overhead").operation is DoorOperation.OVERHEAD
    assert DoorType(tag="DT-Y", width=ft(3), height=ft(6, 8)).operation is DoorOperation.SWING


def test_push_set_leaf_needs_a_trimless_jamb():
    """``leaf_set="push"`` places a leaf in a concealed jamb; a cased door has no such jamb."""
    assert DoorType(tag="DT-P", width=ft(2, 8), height=ft(6, 8), trimless=True,
                    leaf_set="push").leaf_set == "push"
    with pytest.raises(ValueError, match="trimless"):
        DoorType(tag="DT-Q", width=ft(2, 8), height=ft(6, 8), leaf_set="push")


def test_door_operation_rejects_an_unknown_value():
    with pytest.raises(ValueError):
        DoorType(tag="DT-Z", width=ft(3), height=ft(6, 8), operation="barn")


@pytest.mark.catlin
def test_catlin_door_catalog_tags_state_operation_and_width(catlin_plan):
    types = {door_type.tag: door_type for door_type in catlin_plan.library.door_types}
    expected = {
        # D-M-ENTRY: an opaque Therma-Tru Smooth-Star (2026-10-21).
        "DT-EXT-SWING36": (36.0, DoorOperation.SWING, True, False),
        # D-G-SERVICE: MMI nominal 32x80 leaf; its 34x81.5 RO is published.
        "DT-EXT-SWING32-G": (32.0, DoorOperation.SWING, True, False),
        "DT-EXT-FRENCH60": (60.0, DoorOperation.DOUBLE_SWING, True, True),
        "DT-EXT-FRENCH60-CATALOG": (60.0, DoorOperation.DOUBLE_SWING, True, True),
        "DT-INT-SWING32": (32.0, DoorOperation.SWING, False, False),
        # The library's own row; the house's override went with D-B-FURN (2026-12-21).
        "DT-INT-SWING36": (36.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING30": (30.0, DoorOperation.SWING, False, False),
        # Library solid-core siblings (the starter's privacy doors); no catlin door hangs them.
        "DT-INT-SWING30-SC": (30.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING32-SC": (32.0, DoorOperation.SWING, False, False),
        # Interior function/core split, 2026-11-03 (plan/interior_door_types.py).
        "DT-INT-SWING30-PRIV": (30.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING30-PRIV-STOCK": (30.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING30-PRIV-SOLID": (30.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING32-PRIV": (32.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING32-PRIV-SOLID": (32.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING32-PRIV-SOLID-SEALED": (32.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING24-PRIV": (24.0, DoorOperation.SWING, False, False),
        "DT-INT-STEEL36-KEYED": (36.0, DoorOperation.SWING, False, False),
        "DT-INT-SAUNA24": (24.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING30-GLAZED": (30.0, DoorOperation.SWING, False, True),
        "DT-INT-SWING30-GLAZED-TRIMLESS": (30.0, DoorOperation.SWING, False, True),
        # The library's EzyJamb-type preset, spliced in with STANDARD_DOOR_TYPES; no catlin
        # door hangs it since D-M-BED2 went push-set on 2026-10-05.
        "DT-INT-SWING36-TRIMLESS": (36.0, DoorOperation.SWING, False, False),
        # D-M-BED2: a 32" in-swing set at the living-room face, out of the traffic lane.
        "DT-INT-SWING32-TRIMLESS-PUSH": (32.0, DoorOperation.SWING, False, False),
        "DT-INT-SWING24": (24.0, DoorOperation.SWING, False, False),
        # Library closet and small-room stock; no catlin door hangs them.
        "DT-INT-SWING28": (28.0, DoorOperation.SWING, False, False),
        "DT-INT-BIFOLD24": (24.0, DoorOperation.BIFOLD, False, False),
        "DT-INT-BIFOLD30": (30.0, DoorOperation.BIFOLD, False, False),
        "DT-INT-BIFOLD36": (36.0, DoorOperation.BIFOLD, False, False),
        "DT-INT-BIFOLD56": (56.0, DoorOperation.BIFOLD, False, False),
        # RM-M-MUD-CLOSET's bypass slider: the framed replacement for FURN-M-MUD-CLOSET-S,
        # keeping the furniture's sliding-door intent.
        "DT-INT-BYPASS48": (48.0, DoorOperation.SLIDE, False, False),
        # Shared bypass catalog entry; the pantry now uses DT-POCKET-INT-36.
        "DT-INT-BYPASS60": (60.0, DoorOperation.SLIDE, False, False),
        "DT-INT-DOUBLE60": (60.0, DoorOperation.DOUBLE_SWING, False, False),
        # The purchased Murphy unit, a custom 30x80 ordered by its 32x82 RO (2026-11-01).
        "DT-INT-BOOKCASE30": (30.0, DoorOperation.SWING, False, False),
        "DT-EXT-OVERHEAD192": (192.0, DoorOperation.OVERHEAD, True, False),
        # The house's one sub-6'-8" leaf: RM-A-POCKET's service access under the attic's
        # 6:12 west rake, where no full-height door fits anywhere on its host wall. 24 x 36
        # still clears IRC M1305.1.3's 30" x 22" passageway minimum, and no habitable room
        # is reached through it.
        "DT-INT-ACCESS24": (24.0, DoorOperation.SWING, False, False),
        # RM-B-UNDERSTAIR's closet door, 2026-09-05: 2'-0" x 6'-0", the tallest leaf the
        # arriving flight's rake admits at its far jamb. A finished door, not a hatch —
        # ACCESS24 above is the service opening, this one has casing and a passage set.
        "DT-INT-CLOSET24": (24.0, DoorOperation.SWING, False, False),
        "DT-INT-CLOSET32": (32.0, DoorOperation.SWING, False, False),
        # D-B-ESS (2026-12-28): unrated stock steel half-lite.
        "DT-INT-STEEL32-HALFLITE": (32.0, DoorOperation.SWING, False, True),
        # D-S-PLANT (2026-11-12): sealed exterior-grade steel prehung, full tempered lite.
        "DT-INT-STEEL30-SEALED": (30.0, DoorOperation.SWING, False, True),
    }
    # The catalog carries the pocket sizes the house hangs, not the library's whole ladder:
    # the 36" Eclisse pocket in its passage and privacy functions (2026-11-03), and no other
    # Johnson 1500PF size with no door or price row behind it.
    house_pockets = {"DT-POCKET-INT-36", "DT-POCKET-INT-36-PRIV"}
    library_pockets = {door_type.tag for door_type in POCKET_DOOR_TYPES}
    assert "DT-POCKET-INT-36" in library_pockets
    assert set(types) == set(expected) | house_pockets
    assert not (set(expected) & library_pockets)
    assert all(types[tag].operation is DoorOperation.POCKET for tag in house_pockets)
    for tag, (width_in, operation, exterior, glazed) in expected.items():
        door_type = types[tag]
        assert door_type.width.inches == pytest.approx(width_in)
        assert door_type.operation is operation
        assert door_type.exterior is exterior
        assert door_type.glazed is glazed
    service = types["DT-EXT-SWING32-G"]
    assert service.jamb_framing is not None and not service.jamb_framing.blocking


# --- plan symbols -----------------------------------------------------------------


# A 2x6 stud wall with 1/2" board each side — the catlin interior partition depth.
TEST_WALL_THICKNESS_IN = 6.5


def _symbol(name: str, width_in: float, height_in: float = 84.0, swing_sign: float = 1.0,
            rotation: float = 0.0, hinge_jamb_sign: float = 1.0) -> Symbol:
    params = door_symbol_params(name, width_in, height_in, swing_sign,
                                hinge_jamb_sign=hinge_jamb_sign,
                                host_wall_thickness_in=TEST_WALL_THICKNESS_IN)
    if name == DOOR_SLIDING:  # what the plan builder adds from ``SlidingDoorDimensions``
        half = TEST_WALL_THICKNESS_IN / 2
        params.update(finished_width_in=width_in - 2, leaf_width_in=(width_in - 1) / 2,
                      leaf_thickness_in=1.375, lane_pitch_in=1.6875, overlap_in=1.0,
                      jamb_thickness_in=1.0, centre_normal_in=0.0,
                      frame_normal_low_in=-half, frame_normal_high_in=half)
    return Symbol(name=name, insert=(0.0, 0.0), rotation=rotation, scale=width_in,
                  layer="A-DOOR", params=params)


def _along(rotation_deg: float, distance_in: float) -> tuple[float, float]:
    """A point ``distance_in`` down the wall from the symbol insert (which is the origin)."""
    angle = math.radians(rotation_deg)
    return (math.cos(angle) * distance_in, math.sin(angle) * distance_in)


def _arc_point(arc: SymbolArc, angle_deg: float) -> tuple[float, float]:
    angle = math.radians(angle_deg)
    return (arc.center[0] + arc.radius * math.cos(angle),
            arc.center[1] + arc.radius * math.sin(angle))


def _arc_sweep_deg(arc: SymbolArc) -> float:
    """How far the writers travel: both draw counter-clockwise from start to end."""
    return (arc.end_angle_deg - arc.start_angle_deg) % 360.0


def _endpoints(arc: SymbolArc) -> tuple[tuple[float, float], tuple[float, float]]:
    return _arc_point(arc, arc.start_angle_deg), _arc_point(arc, arc.end_angle_deg)


def _matches(point, candidates) -> bool:
    return any(_distance(point, candidate) < 1e-6 for candidate in candidates)


def test_overhead_symbol_draws_track_and_never_a_swing_arc():
    geometry = door_symbol_geometry(_symbol(DOOR_OVERHEAD, 192.0))
    assert not geometry.arcs, "an overhead sectional does not swing"
    solid = [stroke for stroke in geometry.strokes if not stroke.dashed]
    dashed = [stroke for stroke in geometry.strokes if stroke.dashed]
    # The closed panel spans the opening; the two track legs and the parked panel are
    # above the cut plane and therefore dashed.
    assert len(solid) == 1 and len(dashed) == 3
    (panel,) = solid
    assert abs(panel.points[1][0] - panel.points[0][0]) == pytest.approx(192.0)
    # Track projects into the garage by the door height, on the handed operating side.
    assert max(point[1] for stroke in geometry.strokes for point in stroke.points) \
        == pytest.approx(84.0)


def test_overhead_symbol_track_follows_the_authored_handing():
    flipped = door_symbol_geometry(_symbol(DOOR_OVERHEAD, 192.0, swing_sign=-1.0))
    assert min(point[1] for stroke in flipped.strokes for point in stroke.points) \
        == pytest.approx(-84.0)


def test_bifold_symbol_folds_real_length_leaves_without_an_arc():
    width_in = 60.0
    geometry = door_symbol_geometry(_symbol(DOOR_BIFOLD, width_in))
    assert not geometry.arcs, "a bifold folds against its jambs, it does not swing"
    assert len(geometry.strokes) == 2, "one folded run per half of the pair"
    leaf_length = width_in / 4
    for stroke in geometry.strokes:
        jamb, knuckle, leading_edge = stroke.points
        assert _distance(jamb, knuckle) == pytest.approx(leaf_length)
        assert _distance(knuckle, leading_edge) == pytest.approx(leaf_length)
        assert knuckle[1] > 0, "the knuckle folds toward the operating side"


def test_sliding_symbol_draws_two_lapping_leaves_inside_the_frame():
    width_in = 60.0
    geometry = door_symbol_geometry(_symbol(DOOR_SLIDING, width_in))
    assert not geometry.arcs, "a bypass pair rides a track, it does not swing"
    near, far, *jambs = geometry.strokes
    assert len(jambs) == 2
    assert not any(stroke.dashed for stroke in geometry.strokes)
    finished = width_in / 2 - 1
    # The operating side's leaf runs from the -along jamb; they lap 1" at the centre.
    assert min(x for x, _y in near.points) == pytest.approx(-finished)
    assert max(x for x, _y in near.points) == pytest.approx(0.5)
    assert min(x for x, _y in far.points) == pytest.approx(-0.5)
    assert max(x for x, _y in far.points) == pytest.approx(finished)
    assert min(y for _x, y in near.points) > max(y for _x, y in far.points)
    assert all(abs(y) < TEST_WALL_THICKNESS_IN / 2 for leaf in (near, far) for _x, y in leaf.points)
    flipped = door_symbol_geometry(_symbol(DOOR_SLIDING, width_in, swing_sign=-1.0))
    assert max(y for _x, y in flipped.strokes[0].points) < 0


def test_pocket_symbol_recedes_into_the_wall_without_standing_off_it():
    width_in = 60.0
    geometry = door_symbol_geometry(_symbol(DOOR_POCKET, width_in))
    assert not geometry.arcs, "a pocket panel slides into the wall, it does not swing"
    panel, concealed, stop = geometry.strokes
    assert not panel.dashed
    assert concealed.dashed and stop.dashed, "everything inside the pocket is concealed"
    assert _distance(*panel.points) == pytest.approx(width_in)
    assert _distance(*concealed.points) == pytest.approx(width_in)
    # On the wall axis, not offset from it — that is what separates it from the slider.
    assert all(point[1] == pytest.approx(0.0)
               for point in panel.points + concealed.points)
    pocket_end = width_in / 2 + width_in
    assert all(point[0] == pytest.approx(pocket_end) for point in stop.points)
    assert _distance(*stop.points) == pytest.approx(TEST_WALL_THICKNESS_IN), \
        "the stop spans the wall the panel hides in — it is the stud closing the cavity"


def test_every_door_operation_draws_its_own_plan_symbol():
    """A shared glyph is a silent lie in plan — sliding and pocket both drew as swings."""
    by_operation = {operation: symbol_name_for_operation(operation)
                    for operation in DoorOperation}
    assert by_operation[DoorOperation.SWING] == DOOR_SWING
    assert len(set(by_operation.values())) == len(DoorOperation)


# --- swing arc handedness ---------------------------------------------------------


@pytest.mark.parametrize("rotation", [0.0, 37.0, 90.0, 180.0, 285.0])
@pytest.mark.parametrize("swing_sign", [1.0, -1.0])
@pytest.mark.parametrize("hinge_jamb_sign", [1.0, -1.0])
def test_single_swing_arc_stays_concave_toward_its_hinge(rotation, swing_sign,
                                                         hinge_jamb_sign):
    """The arc spans shut leaf → open leaf for every handing, never the complement.

    Sweeping a fixed quadrant drew the arc over the wall *beside* the door for every leaf
    hinged the other way, which is what read as a convex swing.
    """
    width_in = 36.0
    geometry = door_symbol_geometry(_symbol(DOOR_SWING, width_in, swing_sign=swing_sign,
                                            rotation=rotation,
                                            hinge_jamb_sign=hinge_jamb_sign))
    leaf, *jambs = geometry.strokes
    assert len(jambs) == 2
    (arc,) = geometry.arcs
    assert arc.center == (0.0, 0.0) and arc.radius == pytest.approx(width_in)
    assert _arc_sweep_deg(arc) == pytest.approx(90.0)
    shut_tip = _along(rotation, -hinge_jamb_sign * width_in)
    open_tip = leaf.points[1]
    ends = _endpoints(arc)
    assert _matches(shut_tip, ends) and _matches(open_tip, ends)
    # Concavity: mid-sweep sits in the quadrant the leaf actually crosses — same side of
    # the wall as the open leaf, same side of the hinge as the shut one.
    mid = _arc_point(arc, arc.start_angle_deg + 45.0)
    assert _dot(mid, open_tip) > 0.0 and _dot(mid, shut_tip) > 0.0


@pytest.mark.parametrize("rotation", [0.0, 37.0, 180.0])
@pytest.mark.parametrize("swing_sign", [1.0, -1.0])
def test_double_swing_leaves_are_mirror_images(rotation, swing_sign):
    """A French pair is symmetric about the mullion — not one concave leaf beside one convex."""
    width_in = 72.0
    half = width_in / 2.0
    geometry = door_symbol_geometry(_symbol(DOOR_SWING_DOUBLE, width_in,
                                            swing_sign=swing_sign, rotation=rotation))
    assert len(geometry.strokes) == 4 and len(geometry.arcs) == 2
    mullion = (0.0, 0.0)
    for arc, jamb_sign in zip(geometry.arcs, (-1.0, 1.0)):
        assert arc.center == pytest.approx(_along(rotation, jamb_sign * half))
        assert arc.radius == pytest.approx(half)
        assert _arc_sweep_deg(arc) == pytest.approx(90.0)
        assert _matches(mullion, _endpoints(arc)), "each leaf shuts against the mullion"
    # Sampling one arc forward and the other backward walks the pair from the mullion
    # outward together, so a mismatch means the leaves are not each other's reflection.
    left, right = geometry.arcs
    for step in range(11):
        left_point = _arc_point(left, left.start_angle_deg + step * 9.0)
        right_point = _arc_point(right, right.end_angle_deg - step * 9.0)
        assert _mirror_across_the_opening_centre(left_point, rotation) \
            == pytest.approx(right_point)


def _distance(a, b) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def _dot(a, b) -> float:
    return a[0] * b[0] + a[1] * b[1]


def _mirror_across_the_opening_centre(point, rotation_deg: float):
    """Reflect a point in the line through the opening centre, normal to the wall."""
    angle = math.radians(rotation_deg)
    along = (math.cos(angle), math.sin(angle))
    across = (-math.sin(angle), math.cos(angle))
    u, v = _dot(point, along), _dot(point, across)
    return (-u * along[0] + v * across[0], -u * along[1] + v * across[1])


# --- the floorplan builder --------------------------------------------------------


def test_catlin_garage_door_emits_the_overhead_symbol(catlin_floorplan, catlin_model):
    garage_door = next(op for op in catlin_model.openings if op.tag == "D-G-OVERHEAD")
    symbols = {node.uid: node for node in catlin_floorplan("garage").nodes
               if isinstance(node, Symbol)}
    overhead = symbols[garage_door.uid]
    assert overhead.name == DOOR_OVERHEAD, "the 16 ft sectional must not draw a swing arc"
    assert overhead.params["width_in"] == pytest.approx(GARAGE_DOOR_WIDTH.inches)
    assert overhead.params["track_depth_in"] == pytest.approx(GARAGE_DOOR_HEIGHT.inches)
    assert not door_symbol_geometry(overhead).arcs


def test_catlin_interior_bifolds_emit_the_bifold_symbol(catlin_floorplan):
    """O-S-CLOSET is the house's only bifold, and it lives on ``second``."""
    names = {node.name for node in catlin_floorplan("second").nodes
             if isinstance(node, Symbol)}
    assert DOOR_BIFOLD in names


def test_catlin_leafless_passages_draw_jambs_not_glazing(catlin_floorplan, catlin_model):
    """D-S-STUDY2 and O-S-VANITY are bare floor-level RoughOpenings people walk through."""
    symbols = {node.uid: node for node in catlin_floorplan("second").nodes
               if isinstance(node, Symbol)}
    for tag in ("D-S-STUDY2", "O-S-VANITY"):
        opening = next(op for op in catlin_model.openings if op.tag == tag)
        assert symbols[opening.uid].name == DOOR_PASSAGE, tag
        assert len(door_symbol_geometry(symbols[opening.uid]).strokes) == 2


def test_catlin_laundry_door_emits_the_pocket_symbol(catlin_floorplan, catlin_model):
    """D-M-LAUN is the house's (and the repo's) first authored pocket door."""
    laundry = next(op for op in catlin_model.openings if op.tag == "D-M-LAUN")
    symbols = {node.uid: node for node in catlin_floorplan("main").nodes
               if isinstance(node, Symbol)}
    assert symbols[laundry.uid].name == DOOR_POCKET
    # A pocket sweeps nothing: no arc, and no swing clearance ring to conflict with the
    # appliances 8-3/4" in front of it — which is the whole reason for the retype.
    assert not door_symbol_geometry(symbols[laundry.uid]).arcs
    assert not laundry.swing_clearance


def test_synthetic_slide_door_emits_the_sliding_symbol():
    """A slider must not draw a swing arc into the room.

    Synthetic because this pins the operation-to-symbol mapping itself, not a house: the
    remaining SLIDE door catlin hangs is the mudroom bypass pair (D-M-MUDC), and the
    docstring here used to claim DT-EXT-SLIDE60 was the only SLIDE type and was
    "deliberately kept in the catalog" while orphaned. It was neither — the bypass pairs
    predate it — and it was deleted on 2026-09-12 along with DT-INT-BIFOLD60.
    """
    width_in = 60.0
    assert symbol_name_for_operation(DoorOperation.SLIDE) == DOOR_SLIDING
    geometry = door_symbol_geometry(_symbol(DOOR_SLIDING, width_in))
    assert not geometry.arcs
    assert len(geometry.strokes) == 4  # two leaves, two jambs


@pytest.mark.slow
@pytest.mark.parametrize("storey", ["garage", "main"])
def test_new_symbols_survive_both_writers(catlin_floorplan, tmp_path, storey):
    """Garage carries the sectional; main carries the bifolds and the alarms."""
    scene = catlin_floorplan(storey)
    assert write_dxf(scene, tmp_path / f"{storey}.dxf").exists()
    assert write_raster(scene, tmp_path / f"{storey}.png").exists()


# --- writer coverage of the plan symbol vocabulary --------------------------------

# Both writers fall back to the window-glass bar for a name they do not recognise, so the
# fallback is only correct for the window mark itself. Every other emitted name must have
# a glyph of its own — a smoke alarm drew as glazing for exactly this reason.
WINDOW_MARK_SYMBOL = "window-mark"


@pytest.mark.slow
def test_every_floorplan_symbol_is_drawn_by_both_writers(catlin_floorplan, catlin_model):
    from typehaus.emit.draw.dxf_writer import SYMBOL_NAMES_WITH_DEDICATED_GLYPH as DXF_GLYPHS
    from typehaus.emit.draw.pdf_writer import SYMBOL_NAMES_WITH_DEDICATED_GLYPH as PDF_GLYPHS

    emitted = {node.name
               for storey in catlin_model.plan.storeys
               for node in catlin_floorplan(storey.tag).nodes
               if isinstance(node, Symbol)}
    assert emitted, "the catlin plans draw symbols"
    assert emitted - PDF_GLYPHS == {WINDOW_MARK_SYMBOL}, "unstyled names draw as glazing (PDF)"
    assert emitted - DXF_GLYPHS == {WINDOW_MARK_SYMBOL}, "unstyled names draw as glazing (DXF)"


def test_the_alarm_marker_is_styled_rather_than_drawn_as_a_window(catlin_floorplan, catlin_model):
    from typehaus.emit.draw.dxf_writer import _DEVICE_SYMBOLS
    from typehaus.emit.draw.pdf_writer import _MARKER_STYLE

    alarms = [node for storey in catlin_model.plan.storeys
              for node in catlin_floorplan(storey.tag).nodes
              if isinstance(node, Symbol) and node.name == "alarm"]
    assert alarms, "the catlin plan places smoke/CO alarms"
    assert "alarm" in _MARKER_STYLE and "alarm" in _DEVICE_SYMBOLS
    marker, color = _MARKER_STYLE["alarm"]
    assert marker and color != "#3a6a8a", "the glazing blue was the symptom of the bug"


# --- framing ----------------------------------------------------------------------


def _wall_and_plan() -> tuple[SimpleNamespace, ResolvedWall]:
    layer = Layer(name="stud", material_ref="spf", thickness=inch(5.5),
                  function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6"))
    plan = SimpleNamespace(
        library=SimpleNamespace(resolve_assembly=lambda tag: SimpleNamespace(layers=(layer,)))
    )
    wall = ResolvedWall(uid="W1", tag="W-GARAGE", storey="GARAGE", assembly="TEST_ASM",
                        axis=((0.0, 0.0), (8.0, 0.0)), layers=(), z0_m=0.0, z1_m=3.0)
    return plan, wall


def _overhead_members():
    plan, wall = _wall_and_plan()
    opening = WallOpening(center_m=4.0, width_m=GARAGE_DOOR_WIDTH.meters,
                          height_m=GARAGE_DOOR_HEIGHT.meters, sill_m=0.0, is_door=True,
                          operation=DoorOperation.OVERHEAD)
    return frame_wall(plan, wall, openings=[opening])


def test_overhead_jamb_pack_is_sized_from_the_span_not_the_prescriptive_cap():
    members = _overhead_members()
    jacks = [m for m in members if m.child_key.startswith("jack-")]
    kings = [m for m in members if m.category == "king"]
    # 16 ft at one trimmer per 6 ft → three a side, matched by kings. The width-only
    # prescriptive table caps at two of each however wide the opening gets.
    assert len(jacks) == 6 and len(kings) == 6


def test_overhead_door_gets_track_jamb_legs_and_head_backing():
    members = _overhead_members()
    legs = [m for m in members if m.child_key.startswith("trackjamb-")]
    backing = [m for m in members if m.child_key.startswith("trackbacking-")]
    assert len(legs) == 2 and len(backing) == 1
    assert all(m.profile == "2x6" for m in legs + backing)
    header = next(m for m in members if m.category == "header")
    # The legs stop at the header rather than running through it.
    assert all(m.z1_m == pytest.approx(header.z0_m) for m in legs)
    # The backing sits directly on the header, where the ceiling track hangs from.
    assert backing[0].z0_m == pytest.approx(header.z1_m)


def test_a_dropped_sill_takes_the_track_legs_down_with_it():
    """The branch ``_overhead_members`` above can never reach: its sill is 0.0.

    A garage overhead door drops its sill to the slab below the stem its wall bears on, and
    ``sole_plate_breaks`` then takes the bottom plate out from under the opening entirely.
    Legs bottomed on ``z0`` were left standing in the air by the whole drop *plus* the
    plate — catlin's D-G-OVERHEAD by 23 1/2" — so this pins the bottom against the sill and
    the length against the bottom, which is the pair that actually went wrong.
    """
    plan, wall = _wall_and_plan()
    drop = -0.5588  # 22", catlin's garage slab below its wall's framing base
    opening = WallOpening(center_m=4.0, width_m=GARAGE_DOOR_WIDTH.meters,
                          height_m=GARAGE_DOOR_HEIGHT.meters, sill_m=drop, is_door=True,
                          operation=DoorOperation.OVERHEAD)
    members = frame_wall(plan, wall, openings=[opening])

    legs = [m for m in members if m.child_key.startswith("trackjamb-")]
    assert len(legs) == 2
    plates = [m for m in members if m.child_key.startswith("plate-bottom")]
    assert plates, "the plate is broken around the door, not absent from the wall"

    for leg in legs:
        assert leg.z0_m == pytest.approx(wall.z0_m + drop), "the leg reaches the slab"
        assert leg.z0_m < min(p.z1_m for p in plates), "and starts below the plate top"
        # The length term is the other half of the bug: fixing only ``z0`` leaves a leg
        # that starts at the slab and stops 23 1/2" short of its own header.
        assert leg.length_m == pytest.approx(leg.z1_m - leg.z0_m)
    header = next(m for m in members if m.category == "header")
    assert all(m.z1_m == pytest.approx(header.z0_m) for m in legs)


def test_overhead_header_carries_a_real_engineered_depth():
    header = next(m for m in _overhead_members() if m.category == "header")
    assert header.profile == ENGINEERED_LVL
    # 16 ft at L/20 rounds up to the 11-7/8" stocked LVL depth, not the old flat 0.14 m.
    assert header.z1_m - header.z0_m == pytest.approx(inch(11.875).meters)


def test_an_unsized_wide_header_is_called_a_stand_in_where_the_bill_counts_one():
    from types import SimpleNamespace

    from typehaus.checks.structural.header_prescriptive import _stand_in

    header = next(m for m in _overhead_members() if m.category == "header")
    op = SimpleNamespace(tag="D", host_wall="W")

    def said(profile):
        member = replace(header, profile=profile, opening_tag="D")
        wall = SimpleNamespace(members=[member])
        return _stand_in(SimpleNamespace(model=SimpleNamespace(wall=lambda _tag: wall)), op)

    assert '11.875" deep engineered-LVL' in said(ENGINEERED_LVL)
    assert said("2-2x12") == ""


def test_header_depth_follows_the_named_size():
    assert header_depth("2-2x8", ft(4)).inches == pytest.approx(7.25)
    assert header_depth("2-2x12", ft(8)).inches == pytest.approx(11.25)
    assert header_depth(header_size(ft(16)), ft(16)).inches == pytest.approx(11.875)


def test_bifold_gets_a_flat_head_instead_of_a_bearing_header():
    plan, wall = _wall_and_plan()
    opening = WallOpening(center_m=4.0, width_m=ft(5).meters, height_m=ft(6, 8).meters,
                          sill_m=0.0, is_door=True, operation=DoorOperation.BIFOLD)
    members = frame_wall(plan, wall, openings=[opening])
    header = next(m for m in members if m.category == "header")
    # A bifold hangs from its own head track in a partition; it is not a bearing opening,
    # and it gets none of the overhead door's track framing.
    assert header.profile == "2-2x6"
    assert not [m for m in members if m.child_key.startswith("track")]


def _pocket_members(width=ft(4), *, flip=False, wall_len=6.0, track_nailer=True):
    """A 4'-0" pocket in a 20' wall, pocketing toward the end node unless ``flip``."""
    plan, wall = _wall_and_plan()
    wall = replace(wall, axis=((0.0, 0.0), (wall_len, 0.0)))
    sign = -1 if flip else 1
    center = 0.1016 + width.meters / 2 if not flip else wall_len - 0.1016 - width.meters / 2
    opening = WallOpening(center_m=center, width_m=width.meters, height_m=ft(6, 8).meters,
                          sill_m=0.0, is_door=True, operation=DoorOperation.POCKET,
                          pocket_run_m=pocket_run(width).meters, pocket_sign=sign,
                          track_nailer=track_nailer)
    return frame_wall(plan, wall, openings=[opening]), opening


def test_pocket_rough_opening_is_the_published_two_w_plus_one():
    """The commodity kits size the RO at 2W + 1"; ``pocket_run`` is the second half of it."""
    assert (ft(4) + pocket_run(ft(4))).inches == pytest.approx(97.0)
    assert (ft(3) + pocket_run(ft(3))).inches == pytest.approx(73.0)
    assert (ft(2, 6) + pocket_run(ft(2, 6))).inches == pytest.approx(61.0)


def test_pocket_leaves_the_mouth_open_and_moves_the_jamb_pack_to_the_closed_end():
    members, opening = _pocket_members()
    mouth = opening.center_m + opening.width_m / 2
    closed = mouth + opening.pocket_run_m
    stations = sorted(m.p0[0] for m in members
                      if m.category in ("king", "jack") and m.p0 == m.p1)
    # Nothing stands at the mouth: that edge is the split jamb the leaf passes through,
    # and a trimmer there is a door that will not open.
    assert not [s for s in stations if abs(s - mouth) < inch(3).meters]
    # Both packs are present, one at the strike jamb and one closing the cavity.
    strike = opening.center_m - opening.width_m / 2
    assert min(stations) < strike + inch(3).meters
    assert max(stations) > closed - inch(0.1).meters


def test_pocket_header_spans_the_opening_and_the_cavity_together():
    members, opening = _pocket_members()
    header = next(m for m in members if m.category == "header")
    # RO + pocket, plus the one jack each end the header bears on: 48 + 49 + 1.5 + 1.5.
    assert header.length_m == pytest.approx(inch(100.0).meters)
    # A pocket hangs from the kit's own head track inside a partition, so the head is a
    # nailer — never a bearing header, however wide the span gets.
    assert header.profile == "2-2x6"
    # A commodity kit screws its track into a flat 2x6 over the header...
    backing = [m for m in members if m.child_key.startswith("trackbacking-")]
    assert len(backing) == 1 and backing[0].z0_m == pytest.approx(header.z1_m)
    # ...and none of the overhead sectional's vertical track framing.
    assert not [m for m in members if m.child_key.startswith("trackjamb-")]
    # An Eclisse cassette hangs it from its own steel header: no nailer, and the head
    # cripples bear on the header itself.
    steel, _ = _pocket_members(track_nailer=False)
    assert not [m for m in steel if m.child_key.startswith("trackbacking-")]
    lowest = min(m.z0_m for m in steel if m.category == "cripple" and m.z0_m > header.z0_m)
    assert lowest == pytest.approx(header.z1_m)


def test_the_track_nailer_is_a_property_of_the_pocket_kit():
    from typehaus.resolve.framing.tables import pocket_kit_takes_track_nailer

    assert pocket_kit_takes_track_nailer(None, 36, ())  # Johnson 1500PF
    assert not pocket_kit_takes_track_nailer("eclisse", 36, ())


def test_pocket_split_studs_stop_at_the_header_so_the_plates_stay_continuous():
    """This is what lets a partition tee into a wall over a pocket.

    The cavity exists only below the head, so the wall's double top plate runs unbroken
    above it and its bottom plate below. A branch wall ties to both, plate to plate, and
    only its vertical edge floats against the split jamb.
    """
    members, opening = _pocket_members()
    splits = [m for m in members if m.child_key.startswith("pocketsplit-")]
    header = next(m for m in members if m.category == "header")
    assert splits, "a pocket must frame its cavity"
    assert all(m.profile == "2-1x4" for m in splits)
    assert all(m.z1_m == pytest.approx(header.z0_m) for m in splits)
    assert all(m.z0_m == pytest.approx(min(s.z0_m for s in splits)) for m in splits)
    # 12" o.c. from the mouth, and never inside the pack that closes the cavity.
    mouth = opening.center_m + opening.width_m / 2
    offsets = sorted(m.p0[0] - mouth for m in splits)
    assert offsets == pytest.approx([inch(12).meters, inch(24).meters, inch(36).meters])


def test_pocket_frames_no_two_members_on_one_station():
    """The closed end is the relocated jamb pack, not a pack *and* a separate end post."""
    members, _ = _pocket_members()
    stations = [round(m.p0[0], 6) for m in members if m.p0 == m.p1]
    assert len(stations) == len(set(stations))


def test_pocket_can_run_either_way_along_the_wall():
    forward, op_f = _pocket_members()
    reverse, op_r = _pocket_members(flip=True)
    f_splits = sorted(m.p0[0] for m in forward if m.child_key.startswith("pocketsplit-"))
    r_splits = sorted(m.p0[0] for m in reverse if m.child_key.startswith("pocketsplit-"))
    assert len(f_splits) == len(r_splits)
    # flip_hinge picks the side: forward pockets past the opening, reverse before it.
    assert min(f_splits) > op_f.center_m
    assert max(r_splits) < op_r.center_m


def test_a_swing_door_is_untouched_by_the_pocket_path():
    """The pocket branch must be inert for every other operation."""
    plan, wall = _wall_and_plan()
    opening = WallOpening(center_m=4.0, width_m=ft(2, 6).meters, height_m=ft(6, 8).meters,
                          sill_m=0.0, is_door=True, operation=DoorOperation.SWING)
    members = frame_wall(plan, wall, openings=[opening])
    header = next(m for m in members if m.category == "header")
    assert header.length_m == pytest.approx(inch(33.0).meters)  # 30 RO + two jacks
    assert not [m for m in members if "pocket" in m.child_key]


# --- the cavity crossing a node ---------------------------------------------------


def _colinear_plan(*, second_assembly="INT", second_len=1.4224, angled=False):
    """Two walls meeting end-to-start at a node: 64" then 56", the catlin laundry band."""
    from typehaus.model.elements import Wall

    a = Wall(uid="WA", tag="W-A", start_node="N0", end_node="N1", assembly="INT")
    b = Wall(uid="WB", tag="W-B", start_node="N1", end_node="N2", assembly=second_assembly)
    end = (1.6256, second_len) if angled else (1.6256 + second_len, 0.0)
    resolved = {
        "W-A": SimpleNamespace(tag="W-A", axis=((0.0, 0.0), (1.6256, 0.0))),
        "W-B": SimpleNamespace(tag="W-B", axis=((1.6256, 0.0), end)),
    }
    plan = SimpleNamespace(all_elements=lambda: [a, b])
    model = SimpleNamespace(wall=resolved.get)
    return plan, model


def _pocket_opening(width=ft(4)):
    return SimpleNamespace(
        tag="D-TEST", host_wall="W-A",
        center_along_m=inch(4).meters + width.meters / 2, width_m=width.meters,
        pocket_run_m=pocket_run(width).meters, pocket_sign=1)


def test_a_pocket_may_run_across_a_node_into_a_colinear_wall():
    """Wall segmentation at a tee is an authoring convention, not a wall.

    ``classify_storey_junctions`` builds junctions from wall *endpoints*, so a partition
    teeing in has to split the wall it lands on. The two halves are still one plane, one
    assembly and one pair of plates, and the leaf really does travel across the node.
    """
    plan, model = _colinear_plan()
    segments, shortfall = pocket_segments(plan, model, _pocket_opening())
    assert shortfall == pytest.approx(0.0), "a 49\" cavity fits 64\" + 56\" of wall"
    assert [segment.wall_tag for segment in segments] == ["W-A", "W-B"]
    # The mouth is 52" along W-A, which is 64" long, so 12" lands there and the rest next
    # door — the run is contiguous across the node, with no gap and no overlap.
    assert segments[0].high_m == pytest.approx(1.6256)
    assert segments[1].low_m == pytest.approx(0.0)


def test_a_pocket_is_refused_when_the_colinear_run_is_too_short():
    plan, model = _colinear_plan(second_len=inch(6).meters)
    _segments, shortfall = pocket_segments(plan, model, _pocket_opening())
    assert shortfall > 0.0, "a leaf with nowhere to go must be reported, not drawn"


def test_a_pocket_stops_at_a_corner_and_at_an_assembly_change():
    """Neither a turn nor a different assembly continues the run.

    A leaf cannot slide round a corner, and a different assembly is a different wall in
    every way that matters — a thickness change, a different stud depth, often a different
    trade — so the cavity must not be allowed to open into one.
    """
    for kwargs in ({"angled": True}, {"second_assembly": "EXT_2X6"}):
        plan, model = _colinear_plan(**kwargs)
        segments, shortfall = pocket_segments(plan, model, _pocket_opening())
        assert shortfall > 0.0, f"the run must stop: {kwargs}"
        assert [segment.wall_tag for segment in segments] == ["W-A"]


def test_catlin_laundry_pocket_crosses_into_the_matching_section(catlin_model_ro):
    """D-M-LAUN's pocket runs past the end of W-M-HS3 into W-M-HS4 and still frames.

    D-B-BATH was the 2x6 pocket (W-B-BA-E into W-B-HALL-W) until the 2026-11-25 basement
    replan made it a swing door; the laundry is the pocket left that crosses a wall.
    """
    from typehaus.takeoff.doors import door_hardware_rows

    model = catlin_model_ro
    laundry = next(op for op in model.openings if op.tag == "D-M-LAUN")
    assert laundry.type_ref == "DT-POCKET-INT-36"
    segments, shortfall = pocket_segments(model.plan, model, laundry)
    assert shortfall == pytest.approx(0)
    assert [segment.wall_tag for segment in segments] == ["W-M-HS3", "W-M-HS4"]
    splits = [member for member in model.wall("W-M-HS3").members
              if member.child_key.startswith("pocketsplit-")]
    assert splits and {member.profile for member in splits} == {"2-1x4"}
    frames = {row["part_number"]: row for row in door_hardware_rows(model)}
    assert frames["EKC3680"]["count"] == 2  # D-M-LAUN and D-M-PANTRY, 2x4
    assert "POCKET-FRAME-ECLISSE-2X6" not in frames  # no 2x6 pocket left in the house


@pytest.mark.catlin
def test_catlin_murphy_door_keeps_published_dimensions_and_hinge_clearance(catlin_model_ro):
    door_type = next(t for t in catlin_model_ro.plan.library.door_types
                     if t.tag == "DT-INT-BOOKCASE30")
    spec = door_type.bookcase_door
    assert spec is not None
    # Scaled from the 36" chart by -6" (custom width; Murphy to confirm).
    assert (door_type.width.inches, door_type.height.inches) == pytest.approx((30, 80))
    ro = door_type.rough_opening
    assert (ro.width.inches, ro.height.inches) == pytest.approx((32, 82))
    assert spec.clear_passage_width.meters / inch(1).meters == pytest.approx(24.25)
    assert spec.casing_overall_width.meters / inch(1).meters == pytest.approx(36.5)

    casing = next(c for c in catlin_model_ro.door_casings if c.opening_ref == "D-A-STUDY")
    casing_west_x = min(x for piece in casing.pieces for x, _y in piece.outline)
    center_wall = catlin_model_ro.wall("W-A-C1B")
    center_wall_east_face = max(x for layer in center_wall.layers for x, _y in layer.polygon)
    assert casing_west_x - center_wall_east_face >= spec.hinge_side_clearance.meters


@pytest.mark.catlin
def test_catlin_exterior_bottom_components_wait_for_approved_sections(catlin_model_ro):
    """Read-only shared resolve: product identities survive while unapproved shapes stay absent."""
    types = {t.tag: t for t in catlin_model_ro.plan.library.door_types}
    selected = {"D-M-ENTRY", "D-M-PORCH", "D-G-SERVICE", "D-G-OVERHEAD"}
    for opening in catlin_model_ro.openings:
        if opening.tag not in selected:
            continue
        assembly = opening.doorway
        assert assembly is not None and assembly.status == "UNKNOWN"
        assert not assembly.components
        assert assembly.selected_products[0].product_ref == types[opening.type_ref].product_ref
        assert assembly.selected_products[0].verified is False
        if opening.tag == "D-G-OVERHEAD":
            assert assembly.selected_products[0].role == "bottom_seal"
        else:
            assert assembly.selected_products[0].role == "sill"


@pytest.mark.parametrize("leaf_h, expected", [(ft(3), 0.4572), (ft(6, 8), 0.914)])
def test_a_low_access_leaf_takes_its_lever_at_mid_height(leaf_h, expected):
    heights = []
    lever_solids(lambda w, h, d, along, z, offset=0.0: heights.append(z),
                 0.0, 1.0, (-0.02, 0.02), 0.0, leaf_h.meters)
    assert heights == pytest.approx([expected] * len(heights))


def test_catlin_access_door_takes_no_casing_lever_or_floor_joint(catlin_model_ro):
    door = next(o for o in catlin_model_ro.openings if o.tag == "D-A-POCKET")
    assert door.access_frame is not None
    assert door.doorway is None and door.cased_product is None
    assert not [c for c in catlin_model_ro.door_casings if c.opening_ref == door.tag]
