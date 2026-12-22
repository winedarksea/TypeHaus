"""A-601: each door and what the code reads there, each type as it is ordered and drawn,
and what is still open."""

from __future__ import annotations

import re
from collections import Counter

from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.opening_facts import (
    NONE,
    OUTSIDE,
    CodeFacts,
    DetailRefs,
    code_facts,
    counted,
    detail_refs,
    join_marks,
    level_name,
    plain,
    product_name,
    short_name,
    side_names,
)
from typehaus.model.enums import DoorOperation

DOOR_COLUMNS = ("MARK", "QTY", "FROM", "TO", "LEVEL", "OPERATION", "HAND", "DOOR SIZE",
                "ROUGH OPENING", "RO SILL", "JAMB", "UNDERCUT", "NET CLEAR", "SILL OR FLOOR EDGE",
                "CODE", "DETAIL")
TYPE_COLUMNS = ("MARK", "QTY", "PRODUCT", "UNIT SIZE", "CORE", "THICK", "GLASS", "U-FACTOR",
                "SHGC", "VT", "FIRE RATING", "SELF-CLOSING", "LOCK", "HW SET")

_WORDS = {DoorOperation.SWING: "Swing", DoorOperation.DOUBLE_SWING: "Pair, both swing",
          DoorOperation.SLIDE: "Sliding", DoorOperation.POCKET: "Pocket",
          DoorOperation.BIFOLD: "Bifold", DoorOperation.OVERHEAD: "Overhead"}
_LOCKS = {"entry": "Keyed entry", "passage": "Passage, no lock", "privacy": "Privacy",
          "pocket_privacy": "Pocket privacy", "closet": "Closet pull",
          "garage_man_door": "Garage service door", "overhead": "Operator"}
#: The resolver's standing findings, as a site reader needs them. Any other prints as written.
_SAID = {
    "adjacent walking surface or finish thickness is missing":
        "the finished floor on one side is not stated.",
    "exact exterior sill/track or leaf-mounted bottom-seal section is unspecified":
        "no sill or bottom seal is selected.",
    "documented guide/track installation is unspecified; no bottom track inferred":
        "the floor guide or track is not selected.",
    "compatible flooring trim or documented transition is unspecified":
        "the trim between the two floors is not selected.",
}
_SUPPLIER = re.compile("supplier|section|catalog|confirm|compatib|U-factor")
_UNREAD_SECTION = "section/installation variant is unverified"
_UNHEATED = frozenset({"garage", "unconditioned"})


def door_tables(model, openings, doors, marks) -> list[ScheduleBlock]:
    from typehaus.emit.draw.schedules.door_hardware import hardware_set_marks, hardware_tables

    facts, refs = code_facts(model), detail_refs(model)
    spec_of = {o.tag: doors.get(o.type_ref or "") for o in openings}
    estimates = clear_estimates(openings)
    sets = hardware_set_marks(model)
    rows = counted(_unit_row(model, o, spec_of[o.tag], marks, facts, refs, estimates)
                   for o in openings)
    kinds: dict[str, list] = {}
    for opening in openings:
        kinds.setdefault(opening.type_ref or NONE, []).append(opening)
    tables: list[ScheduleBlock] = [
        ScheduleTable("DOOR SCHEDULE", DOOR_COLUMNS,
                      tuple((row[0], str(n), *row[1:]) for n, row in rows)),
        ScheduleTable("DOOR TYPES", TYPE_COLUMNS, tuple(
            _type_row(model, group, spec_of[group[0].tag], marks, sets)
            for group in kinds.values())),
        NoteBlock("DOOR NOTES", _notes(model, openings, spec_of, marks, facts, refs, estimates))]
    items = _open_items(model, openings, spec_of, marks, facts)
    if items:
        from typehaus.emit.draw.schedules.window_schedule import open_items

        tables.append(open_items(items))
    return [*tables, *hardware_tables(model, marks), _elevations(model, kinds, spec_of, marks)]


def clear_estimates(openings) -> dict[str, str]:
    """``basis -> marker`` for each estimated net-clear basis; the commonest gets ``*``."""
    counts: Counter[str] = Counter()
    for opening in openings:
        sizing = opening.sizing
        basis = sizing.basis_of("clear_w") if sizing and sizing.clear_w_m is not None else ""
        if basis and not basis.startswith(("published", "authored")):
            counts[basis] += 1
    return {basis: "*" * index for index, (basis, _n) in enumerate(counts.most_common(), 1)}


