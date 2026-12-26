"""Floorplan slice → drawing IR.

Every 2D view is a ``Slice``; a floorplan is the auto-scaffolded plan slice cut 4' above a
storey floor. This builder projects the *resolved* geometry — per-layer wall polygons, real
framing member sections, insulation hatch, openings, room labels — into the pure-data 2D IR.
It never redraws from scalar specs (the old failure mode) and never re-measures: all numbers
come from the ``ResolvedModel``.
"""

from __future__ import annotations

from dataclasses import asdict

from shapely.geometry import Point, Polygon

from typehaus.emit.draw._shared import (
    PLAN_RESERVATION_SCALE,
    emit_bbox_dimension_chain,
    emit_facade_dimension_strings,
    emit_fixtures,
    emit_wall,
)
from typehaus.emit.draw._shared import (
    to_in as _in,
)
from typehaus.emit.draw.dimension_rows import tier_offsets
from typehaus.emit.draw.door_symbols import (
    DOOR_SLIDING,
    DOOR_SWING,
    DOOR_SWING_DOUBLE,
    door_symbol_params,
    passage_symbol,
    symbol_is_centre_anchored,
    symbol_name_for_operation,
)
from typehaus.emit.draw.lineweights import LIGHT, PROFILE
from typehaus.emit.draw.plan_alarms import _alarm_glyph_boxes, _emit_alarms
from typehaus.emit.draw.plan_annotations import plan_notes
from typehaus.emit.draw.plan_attic_access import emit_attic_accesses
from typehaus.emit.draw.plan_dimensions import emit_interior_dimension_chains
from typehaus.emit.draw.plan_labels import _block_box, emit_room_blocks
from typehaus.emit.draw.plan_marks import (
    emit_opening_mark,
    opening_type_marks,
    preferred_normal,
)
from typehaus.emit.draw.plan_posts import emit_posts
from typehaus.emit.draw.plan_voids import (
    emit_floor_opening_notes,
    emit_floor_opening_rings,
)
from typehaus.emit.draw.plan_window_wells import emit_window_wells
from typehaus.emit.draw.scene import Polyline, Scene, SceneBuilder, Symbol, Text
from typehaus.emit.draw.stair_symbol import emit_stairs
from typehaus.emit.draw.typography import TEXT_PT
from typehaus.model.enums import DoorOperation
from typehaus.quantities import M_PER_IN
from typehaus.resolve.assembly_material import is_cast_beam, is_flatwork
from typehaus.resolve.door_plan_dimensions import door_plan_dimensions
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.geometry_bypass_doors import sliding_door_dimensions
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_intersection import deck_walls
from typehaus.resolve.room_openings import closed_by_access_panel
from typehaus.resolve.solid_categories import in_slab_family

#: The placeable domains an ARCHITECTURAL plan draws. Electrical (``E-POWR``) and mechanical
#: (``M-EQPT``) devices are excluded even though ``emit_fixtures`` can draw them: they have
#: their own sheets — E-10x, E-20x and M-10x already build from the same resolved objects —
#: and without this filter ~90 ``ED-T-LT-CAN4`` and ``REG-T-ERV-SUP`` glyphs land over
#: catlin's main-floor room plan.
ARCHITECTURAL_DOMAINS = frozenset({"plumbing", "appliance", "furniture"})


