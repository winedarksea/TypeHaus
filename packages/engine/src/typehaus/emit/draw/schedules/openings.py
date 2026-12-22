"""A-601 / A-602 / A-603 — the opening and room-finish schedules.

A-601 and A-602 carry the energy columns a plan reviewer looks for first: every column is
read off the *type*, and a type that states nothing prints ``—``. An assumed U-factor or a
defaulted SHGC on a schedule is a compliance claim nobody made.

Lengths print through ``feet_inches_8th`` (RO, jamb and frame to 1/16"), and the tables flow at
one legible size across continuation sheets (``paged_tables``) rather than shrinking to fit.
"""

from __future__ import annotations

from typehaus.emit.draw.schedules.paged_tables import (
    PagedTable,
    continuation_number,
    draw_page,
    wrap_cells,
)
from typehaus.emit.draw.schedules.tables import _add_table
from typehaus.emit.draw.sheet_writer import schedule_sheet, section
from typehaus.emit.draw.table_page import fraction_page
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.emit.draw.view_index import view_index
from typehaus.model.enums import DoorOperation
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_DOOR_COLUMNS = ("Mark", "Tag", "Type", "Operation", "Hand", "Nominal", "Unit", "RO", "Jamb",
                 "RO sill", "Undercut", "Net clear", "U-factor", "SHGC", "VT", "Tempered",
                 "Function", "HW set", "Doorway")
_DOORWAY_WRAP = 46
#: Secure-side rank (A115.1G "outside"): outdoors, then a garage or unconditioned space,
#: then circulation. Lower is outside; a tie goes to the larger room.
_OUTSIDE_RANK = {"garage": 1, "unconditioned": 1, "hallway": 2, "foyer": 2, "stair": 2}


#: The symbol sheet's key to the opening schedules' columns, kept beside ``door_hand``
#: so the two cannot drift.
HAND_LEGEND = (
    ("Hand: viewed from",
     "the secure (outside) side, ANSI/DHI A115.1G: outdoors, else a garage or unconditioned "
     "space, else the hall or stair, else the larger room"),
    ("LH / RH", "hinges on the viewer's left / right; the door swings away from the viewer"),
    ("LHR / RHR", "hinges on the viewer's left / right; the door swings toward the viewer"),
    ("PAIR / PAIR R", "a pair swinging away from / toward the viewer; active leaf per HW set"),
    ("—", "does not swing: pocket, bypass, bifold, overhead"),
    ("RO sill", "rough-opening bottom above its storey datum (listed in the door schedule's "
     "notes); a door RO on a framed floor stands on the subfloor"),
    ("Jamb", "stock set as-is, ripped from a stock depth, extended, a milled flat jamb, or a "
     "KD frame to the wall; — comes with the unit or kit"),
    ("Undercut", "leaf bottom over the higher finished floor; cut: what comes off the stock "
     "slab on site; sealed: a sweep or automatic bottom closes it"),
    ("Net clear", "door: clear passage, * an estimate (see its notes); window: the maker's "
     "published net clear opening"),
    ("Hinge", "window: the jamb an operable sash hinges on, plan north"),
)


def opening_tables(model: ResolvedModel, kinds: str = "all") -> list[PagedTable]:
    """``door``: the door schedule, then the hardware sets; ``window``: the windows.

    The Mark column is what makes the plan's bubbled ``D13a``/``W3`` mean something, and it
    comes from ``plan_marks.opening_type_marks`` so the plan and schedule read one mapping.
    Rows sort by mark, so one bubble's openings stand together.
    """
    from typehaus.emit.draw.plan_marks import opening_type_marks
    from typehaus.emit.draw.schedules.door_hardware import hardware_set_marks, hardware_tables
    from typehaus.emit.draw.schedules.window_schedule import window_tables

    marks = opening_type_marks(model)
    doors = {item.tag: item for item in model.plan.library.door_types}
    windows = {item.tag: item for item in model.plan.library.window_types}
    hardware = hardware_set_marks(model)
    ordered = sorted(model.openings, key=lambda o: (mark_key(marks.get(o.tag)), o.tag))
    tables: list[PagedTable] = []
    legend = f" ({where})" if (where := view_index(model).cite("general.symbols")) else ""
    if kinds in ("all", "door"):
        door_rows = [(o, doors.get(o.type_ref or "")) for o in ordered if o.is_door]
        estimates = _clear_estimates(o for o, _spec in door_rows)
        rows = [_door_row(model, o, spec, marks, hardware, estimates)
                for o, spec in door_rows]
        tables.append(PagedTable(
            f"DOOR SCHEDULE — HAND PER ANSI/DHI A115.1G FROM THE SECURE SIDE{legend}",
            _DOOR_COLUMNS, wrap_cells(rows, {len(_DOOR_COLUMNS) - 1: _DOORWAY_WRAP})))
        tables.append(PagedTable("DOOR SCHEDULE NOTES", ("Note",),
                                 wrap_cells(_door_notes(model, [o for o, _s in door_rows],
                                                        estimates), {0: 110})))
        tables.extend(hardware_tables(model))
    if kinds in ("all", "window"):
        tables.extend(window_tables(model, ordered, windows, marks))
    return tables


