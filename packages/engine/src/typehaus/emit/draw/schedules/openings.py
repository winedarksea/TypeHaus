"""A-601 / A-602 / A-603 — the opening and room-finish schedules.

A-601 and A-602 carry the energy columns a plan reviewer looks for first: every column is
read off the *type*, and a type that states nothing prints ``—``. An assumed U-factor or a
defaulted SHGC on a schedule is a compliance claim nobody made.

Lengths print through ``feet_inches_8th`` (RO, jamb and frame to 1/16"), and the tables flow at
one legible size across continuation sheets (``paged_tables``) rather than shrinking to fit.
"""

from __future__ import annotations

import re

from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.model.enums import DoorOperation
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

#: Secure-side rank (A115.1G "outside"): outdoors, then a garage or unconditioned space,
#: then circulation. Lower is outside; a tie goes to the larger room.
_OUTSIDE_RANK = {"garage": 1, "unconditioned": 1, "hallway": 2, "foyer": 2, "stair": 2}


#: The symbol sheet's key to the opening schedules' columns, kept beside ``door_hand``
#: so the two cannot drift.
HAND_LEGEND = (
    ("Hand: seen from",
     "the FROM side of the door schedule, the secure (outside) side of ANSI/DHI A115.1G: "
     "outdoors, else a garage or unconditioned space, else the hall or stair, else the larger "
     "room"),
    ("LH / RH", "hinges on the viewer's left / right; the door swings away from the viewer"),
    ("LHR / RHR", "hinges on the viewer's left / right; the door swings toward the viewer"),
    ("PAIR / PAIR R", "a pair swinging away from / toward the viewer; active leaf per HW set"),
    ("—", "does not swing: pocket, sliding, bifold, overhead"),
    ("RO sill", "rough-opening bottom above its level (listed in the schedule's notes); a door "
     "on a framed floor stands on the subfloor"),
    ("Jamb", "stock set as-is, ripped from a stock depth, extended, a milled flat jamb, or a "
     "KD (knock-down steel) frame to the wall; — comes with the unit or kit"),
    ("Undercut", "leaf bottom over the higher finished floor; cut: what comes off the stock "
     "slab on site; sealed: a sweep or automatic bottom closes it"),
    ("Net clear", "door: clear passage, * an estimate (see its notes); window: the maker's "
     "published net clear opening"),
    ("Hinge", "window: the side a sash hinges on, seen from outside, and its compass side"),
)


def opening_tables(model: ResolvedModel, kinds: str = "all") -> list[ScheduleBlock]:
    """``door``: A-601's blocks; ``window``: A-602's. Rows sort by the plan's mark
    (``plan_marks.opening_type_marks``), so one mark's openings stand together."""
    from typehaus.emit.draw.plan_marks import opening_type_marks
    from typehaus.emit.draw.schedules.door_schedule import door_tables
    from typehaus.emit.draw.schedules.window_schedule import window_tables

    marks = opening_type_marks(model)
    ordered = sorted(model.openings, key=lambda o: (mark_key(marks.get(o.tag)), o.tag))
    tables: list[ScheduleBlock] = []
    if kinds in ("all", "door") and (doors := [o for o in ordered if o.is_door]):
        types = {item.tag: item for item in model.plan.library.door_types}
        tables.extend(door_tables(model, doors, types, marks))
    if kinds in ("all", "window"):
        types = {item.tag: item for item in model.plan.library.window_types}
        tables.extend(window_tables(model, ordered, types, marks))
    return tables


def ro_sill_m(model: ResolvedModel, opening) -> float | None:
    """The RO bottom above its storey's datum. ``sill_m`` is off the host's base, which a
    curb or stem wall lifts off the datum (D-B-SUNKEN on W-B-S3-FR)."""
    wall = model.wall(opening.host_wall)
    storey = model.plan.storey(getattr(wall, "storey", "") or "")
    if wall is None or storey is None:
        return opening.sill_m
    return wall.base_ref_z_m + opening.sill_m - storey.elevation.meters


def level_datums(model: ResolvedModel, openings) -> str:
    """``Basement -9'-1 7/16", Main floor 0'-0"``: the levels ``openings`` stand on."""
    from typehaus.emit.draw.view_titles import storey_name

    walls = (model.wall(o.host_wall) for o in openings)
    storeys = {s for w in walls if (s := getattr(w, "storey", ""))}
    found = sorted((s for s in model.plan.storeys if s.tag in storeys),
                   key=lambda s: s.elevation.meters)
    return ", ".join(f"{storey_name(s.tag)} {_fi(s.elevation.meters, 16)}" for s in found)


