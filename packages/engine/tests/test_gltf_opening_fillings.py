"""The .glb's door/window products, against the live viewer's ``Panel3D.tsx:buildOpening``.

The static export and the interactive viewer are a mirrored pair (see the constants block above
``_add_opening_filling``): both draw a four-piece frame plus either a full-width door panel, a
glass pane, or two swing leaves split at a center mullion. These tests read the finished glTF
back — positions out of the binary blob, one solid per connected triangle group — so they fail
if the export ever regresses to bare void rectangles again.
"""

from __future__ import annotations

import math
import struct
from pathlib import Path
from typing import NamedTuple

import pytest

from typehaus.emit.gltf import emit_gltf_dict
from typehaus.emit.gltf.emitter import _PALETTE
from typehaus.emit.gltf.mesh import _MeshBuilder
from typehaus.emit.gltf.openings import (
    _DOOR_LEAF_THICKNESS_M,
    _DOUBLE_SWING_MULLION_CLEAR_WIDTH_DIVISOR,
    _OPENING_FRAME_DEPTH_M,
    _WINDOW_GLAZING_THICKNESS_M,
    _WINDOW_TRIM_PROUD_DEPTH_M,
    _add_opening_filling,
)
from typehaus.model.enums import DoorOperation
from typehaus.resolve import resolve
from typehaus.resolve.geometry import wall_frame
from typehaus.resolve.geometry_door_products import (
    _PUSH_SET_REBATE_M,
    finish_faces,
)
from typehaus.resolve.geometry_openings import (
    _OPENING_FRAME_FACE_WIDTH_M,
    _OPENING_FRAME_SPAN_DIVISOR,
    opening_parts,
)
from typehaus.resolve.room_lookup import room_owning
from typehaus.resolve.model import ResolvedLayer, ResolvedOpening, ResolvedWall
from typehaus.source import load_plan

# Positions round-trip through float32, so ~1e-6 m of noise on a 10 m coordinate is expected.
# Weld vertices at 10 µm (well above the noise, far below any real product dimension) and
# compare dimensions at 0.1 mm.
_VERTEX_WELD_PLACES = 5
_DIMENSION_TOLERANCE_M = 1e-4

# Panel3D and the emitter both build a frame of exactly four pieces: two jambs, head, sill.
_FRAME_PIECE_COUNT = 4
# A window in a *clad* wall also ships a four-board exterior casing on the cladding plane
# (two jamb boards, head, apron) — the ``exterior_trim`` part in resolve/geometry_openings.py.
# Doors never do, and neither does a window in an unclad host (concrete, interior).
_TRIM_PIECE_COUNT = 4
# One box = 4 side quads + 2 caps = 12 triangles, de-indexed to 3 vertices each.
_VERTICES_PER_BOX = 36


# --- reading solids back out of the finished glTF --------------------------------------

class _Solid(NamedTuple):
    """One connected box out of a node's mesh, measured in glTF axes (x east, y up, z south)."""

    plan_dimensions_m: tuple[float, float]  # the horizontal footprint's two side lengths, sorted
    height_m: float
    center: tuple[float, float, float]
    material_index: int

    def has_thickness(self, thickness_m: float) -> bool:
        return any(abs(side - thickness_m) < _DIMENSION_TOLERANCE_M
                   for side in self.plan_dimensions_m)


def _read_vec3_accessor(gltf: dict, blob: bytes, accessor_index: int) -> list[tuple[float, ...]]:
    accessor = gltf["accessors"][accessor_index]
    view = gltf["bufferViews"][accessor["bufferView"]]
    start = view["byteOffset"]
    values = struct.unpack_from(f"<{accessor['count'] * 3}f", blob, start)
    return [tuple(values[i:i + 3]) for i in range(0, len(values), 3)]


def _vertex_key(vertex: tuple[float, ...]) -> tuple[float, ...]:
    return tuple(round(component, _VERTEX_WELD_PLACES) for component in vertex)


def _box_vertex_chunks(positions: list[tuple[float, ...]]) -> list[list[tuple[float, ...]]]:
    """Split a de-indexed triangle soup into one chunk per emitted box.

    Vertex-adjacency clustering cannot separate the pieces — a jamb and the sill under it share
    corners exactly — but every product piece is one ``add_prism`` call over a four-sided ring,
    which is a fixed 12 triangles (4 side quads + 2 triangulated caps) of 3 vertices each,
    written contiguously. The 8-distinct-corners assertion below fails loudly if that ever stops
    holding (e.g. a degenerate face gets dropped and shifts the chunking).
    """
    assert len(positions) % _VERTICES_PER_BOX == 0, (
        f"{len(positions)} vertices is not a whole number of 12-triangle boxes")
    return [positions[start:start + _VERTICES_PER_BOX]
            for start in range(0, len(positions), _VERTICES_PER_BOX)]