def ro_sill_m(model: ResolvedModel, opening) -> float | None:
    """The RO bottom above its storey's datum. ``sill_m`` is off the host's base, which a
    curb or stem wall lifts off the datum (D-B-SUNKEN on W-B-S3-FR)."""
    wall = model.wall(opening.host_wall)
    storey = model.plan.storey(getattr(wall, "storey", "") or "")
    if wall is None or storey is None:
        return opening.sill_m
    return wall.base_ref_z_m + opening.sill_m - storey.elevation.meters


def _clear_estimates(openings) -> dict[str, str]:
    """``basis -> marker`` for each estimated net-clear basis; the commonest gets ``*``."""
    from collections import Counter

    counts: Counter[str] = Counter()
    for opening in openings:
        sizing = opening.sizing
        basis = sizing.basis_of("clear_w") if sizing and sizing.clear_w_m is not None else ""
        if basis and not basis.startswith(("published", "authored")):
            counts[basis] += 1
    return {basis: "*" * index for index, (basis, _n) in enumerate(counts.most_common(), 1)}


def _door_notes(model, openings, estimates: dict[str, str]) -> list[tuple[str]]:
    walls = (model.wall(o.host_wall) for o in openings)
    storeys = sorted({s for s in (model.plan.storey(getattr(w, "storey", "") or "")
                                  for w in walls) if s is not None},
                     key=lambda s: s.elevation.meters)
    datums = ", ".join(f"{s.tag} {_fi(s.elevation.meters, 16)}" for s in storeys)
    notes = [(f"RO sill: the rough-opening bottom above its storey datum ({datums}). A door "
              "RO on a framed floor stands on the subfloor, so it reads the sheet's "
              "thickness.",),
             ("Function: what the leaf's lockset is bought as (DoorType.function); HW set: a "
              "type with its own hardware set below.",),
             ("Undercut: the leaf's bottom over the higher finished floor at the doorway. A "
              "stock prehung is set in the RO as framed and cut down on site: jamb legs "
              "trimmed and the slab cut by the listed amount.",)]
    notes += [(f"{marker} Net clear width {basis}.",) for basis, marker in estimates.items()]
    return notes


def _write_opening_schedule(pdf, model: ResolvedModel, number: str, name: str,
                            kinds: str = "all", *, page: int = 0) -> None:
    """One page of A-601 / A-602; ``number`` is this page's own (``A-601.1``)."""
    base = number if page == 0 else number.rsplit(".", 1)[0]
    with schedule_sheet(pdf, model, number, name) as fig:
        size = tuple(fig.get_size_inches())
        draw_page(fig, opening_tables(model, kinds), size, page,
                  continuation_number(base, page + 1))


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


def _door_row(model, opening, spec, marks, hardware, estimates) -> tuple[str, ...]:
    sizing = opening.sizing
    u_text, shgc, vt, operation, tempered = energy_columns(spec, True)
    if sizing is None:
        nominal, unit, rough = "—", "—", size_pair(opening.width_m, opening.height_m, 16)
    else:
        nominal = size_pair(sizing.nominal_w_m, sizing.nominal_h_m)
        unit = size_pair(*(sizing.installed_unit or (None, None)))
        rough = size_pair(sizing.rough_w_m, sizing.rough_h_m, 16)  # the catalog's 1/16"
    # 1/16": a published clear (Therma-Tru 33-5/16") must not round up at 1/8".
    clear = "—"
    if sizing is not None and sizing.clear_w_m is not None:
        marker = estimates.get(sizing.basis_of("clear_w"), "")
        clear = size_pair(sizing.clear_w_m, sizing.clear_h_m, 16) + (f" {marker}" if marker
                                                                      else "")
    function = getattr(spec, "function", None)
    return (marks.get(opening.tag, "—"), opening.tag, opening.type_ref or "RO", operation,
            door_hand(model, opening, spec), nominal, unit, rough, jamb_text(sizing, spec),
            _fi(ro_sill_m(model, opening)), undercut_text(sizing, spec), clear, u_text, shgc,
            vt, tempered,
            function.replace("_", " ") if function else "—",
            hardware.get(opening.type_ref, "—"), _doorway_text(opening))


