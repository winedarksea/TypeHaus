"""The house's own ``Annotation`` notes that opt onto their storey's plan."""

from __future__ import annotations

import textwrap

from typehaus.emit.draw._shared import to_in
from typehaus.emit.draw.floor_sheet.canvas import NOTE, Canvas
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.trade_sheet.marks import names_by_tag, plain
from typehaus.model.spatial import Annotation
from typehaus.resolve.model import ResolvedModel

_WRAP = 40   #: characters a line


def plan_notes(model: ResolvedModel, storey: str) -> list[tuple]:
    """``(tag, at, lines, leader end or None)`` in model inches, for the level of ``storey``."""
    plan = model.plan
    found = {e.tag: e for level in plan.level_of(storey) for e in plan.elements.get(level, ())
             if isinstance(e, Annotation) and e.on_plan}
    names = names_by_tag(model)
    return [(tag, to_in(note.position.xy_m), textwrap.wrap(plain(note.text, names), _WRAP),
             to_in(note.leader_to.xy_m) if note.leader_to is not None else None)
            for tag, note in sorted(found.items())]


def emit_plan_notes(c: Canvas, model: ResolvedModel, storey: str) -> None:
    """The same notes on the printed floor sheet, each where its author put it."""
    for _tag, at, lines, end in plan_notes(model, storey):
        if not c.holds(at):
            continue
        if end is not None:
            c.line([at, end], "A-ANNO-TEXT", LIGHT, anywhere=True)
        step = c.size("X", NOTE)[1] * 1.3
        for row, line in enumerate(lines):
            c.text((at[0], at[1] - row * step), line, NOTE, align="left")