def _measure_box(corners: list[tuple[float, ...]]) -> tuple[tuple[float, float], float,
                                                            tuple[float, float, float]]:
    """A vertical rectangular prism's footprint side lengths, height and center.

    The footprint sides are read as the two nearest neighbours of one bottom corner — for a
    rectangle the remaining corner is always the (longer) diagonal — so the measurement holds
    for a wall running at any bearing, not only the axis-aligned ones.
    """
    heights = [corner[1] for corner in corners]
    bottom = min(heights)
    footprint = sorted({(round(c[0], _VERTEX_WELD_PLACES), round(c[2], _VERTEX_WELD_PLACES))
                        for c in corners if abs(c[1] - bottom) < _DIMENSION_TOLERANCE_M})
    assert len(footprint) == 4, f"expected a rectangular footprint, got {footprint}"
    origin, *others = footprint
    spans = sorted(math.dist(origin, other) for other in others)
    center = tuple(sum(c[axis] for c in corners) / len(corners) for axis in range(3))
    return (spans[0], spans[1]), max(heights) - bottom, center  # type: ignore[return-value]


def _solids_of_node(gltf: dict, blob: bytes, node: dict,
                    skip_swept: bool = False) -> list[_Solid]:
    """``skip_swept`` drops primitives that are not whole boxes (a doorway reducer's section)."""
    solids: list[_Solid] = []
    for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
        positions = _read_vec3_accessor(gltf, blob, primitive["attributes"]["POSITION"])
        if skip_swept and len(positions) % _VERTICES_PER_BOX:
            continue
        for chunk in _box_vertex_chunks(positions):
            corners = sorted({_vertex_key(vertex) for vertex in chunk})
            assert len(corners) == 8, f"a product piece must be a closed box, got {corners}"
            plan_dimensions, height, center = _measure_box(corners)
            solids.append(_Solid(plan_dimensions, height, center, primitive["material"]))
    return solids


def _product_solids_of_node(gltf: dict, blob: bytes, model, opening) -> list[_Solid]:
    """The node's door-PRODUCT boxes: frame, mullion, leaves, hardware.

    An exterior door's node also ships its installation (casings, returns, threshold, the
    swept sill pan), and some of it shares the frame's colour, so the product is picked out
    by matching each shipped box to a non-installation part from ``opening_parts``.
    """
    door_type = next(t for t in model.plan.library.door_types if t.tag == opening.type_ref)
    wall = model.wall(opening.host_wall)
    centers = [(sum(x for x, _ in solid.ring) / len(solid.ring), (solid.z0_m + solid.z1_m) / 2,
                -sum(y for _, y in solid.ring) / len(solid.ring))
               for part in opening_parts(wall, opening, door_type.operation,
                                         is_glazed=door_type.glazed,
                                         is_trimless=door_type.trimless,
                                         bookcase_door=door_type.bookcase_door,
                                         leaf_set=door_type.leaf_set,
                                         hardware=door_type.hardware)
               if not part.key.startswith("installation:")
               for solid in part.solids if hasattr(solid, "ring")]
    solids: list[_Solid] = []
    for primitive in gltf["meshes"][_opening_node(gltf, opening.uid)["mesh"]]["primitives"]:
        positions = _read_vec3_accessor(gltf, blob, primitive["attributes"]["POSITION"])
        if len(positions) % _VERTICES_PER_BOX:
            continue  # a sweep (the formed sill pan), never a product box
        for chunk in _box_vertex_chunks(positions):
            corners = sorted({_vertex_key(vertex) for vertex in chunk})
            center = tuple(sum(c[axis] for c in corners) / len(corners) for axis in range(3))
            if len(corners) == 8 and any(math.dist(center, c) < _DIMENSION_TOLERANCE_M
                                         for c in centers):
                plan_dimensions, height, center = _measure_box(corners)
                solids.append(_Solid(plan_dimensions, height, center, primitive["material"]))
    return solids


def _split_hardware(gltf: dict, solids: list[_Solid]) -> tuple[list[_Solid], list[_Solid]]:
    """``(product, hardware)``: lever sets are appended to every swing leaf and counted apart."""
    rgba = list(_PALETTE["door_hardware"])

    def is_hardware(solid: _Solid) -> bool:
        color = gltf["materials"][solid.material_index]["pbrMetallicRoughness"]["baseColorFactor"]
        return all(abs(a - b) < 1e-6 for a, b in zip(color, rgba, strict=True))

    return ([x for x in solids if not is_hardware(x)], [x for x in solids if is_hardware(x)])


