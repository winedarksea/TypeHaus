"""What the openings pages say of each door and window: its schedule row, the details that row
cites, the notes that go with both. Every word is the schedule's own builder's."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import cached_property
from typing import TYPE_CHECKING

from typehaus.emit.draw.field.tasks.marked import named
from typehaus.emit.draw.open_items import open_items_table
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules import door_schedule, window_schedule
from typehaus.emit.draw.schedules.door_hardware import hardware_set_marks
from typehaus.emit.draw.schedules.opening_facts import (
    FULL_SET,
    IN_SECTION,
    NONE,
    DetailRefs,
    code_facts,
    counted,
    detail_refs,
    with_content,
)
from typehaus.emit.draw.schedules.openings import level_datums, mark_key, measured

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

WINDOWS = ("MARK", "ROOM", "OPERATION", "HINGE", "ROUGH OPENING", "SILL ABOVE {floor}",
           "HEAD ABOVE {floor}", "FRAME SIZE", "FRAME DEPTH", "ESCAPE", "TEMPERED", "SECTION",
           "HEAD", "SILL")
DOORS = ("MARK", "FROM", "TO", "OPERATION", "HAND", "DOOR SIZE", "ROUGH OPENING",
         "SILL ABOVE {floor}", "JAMB", "UNDERCUT", "SILL OR FLOOR EDGE", "CODE", "FIRE RATING",
         "LOCK", "HW SET", "DETAIL")
_UNREAD = {"HEAD": (IN_SECTION, FULL_SET), "SILL": (IN_SECTION, FULL_SET)}


@dataclass(frozen=True)
class Openings:
    """The house's door and window schedules, by opening."""

    model: ResolvedModel

    @cached_property
    def marks(self) -> dict[str, str]:
        return opening_type_marks(self.model)

    @cached_property
    def all(self) -> list:
        """Every opening with a mark, in the schedules' order."""
        return sorted((o for o in self.model.openings if o.tag in self.marks),
                      key=lambda o: (mark_key(self.marks[o.tag]), o.tag))

    @cached_property
    def refs(self) -> dict[str, DetailRefs]:
        return detail_refs(self.model)

    @cached_property
    def _facts(self):
        return code_facts(self.model)

    @cached_property
    def spec(self) -> dict:
        library = self.model.plan.library
        types = {item.tag: item for item in (*library.door_types, *library.window_types)}
        return {o.tag: types.get(o.type_ref or "") for o in self.all}

    @cached_property
    def _kinds(self) -> dict[str, list]:
        """The openings that share a line of the type schedules."""
        out: dict[str, list] = {}
        for o in self.all:
            out.setdefault(o.type_ref if o.is_door else self.marks[o.tag], []).append(o)
        return out

    @cached_property
    def _estimates(self) -> dict[str, str]:
        return door_schedule.clear_estimates([o for o in self.all if o.is_door])

    @cached_property
    def _built(self) -> tuple[dict[str, dict[str, str]], tuple, tuple]:
        """``opening tag -> column -> cell``, and the windows' and the doors' open items."""
        model, spec, marks = self.model, self.spec, self.marks
        units = [o for o in self.all if not o.is_door and o.kind != "rough_opening"]
        doors = [o for o in self.all if o.is_door]
        cells: dict[str, dict[str, str]] = {}
        window_items: Sequence = ()
        if units:
            rows, window_items = window_schedule.unit_rows(model, units, spec, marks)
            columns = [c for c in window_schedule.UNIT_COLUMNS if c != "QTY"]
            cells |= {o.tag: dict(zip(columns, row, strict=True)) for o, row in rows}
        rows = door_schedule.unit_rows(model, doors, spec, marks, self._facts, self._estimates)
        columns = [c for c in door_schedule.DOOR_COLUMNS if c != "QTY"]
        cells |= {o.tag: dict(zip(columns, row, strict=True)) for o, row in rows}
        sets = hardware_set_marks(model)
        for group in self._kinds.values():
            first = group[0]
            if first.is_door:
                names = door_schedule.TYPE_COLUMNS
                row = door_schedule._type_row(model, group, spec[first.tag], marks, sets)
            else:
                names = window_schedule.TYPE_COLUMNS
                row = window_schedule._type_row(model, marks[first.tag], group, spec[first.tag])
            for o in group:
                cells[o.tag] = dict(zip(names, row, strict=True)) | cells[o.tag]
        return cells, tuple(window_items), tuple(door_schedule.open_item_rows(
            model, doors, spec, marks, self._facts))

    def cells(self, opening) -> dict[str, str]:
        return self._built[0][opening.tag]

    def outdoors(self, opening) -> bool:
        """Whether it stands in an outside wall."""
        from typehaus.resolve.room_lookup import opening_rooms
        from typehaus.resolve.room_openings import exterior_side

        wall = self.model.wall(opening.host_wall)
        if exterior_side(self.model, wall) is not None or opening.is_door:
            return exterior_side(self.model, wall) is not None
        left, right = opening_rooms(self.model, opening)   # a dormer has its room both sides
        return left is None or right is None or left.tag == right.tag

    # --- one page's -------------------------------------------------------------------
    def tables(self, openings: Sequence, faces: bool) -> list[ScheduleBlock]:
        out: list[ScheduleBlock] = []
        for title, columns, door in (("WINDOWS", WINDOWS, False), ("DOORS", DOORS, True)):
            found = [o for o in self.all if o in openings and o.is_door is door]
            if not found:
                continue
            if faces and not door:
                columns = ("MARK", "FACES", *columns[1:])
            out.append(ScheduleTable(title, *self._table(columns, found)))
        return out

    def _table(self, columns: tuple[str, ...], found: Sequence):
        rows = counted(tuple(self.cells(o).get(c, NONE) for c in columns) for o in found)
        if any(count > 1 for count, _row in rows):
            columns = (columns[0], "QTY", *columns[1:])
            body = [(row[0], str(count), *row[1:]) for count, row in rows]
        else:
            body = [row for _count, row in rows]
        return with_content(measured(self.model, found, columns), body, _UNREAD)

    def ends(self, opening) -> tuple[tuple[str, str], ...]:
        """``(reference, "" or which end of it)`` for its head and its sill."""
        refs = self.refs.get(opening.tag, DetailRefs())
        return tuple((ref, "") if ref not in (NONE, IN_SECTION, FULL_SET) else
                     (refs.section, end) for ref, end in ((refs.head, "head"),
                                                          (refs.sill, "sill")))

    def notes(self, openings: Sequence) -> list[str]:
        """What this page's columns mean, off the schedules' own notes, the needed first."""
        out: list[str] = []
        units = [o for o in openings if not o.is_door]
        doors = [o for o in openings if o.is_door]
        if units:
            columns, rows = self._table(WINDOWS, units)
            out += window_schedule._notes(columns, rows, level_datums(self.model, units))[:-1]
        if doors:
            columns, rows = self._table(DOORS, doors)
            here = {o.tag for o in doors}
            facts = replace(self._facts, garage={
                tag: room for tag, room in self._facts.garage.items() if tag in here})
            said = door_schedule._notes(
                self.model, doors, self.spec, self.marks, facts, {},
                {*columns, "FIRE RATING", "PRODUCT"} - {"UNIT SIZE", "DETAIL"}, set())
            out += [line for line in said if _about(line, columns)]
        return out

    def open_items(self, openings: Sequence) -> list[ScheduleBlock]:
        """The schedules' open items about these openings, under the numbers they have there."""
        here = {self.marks[o.tag] for o in openings}
        found = [item for items, door in zip(self._built[1:], (False, True), strict=True)
                 if any(o.is_door is door for o in openings) for item in items
                 if here & named(item.text, set(self.marks.values()))]
        table = open_items_table(self.model, found)
        return [table] if table is not None else []


def _about(line: str, columns: Sequence[str]) -> bool:
    """Whether a door note is about a column this page has."""
    needs = {"Undercut:": "UNDERCUT", "Net clear:": "NET CLEAR", "Hand:": "HAND",
             "Fire rating": "FIRE RATING", "No door here states a fire": "CODE"}
    return next((column in columns for start, column in needs.items()
                 if line.startswith(start)), True)
