"""Floor trusses ordered with a load of their own: ``J3a`` on S-101 and in S-001's order.

A lettered mark is the deck's joist mark plus what is added to it. Lines loaded alike share a
letter, so a framer holds one truss up to one line and a supplier counts what to build.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from string import ascii_lowercase

from typehaus.emit.draw.datum import drawn_from
from typehaus.emit.draw.foundation_labels import Bounds, Label
from typehaus.emit.draw.foundation_marks import mark_list
from typehaus.emit.draw.framing_labels import clear_point, mark_label
from typehaus.emit.draw.framing_layout import Layout
from typehaus.emit.draw.framing_levels import FramedLevel
from typehaus.emit.draw.framing_marks import framing_marks
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.structural_common import feet_inches
from typehaus.emit.draw.view_index import view_index
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel


def truss_line_marks(model: ResolvedModel) -> dict[str, dict[float, str]]:
    """``{floor tag: {line, inches: mark}}`` for the whole house."""
    house = drawn_from(model)
    return memo(house, "truss_line_marks", lambda: _marks(house))


def line_key(load) -> float:
    """A load's line in inches, clear of the metres it is held in."""
    return round(load.line.inches, 3)


def _marks(house: ResolvedModel) -> dict[str, dict[float, str]]:
    every, known = framing_marks(house), {}
    out: dict[str, dict[float, str]] = {}
    for floor in sorted(house.floors, key=lambda f: f.tag):
        order = getattr(house.plan.by_tag(floor.tag), "truss_order", None)
        joist = next((m for m in floor.members if m.category == "joist"), None)
        base = every.get(f"{floor.tag}/joist/{joist.profile}") if joist is not None else None
        if order is None or base is None:
            continue
        by_line: dict[float, list] = {}
        for load in order.loads:
            by_line.setdefault(line_key(load), []).append(
                (load.x0.inches, load.x1.inches, load.load_lb, load.plies))
        for line, loads in sorted(by_line.items()):
            letters = known.setdefault(base, {})
            alike = tuple(sorted(loads))
            if alike not in letters:
                letters[alike] = f"{base}{ascii_lowercase[len(letters) % 26]}"
            out.setdefault(floor.tag, {})[line] = letters[alike]
    return out


def _trusses(model: ResolvedModel, levels: Sequence[FramedLevel]) -> list[tuple]:
    """``(mark, level, joist, plies)`` for each loaded line these decks hold."""
    marks, out = truss_line_marks(model), []
    for level in levels:
        across = 1 if level.floor.direction == "x" else 0
        joists = [m for m in level.floor.members if m.category == "joist"  # or beside a hole
                  or (m.category == "trimmer" and "truss" in m.profile)]
        for line, mark in marks.get(level.floor.tag, {}).items():
            joist = min(joists, key=lambda m, at=line: abs(m.p0[across] / M_PER_IN - at))
            plies = max(load.plies for load in level.system.truss_order.loads
                        if line_key(load) == line)
            out.append((mark, level, joist, plies))
    return sorted(out, key=lambda t: t[0])


def truss_line_labels(model: ResolvedModel, levels: Sequence[FramedLevel], scale: float,
                      within: Bounds, taken: Sequence[tuple[float, float]]) -> list[Label]:
    return [mark_label(f"framing:truss-{level.floor.tag}-{joist.child_key}", mark,
                       clear_point(joist, taken), 0.0, scale, within, 87)
            for mark, level, joist, _plies in _trusses(model, levels)]


def with_truss_lines(table: ScheduleTable, model: ResolvedModel, levels: Sequence[FramedLevel],
                     found: Sequence[Layout]) -> ScheduleTable:
    """The joist schedule with each lettered truss under the joist it is one of, and where it
    stands from the wall its layout starts at."""
    lettered: dict[str, tuple[str, int, list[str]]] = {}
    for mark, level, joist, plies in _trusses(model, levels):
        across = 1 if level.floor.direction == "x" else 0
        base = level.marks[f"{level.floor.tag}/joist/{joist.profile}"]
        layout = next((la for la in found if la.axis == across and base in la.marks), None)
        at = lettered.setdefault(mark, (base, plies, []))[2]
        if layout is not None:
            at.append(feet_inches(abs(joist.p0[across] - layout.face)))
    if not lettered:
        return table
    rows: list = []
    for row in table.rows:
        rows.append(row)
        rows += [(mark, "With added loads", f"{base}, doubled" if plies > 1 else base,
                  f"At {' and '.join(at)}" if at else "As marked", "", "")
                 for mark, (base, plies, at) in lettered.items() if base == row[0]]
    where = view_index(model).cite("notes.structural")
    note = (f"{mark_list(lettered)}: ordered for the loads on {where}, and counted in the row "
            "above. Placed from the wall face the layout starts at.")
    return replace(table, rows=tuple(rows), notes=(*table.notes, *([note] if where else [])))
