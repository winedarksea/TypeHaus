"""A-602: each window and what the code reads there, each unit as it is ordered and drawn,
what is still open, and the wall openings that take no unit."""

from __future__ import annotations

from typehaus.emit.draw.open_items import OpenItem, item_ref, open_cell, open_items_table
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.energy_items import WINDOW_U
from typehaus.emit.draw.schedules.opening_facts import (
    FULL_SET,
    IN_SECTION,
    NONE,
    DetailRefs,
    area_sf,
    code_facts,
    counted,
    detail_refs,
    facade,
    hinge_side,
    join_marks,
    level_name,
    located,
    product_name,
    room_of,
    side_names,
    unchosen_cells,
    wall_place,
    with_content,
)
from typehaus.model.enums import WindowOperation
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model_window_seat import window_frame_dimensions

UNIT_COLUMNS = ("MARK", "QTY", "ROOM", "LEVEL", "FACES", "OPERATION", "HINGE", "ROUGH OPENING",
                "SILL ABOVE {floor}", "HEAD ABOVE {floor}", "NET CLEAR", "CLEAR SF", "ESCAPE",
                "TEMPERED", "SECTION", "HEAD", "SILL")
TYPE_COLUMNS = ("MARK", "QTY", "PRODUCT", "FRAME SIZE", "FRAME DEPTH", "U-FACTOR", "SHGC", "VT",
                "GLASS")
ROUGH_COLUMNS = ("WHERE", "LEVEL", "WHAT IT IS", "OPENING", "BOTTOM ABOVE {floor}", "DEPTH")
BY_CHOICE = "Yes, by choice"
#: The permit checklist's own line for it.
_CLEAR_SIZE, _PRODUCT = "Emergency escape and rescue openings", "window.product"

_WORDS = {WindowOperation.FIXED: "Fixed", WindowOperation.CASEMENT: "Casement",
          WindowOperation.DOUBLE_HUNG: "Double hung", WindowOperation.SLIDER: "Sliding",
          WindowOperation.AWNING: "Awning", WindowOperation.TILT_TURN: "Tilt and turn"}
_DUCTS = {"outdoor_air": "Outdoor air duct", "supply": "Supply air duct",
          "return": "Return air duct", "exhaust": "Exhaust duct", "dryer": "Dryer vent",
          "transfer": "Air transfer grille"}
_PIPES = {"water_cold": "Cold water pipe", "water_hot": "Hot water pipe", "gas": "Gas pipe",
          "refrigerant": "Refrigerant lines", "drain": "Drain pipe", "vent": "Plumbing vent",
          "radon": "Radon vent", "sump_discharge": "Sump discharge pipe",
          "flue": "Appliance vent", "combustion_air": "Combustion air pipe"}


def window_tables(model, ordered, windows, marks) -> list[ScheduleBlock]:
    units = [o for o in ordered if not o.is_door and o.kind != "rough_opening"]
    from typehaus.emit.draw.schedules.openings import measured

    rough = [o for o in ordered if not o.is_door and o.kind == "rough_opening"]
    tables: list[ScheduleBlock] = []
    if units:
        tables += _unit_tables(model, units, windows, marks)
    if rough:
        tables.append(ScheduleTable(
            "WALL OPENINGS WITH NO WINDOW OR DOOR", measured(model, rough, ROUGH_COLUMNS),
            tuple(_rough_row(model, o) for o in rough),
            ("They have no mark. Frame, sleeve or line each to the size given.",)))
    return tables


def _unit_tables(model, units, windows, marks) -> list[ScheduleBlock]:
    from typehaus.emit.draw.schedules.openings import level_datums, measured

    facts, refs = code_facts(model), detail_refs(model)
    spec_of = {o.tag: windows.get(o.type_ref or "") for o in units}
    items = _open_items(model, units, spec_of, marks, facts.escape)
    rows = located(model, ((o, _unit_row(model, o, spec_of[o.tag], marks, facts, refs))
                           for o in units), alike=4, column=1, noun="unit")
    kinds: dict[str, list] = {}
    for opening in units:
        kinds.setdefault(marks.get(opening.tag, NONE), []).append(opening)
    unread = (IN_SECTION, FULL_SET)
    columns, body = with_content(
        measured(model, units, UNIT_COLUMNS),
        ((row[0], str(n), *row[1:]) for n, row in counted(rows)),
        {"HEAD": unread, "SILL": unread})
    types, type_rows = with_content(TYPE_COLUMNS, (
        _type_row(model, mark, group, spec_of[group[0].tag]) for mark, group in kinds.items()))
    notes = _notes(columns, body, level_datums(model, units))
    if "PRODUCT" not in types:
        notes = (*notes, f"No window here has a product chosen: {item_ref(_PRODUCT)}.")
    tables: list[ScheduleBlock] = [
        ScheduleTable("WINDOW SCHEDULE", columns, body),
        ScheduleTable("WINDOW TYPES", types, unchosen_cells(types, type_rows, _PRODUCT)),
        NoteBlock("WINDOW NOTES", notes)]
    if (gaps := open_items_table(model, items)) is not None:
        tables.append(gaps)
    elevations = _elevations(model, kinds, spec_of)
    return [*tables, elevations] if elevations else tables