# A lever set is a rose, a neck and a lever on each face of the leaf.
_LEVER_SET_BOXES = 6


def _opening_node(gltf: dict, uid: str) -> dict:
    node = next((n for n in gltf["nodes"] if n["extras"].get("uid") == uid
                 and n["extras"]["trade"] == "openings"), None)
    assert node is not None, f"opening {uid} shipped no geometry at all"
    return node


def _opening_center_plan_point(wall, opening) -> tuple[float, float]:
    """The opening's center station, in the glTF horizontal axes (model x, -model y)."""
    (x0, y0), (x1, y1) = wall.axis
    length = math.hypot(x1 - x0, y1 - y0)
    along_x, along_y = (x1 - x0) / length, (y1 - y0) / length
    return (x0 + along_x * opening.center_along_m, -(y0 + along_y * opening.center_along_m))


def _face_width_m(opening) -> float:
    """The type's authored frame face (``WindowType.frame_face_width``), else the default."""
    return opening.frame_face_width_m or _OPENING_FRAME_FACE_WIDTH_M


def _frame_width_m(opening, available_height_m: float) -> float:
    """A sized door's jamb fills the RO out to its leaf (resolve/door_sizing)."""
    sizing = getattr(opening, "sizing", None)
    if sizing is not None and sizing.leaf_w_m < opening.width_m:
        return (opening.width_m - sizing.leaf_w_m) / 2
    return min(_face_width_m(opening),
               opening.width_m / _OPENING_FRAME_SPAN_DIVISOR,
               available_height_m / _OPENING_FRAME_SPAN_DIVISOR)


# --- fixtures --------------------------------------------------------------------------

@pytest.fixture(scope="module")
def starter_model(starter_dir: Path):
    result = load_plan(starter_dir)
    model, _findings = resolve(result.plan)
    return model


@pytest.fixture(scope="module")
def box_model(tmp_path_factory):
    from _box_house import box_house

    result = load_plan(box_house(tmp_path_factory.mktemp("box") / "box"))
    model, _findings = resolve(result.plan)
    return model


def _first_opening(model, kind: str):
    opening = next((op for op in model.openings if op.kind == kind), None)
    assert opening is not None, f"fixture regression: the plan lost every {kind}"
    return opening


def _host_wall(model, opening):
    return next(wall for wall in model.walls if wall.tag == opening.host_wall)


def test_murphy_door_is_an_open_shelf_cabinet_in_the_finished_gltf(catlin_model_ro):
    opening = next(op for op in catlin_model_ro.openings if op.tag == "D-A-STUDY")
    wall = _host_wall(catlin_model_ro, opening)
    door_type = next(dt for dt in catlin_model_ro.plan.library.door_types
                     if dt.tag == opening.type_ref)
    spec = door_type.bookcase_door
    assert spec is not None

    parts = {part.key: part for part in opening_parts(
        wall, opening, door_type.operation, bookcase_door=spec)}
    assert set(parts) == {"bookcase_sides", "bookcase_caps", "bookcase_shelves",
                          "bookcase_back", "doorway:transition:reducer"}  # the oak nosing
    assert len(parts["bookcase_shelves"].solids) == 4
    assert len(parts["bookcase_sides"].solids) == 2
    assert len(parts["bookcase_caps"].solids) == 2
    assert len(parts["bookcase_back"].solids) == 1
    assert all(solid.z1_m - solid.z0_m == pytest.approx(0.75 * 0.0254)
               for solid in parts["bookcase_shelves"].solids)
    gltf, blob = emit_gltf_dict(catlin_model_ro)
    solids = _solids_of_node(gltf, blob, _opening_node(gltf, opening.uid))
    assert len(solids) == sum(len(part.solids) for part in parts.values()) == 10
    assert len([solid for solid in solids if solid.has_thickness(spec.body_depth.meters)]) == 2


# --- window / single-operation door ------------------------------------------------------

