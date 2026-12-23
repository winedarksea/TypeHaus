"""A sheet's plan and its schedules read together: which marks a part of the plan letters, and
the schedule rows and notes about them. Every row is the sheet's own."""

from __future__ import annotations

import re
from collections.abc import Callable, Collection
from dataclasses import dataclass, replace
from functools import cached_property

from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.tasks.crop import shows, window
from typehaus.emit.draw.field.tiles import inside
from typehaus.emit.draw.open_items import TITLE as OPEN_ITEMS
from typehaus.emit.draw.scene import ArchDimension, Leader, Text
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleTable
from typehaus.emit.draw.sheet_geometry import Rect

BUBBLES = "A-ANNO-REFR"
_SPLIT = re.compile(r"[\s/,:;()]+")
_RANGE = re.compile(r"\b([A-Z]*)(\d+) to \1(\d+)\b")
_LINES = re.compile(r"\b[Ll]ines?((?:[\s,]+(?:and|to|[A-Z0-9][\w.]{0,3})\b)+)")
_PART = re.compile(r"\b[A-Z]{2,}[A-Z-]*\d\w*")
_NUMBERED = "NO."
_JOINING = {"and", "to", "&"}
_TOL = 0.06
_GUTTER_IN = 1.0       #: a key's words stand this near its symbols' left
_ROW_IN = 0.45         #: and its lines this near one another


@dataclass(frozen=True)
class FixedCrop:
    """A part of a plan that is as big as it is."""

    rect: Rect

    def size(self) -> tuple[float, float]:
        return self.rect[2] - self.rect[0], self.rect[3] - self.rect[1]

    def deeper(self, by: float) -> FixedCrop:
        return self

    def placed(self, drawing: Drawing, x: float, top: float) -> list[tuple[Drawing, Rect]]:
        w, h = self.size()
        return [(window(drawing, self.rect), (x, top - h, x + w, top))]


@dataclass(frozen=True)
class MarkedPlan:
    drawing: Drawing
    content: Content

    @property
    def tables(self) -> list[ScheduleTable]:
        return [b for b in self.content.blocks if isinstance(b, ScheduleTable)]

    @cached_property
    def known(self) -> set[str]:
        """Every mark with a row of its own."""
        return {mark for table in self.tables if table.columns[0] != _NUMBERED
                for row in table.rows if not isinstance(row, str) for mark in marks_in(row[0])
                if any(c.isdigit() for c in mark) or len(mark) < 3 and mark.isupper()}

    @cached_property
    def _numbers(self) -> set[str]:
        """The numbers the plan letters for the rows of a table: a sleeve's, no open item's."""
        return {row[0] for table in self.tables if self._lists_numbers(table)
                for row in table.rows if not isinstance(row, str)}

    def _lists_numbers(self, table: ScheduleTable) -> bool:
        return (table.columns[0] == _NUMBERED and table.title != OPEN_ITEMS
                and not any(_key_to(table) in other.columns for other in self.tables))

    @cached_property
    def lettered(self) -> list[tuple[Rect, set[str]]]:
        """Each lettering of the plan that names a mark, the reference bubbles aside; the row a
        bare number is for as ``No. 4``."""
        out = []
        for i, (box, _w) in self.drawing.letters.items():
            node = self.drawing.scene.nodes[i]
            if isinstance(node, (Text, Leader, ArchDimension)) and node.layer != BUBBLES:
                words = (node.content if isinstance(node, Text) else node.text) or ""
                found = named(words, self.known)
                if not found and marks_in(words) <= self._numbers:   # "4", or "8, 9"
                    found = {f"No. {number}" for number in marks_in(words)}
                if found:
                    out.append((box, found))
        return out

    @cached_property
    def bubbles(self) -> list[tuple[Rect, str]]:
        """Its reference bubbles, a number over a sheet, as ``1/A-540``."""
        found = [(box, node.content) for i, (box, _w) in self.drawing.letters.items()
                 if isinstance(node := self.drawing.scene.nodes[i], Text)
                 and node.layer == BUBBLES]
        return [((min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])),
                 f"{number}/{sheet}")
                for (a, number), (b, sheet) in zip(found[::2], found[1::2], strict=False)]

    def by(self, at: Rect) -> set[str]:
        """The marks of the lettering nearest to ``at``."""
        def away(box: Rect) -> float:
            return max(at[0] - box[2], box[0] - at[2], 0.0) + max(
                at[1] - box[3], box[1] - at[3], 0.0)

        return min(self.lettered, key=lambda one: away(one[0]), default=(at, set()))[1]

    def marks(self, *rects: Rect) -> set[str]:
        """The marks lettered whole in ``rects``."""
        return {mark for box, found in self.lettered for mark in found
                if any(shows(rect, box) for rect in rects)}

    def rows(self, here: Collection[str]) -> list[ScheduleTable]:
        """The sheet's tables with only the rows of the marks ``here``, under their section
        rows, and the notes about them."""
        out: list[ScheduleTable] = []
        for table in self.tables:
            name = _key_to(table)
            if any(name in other.columns for other in self.tables):
                # A key to the figures in a column of another table: only those cited.
                wanted = {mark for kept in out if name in kept.columns for row in kept.rows
                          if not isinstance(row, str)
                          for mark in marks_in(row[kept.columns.index(name)])}
                rows = _sectioned(table, lambda row, w=wanted: row[0] in w)
            elif self._lists_numbers(table):
                rows = _sectioned(table, lambda row: f"No. {row[0]}" in here)
            else:
                cell = 1 if table.columns[0] == _NUMBERED else 0
                rows = _sectioned(table, lambda row, i=cell: bool(
                    named(row[i], self.known) & set(here)))
            if rows:
                kept_ = replace(table, rows=rows)
                gone = _parts_in(table) - _parts_in(kept_)
                out.append(replace(kept_, notes=tuple(
                    line for line in table.notes if not _only_of(_PART.findall(line), gone))))
        return out

    def notes(self, here: Collection[str]) -> list[str]:
        """The sheet's notes that name one of the marks ``here``."""
        return [line for block in self.content.blocks if isinstance(block, NoteBlock)
                for line in block.notes if named(line, self.known) & set(here)]

    def about(self, block: NoteBlock, here: Collection[str]) -> NoteBlock:
        """``block`` less the notes that name only marks not ``here``, by its own numbers: one
        note cites another by them."""
        kept = [(i, line) for i, line in enumerate(block.notes, 1)
                if not _only_of(named(line, self.known), self.known - set(here))]
        lines = tuple(line for _i, line in kept)
        if not block.numbered or lines == block.notes[:len(lines)]:
            return replace(block, notes=lines)
        return replace(block, numbered=False, notes=tuple(f"{i}.    {t}" for i, t in kept))