def _notes(columns, rows, datums: str) -> tuple[str, ...]:
    """What the printed columns mean, and a line for each code column with nothing in it."""
    said = {cell for row in rows for cell in row}
    notes = ["Rough opening: width × height. Sill and head are the bottom and top of the rough "
             "opening, measured from: " + datums + "."]
    if "HINGE" in columns:
        notes.append("Hinge: the side the sash hangs on, seen from outside.")
    if "NET CLEAR" in columns:
        notes.append("Net clear: the open area the window maker publishes, width × height. A "
                     "dash is a fixed window, or one no escape depends on.")
    notes.append(
        "Escape: an emergency escape and rescue opening (IRC R310): at least 20\" wide, 24\" "
        "high and 5.7 SF clear (5.0 SF at grade), sill no more than 44\" above the floor."
        if "ESCAPE" in columns else "No window here is counted as an escape opening (IRC R310).")
    tempered = ("Tempered: safety glass, with the IRC R308.4 paragraph that calls for it."
                if "TEMPERED" in columns else "No window here needs safety glass (IRC R308.4).")
    if BY_CHOICE in said:
        tempered += " \"By choice\": no paragraph calls for it here."
    notes.append(tempered)
    where = "Section, head, sill" if "HEAD" in columns else "Section"
    detail = (f"{where}: detail number over sheet. The section cuts the whole opening, head and "
              "sill. No jamb section is drawn.")
    if FULL_SET in said:
        detail += " \"Full set\": drawn in the full set, not in this one."
    if IN_SECTION in said:
        detail += " \"In section\": not enlarged, so read the section."
    if "HEAD" in columns:
        detail += (" Frame depth is in WINDOW TYPES, and by mark at each numbered head and "
                   "sill.")
    return (*notes, detail)


def _operation(spec) -> WindowOperation | None:
    return getattr(spec, "operation", None)


def _unit_row(model, opening, spec, marks, facts, refs) -> tuple[str, ...]:
    from typehaus.emit.draw.schedules.openings import _fi, ro_sill_m, size_pair

    sill = ro_sill_m(model, opening)
    clear = net_clear_m(opening, spec)
    detail = refs.get(opening.tag, DetailRefs())
    fixed = _operation(spec) in (None, WindowOperation.FIXED)
    escape = opening.tag in facts.escape
    missing = open_cell(_CLEAR_SIZE) if escape and not fixed else NONE
    return (marks.get(opening.tag, NONE), room_of(model, opening), level_name(model, opening),
            facade(model, opening), _WORDS.get(_operation(spec), NONE),
            hinge_text(model, opening),
            size_pair(opening.width_m, opening.height_m, 16), _fi(sill, 16),
            _fi(None if sill is None else sill + opening.height_m, 16),
            size_pair(*clear) if clear else missing, area_sf(*clear) if clear else NONE,
            NONE if not escape else "Yes" if clear
            else f"Needed; size not confirmed, {item_ref(_CLEAR_SIZE)}",
            tempered_text(spec, facts.glazing.get(opening.tag)),
            detail.section, detail.head, detail.sill)


def tempered_text(spec, clause: str | None) -> str:
    """The glass as ordered, and the clause that asks for it."""
    if getattr(spec, "tempered", False):
        return f"Yes, {clause}" if clause else BY_CHOICE
    return f"REQUIRED by {clause}, not ordered" if clause else NONE


def _type_row(model, mark: str, group, spec) -> tuple[str, ...]:
    from typehaus.emit.draw.schedules.openings import energy_columns

    u_text, shgc, vt, _operation_, _tempered = energy_columns(spec, False)
    depth = getattr(spec, "frame_depth", None)
    return (mark, str(len(group)), product_name(model, getattr(spec, "product_ref", None)),
            _frame_size_text(window_frame_dimensions(group[0])).replace(" ", "\u00a0"),
            _inches(depth.meters) if depth is not None else NONE, u_text, shgc, vt,
            "Tempered" if getattr(spec, "tempered", False) else "Not tempered" if spec else NONE)


def _inches(length_m: float) -> str:
    from typehaus.emit.draw.detail_components.stack_dimensions import dim_text

    return dim_text(length_m / M_PER_IN)


def hinge_text(model, opening) -> str:
    """``Left (south)``, seen from outside; ``, default`` where the plan states no side."""
    side = hinge_side(model, opening)
    if side is None:
        return NONE
    return f"{side[0]} ({side[1]})" + ("" if opening.hand.hinge_stated else ", default")


def net_clear_m(opening, spec) -> tuple[float, float] | None:
    """The maker's published net clear opening (R310.2.1), never a nominal estimate."""
    frame = window_frame_dimensions(opening)
    sizes = []
    for index, axis in enumerate(("width", "height")):
        exact = getattr(spec, f"net_clear_{axis}", None)
        deduction = getattr(spec, f"net_clear_{axis}_deduction", None)
        if exact is not None:
            sizes.append(exact.meters)
        elif deduction is not None and frame is not None:
            sizes.append(frame[index] - deduction.meters)
        else:
            return None
    return sizes[0], sizes[1]