def test_a_window_ships_a_four_piece_frame_and_one_glass_pane(box_model):
    # Lap siding over ZIP: the starter's vinyl windows are kit-trimmed (J-channel, no casing).
    opening = _first_opening(box_model, "window")
    wall = _host_wall(box_model, opening)
    gltf, blob = emit_gltf_dict(box_model)
    solids = _solids_of_node(gltf, blob, _opening_node(gltf, opening.uid))

    panes = [s for s in solids if s.has_thickness(_WINDOW_GLAZING_THICKNESS_M)]
    trim = [s for s in solids if s.has_thickness(_WINDOW_TRIM_PROUD_DEPTH_M)]
    # A clad-wall frame extends from its interior face to the casing's proud face, so its
    # thickness is per-wall rather than the fixed _OPENING_FRAME_DEPTH_M — identify the
    # frame as everything that is neither glazing nor a casing board.
    frame = [s for s in solids if s not in panes and s not in trim]
    assert len(solids) == _FRAME_PIECE_COUNT + _TRIM_PIECE_COUNT + 1, (
        "a window in a clad wall is four frame pieces, four casing boards and glazing")
    assert len(panes) == 1 and len(frame) == _FRAME_PIECE_COUNT
    assert len(trim) == _TRIM_PIECE_COUNT, "the exterior casing is a four-board picture frame"
    # Glazing is the export's only translucent material — the viewer draws it at 48% opacity.
    assert gltf["materials"][panes[0].material_index]["pbrMetallicRoughness"][
        "baseColorFactor"][3] == pytest.approx(0.48)
    assert gltf["materials"][frame[0].material_index]["alphaMode"] == "OPAQUE"

    # A flashed window's unit sits inside its RO, on its pan.
    seat = opening.window_seat
    assert seat is not None, "a window in a clad wall is seated on its sill pan"
    unit_width = opening.width_m - 2 * seat.jamb_inset_m
    available_height = min(opening.height_m, wall.z1_m - wall.z0_m - opening.sill_m) \
        - seat.sill_rise_m - seat.head_drop_m
    frame_width = min(_face_width_m(opening), unit_width / _OPENING_FRAME_SPAN_DIVISOR,
                      available_height / _OPENING_FRAME_SPAN_DIVISOR)
    jambs = [s for s in frame if s.height_m == pytest.approx(available_height, abs=_DIMENSION_TOLERANCE_M)]
    heads = [s for s in frame if s.height_m == pytest.approx(frame_width, abs=_DIMENSION_TOLERANCE_M)]
    assert len(jambs) == 2, "two full-height jambs"
    assert len(heads) == 2, "a head and a sill, each one frame-width tall"
    for head in heads:
        assert head.plan_dimensions_m[1] == pytest.approx(unit_width, abs=_DIMENSION_TOLERANCE_M)
    assert panes[0].plan_dimensions_m[1] == pytest.approx(
        unit_width - 2 * frame_width, abs=_DIMENSION_TOLERANCE_M)
    # The apron's top is the RO bottom: the casing frames the RO, the unit bears on the pan.
    def bottom(solid):
        return solid.center[1] - solid.height_m / 2

    apron = min(trim, key=bottom)
    sill = min(heads, key=bottom)
    assert bottom(sill) - (bottom(apron) + apron.height_m) == pytest.approx(
        seat.sill_rise_m, abs=_DIMENSION_TOLERANCE_M)


def test_a_single_operation_door_ships_one_full_width_panel(starter_model):
    opening = _first_opening(starter_model, "door")
    wall = _host_wall(starter_model, opening)
    gltf, blob = emit_gltf_dict(starter_model)
    # The first door is exterior: its node also ships a swept sill pan, so read the product only.
    solids, hardware = _split_hardware(
        gltf, _product_solids_of_node(gltf, blob, starter_model, opening))

    panels = [s for s in solids if s.has_thickness(_DOOR_LEAF_THICKNESS_M)]
    assert len(solids) == _FRAME_PIECE_COUNT, "a door has two jambs, a head and a panel"
    assert len(hardware) == _LEVER_SET_BOXES, "a swing leaf carries one lever set"
    assert len(panels) == 1, "a single-operation door is one leaf, not two"
    available_height = min(opening.height_m, wall.z1_m - wall.z0_m - opening.sill_m)
    frame_width = _frame_width_m(opening, available_height)
    assert panels[0].plan_dimensions_m[1] == pytest.approx(
        opening.width_m - 2 * frame_width, abs=_DIMENSION_TOLERANCE_M)
    assert panels[0].height_m == pytest.approx((wall.base_ref_z_m + opening.sill_m + available_height
        - frame_width - opening.doorway.leaf_bottom_z_m)
        if opening.doorway.leaf_bottom_z_m is not None else available_height - 2 * frame_width,
                                               abs=_DIMENSION_TOLERANCE_M)
    # No glazing material anywhere in a door node.
    assert all(gltf["materials"][s.material_index]["alphaMode"] == "OPAQUE" for s in solids)