def _write_opening_schedule(pdf, model: ResolvedModel, number: str, name: str,
                            kinds: str = "all", *, page: int = 0) -> None:
    """One page of A-601 / A-602; ``number`` is this page's own (``A-601.1``)."""
    write_tables(pdf, model, number, name, opening_tables(model, kinds), page)


def mark_key(mark: str | None) -> tuple:
    """``D2`` < ``D10`` < ``D13a``; unmarked openings last."""
    if not mark:
        return ("~", 0, "")
    digits = "".join(c for c in mark[1:] if c.isdigit())
    return (mark[0], int(digits or 0), mark[1 + len(digits):])


def _fi(length_m: float | None, denominator: int = 8) -> str:
    return "—" if length_m is None else feet_inches_8th(length_m / M_PER_IN, denominator)


def size_pair(width_m: float | None, height_m: float | None, denominator: int = 8) -> str:
    if width_m is None or height_m is None:
        return _fi(width_m, denominator) if width_m is not None else "—"
    return f"{_fi(width_m, denominator)} × {_fi(height_m, denominator)}"


def in_inches(text: str) -> str:
    """``0'-4 9/16" stock`` as a door shop reads it: ``4 9/16" stock``."""
    return re.sub(r"\b0'-(?:0 (?=\d))?", "", text)


def undercut_text(sizing, spec) -> str:
    """``3/4" cut 3/8"``: the hung undercut and the site cut; ``—`` for an unhung leaf."""
    if sizing is None or sizing.undercut_m <= 0 or getattr(spec, "exterior", False):
        return "—"
    from typehaus.emit.draw.structural_common import inches

    text = inches(sizing.undercut_m)
    if sizing.leaf_cut_m > 1e-4:
        text += f" cut {inches(sizing.leaf_cut_m)}"
    return text + (" sealed" if getattr(spec, "bottom_seal", False) else "")


def viewed_from_left(model: ResolvedModel, opening) -> bool:
    """Whether the secure ("outside") side of a door is its wall's left.

    That side is outdoors, else a garage or unconditioned space, else circulation, else the
    larger room; with nothing either side, the side the leaf swings away from."""
    from typehaus.resolve.room_lookup import opening_rooms

    def rank(room) -> tuple:
        if room is None:
            return (0, 0.0, 0)
        return (_OUTSIDE_RANK.get(room.occupancy, 3), -room.area_m2, 0)

    left, right = (rank(room) for room in opening_rooms(model, opening))
    return left < right or (left == right and opening.flip_swing)


def door_hand(model: ResolvedModel, opening, spec) -> str:
    """ANSI/DHI A115.1G hand, seen from the secure side; ``—`` if it does not swing.

    Hinges on the viewer's right read RH; a leaf swinging toward the viewer adds R (reverse).
    A pair is named ``PAIR`` because no active leaf is modelled. Unflipped, the leaf hangs on
    the END-node jamb and swings toward the wall's left normal (``ResolvedOpening``).
    """
    operation = getattr(spec, "operation", DoorOperation.SWING)
    if operation not in (DoorOperation.SWING, DoorOperation.DOUBLE_SWING) \
            or model.wall(opening.host_wall) is None:
        return "—"
    viewer_left = viewed_from_left(model, opening)
    reverse = viewer_left != opening.flip_swing
    if operation == DoorOperation.DOUBLE_SWING:
        return "PAIR R" if reverse else "PAIR"
    hinge_right = viewer_left == opening.flip_hinge
    return ("RH" if hinge_right else "LH") + ("R" if reverse else "")


def jamb_text(sizing, spec=None) -> str:
    """The jamb as hung: stock set as-is, ripped from a stock, extended, or a milled flat.
    With the type: a KD frame's throat and a trimless type's site-built flat jamb, both to
    the wall's finish-to-finish depth."""
    if sizing is None:
        return "—"
    wall = getattr(sizing, "wall_depth_m", None)
    if sizing.jamb_depth_m is None:
        if wall is None or spec is None:
            return "—"
        if spec.factory_frame:
            return f"KD frame to {_fi(wall, 16)} wall"
        return f"{_fi(wall, 16)} flat, site-built" if spec.trimless else "—"
    depth = _fi(sizing.jamb_depth_m, 16)
    if sizing.jamb_material_ref:
        return f"{depth} flat, {sizing.jamb_material_ref}"
    stock = _fi(sizing.jamb_stock_m, 16)
    if sizing.jamb_rip_m > 0:
        return f"{depth} rip of {stock}"
    if sizing.jamb_extension_m > 0:
        return f"{depth} = {stock} + ext."
    return f"{stock} stock"