def build_floorplan(model: ResolvedModel, storey: str, *,
                    dimension_scale: float = PLAN_RESERVATION_SCALE) -> Scene:
    """Build the plan-slice IR scene for one storey tag.

    ``dimension_scale`` is the scale the dimension tiers are spaced for; a permit sheet
    passes the one it chose (``floorplan_sheet``), so the tiers print at the same
    paper distances whatever the plot scale.
    """
    b = SceneBuilder(name=f"plan-{storey}", units="in")
    # A dormer's walls stand on the roof deck, over the ceiling: no floor plan cuts them.
    on_deck = deck_walls(model.plan)
    walls = [w for w in model.walls if w.storey == storey and w.tag not in on_deck]

    for wall in walls:
        emit_wall(b, wall)
    slab_boxes = _emit_slabs(b, model, storey, dimension_scale)
    _emit_grade_beams(b, model, storey)
    emit_window_wells(b, model, storey)
    mark_boxes = _emit_openings(b, model, {w.tag for w in walls}, storey)
    # The floor opening's RING before the stair and its NOTE after, for two different
    # reasons. The ring seeds the stair symbol's segment ledger — a well's own edge is the
    # arrival nosing of the flight that comes up through it, and drawing both is the doubled
    # line a reader counts as an extra riser. The note has to dodge ``UP 16 R``, which does
    # not exist until the stair has been placed.
    opening_segments = emit_floor_opening_rings(b, model, storey)
    hatch_boxes = emit_attic_accesses(b, model, storey, scale=dimension_scale)
    stair_boxes = emit_stairs(b, model, storey, opening_segments)
    _emit_railings(b, model, storey)
    emit_posts(b, model, storey)
    alarm_boxes = _alarm_glyph_boxes(model, storey, dimension_scale)
    void_boxes = emit_floor_opening_notes(b, model, storey, stair_boxes + slab_boxes,
                                          dimension_scale, mark_boxes + alarm_boxes)
    # Order is the whole argument here. A mark bubble is pinned to its opening and an alarm
    # glyph to its device — neither can move — so the room block, which is the one thing on
    # the plan free to sit anywhere inside its own room, is placed last among the three and
    # told where the other two already are. Its caption then goes back the other way: the
    # block is fixed by the time the alarm's SD/CO label picks a side.
    room_boxes = emit_room_blocks(b, model, storey,
                                  avoid=(mark_boxes + void_boxes + alarm_boxes + stair_boxes
                                         + hatch_boxes),
                                  prefer=_placeable_boxes(model, storey),
                                  scale=dimension_scale)
    # Floor heat is MECHANICAL and now lives in ``_shared.emit_floor_heat`` for the HVAC
    # plan to adopt; the smoke/CO alarms stay, because A-1xx is where a plan reviewer looks
    # for them and ``code.R314``/``R315`` reconcile against the same elements.
    _emit_alarms(b, model, storey, room_boxes + mark_boxes, dimension_scale)
    emit_fixtures(b, model, storey, domains=ARCHITECTURAL_DOMAINS, labels=False)
    # Three dimension tiers, inner to outer: per-facade opening strings, the face-to-face
    # interior partition chains, the overall bbox chain. Each sits outside the last so a
    # reader walks from the detail to the extent. Spacing is PAPER-constant (NCS: 9/16" to
    # the first line, 3/8" between), with room for the stagger rows (``dimension_rows``).
    facade, interior, overall = tier_offsets(dimension_scale)
    emit_facade_dimension_strings(b, model, walls, offset=facade, scale=dimension_scale)
    emit_interior_dimension_chains(b, walls, offset=interior, scale=dimension_scale, model=model)
    emit_bbox_dimension_chain(b, walls, offset=-overall, reference="face")
    _emit_notes(b, model, storey)
    return b.build()


def _emit_notes(b: SceneBuilder, model: ResolvedModel, storey: str) -> None:
    for tag, at, lines, end in plan_notes(model, storey):
        if end is not None:
            b.add(Polyline(points=(at, end), layer="A-ANNO-TEXT", lineweight=LIGHT, tag=tag))
        b.add(Text(anchor=at, content="\n".join(lines), height_pt=TEXT_PT, layer="A-ANNO-TEXT"))