def test_catlin_plant_room_door_ships_translucent_glazing(catlin_model):
    opening = next(op for op in catlin_model.openings if op.tag == "D-S-PLANT")
    door_type = next(dt for dt in catlin_model.plan.library.door_types
                     if dt.tag == opening.type_ref)
    assert door_type.glazed
    gltf, blob = emit_gltf_dict(catlin_model)
    solids = _solids_of_node(gltf, blob, _opening_node(gltf, opening.uid), skip_swept=True)

    panes = [solid for solid in solids if solid.has_thickness(_WINDOW_GLAZING_THICKNESS_M)]
    assert len(panes) == 1
    assert gltf["materials"][panes[0].material_index]["pbrMetallicRoughness"][
        "baseColorFactor"][3] == pytest.approx(0.48)


# --- trimless door -----------------------------------------------------------------------

def test_catlin_push_set_door_is_near_flush_on_its_push_side(catlin_model):
    """D-M-BED2 swings into RM-M-BED, hinged south, with its leaf set behind a 5/8" rebate at
    the LIVING-room face: no casing, the stop between the leaf and that face, and nothing
    proud of the wall. The same opening drawn pull-set puts the leaf on the bedroom face."""
    opening = next(op for op in catlin_model.openings if op.tag == "D-M-BED2")
    door_type = next(dt for dt in catlin_model.plan.library.door_types
                     if dt.tag == opening.type_ref)
    assert door_type.trimless and door_type.leaf_set == "push"
    assert opening.flip_hinge and not opening.flip_swing
    wall = _host_wall(catlin_model, opening)
    (x0, y0), _t, (nx, ny), _len = wall_frame(wall)

    def offset(x: float, y: float) -> float:
        return (x - x0) * nx + (y - y0) * ny

    # The resolved swing ring is the oracle for which side the leaf sweeps.
    ring = opening.swing_clearance
    cx, cy = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
    assert room_owning(catlin_model, wall.storey, (cx, cy)).tag == "RM-M-BED"
    swing_side = 1.0 if offset(cx, cy) > offset(*opening_center_xy(wall, opening)) else -1.0
    lo, hi = finish_faces(wall)
    pull, push = (hi, lo) if swing_side > 0 else (lo, hi)

    def span(solid) -> tuple[float, float]:
        offsets = [offset(x, y) for x, y in solid.ring]
        return min(offsets), max(offsets)

    parts = {part.key: part for part in opening_parts(
        wall, opening, door_type.operation, is_trimless=True, leaf_set="push")}
    assert "frame" not in parts, "no applied casing"
    (leaf,) = parts["leaf"].solids
    leaf_lo, leaf_hi = span(leaf)
    leaf_push = leaf_lo if swing_side > 0 else leaf_hi
    assert leaf_push == pytest.approx(push + swing_side * _PUSH_SET_REBATE_M, abs=1e-6)
    along = [(x - x0) * -ny + (y - y0) * nx for x, y in leaf.ring]
    assert max(along) - min(along) == pytest.approx(
        opening.sizing.leaf_w_m, abs=_DIMENSION_TOLERANCE_M)
    for key in ("jamb_liner", "leaf", "stop", "shadow_gap"):
        for solid in parts[key].solids:
            a, b = span(solid)
            assert lo - 1e-6 <= a and b <= hi + 1e-6, f"{key} stands proud of the wall"
    for solid in parts["stop"].solids:
        a, b = span(solid)
        assert min(a, b, key=lambda v: abs(v - push)) == pytest.approx(push, abs=1e-6), (
            "the stop runs out to the push face")
        assert (b <= leaf_push + 1e-6) if swing_side > 0 else (a >= leaf_push - 1e-6), (
            "the stop sits between the leaf and the push face")
    assert len(parts["hardware"].solids) == _LEVER_SET_BOXES

    pulled = {part.key: part for part in opening_parts(
        wall, opening, door_type.operation, is_trimless=True, leaf_set="pull")}
    (leaf,) = pulled["leaf"].solids
    leaf_lo, leaf_hi = span(leaf)
    assert (leaf_hi if swing_side > 0 else leaf_lo) == pytest.approx(pull, abs=1e-6)


def opening_center_xy(wall, opening) -> tuple[float, float]:
    (x0, y0), (tx, ty), _n, _len = wall_frame(wall)
    return x0 + tx * opening.center_along_m, y0 + ty * opening.center_along_m