def _eighths(length_m: float) -> str:
    """Inches to the nearest 1/8": a 27 1/2" RO must not print as 28"."""
    return f"{round(length_m / M_PER_IN * 8) / 8:g}"


def energy_columns(spec, is_door: bool) -> tuple[str, ...]:
    """The columns a plan reviewer opens A-601/A-602 for, and never a default.

    U-factor is what N1102.1.2 grades a fenestration unit on, and this set carried the
    number in the library and printed it nowhere. SHGC, VT, operation and tempered glazing
    are the other four a Minnesota reviewer reads off the schedule — SHGC because the
    energy certificate has a line for the area-weighted average, tempered because R308.4
    derives the *locations* from geometry and can never know what was ordered.

    ``—`` is a type that states nothing, and it is never filled in: a defaulted SHGC on a
    permit schedule is a compliance claim nobody made. An UNGLAZED door has no SHGC and no
    VT to state — not a missing number but an absent property — and prints ``—`` for both
    however the product is spelled.

    **Operation joins the door table.** It is the one column here that is not a performance
    claim: ``DoorOperation`` is a closed vocabulary that drives the plan symbol and the
    framing pattern, so what prints is what the model built, and swing / slide / pocket /
    overhead is the first thing a door supplier reads off a schedule. Its default (SWING)
    is a product configuration the rest of the set already acts on, not an invented number
    of the kind the ``—`` rule exists to forbid — the same call A-602 already made.
    """
    u_factor = getattr(spec, "u_factor", None)
    u_text = f"{u_factor.u_us:.2f}" if u_factor is not None else "—"
    shgc, vt = getattr(spec, "shgc", None), getattr(spec, "vt", None)
    if is_door and not getattr(spec, "glazed", False):
        shgc = vt = None  # a solid leaf has no glazing to state these of
    operation = getattr(spec, "operation", None)
    return (u_text,
            f"{shgc:.2f}" if shgc is not None else "—",
            f"{vt:.2f}" if vt is not None else "—",
            str(getattr(operation, "value", operation or "—")).upper(),
            "YES" if getattr(spec, "tempered", False) else "—")


def room_finish_tables(model: ResolvedModel) -> list[ScheduleTable]:
    """A-603 — the room finish schedule, and the fixtures that stand in each room.

    Every column is DERIVED: ``Room.floor_finish``, the ceiling the resolver worked out per
    deck region, and the bounding walls' own assemblies. ``—`` is printed where a room states
    nothing, never a guess.
    """
    rooms = sorted(model.rooms, key=lambda r: (r.storey or "", r.tag))
    types = {item.tag: item for item in (*model.plan.library.fixture_types,
                                         *model.plan.library.appliance_types)}
    rows = [(room.tag, (room.storey or "—"), _finish(room, "floor_finish"),
             _base_finish(model, room), _wall_finish(model, room),
             _ceiling_finish(model, room), f"{room.area_m2 * 10.7639:,.0f}")
            for room in rooms]
    outdoors = _on_exterior_face(model)
    fixture_rows = [
        (fixture.tag, "Exterior" if fixture.tag in outdoors
         else getattr(fixture, "room", None) or "—", fixture.element_kind,
         fixture.type_ref,
         f"{_eighths(types[fixture.type_ref].footprint[0].inches * M_PER_IN)}\" × "
         f"{_eighths(types[fixture.type_ref].footprint[1].inches * M_PER_IN)}\"")
        for storey in model.plan.storeys
        for fixture in model.plan.storey_elements(storey.tag)
        if fixture.element_kind in {"Fixture", "Appliance"} and fixture.type_ref in types
    ]
    return [
        ScheduleTable("ROOM FINISH SCHEDULE",
                      ("Room", "Storey", "Floor", "Base", "Walls", "Ceiling", "Area (ft2)"),
                      rows),
        ScheduleTable("FIXTURES AND APPLIANCES",
                      ("Tag", "Room", "Kind", "Type", "Footprint (envelope)"), fixture_rows),
    ]


def _write_room_finish_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                                page: int = 0) -> None:
    write_tables(pdf, model, number, name, room_finish_tables(model), page)


def _on_exterior_face(model) -> set[str]:
    """Placeables hosted on an envelope wall's weather face (a wall hydrant): the room such a
    fixture names is only the one behind it."""
    from typehaus.resolve.room_openings import exterior_side, rooms_by_storey

    index = rooms_by_storey(model)
    out = set()
    for obj in model.canvas_objects:
        wall = model.wall(obj.attachment_wall) if obj.attachment_wall else None
        if wall is not None and exterior_side(model, wall, index) == obj.attachment_face:
            out.add(obj.tag)
    return out