def _placeable_boxes(model: ResolvedModel,
                     storey: str) -> list[tuple[float, float, float, float]]:
    """Plan boxes of everything ``emit_fixtures`` will draw on this sheet, in metres.

    Handed to the room block as a *preference*, not a constraint — see
    ``plan_labels._place_block``. The same ``ARCHITECTURAL_DOMAINS`` filter the drawing
    itself uses, so the block is told about exactly what will be on the paper beside it and
    nothing that will not.
    """
    boxes: list[tuple[float, float, float, float]] = []
    for item in model.canvas_objects:
        if item.storey != storey or item.domain not in ARCHITECTURAL_DOMAINS:
            continue
        if len(item.footprint) < 3:
            continue
        xs = [point[0] for point in item.footprint]
        ys = [point[1] for point in item.footprint]
        boxes.append((min(xs), min(ys), max(xs), max(ys)))
    return boxes


def _door_operation(model: ResolvedModel, type_ref: str | None) -> DoorOperation:
    """The authored operation of a door opening's product type (default: a hinged leaf)."""
    if type_ref is None:
        return DoorOperation.SWING
    door_type = next((t for t in model.plan.library.door_types if t.tag == type_ref), None)
    return door_type.operation if door_type is not None else DoorOperation.SWING


def _emit_openings(b: SceneBuilder, model: ResolvedModel, wall_tags: set[str],
                   storey: str) -> list[tuple[float, float, float, float]]:
    """Draw every opening's plan glyph and its A-601 schedule mark.

    The mark replaced ``op.tag``. A tag is what the plan source calls the element and it is
    the wrong thing to print on a drawing: ``WIN-M-EAST-MID`` is thirteen characters of
    authoring vocabulary next to a 27" unit, and the plan carried one for every window in
    the house. What a reader needs is the schedule row — see ``plan_marks``.
    """
    marks = opening_type_marks(model)
    boxes: list[tuple[float, float, float, float]] = []
    rooms = [Polygon(room.clear_face) for room in model.rooms
             if room.storey == storey and len(room.clear_face) >= 3]
    for op in model.openings:
        if op.host_wall not in wall_tags:
            continue
        wall = model.wall(op.host_wall)
        if wall is None:
            continue
        (sx, sy), (ex, ey) = wall.axis
        _origin, _tangent, (normal_x, normal_y), axis_length = wall_frame(wall)
        length = axis_length or 1.0
        cx, cy = opening_center(wall, op) or (sx, sy)
        angle = wall_angle(sx, sy, ex, ey)
        mark = marks.get(op.tag)
        if closed_by_access_panel(model, op):
            continue  # shut, and below the plan cut: never a glazing bar
        if op.is_door:
            b.add(door_symbol(model, op, (cx, cy), (ex - sx, ey - sy), length, angle,
                              wall.thickness_m / M_PER_IN))
        elif op.is_passage:  # leafless: jambs, never a glazing bar
            b.add(passage_symbol(op, _in((cx, cy)), angle, wall.thickness_m / M_PER_IN))
        else:
            b.add(Symbol(
                name="window-mark", insert=_in((cx, cy)), rotation=angle,
                scale=op.width_m / M_PER_IN, layer="A-GLAZ", uid=op.uid,
                params={"width_in": op.width_m / M_PER_IN,
                        **({"lites": op.lites} if op.lites > 1 else {})},
            ))
        if mark is not None:
            boxes.append(emit_opening_mark(
                b, mark, (cx, cy),
                preferred_normal((cx, cy), (normal_x, normal_y), rooms),
                op.is_door, op.uid))
    return boxes