def _unit_row(model, opening, spec, marks, facts, refs, estimates) -> tuple[str, ...]:
    from typehaus.emit.draw.schedules.openings import (
        _fi,
        door_hand,
        in_inches,
        jamb_text,
        ro_sill_m,
        size_pair,
        undercut_text,
        viewed_from_left,
    )

    sizing = opening.sizing
    left, right = side_names(model, opening, facts.garage)
    start, end = (left, right) if viewed_from_left(model, opening) else (right, left)
    nominal = size_pair(sizing.nominal_w_m, sizing.nominal_h_m) if sizing else NONE
    rough = (sizing.rough_w_m, sizing.rough_h_m) if sizing else (opening.width_m,
                                                                 opening.height_m)
    clear = NONE
    if sizing is not None and sizing.clear_w_m is not None:
        # 1/16": a published clear (33 5/16") must not round up at 1/8".
        clear = " ".join(filter(None, (size_pair(sizing.clear_w_m, sizing.clear_h_m, 16),
                                       estimates.get(sizing.basis_of("clear_w"), ""))))
    jamb = in_inches(jamb_text(sizing, spec))
    if sizing is not None and sizing.jamb_material_ref:
        wood = model.plan.library.material(sizing.jamb_material_ref)
        jamb = jamb.replace(sizing.jamb_material_ref, short_name(wood.name) if wood else "wood")
    return (marks.get(opening.tag, NONE), start, end, level_name(model, opening),
            _operation(spec), door_hand(model, opening, spec), nominal, size_pair(*rough, 16),
            _fi(ro_sill_m(model, opening), 16), jamb, undercut_text(sizing, spec), clear,
            floor_edge(model, opening), _code_text(opening, spec, facts),
            refs.get(opening.tag, DetailRefs()).section)


def _operation(spec) -> str:
    if getattr(spec, "bypass_door", None) is not None:
        return "Bypass sliding"
    return _WORDS.get(getattr(spec, "operation", None), NONE)


def floor_edge(model, opening) -> str:
    """What finishes the floor under the leaf; an unsettled one says so."""
    assembly = opening.doorway
    if assembly is None:
        return "Not resolved, open item"
    names = []
    for item in assembly.selected_products:
        product = model.plan.library.product(item.product_ref)
        if item.role in ("sill", "bottom_seal") and item.purchase == "factory_included":
            names.append("Door maker's sill" if item.role == "sill" else "Door maker's seal")
        else:
            names.append(short_name(product.name) if product else item.role.replace("_", " "))
    text = ", ".join(names) or ("Floor runs through" if assembly.floor_treatment == "continuous"
                                else "Not selected")
    if assembly.conflicts:
        return f"{text}, CONFLICT"
    return f"{text}, open item" if assembly.unknown else text


def _code_text(opening, spec, facts: CodeFacts) -> str:
    said = []
    if opening.tag in facts.exits:
        said.append("Main exit, R311")
    if opening.tag in facts.escape:
        said.append("Basement escape, R310")
    if opening.tag in facts.garage:
        said.append(f"Garage to house, R302.5.1: {_fire_text(spec) or 'NOT STATED'}")
    if clause := facts.glazing.get(opening.tag):
        said.append(f"Tempered, {clause}" if getattr(spec, "tempered", False)
                    else f"TEMPERED REQUIRED, {clause}, not ordered")
    return "; ".join(said) or NONE


def _fire_text(spec) -> str:
    minutes = getattr(spec, "fire_rating_minutes", None)
    core = getattr(spec, "core", None)
    return f"{minutes} min" if minutes else f"{core} core" if core else ""


def _type_row(model, group, spec, marks, sets) -> tuple[str, ...]:
    from typehaus.emit.draw.schedules.openings import energy_columns, in_inches, size_pair

    sizing = group[0].sizing
    u_text, shgc, vt, _op, _tempered = energy_columns(spec, True)
    unit = size_pair(*(sizing.installed_unit or (None, None)), 16) if sizing else NONE
    thick = getattr(spec, "leaf_thickness", None)
    minutes = getattr(spec, "fire_rating_minutes", None)
    glass = NONE
    if getattr(spec, "glazed", False):
        glass = "Tempered" if spec.tempered else "Not tempered"
    return (join_marks(marks.get(o.tag) for o in group) or NONE, str(len(group)),
            product_name(model, getattr(spec, "product_ref", None)), unit,
            (getattr(spec, "core", None) or NONE).capitalize(),
            in_inches(size_pair(thick.meters, None, 16)) if thick else NONE, glass,
            u_text, shgc, vt, f"{minutes} min" if minutes else NONE,
            "Yes" if getattr(spec, "self_closing", False) else NONE,
            _LOCKS.get(getattr(spec, "function", None), NONE),
            sets.get(getattr(spec, "tag", ""), NONE))


