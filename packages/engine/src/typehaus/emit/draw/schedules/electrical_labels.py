"""E-605 — the NEC label schedule: a view of ``model.electrical_labels``, nothing summed here.

Quoted wording is the code's own; unquoted is the content the code requires. A label resting
on an open question says so in the note, and an unauthored input prints as TO BE DECIDED.
"""

from __future__ import annotations

from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.trade_sheet.marks import DASH, names_by_tag, plain
from typehaus.resolve.model import ResolvedModel


def has_label_schedule(model: ResolvedModel) -> bool:
    return bool(model.electrical_labels)


def label_rows(model: ResolvedModel) -> tuple[tuple[str, ...], ...]:
    names = names_by_tag(model)
    rows = []
    for label in model.electrical_labels:
        notes = []
        if label.also:
            notes.append("also " + ", ".join(label.also))
        if label.missing:
            notes.append("TO BE DECIDED: " + ", ".join(label.missing))
        if label.condition:
            notes.append("if " + label.condition)
        wording = f'"{label.wording}"' if label.literal else label.wording
        rows.append((label.section, plain(wording, names),
                     names.get(label.host_ref or "", DASH), plain(label.location, names),
                     str(label.quantity), plain("; ".join(notes), names) or DASH))
    return tuple(rows)


def label_tables(model: ResolvedModel) -> list[ScheduleTable]:
    return [ScheduleTable("ELECTRICAL LABEL SCHEDULE (NEC)",
                          ("NEC", "Wording", "Goes on", "Placement", "Qty", "Note"),
                          label_rows(model), notes=(
                              "Quoted wording is the code's own. Unquoted wording states what "
                              "the label must say.",))]


def write_label_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                         page: int = 0) -> None:
    write_tables(pdf, model, number, name, label_tables(model), page)