def door_symbol(model: ResolvedModel, op, center: tuple[float, float],
                axis_delta: tuple[float, float], length: float, angle: float,
                host_wall_thickness_in: float) -> Symbol:
    """The plan glyph matching the door's authored operation.

    A hinged leaf is anchored at its *hinge* so the drawn leaf and arc describe the
    authored handing; every other glyph is symmetric about the opening and anchors at the
    centre. Which of the two applies is the symbol's property, not the caller's — but the
    handed jamb reaches the params either way, because a pocket panel parks
    toward the same jamb a hinged leaf would hang from.
    """
    authored = model.plan.by_tag(op.tag)
    name = symbol_name_for_operation(_door_operation(model, op.type_ref))
    width_in = op.width_m / M_PER_IN
    hinge_jamb_sign = -1.0 if op.flip_hinge else 1.0
    dimensions = (door_plan_dimensions(op, model.wall(op.host_wall))
                  if name in (DOOR_SWING, DOOR_SWING_DOUBLE) else None)
    placement = op.doorway.exterior_placement if op.doorway else None
    if placement and name != DOOR_SLIDING:  # a slider's dimensions carry its own normal
        center = (center[0] - axis_delta[1] / length * placement.leaf_normal_m,
                  center[1] + axis_delta[0] / length * placement.leaf_normal_m)
    # A hinged leaf hangs at the jamb face and is the leaf's width (resolve/door_sizing).
    hinge_half_m, leaf_in = op.width_m / 2, width_in
    if dimensions is not None:
        hinge_half_m = dimensions.hinge_half_m
        leaf_in = dimensions.leaf_width_m / M_PER_IN
    insert = center if symbol_is_centre_anchored(name) else (
        center[0] + hinge_jamb_sign * axis_delta[0] / length * hinge_half_m,
        center[1] + hinge_jamb_sign * axis_delta[1] / length * hinge_half_m)
    params = door_symbol_params(name, leaf_in, op.height_m / M_PER_IN,
                                  -1.0 if op.flip_swing else 1.0,
                                  hinge_jamb_sign=hinge_jamb_sign,
                                  host_wall_thickness_in=host_wall_thickness_in,
                                  maximum_opening_degrees=getattr(
                                      authored, "maximum_opening_degrees", 90.0))
    if dimensions is not None:
        params.update({key.removesuffix("_m") + "_in": value / M_PER_IN
                       for key, value in asdict(dimensions).items()
                       if key != "leaf_width_m"})
    if name == DOOR_SLIDING:
        params.update({key.removesuffix("_m") + "_in": value / M_PER_IN for key, value
                       in asdict(sliding_door_dimensions(op, model.wall(op.host_wall))).items()})
    return Symbol(
        name=name, insert=_in(insert), rotation=angle, scale=leaf_in, layer="A-DOOR",
        uid=op.uid, params=params,
    )


def surface_outlines(model: ResolvedModel, storey: str) -> list[tuple]:
    """``(outline, uid, tag)`` of every walking surface drawn on ``storey``'s plan.

    A FLOOR SYSTEM'S DECK SHEET COUNTS, not only a Slab. An exterior deck modelled as a
    FloorSystem's ``subfloor`` (rather than a ``datum="walking_surface"`` Slab on top of its
    joists) is the right model, but a subfloor sheet is not a solid, so reading ``model.floors``
    beside ``model.solids`` is what keeps it on the drawing.
    """
    seen_outlines: set[tuple[tuple[float, float], ...]] = set()
    found: list[tuple] = []
    rooms = [Polygon(room.clear_face) for room in model.rooms
             if room.storey == storey and len(room.clear_face) >= 3]

    def _take(outline, uid: str, tag: str) -> None:
        outline_key = tuple(sorted((round(x, 6), round(y, 6)) for x, y in outline))
        if outline_key not in seen_outlines:
            seen_outlines.add(outline_key)
            found.append((outline, uid, tag))

    # Flatwork (walks, drives) is site work: C-101 draws it, and a drive running to the lot
    # line would otherwise set this sheet's extent and drop its scale.
    for slab in sorted((s for s in model.solids
                        if in_slab_family(s.category) and s.storey == storey
                        and not is_flatwork(model.plan, s)
                        and s.dish is None),  # a drain dish lies inside its slab (#148)
                       key=lambda s: s.uid):
        _take(slab.outline, slab.uid, slab.tag)
    # Only a deck no rooms sit on: an interior floor's subfloor covers the whole storey and
    # drawing its rectangle would put a box over every room plan.
    walled = {wall.storey for wall in model.walls}
    for floor in sorted((f for f in model.floors
                         if f.storey == storey and len(f.deck_outline) >= 3),
                        key=lambda f: f.uid):
        if _is_interior_floor(model, floor, rooms):
            continue
        if not rooms and floor.storey in walled and _has_enclosing_walls(model, floor):
            continue
        _take(floor.deck_outline, floor.uid, floor.tag)
    return found