def _key_to(table: ScheduleTable) -> str:
    """The column of another table a numbered one is the key to, if there is one."""
    return table.title.partition(",")[0] if table.columns[0] == _NUMBERED else ""


def _sectioned(table: ScheduleTable, wanted: Callable[[tuple[str, ...]], bool]) -> tuple:
    """The rows ``wanted``, each under its section row."""
    out: list = []
    head = None
    for row in table.rows:
        if isinstance(row, str):
            head = row
        elif wanted(row):
            out += [row] if head is None else [head, row]
            head = None
    return tuple(out)


def _parts_in(table: ScheduleTable) -> set[str]:
    """The catalog numbers and marks in its cells."""
    return {part for row in table.rows for cell in ((row,) if isinstance(row, str) else row)
            for part in _PART.findall(cell)}


def _only_of(said: Collection[str], gone: Collection[str]) -> bool:
    """Whether what a note names is all ``gone``."""
    return bool(said) and set(said) <= set(gone)


def without_key(drawing: Drawing) -> Drawing:
    """``drawing`` less its plan key: a part would cut the words off the key's symbols."""
    boxes = [(box, drawing.scene.nodes[i]) for i, (box, _w) in drawing.letters.items()]
    key = next((box for box, node in boxes
                if isinstance(node, Text) and node.content == "PLAN KEY"), None)
    if key is None:
        return drawing
    x0, y0, x1, y1 = key
    for box, _node in sorted(boxes, key=lambda b: -b[0][3]):
        if key[0] - _TOL <= box[0] <= key[0] + _GUTTER_IN and 0 < y0 - box[3] < _ROW_IN:
            x1, y0 = max(x1, box[2]), box[1]
    around = (x0 - _TOL, y0 - _TOL, x1 + _TOL, y1 + _TOL)
    out = {i for i, _box in drawing.inked}
    out -= {i for i, box in drawing.inked if not inside(box, around)}
    kept = tuple(node for i, node in enumerate(drawing.scene.nodes) if i not in out)
    return drawing.with_scene(drawing.scene.model_copy(update={"nodes": kept}))


def named(words: str, known: Collection[str]) -> set[str]:
    """The ``known`` marks ``words`` name. One letter or a bare number is a mark only where
    ``words`` are nothing but marks, or after "line": elsewhere it is an article or a size."""
    found = marks_in(words)
    if found - _JOINING <= set(known):
        return found - _JOINING
    lines = {mark for run in _LINES.findall(words) for mark in marks_in(run)}
    return {mark for mark in found & set(known)
            if mark in lines or len(mark) > 1 and not mark.isdigit()}


def marks_in(words: str) -> set[str]:
    """The marks ``words`` name, ``F1 to F3`` all three."""
    out = set(_SPLIT.split(words)) - {""}
    for letters, low, high in _RANGE.findall(words):
        out |= {f"{letters}{n}" for n in range(int(low), int(high) + 1)}
    return {mark.rstrip(".") for mark in out}


def in_order(marks: Collection[str]) -> list[str]:
    """``marks`` as a schedule lists them."""
    return sorted(marks, key=lambda mark: [
        (0, int(p), "") if p.isdigit() else (1, 0, p) for p in re.findall(r"\d+|\D+", mark)])
