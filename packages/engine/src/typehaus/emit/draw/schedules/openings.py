"""A-601 / A-602 / A-603 — the opening and room-finish schedules.

A-601 and A-602 carry the energy columns a plan reviewer looks for first: every column is
read off the *type*, and a type that states nothing prints ``—``. An assumed U-factor or a
defaulted SHGC on a schedule is a compliance claim nobody made.

Lengths print through ``feet_inches_8th`` (RO, jamb and frame to 1/16"), and the tables flow at
one legible size across continuation sheets (``paged_tables``) rather than shrinking to fit.
"""

from __future__ import annotations

import re

from typehaus.emit.draw.opening_level import basis_words, opening_level
from typehaus.emit.draw.schedule_block import ScheduleBlock
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.typography import feet_inches_8th, level_feet_inches
from typehaus.model.enums import DoorOperation
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

#: Secure-side rank (A115.1G "outside"): outdoors, then a garage or unconditioned space,
#: then circulation. Lower is outside; a tie goes to the larger room.
_OUTSIDE_RANK = {"garage": 1, "unconditioned": 1, "hallway": 2, "foyer": 2, "stair": 2}


#: The symbol sheet's key to the opening schedules' columns, kept beside ``door_hand``
#: so the two cannot drift.
HAND_LEGEND = (
    ("Hand: seen from", "the FROM side of the door schedule: outdoors, else a garage or unheated "
     "space, else the hall or stair, else the larger room"),
    ("LH / RH", "hinges on your left / right; the door swings away from you"),
    ("LHR / RHR", "hinges on your left / right; the door swings toward you"),
    ("PAIR / PAIR R", "a pair swinging away from / toward you"),
    ("Sill, head", "bottom and top of the rough opening, above the subfloor or slab"),
    ("KD frame", "a knock-down steel frame set after the wall is finished"),
    ("Net clear", "the open width and height with the door or window open"),
    ("Hinge", "the side a window hinges on, seen from outside, and its compass side"),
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
    """The RO bottom above its rough floor (``opening_level``). ``sill_m`` is off the host's
    base, which a curb or stem wall lifts off the datum."""
    level = opening_level(model, opening)
    if level is None:
        return opening.sill_m
    return model.wall(opening.host_wall).base_ref_z_m + opening.sill_m - level[1]


def level_datums(model: ResolvedModel, openings) -> str:
    """``Basement slab -9'-1 7/16", Main floor subfloor 0'-0 3/4"``: the floors they stand on."""
    found = {level for o in openings if (level := opening_level(model, o)) is not None}
    return ", ".join(f"{words} {level_feet_inches(z / M_PER_IN)}"
                     for words, z in sorted(found, key=lambda level: level[1]))


def measured(model: ResolvedModel, openings, columns: tuple[str, ...]) -> tuple[str, ...]:
    """``columns`` with what the heights in them are measured from."""
    floor = basis_words(model, openings).upper().replace("OR ", "OR\u00a0")
    return tuple(name.replace(" {floor}", f"\u00a0{floor}") for name in columns)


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
    from typehaus.emit.draw.typography import inches_16th_m

    text = inches_16th_m(sizing.undercut_m)
    if sizing.leaf_cut_m > 1e-4:
        text += f" cut {inches_16th_m(sizing.leaf_cut_m)}"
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
