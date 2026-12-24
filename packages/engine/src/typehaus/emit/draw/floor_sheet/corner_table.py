"""Every opening centre from one corner of the plan: what a tape hooked there reads, since a
string gives the ones past its first and last only by adding."""

from __future__ import annotations

from collections.abc import Mapping

from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_SIDES = {"N": "North wall, from the west corner", "S": "South wall, from the west corner",
          "W": "West wall, from the south corner", "E": "East wall, from the south corner"}
_BETWEEN = 3   #: a string of fewer openings gives each from one corner or the other


def corner_table(model: ResolvedModel,
                 centers: Mapping[str, Mapping[str, float]]) -> list[ScheduleTable]:
    marks, rows = opening_type_marks(model), []
    for side, words in _SIDES.items():
        found = sorted({(round(at / M_PER_IN * 8.0) / 8.0, marks.get(tag, "Opening"))
                        for tag, at in centers.get(side, {}).items()})
        if len(found) >= _BETWEEN:
            rows.append((words, ", ".join(f"{mark} at {feet_inches_8th(at)}"
                                          for at, mark in found)))
    return [ScheduleTable("OPENING CENTERS FROM ONE CORNER", ("WALL", "OPENINGS"), rows, notes=(
        "From the outside face of the wall sheathing or concrete at that corner.",))] \
        if rows else []