def _finish(room, field: str) -> str:
    """A room's stated finish, or ``—``. Never a default — see the schedule's docstring."""
    value = getattr(room, field, None)
    return str(value) if value else "—"


def _base_finish(model, room) -> str:
    """Base stock and height from the room's derived ``base_runs``, or ``—``. A base the
    floor trade sets (resilient, tile, flash cove) is named by its kind, not the floor."""
    from typehaus.takeoff.interior_trim import _KIND

    names = sorted({f'{run.material_ref if run.kind == "trim" else _KIND.get(run.kind, run.kind)}'
                    f' {_eighths(run.height_m)}"'
                    for run in model.base_runs if run.room in (room.tag, room.uid)})
    return " / ".join(names) if names else "—"


def _wall_finish(model, room) -> str:
    """The room-side board of each bounding wall: the thick layer standing furthest
    toward the room (a coating has no depth, so it never wins)."""
    from typehaus.resolve.geometry import normal, sub, unit
    from typehaus.resolve.paneling import _room_side_sign
    from typehaus.resolve.room_walls import bounding_walls

    cx = sum(p[0] for p in room.clear_face) / max(len(room.clear_face), 1)
    cy = sum(p[1] for p in room.clear_face) / max(len(room.clear_face), 1)
    from typehaus.emit.draw.schedules.paint import paint_mark

    names: set[str] = set()
    marks: set[str] = set()
    for wall, _span in bounding_walls(model, room):
        n = normal(unit(sub(wall.axis[1], wall.axis[0])))
        sign = _room_side_sign(wall, (cx, cy))
        best, ref = float("-inf"), ""
        coat_reach, coat = float("-inf"), None
        for layer in wall.layers:
            if not layer.material_ref or not layer.polygon:
                continue
            reach = max(((x - wall.axis[0][0]) * n[0] + (y - wall.axis[0][1]) * n[1]) * sign
                        for x, y in layer.polygon)
            if layer.thickness_m <= 0:
                # A coating has no depth: the room-side one is the paint mark (A-604).
                mark = paint_mark(model.plan.library, layer.material_ref)
                if mark and reach > coat_reach + 1e-6:
                    coat_reach, coat = reach, mark
                continue
            if reach > best + 1e-6:
                best, ref = reach, layer.material_ref
        if ref:
            names.add(ref)
            if coat is not None and coat_reach >= best - 1e-6:
                marks.add(coat)
    text = " / ".join(sorted(names)) if names else "—"
    text = f"{text} + {'/'.join(sorted(marks))}" if marks else text
    # A WallPaneling band is a wall finish the layers never carry (I2-104: BATH2 surround).
    panels = sorted({p.material_ref for p in model.panelings if p.room in (room.tag, room.uid)})
    return f"{text}; {', '.join(panels)}" if panels else text


def _ceiling_finish(model, room) -> str:
    """The ceiling a room actually resolved, named by its ROOM-SIDE layer's material.

    ``ResolvedCeiling`` carries a layer stack, not a finish string — it is derived (a room
    override, else the covering deck's ``ceiling_below``, else the roof's default lining),
    which is exactly why this schedule can be trusted: the board named here is the board the
    take-off ordered.

    A room may resolve MORE THAN ONE, because ``resolve/ceilings.py`` derives a ceiling per
    DECK REGION rather than per room — catlin's gym has two, 234 sf under the I-joists and
    90 sf under the cast deck, 1 9/16" apart. Both are named. A vaulted room resolves a
    stack with no flat plane and still names its board.
    """
    names = sorted({_room_side_material(c, model.plan.library) for c in model.ceilings
                    if c.room_ref == room.tag or c.room_ref == room.uid} - {""})
    return " / ".join(names) if names else "—"


def _room_side_material(ceiling, library) -> str:
    """The material of the layer a person standing in the room can touch.

    Layers run interior-first, so it is ``layers[0]`` — and it is a *material* ref rather
    than the layer's function name, because "FINISH" tells a builder nothing and
    ``gwb-x`` tells them which board to buy.
    """
    from typehaus.resolve.coatings import is_coating

    coat = ""
    for layer in ceiling.layers:
        ref = getattr(layer, "material_ref", "") or ""
        if not ref:
            continue
        if is_coating(library, ref):  # a coating takes no depth; name the board, then the coat
            from typehaus.emit.draw.schedules.paint import paint_mark

            coat = coat or paint_mark(library, ref) or ref
            continue
        return f"{ref} + {coat}" if coat else ref
    return coat