def test_only_swinging_leaves_carry_a_lever_set(catlin_model):
    """A lever set per swing leaf; a pocket, slider, bifold or overhead door carries none."""
    door_types = {dt.tag: dt for dt in catlin_model.plan.library.door_types}
    walls = {wall.tag: wall for wall in catlin_model.walls}
    seen = set()
    for opening in catlin_model.openings:
        door_type = door_types.get(opening.type_ref)
        if not opening.is_door or door_type is None or opening.host_wall not in walls:
            continue
        parts = {part.key: part for part in opening_parts(
            walls[opening.host_wall], opening, door_type.operation,
            is_glazed=door_type.glazed, is_trimless=door_type.trimless,
            bookcase_door=door_type.bookcase_door)}
        operation = DoorOperation(door_type.operation).value
        leaves = {"swing": 1, "double_swing": 2}.get(operation, 0)
        if door_type.bookcase_door is not None:
            leaves = 0
        count = len(parts["hardware"].solids) if "hardware" in parts else 0
        assert count == leaves * _LEVER_SET_BOXES, opening.tag
        seen.add(operation)
    assert {"swing", "pocket"} <= seen, "fixture regression: catlin lost a swing or pocket door"


# --- French / double-swing door ----------------------------------------------------------

@pytest.mark.parametrize("glazed", [True, False])
def test_a_double_swing_door_ships_two_leaves_split_by_a_center_mullion(catlin_model, glazed):
    # Catlin hangs both kinds of pair: the glazed DT-EXT-FRENCH60 exterior doors, and
    # D-B-PLAY's opaque solid-core DT-INT-DOUBLE60. Only the leaf material differs — the
    # frame, the mullion and the two-leaf split are the operation's, not the glazing's.
    double_swing_types = {door_type.tag for door_type in catlin_model.plan.library.door_types
                          if door_type.operation == "double_swing"
                          and door_type.glazed is glazed}
    assert double_swing_types, "fixture regression: catlin lost a double-swing door type"
    opening = next((op for op in catlin_model.openings if op.type_ref in double_swing_types), None)
    assert opening is not None, "fixture regression: catlin lost its French doors"
    wall = _host_wall(catlin_model, opening)
    gltf, blob = emit_gltf_dict(catlin_model)
    solids, hardware = _split_hardware(
        gltf, _product_solids_of_node(gltf, blob, catlin_model, opening))
    spec = next(spec for spec in catlin_model.plan.library.door_types
                if spec.tag == opening.type_ref)
    if spec.hardware:
        # One active-leaf passage set, six hinges, deadbolt faces, multipoint keep,
        # full-height astragal and a fastener-kit marker replace two generic levers.
        assert len(hardware) == 17
    else:
        assert len(hardware) == 2 * _LEVER_SET_BOXES, "a lever set on each leaf of the pair"

    available_height = min(opening.height_m, wall.z1_m - wall.z0_m - opening.sill_m)
    frame_width = _frame_width_m(opening, available_height)
    clear_width = opening.width_m - 2 * frame_width
    mullion_width = min(frame_width, clear_width / _DOUBLE_SWING_MULLION_CLEAR_WIDTH_DIVISOR)
    leaf_width = (clear_width - mullion_width) / 2

    leaf_thickness = (_WINDOW_GLAZING_THICKNESS_M if glazed
                      else opening.leaf_thickness_m or _DOOR_LEAF_THICKNESS_M)
    leaves = [s for s in solids if s.has_thickness(leaf_thickness)]
    rough_base = wall.base_ref_z_m + opening.sill_m
    jamb_base = opening.doorway.jamb_bottom_z_m
    jamb_height = rough_base + available_height - (max(rough_base, jamb_base)
                                                  if jamb_base is not None else rough_base)
    full_height = [s for s in solids
                   if s.height_m == pytest.approx(jamb_height, abs=_DIMENSION_TOLERANCE_M)]
    assert len(solids) == _FRAME_PIECE_COUNT + 2, "three frame pieces, a mullion and two leaves"
    assert len(leaves) == 2, "a double_swing door is two leaves"
    for leaf in leaves:
        assert (gltf["materials"][leaf.material_index]["alphaMode"]
                == ("BLEND" if glazed else "OPAQUE"))
        assert leaf.plan_dimensions_m[1] == pytest.approx(leaf_width, abs=_DIMENSION_TOLERANCE_M)
        assert leaf.height_m == pytest.approx((wall.base_ref_z_m + opening.sill_m + available_height
            - frame_width - opening.doorway.leaf_bottom_z_m)
            if opening.doorway.leaf_bottom_z_m is not None else available_height - 2 * frame_width,
                                              abs=_DIMENSION_TOLERANCE_M)

    # The mullion is the full-height piece standing on the opening's center station — the jambs
    # are the same height and can be the same face width, so position is what tells them apart.
    # Along the wall only: a catalog unit sets its frame toward a face, off the wall axis.
    center_x, center_z = _opening_center_plan_point(wall, opening)
    (x0, y0), (x1, y1) = wall.axis
    length = math.hypot(x1 - x0, y1 - y0)
    along = ((x1 - x0) / length, -(y1 - y0) / length)
    mullions = [s for s in full_height
                if s.has_thickness(_OPENING_FRAME_DEPTH_M)
                and s.has_thickness(mullion_width)
                and abs((s.center[0] - center_x) * along[0] + (s.center[2] - center_z) * along[1])
                < _DIMENSION_TOLERANCE_M]
    assert len(mullions) == 1, "exactly one center mullion, on the opening's center station"
    mullion_center = mullions[0].center
    leaf_midpoint = tuple(sum(leaf.center[axis] for leaf in leaves) / 2 for axis in range(3))
    for axis in (0, 2):
        assert leaf_midpoint[axis] == pytest.approx(mullion_center[axis],
                                                    abs=_DIMENSION_TOLERANCE_M), (
            "the two leaves must sit symmetrically either side of the mullion")


