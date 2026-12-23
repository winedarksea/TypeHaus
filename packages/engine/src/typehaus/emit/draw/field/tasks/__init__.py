"""Task pages: one crew question answered on one 11x17 page.

A page takes its drawings, rows and notes from the sheets of the set. Nothing is worked out
again, and the numbered sheet governs.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import TYPE_CHECKING

from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.pages import FieldSheet
from typehaus.emit.draw.sheet_spec import SheetSpec
from typehaus.emit.draw.view_index import view_index

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

PREFIX = "TASK"
#: The views the pages are cut from.
SOURCES = ("plan.", "foundation.plan", "framing.", "roof_framing.", "bracing.",
           "detail.opening_perimeter", "detail.storey_stack", "detail.stack_width_change",
           "detail.wall_foundation", "detail.wall_roof")


def is_source(spec: SheetSpec) -> bool:
    return any(view.id.startswith(SOURCES) for view in spec.views)


def plan_tasks(model: ResolvedModel, sheets: Sequence[SheetSpec],
               contents: Mapping[str, Content]) -> list[FieldSheet]:
    """The set's task pages, numbered through it. Call it under a field page's paper, strip
    and reference index."""
    from typehaus.emit.draw.field.tasks.bracing_pages import bracing_tasks
    from typehaus.emit.draw.field.tasks.details import DetailBook
    from typehaus.emit.draw.field.tasks.joint_pages import joint_tasks
    from typehaus.emit.draw.field.tasks.openings_pages import opening_tasks

    views = {view.id: view for spec in sheets for view in spec.views}
    book = DetailBook(model, view_index(model), contents, views)
    found = [*opening_tasks(model, contents, book), *joint_tasks(sheets, contents, book),
             *bracing_tasks(sheets, contents)]
    return [replace(task, number=f"{PREFIX}-{n}") for n, task in enumerate(found, start=1)]