def _emit_slabs(b: SceneBuilder, model: ResolvedModel, storey: str,
                scale: float) -> list[tuple[float, float, float, float]]:
    """Draw every walking surface's outline on its storey's plan; returns its label boxes."""
    from typehaus.emit.draw.floor_sheet.names import surface_name

    boxes: list[tuple[float, float, float, float]] = []
    rooms = [Polygon(room.clear_face) for room in model.rooms
             if room.storey == storey and len(room.clear_face) >= 3]
    for outline, uid, tag in surface_outlines(model, storey):
        b.add(Polyline(points=tuple(_in(p) for p in outline), layer="A-SLAB",
                       closed=True, lineweight=PROFILE, uid=uid, tag=tag))
        cx = sum(p[0] for p in outline) / len(outline)
        cy = sum(p[1] for p in outline) / len(outline)
        # ONLY A SURFACE NO ROOM ALREADY NAMES. A slab under a room is that room's floor,
        # and a second caption over ``LIVING / 748 SF`` names the same ground twice. What is
        # left is what a reader needs named because nothing else on the sheet does: the porch,
        # the balcony, the breezeway deck, a landing pad at a threshold.
        if any(room.contains(Point(cx, cy)) for room in rooms):
            continue
        name = surface_name(model, tag, Polygon([_in(p) for p in outline]), storey)
        b.add(Text(anchor=_in((cx, cy)), content=name, height_pt=TEXT_PT,
                   layer="A-SLAB", align="center"))
        boxes.append(_block_box((cx, cy), [(name, TEXT_PT)], scale))
    return boxes


def _emit_grade_beams(b: SceneBuilder, model: ResolvedModel, storey: str) -> None:
    """A cast beam is buried below the cut: dashed hidden outline, labelled, never a wall."""
    for solid in sorted((s for s in model.solids
                         if s.category == "beam" and s.storey == storey),
                        key=lambda s: s.uid):
        if not is_cast_beam(model.plan, model.plan.by_tag(solid.tag)):
            continue
        b.add(Polyline(points=tuple(_in(p) for p in solid.outline), layer="A-SLAB",
                       closed=True, lineweight=LIGHT, linetype="HIDDEN2",
                       uid=solid.uid, tag=solid.tag))
        cx = sum(p[0] for p in solid.outline) / len(solid.outline)
        cy = sum(p[1] for p in solid.outline) / len(solid.outline)
        b.add(Text(anchor=_in((cx, cy)), content="GRADE BEAM, BELOW",
                   height_pt=TEXT_PT, layer="A-SLAB", align="center"))


#: Share of a deck's area that must lie under rooms before it counts as an interior floor.
#: Catlin separates at 0.0 % against 90.6 %, so the threshold is nowhere near anything.
_INTERIOR_FLOOR_COVERAGE = 0.5


def _is_interior_floor(model: ResolvedModel, floor, rooms) -> bool:
    """True when rooms sit on this floor, so its outline would box in the room plan.

    Replaces "does a wall stand inside the footprint", which was a proxy for the same
    question and stopped agreeing with it. The north entry's landing is an open-air deck with
    a SCREEN WALL standing on it: once the screen and the landing shared a storey the proxy
    called the landing interior and silently dropped it from A-102 — while the porch and the
    balcony, which no wall touches, kept drawing. Rooms are what the rule is actually about;
    the docstring always said so.
    """
    if not rooms:
        return False
    deck = Polygon(floor.deck_outline)
    if not deck.is_valid or deck.area <= 1e-9:
        return False
    covered = sum(deck.intersection(room).area for room in rooms if room.is_valid)
    return covered / deck.area >= _INTERIOR_FLOOR_COVERAGE