def undercut_text(sizing, spec) -> str:
    """``3/4" cut 3/8"``: the hung undercut and the site cut; ``—`` for an unhung leaf."""
    if sizing is None or sizing.undercut_m <= 0 or getattr(spec, "exterior", False):
        return "—"
    from typehaus.emit.draw.structural_common import inches

    text = inches(sizing.undercut_m)
    if sizing.leaf_cut_m > 1e-4:
        text += f" cut {inches(sizing.leaf_cut_m)}"
    return text + (" sealed" if getattr(spec, "bottom_seal", False) else "")


def door_hand(model: ResolvedModel, opening, spec) -> str:
    """ANSI/DHI A115.1G hand, seen from the secure ("outside") side; ``—`` if it does not swing.

    The outside is outdoors, else a garage or unconditioned space, else circulation, else the
    larger room; with nothing either side, the side the leaf swings away from. Hinges on the
    viewer's right read RH; a leaf swinging toward the viewer adds R (reverse). A pair is
    named ``PAIR`` because no active leaf is modelled. Unflipped, the leaf hangs on the
    END-node jamb and swings toward the wall's left normal (``ResolvedOpening``).
    """
    from typehaus.resolve.room_lookup import opening_rooms

    operation = getattr(spec, "operation", DoorOperation.SWING)
    if operation not in (DoorOperation.SWING, DoorOperation.DOUBLE_SWING) \
            or model.wall(opening.host_wall) is None:
        return "—"
    swing_left = not opening.flip_swing

    def rank(room) -> tuple:
        if room is None:
            return (0, 0.0, 0)
        return (_OUTSIDE_RANK.get(room.occupancy, 3), -room.area_m2, 0)

    left, right = (rank(room) for room in opening_rooms(model, opening))
    # A tie: stand where the leaf swings away (the hinges are not seen from there).
    viewer_left = left < right or (left == right and not swing_left)
    reverse = viewer_left == swing_left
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


def _write_room_finish_schedule(pdf, model: ResolvedModel, number: str, name: str) -> None:
    """A-603 — the room finish schedule, and the fixtures that stand in each room.

    A finish schedule is one of the two or three things a residential plan check looks for
    and this set had none: floor, base, walls and ceiling per room, which is where a builder
    reads what to order and an inspector reads what was promised. Every column is DERIVED —
    ``Room.floor_finish``, the ceiling the resolver worked out per deck region, and the
    bounding walls' own assemblies — so it cannot disagree with the model that priced it.

    ``—`` is printed where a room states nothing, never a guess. An unstated floor finish on
    catlin's two unfinished attic lofts is a real decision (bulk storage walks on the deck)
    and a schedule that filled it in with a plausible default would be inventing scope.
    """
    rooms = sorted(model.rooms, key=lambda r: (r.storey or "", r.tag))
    types = {item.tag: item for item in (*model.plan.library.fixture_types,
                                         *model.plan.library.appliance_types)}
    with schedule_sheet(pdf, model, number, name) as fig:
        fig = fraction_page(fig)
        section(fig, 0.04, 0.93, "ROOM FINISH SCHEDULE")
        rows = [(room.tag, (room.storey or "—"), _finish(room, "floor_finish"),
                 _base_finish(model, room), _wall_finish(model, room),
                 _ceiling_finish(model, room), f"{room.area_m2 * 10.7639:,.0f}")
                for room in rooms]
        _add_table(fig, rows,
                   ("Room", "Storey", "Floor", "Base", "Walls", "Ceiling", "Area (ft2)"),
                   bbox=(0.04, 0.50, 0.92, 0.41))

        section(fig, 0.04, 0.46, "FIXTURES AND APPLIANCES")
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
        _add_table(fig, fixture_rows, ("Tag", "Room", "Kind", "Type", "Footprint (envelope)"),
                   bbox=(0.04, 0.11, 0.92, 0.32))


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




def _doorway_text(opening):
    assembly = opening.doorway
    if assembly is None:
        return "UNKNOWN"
    identities = ", ".join(s.product_ref + " (" + s.purchase.removesuffix("_included") + ")"
                           for s in assembly.selected_products)
    suffix = (f"; section {assembly.section_status}; supplier {assembly.supplier_status}"
              if assembly.exterior_placement else "")
    return f"{assembly.status}: {identities or assembly.floor_treatment}{suffix}"