def _notes(model, openings, spec_of, marks, facts, refs, estimates) -> tuple[str, ...]:
    from typehaus.emit.draw.schedules.openings import level_datums

    notes = [
        "Hand: seen from the FROM side, which is the secure side (ANSI/DHI A115.1G). LH and RH "
        "swing away from you, LHR and RHR swing toward you.",
        "RO sill is measured from the level: " + level_datums(model, openings) + ". A door on "
        "a framed floor stands on the subfloor.",
        "Undercut: the gap under the leaf over the higher finished floor. \"Cut\" is what comes "
        "off a stock door on site; trim the jamb legs to suit. \"Sealed\" has a sweep or an "
        "automatic bottom.",
        "Net clear: the open width and height of the doorway, width × height."]
    notes += [f"{marker} Net clear width {basis}." for basis, marker in estimates.items()]
    if facts.garage:
        joined = join_marks(marks.get(tag) for tag in facts.garage)
        notes.append(f"{joined}: between the garage and the house, graded to IRC R302.5.1.")
    elif facts.has_garage:
        notes.append("No door here opens between a garage and the house, so IRC R302.5.1 asks "
                     "no fire rating or solid core of any of them.")
    notes.append("Fire rating, self-closing, core: a dash is a door whose type states none.")
    cold = join_marks(marks.get(o.tag) for o in openings
                      if _lacks_u(spec_of[o.tag]) and _unheated(model, o))
    if cold:
        notes.append(f"{cold}: no U-factor is given. The space inside is unheated and outside "
                     "the insulated envelope.")
    notes.append("Detail: detail number over sheet."
                 + ("" if all(refs.get(o.tag, DetailRefs()).section for o in openings)
                    else " A blank is a detail this set does not include."))
    return tuple(notes)


def _lacks_u(spec) -> bool:
    return bool(getattr(spec, "exterior", False)) and spec.u_factor is None


def _unheated(model, opening) -> bool:
    """Whether every room at the opening is a garage or other unheated space."""
    from typehaus.resolve.room_lookup import opening_rooms

    rooms = [room for room in opening_rooms(model, opening) if room is not None]
    return bool(rooms) and all(room.occupancy in _UNHEATED for room in rooms)


def _open_items(model, openings, spec_of, marks, facts) -> list[tuple[str, str]]:
    found: dict[tuple[str, str], list] = {}

    def add(opening, text: str) -> None:
        who = ("Door supplier, before the order" if _SUPPLIER.search(text)
               else "Owner, before the door order")
        found.setdefault((text, who), []).append(marks.get(opening.tag))

    for opening in openings:
        spec, assembly = spec_of[opening.tag], opening.doorway
        if spec is None:
            add(opening, "no door type is chosen.")
        if assembly is None:
            add(opening, "the sill and floor edge are not resolved.")
        for message in (*assembly.conflicts, *assembly.unknown) if assembly else ():
            conflict = "CONFLICT: " if message in assembly.conflicts else ""
            add(opening, conflict + _said(model, message))
        if _lacks_u(spec) and not _unheated(model, opening) and OUTSIDE in side_names(
                model, opening, facts.garage):
            add(opening, "the U-factor is not stated.")
        if opening.tag in facts.garage and not _fire_text(spec):
            add(opening, "neither a solid core nor a fire rating is stated (R302.5.1).")
    return [(f"{join_marks(who_marks)}: {text}", who)
            for (text, who), who_marks in found.items()]


def _said(model, message: str) -> str:
    if message in _SAID:
        return _SAID[message]
    if message.endswith(_UNREAD_SECTION):
        name = product_name(model, message.partition(":")[0])
        whose = f" of {name}" if name != NONE else ""
        return f"the installed sill or seal section{whose} is not confirmed."
    return plain(model, message).rstrip(".") + "."


def _elevations(model, kinds, spec_of, marks):
    from typehaus.emit.draw.schedules.openings import door_hand, size_pair
    from typehaus.emit.draw.schedules.type_elevations import (
        DOOR_SCALE,
        ELEVATIONS_IN,
        door_cell,
        elevation_block,
    )

    cells = []
    for group in kinds.values():
        spec, sizing = spec_of[group[0].tag], group[0].sizing
        size = ((sizing.nominal_w_m, sizing.nominal_h_m) if sizing
                else (group[0].width_m, group[0].height_m))
        hands = {door_hand(model, o, spec) for o in group}
        hand = next(iter(hands)) if len(hands) == 1 and NONE not in hands else None
        caption = [join_marks(marks.get(o.tag) for o in group) or NONE, _operation(spec),
                   size_pair(*size)]
        cells.append(door_cell(spec, size, caption + (["Hand varies"] if len(hands) > 1 else []),
                               hand))
    return elevation_block(
        "DOOR TYPES, SEEN FROM THE SECURE SIDE", cells, DOOR_SCALE,
        ("Sizes are the door as ordered, width × height. Lines meet at the hinges: dashed "
         "swings away from you, solid swings toward you. GLASS: a glazed door, its pane size as "
         "the maker makes it. T: tempered.",), ELEVATIONS_IN)