def test_the_porch_door_ships_the_french_door_solid_shape(catlin_model):
    """D-M-PORCH was retyped from a slider to a French pair (DT-EXT-FRENCH60) — a locked
    design decision (the door stays a french door), not a bug — so it now ships the same
    double-swing shape as any other French door: four frame pieces, a center mullion, and
    two leaves (see ``test_a_double_swing_door_ships_two_leaves_split_by_a_center_mullion``
    for the same math against the exterior French door).
    """
    gltf, blob = emit_gltf_dict(catlin_model)
    porch = next(op for op in catlin_model.openings if op.tag == "D-M-PORCH")
    wall = _host_wall(catlin_model, porch)
    solids, _hardware = _split_hardware(
        gltf, _product_solids_of_node(gltf, blob, catlin_model, porch))

    available_height = min(porch.height_m, wall.z1_m - wall.z0_m - porch.sill_m)
    frame_width = _frame_width_m(porch, available_height)
    clear_width = porch.width_m - 2 * frame_width
    mullion_width = min(frame_width, clear_width / _DOUBLE_SWING_MULLION_CLEAR_WIDTH_DIVISOR)
    leaf_width = (clear_width - mullion_width) / 2

    assert len(solids) == _FRAME_PIECE_COUNT + 2, "three frame pieces, a mullion and two leaves"
    porch_leaves = [solid for solid in solids
                      if solid.has_thickness(_WINDOW_GLAZING_THICKNESS_M)]
    assert len(porch_leaves) == 2, "the porch french door is two glazed leaves"
    for leaf in porch_leaves:
        assert leaf.plan_dimensions_m[1] == pytest.approx(leaf_width, abs=_DIMENSION_TOLERANCE_M)
    assert all(gltf["materials"][leaf.material_index]["alphaMode"] == "BLEND"
               for leaf in porch_leaves)


def test_the_laundry_pocket_ships_one_leaf_on_a_head_track(catlin_model):
    """D-M-LAUN is a pocket door.

    A pocket is drawn closed and coplanar on the same principle the slider below uses: the
    wall over the cavity is drywalled on both faces and genuinely reads solid, so the leaf
    fills its opening rather than being staged inside the wall. The cavity is modelled, but
    as framing — the ``pocketsplit-*`` members and the jamb pack relocated to its closed
    end. What separates it from a swing leaf here is the head track: a pocket has no floor
    track, so unlike the slider the rail sits at the top of the opening.
    """
    pocket = next(op for op in catlin_model.openings if op.tag == "D-M-LAUN")
    assert pocket.type_ref == "DT-POCKET-INT-36"
    door_type = next(dt for dt in catlin_model.plan.library.door_types
                     if dt.tag == "DT-POCKET-INT-36")
    assert door_type.width.inches == pytest.approx(36.0)

    gltf, blob = emit_gltf_dict(catlin_model)
    solids = _solids_of_node(gltf, blob, _opening_node(gltf, pocket.uid))
    assert pocket.cased_product is not None
    # The type's own 1 3/8" slab, not the schematic leaf.
    leaves = [solid for solid in solids
              if solid.has_thickness(pocket.cased_product.leaf_thickness_m)]
    assert len(solids) == 7  # receiving jamb, split mouth/head, leaf, metal head track
    assert min(s.center[1] - s.height_m / 2 for s in leaves) == pytest.approx(
        pocket.cased_product.leaf_bottom_z_m, abs=_DIMENSION_TOLERANCE_M)
    assert len(leaves) == 1, "a closed pocket door is a single coplanar leaf"


