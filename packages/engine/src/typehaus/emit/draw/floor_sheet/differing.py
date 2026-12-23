"""Windows that share a mark but not a sill or a hinge: which one stands where."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from typehaus.emit.draw.floor_sheet.names import place_words
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.resolve.model import ResolvedModel


def differing_block(model: ResolvedModel, shown: Iterable) -> list[ScheduleBlock]:
    """The odd ones of each mark by place, then what all the others are."""
    from typehaus.emit.draw.opening_level import basis_words
    from typehaus.emit.draw.schedules.opening_facts import hinge_side, located, room_of
    from typehaus.emit.draw.schedules.openings import _fi, mark_key, ro_sill_m

    marks, groups = opening_type_marks(model), {}
    for opening in shown:
        if not opening.is_door and opening.tag in marks:
            groups.setdefault(marks[opening.tag], []).append(opening)
    rows: list[tuple[str, ...]] = []
    for mark in sorted(groups, key=mark_key):
        # Left or right alone: the compass side turns with the wall, the sash does not.
        built = {o.tag: (_fi(ro_sill_m(model, o), 16), (hinge_side(model, o) or ("—",))[0])
                 for o in groups[mark]}
        kinds = Counter(built.values())
        if len(kinds) < 2:
            continue
        most, count = kinds.most_common(1)[0]
        usual = most if count > len(built) / 2.0 else None
        # Placed among all of its mark in the room, then the usual ones dropped.
        placed = located(model, [(o, (mark, room_of(model, o), *built[o.tag]))
                                 for o in groups[mark]], alike=2, column=1, noun="unit")
        rows += dict.fromkeys(row for _opening, row in placed if row[2:] != usual)
        if usual is not None:
            rows.append((mark, "All others", *usual))
    if not rows:
        return []
    heads = ("Mark", "Where", "Sill", "Hinge")
    rows = [(mark, place_words(where), *rest) for mark, where, *rest in rows]
    if all(row[3] == "—" for row in rows):
        heads, rows = heads[:-1], [row[:-1] for row in rows]
    note = ("Sill is the bottom of the rough opening, above the "
            f"{basis_words(model, [o for found in groups.values() for o in found])}.")
    if len(heads) == 4:
        note += " Hinge is the side the sash hangs on, seen from outside."
    return [ScheduleTable("SAME MARK, DIFFERENT SILL OR HINGE" if len(heads) == 4
                          else "SAME MARK, DIFFERENT SILL", heads, tuple(rows), notes=(note,))]