def _has_enclosing_walls(model: ResolvedModel, floor) -> bool:
    """True when a wall on this floor's storey stands inside its deck footprint.

    The test for "this deck is part of the building" rather than a free-standing platform.
    An interior floor is walled and its outline is redundant with the room plan; a porch,
    a balcony and a breezeway deck are not, and they are the whole reason this draws.
    """
    xs = [p[0] for p in floor.deck_outline]
    ys = [p[1] for p in floor.deck_outline]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for wall in model.walls:
        if wall.storey != floor.storey:
            continue
        for point in wall.axis:
            if x0 - 1e-9 <= point[0] <= x1 + 1e-9 and y0 - 1e-9 <= point[1] <= y1 + 1e-9:
                return True
    return False


def railing_outlines(model: ResolvedModel, storey: str) -> list:
    """The railing solids a floor plan draws on ``storey``, one per plan footprint."""
    seen: set[tuple[tuple[float, float], ...]] = set()
    found = []
    for solid in (s for s in model.solids
                  if s.category == "railing" and s.storey == storey and len(s.outline) >= 3):
        # ``rail_count`` rails share one plan footprint — they are stacked in Z, which plan
        # cannot show — so only the first of each coincident outline is drawn.
        key = tuple(sorted((round(x, 6), round(y, 6)) for x, y in solid.outline))
        if key not in seen:
            seen.add(key)
            found.append(solid)
    return found


def _emit_railings(b: SceneBuilder, model: ResolvedModel, storey: str) -> None:
    """Draw guards and handrails: the rail line, plus every post's true plan section.

    A guard is the one piece of a stair well a plan reader looks for, and the 3D view was
    the only place it existed — an open well edge and a guarded one drew identically. Each
    resolved railing solid is drawn as its own extruded outline, exactly as the 3D viewer
    builds it: a post reads as its true plan section (1 1/2" square for a 2x2 newel) and a
    rail as the 1 1/2" band it sweeps along the path, which is the line down the guard.

    Guards top out at 42", below the 4' plan cut, so this is *below-cut* linework — hence
    the light 0.25 lineweight rather than the cut-wall weights ``emit_wall`` uses.

    THE INFILL IS DELIBERATELY NOT DRAWN. The ``category == "railing"`` filter is the frame
    — posts and rails — and the pickets, cable and lites land on ``railing_infill`` /
    ``railing_glass`` (→ resolve/railings/parts.py), so they fall out of this pass with no
    code here to exclude them. That is the intended behaviour, not an oversight:

    * At 1/4"=1'-0" a 3/4" picket is 0.016" on paper and its pitch is 0.10". The balcony
      guard alone would put 92 near-coincident squares on the sheet, which reads as a smudge
      down the guard line and swamps the rail band that is actually saying something.
    * A-RAIL's job on a floor plan is to say *this edge is guarded*. The rail band already
      says it. What the infill **is** belongs on the section, and ``emit/draw/section.py``
      already cuts ``model.solids`` unfiltered, so a picket, a cable and a glass lite each
      appear there at their true section and with their own material hatch.
    """
    for solid in railing_outlines(model, storey):
        b.add(Polyline(points=tuple(_in(point) for point in solid.outline), closed=True,
                       layer="A-RAIL", lineweight=LIGHT, uid=solid.uid, tag=solid.tag))


def wall_angle(sx: float, sy: float, ex: float, ey: float) -> float:
    import math

    return math.degrees(math.atan2(ey - sy, ex - sx))