def _frame_size_text(frame: tuple[float, float, float] | None) -> str:
    from typehaus.emit.draw.schedules.openings import size_pair

    return size_pair(frame[0], frame[1], 16) if frame is not None else "Not resolved"


def _open_items(model, units, spec_of, marks, escape) -> list[OpenItem]:
    def those(test) -> str:
        return join_marks(marks.get(o.tag) for o in units if test(o, spec_of[o.tag]))

    items = []
    if found := those(lambda o, s: s is None):
        items.append(OpenItem(f"{found}: no window type is chosen.",
                              "Owner, before ordering"))
    if found := those(lambda o, s: s is not None and not getattr(s, "product_ref", None)):
        items.append(OpenItem(f"{found}: no window product is chosen.",
                              "Owner, before ordering", key=_PRODUCT))
    if found := those(lambda o, _s: o.hand.hinge is not None and not o.hand.hinge_stated):
        items.append(OpenItem(f"{found}: hinge side is not chosen; the default is printed.",
                              "Owner, before ordering"))
    if found := those(lambda o, s: o.tag in escape and net_clear_m(o, s) is None):
        items.append(OpenItem(f"{found}: escape windows; the maker's clear size is not stated.",
                              "Window supplier, before ordering", key=_CLEAR_SIZE))
    if found := those(lambda o, _s: window_frame_dimensions(o) is None):
        items.append(OpenItem(f"{found}: frame size is not resolved.",
                              "Window supplier, before ordering"))
    if found := those(lambda o, s: s is not None and s.u_factor is None):
        items.append(OpenItem(f"{found}: U-factor is not stated.",
                              "Window supplier, before ordering", key=WINDOW_U))
    proud: dict[str, set] = {}
    for opening in units:
        depth = getattr(opening.window_seat, "proud_m", 0.0)
        if depth > 1e-4:
            proud.setdefault(_inches(depth), set()).add(marks.get(opening.tag))
    items += [OpenItem(f"{join_marks(found)}: the frame stands {depth} proud of its mounting "
                       "plane; trim not confirmed.", "Window supplier, before ordering")
              for depth, found in proud.items()]
    return items


def _elevations(model, kinds, spec_of):
    from typehaus.emit.draw.schedules.type_elevations import (
        ELEVATIONS_IN,
        WINDOW_SCALE,
        elevation_block,
        window_cell,
    )

    cells = []
    for mark, group in kinds.items():
        spec, frame = spec_of[group[0].tag], window_frame_dimensions(group[0])
        if frame is None:
            continue
        sides = {hinge_side(model, o) for o in group}
        hands = {side and side[0].lower() for side in sides}
        hinge = hands.pop() if len(hands) == 1 else None
        caption = [mark, _WORDS.get(_operation(spec), NONE), _frame_size_text(frame)]
        if len(hands) > 1:
            caption.append("Hinge varies")
        cells.append(window_cell(spec, frame[:2], caption, hinge))
    if not cells:
        return None
    return elevation_block(
        "WINDOW TYPES, SEEN FROM OUTSIDE", cells, WINDOW_SCALE,
        ("Sizes are the frame, width × height. T: tempered glass. Lines meet at the hinged "
         "edge: dashed opens inward, solid opens outward.",), ELEVATIONS_IN)


# --- openings with no unit -------------------------------------------------------------


def _rough_row(model, opening) -> tuple[str, ...]:
    from typehaus.emit.draw.schedules.openings import _fi, ro_sill_m, size_pair

    # A cased opening runs down to the subfloor: its height and its foot are read there.
    sill = ro_sill_m(model, opening)
    drop = min(sill or 0.0, 0.0) if opening.is_passage else 0.0
    to_floor = opening.is_passage and sill is not None and sill < 1e-6
    sides = [name for name in dict.fromkeys(side_names(model, opening)) if name != NONE]
    return (" to ".join(sides) or wall_place(model, opening),
            level_name(model, opening), _purpose(model, opening),
            size_pair(opening.width_m, opening.height_m + drop, 16),
            "At the floor" if to_floor else _fi(sill, 16),
            "Through" if opening.depth_m is None else _inches(opening.depth_m))


def _purpose(model, opening) -> str:
    """What passes through, in words; a run names the fixture or space it serves."""
    said = []
    for tag in opening.penetration_for:
        element = model.plan.by_tag(tag)
        kind = getattr(element, "element_kind", "")
        system = getattr(element, "system", None) or getattr(element, "kind", None)
        value = str(getattr(system, "value", system or ""))
        if kind == "PipeRun":
            words = _PIPES.get(value, "Pipe")
        elif kind == "Register":
            words = "Air transfer grille" if value == "transfer" else "Air grille"
        else:
            words = _DUCTS.get(value, "Duct" if kind == "DuctRun" else "Service sleeve")
        said.append(words)
    if said:
        return ", ".join(dict.fromkeys(said))
    if opening.is_passage:
        return "Passage, no door"
    return "Wall opening" if opening.depth_m is None else "Recess"