def test_a_synthetic_slider_ships_two_panels_without_an_assumed_bottom_track():
    """A synthetic opening, since D-M-PORCH is a French door: a closed slider stays
    coplanar, with two glazed panels meeting at a narrow stile over a low track.
    """
    parts = opening_parts(_synthetic_wall(), _synthetic_opening("door"),
                          DoorOperation.SLIDE, is_glazed=True)
    solids = [solid for part in parts for solid in part.solids]
    assert len(solids) == _FRAME_PIECE_COUNT + 2  # three frame pieces, stile, two panes


# --- rough openings and raked walls --------------------------------------------------------

def _synthetic_wall(top_z0_m: float | None = None, top_z1_m: float | None = None,
                    clad: bool = False) -> ResolvedWall:
    """A bare 4 m wall along +x with a single structure layer, for unit-level filling checks.

    ``clad=True`` adds a thin cladding band on the +y side, which is what qualifies a host
    for the exterior window casing.
    """
    layers = [ResolvedLayer(name="structure", material_ref="spf", thickness_m=0.14,
                            function="structure",
                            polygon=((0.0, -0.07), (4.0, -0.07), (4.0, 0.07), (0.0, 0.07)))]
    if clad:
        layers.append(ResolvedLayer(name="cladding", material_ref="fiber-cement",
                                    thickness_m=0.01, function="cladding",
                                    polygon=((0.0, 0.07), (4.0, 0.07), (4.0, 0.08), (0.0, 0.08))))
    return ResolvedWall(
        uid="W-TEST", tag="W-TEST", storey="main", assembly="EXT",
        axis=((0.0, 0.0), (4.0, 0.0)),
        layers=tuple(layers),
        z0_m=0.0, z1_m=3.0, top_z0_m=top_z0_m, top_z1_m=top_z1_m,
    )


def _synthetic_opening(kind: str, height_m: float = 2.0) -> ResolvedOpening:
    return ResolvedOpening(
        uid="OP-TEST", tag="OP-TEST", host_wall="W-TEST", type_ref="DT-TEST",
        width_m=0.9, height_m=height_m, sill_m=0.0, center_along_m=2.0,
        kind=kind, is_door=kind == "door",
    )


def test_a_window_in_an_unclad_wall_ships_no_exterior_casing():
    """The casing sits on a cladding plane; a host without one (concrete, interior) gets none."""
    parts = opening_parts(_synthetic_wall(), _synthetic_opening("window"), None)
    assert [part.key for part in parts] == ["frame", "glass"]


def test_a_window_in_a_clad_wall_ships_a_four_board_exterior_casing():
    parts = opening_parts(_synthetic_wall(clad=True), _synthetic_opening("window"), None)
    assert [part.key for part in parts] == ["frame", "glass", "exterior_trim"]
    trim = parts[-1]
    assert trim.material_key == "window_trim"
    assert len(trim.solids) == _TRIM_PIECE_COUNT
    for solid in trim.solids:
        # Every board sits proud of the exterior cladding face (y=0.08), not in the void.
        across = [y for _x, y in solid.ring]
        assert min(across) == pytest.approx(0.08, abs=1e-9)
        assert max(across) == pytest.approx(0.08 + _WINDOW_TRIM_PROUD_DEPTH_M, abs=1e-9)


def test_a_rough_opening_ships_no_product():
    """A rough opening is an unfilled void: the wall is carved, but no frame or panel is drawn."""
    mb = _MeshBuilder()
    _add_opening_filling(mb, _synthetic_wall(), _synthetic_opening("rough_opening"), None)
    assert mb.is_empty()


def test_a_product_under_a_raked_wall_top_stops_at_the_rake():
    """Mirrors buildOpening's ``availableHeight``: a gable wall's slope clips the product.

    Without this the door keeps its authored height and pushes its head through the roof plane
    — the same failure the raked wall body already guards against.
    """
    wall = _synthetic_wall(top_z0_m=3.0, top_z1_m=1.5)  # rakes down from start to end
    opening = _synthetic_opening("door", height_m=2.6)
    mb = _MeshBuilder()
    _add_opening_filling(mb, wall, opening, None)
    top_elevation = max(position[1] for _color, positions, _idx in mb.buckets()
                        for position in positions)
    # The lower jamb (at the +x end of the opening) sets the ceiling for the whole product.
    lower_jamb_along = opening.center_along_m + opening.width_m / 2
    rake_at_lower_jamb = 3.0 + (1.5 - 3.0) * (lower_jamb_along / 4.0)
    assert top_elevation == pytest.approx(rake_at_lower_jamb, abs=_DIMENSION_TOLERANCE_M)
    assert top_elevation < wall.z0_m + opening.sill_m + opening.height_m

pytestmark = pytest.mark.slow
