"""A sheet's plan and its schedules read together: which marks a part of the plan letters, and
the schedule rows and notes about them. Every row is the sheet's own."""

from __future__ import annotations

import re
from collections.abc import Collection
from dataclasses import dataclass, replace
from functools import cached_property

from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.tasks.crop import window
from typehaus.emit.draw.field.tiles import inside
from typehaus.emit.draw.scene import ArchDimension, Leader, Text
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleTable
from typehaus.emit.draw.sheet_geometry import Rect

BUBBLES = "A-ANNO-REFR"
_SPLIT = re.compile(r"[\s/,:;()]+")
_RANGE = re.compile(r"\b([A-Z]*)(\d+) to \1(\d+)\b")
_NUMBERED = "NO."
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
                for row in table.rows for mark in marks_in(row[0])}

    @cached_property
    def lettered(self) -> list[tuple[Rect, set[str]]]:
        """Each lettering of the plan that names a mark, the reference bubbles aside."""
        out = []
        for i, (box, _w) in self.drawing.letters.items():
            node = self.drawing.scene.nodes[i]
            if isinstance(node, (Text, Leader, ArchDimension)) and node.layer != BUBBLES:
                words = (node.content if isinstance(node, Text) else node.text) or ""
                if found := self.known & set(_SPLIT.split(words)):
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

    def marks(self, *rects: Rect) -> set[str]:
        """The marks lettered whole in ``rects``."""
        return {mark for box, found in self.lettered for mark in found
                if any(inside(box, rect) for rect in rects)}

    def rows(self, here: Collection[str]) -> list[ScheduleTable]:
        """The sheet's tables with only the rows of the marks ``here``."""
        out: list[ScheduleTable] = []
        for table in self.tables:
            numbered = table.columns[0] == _NUMBERED
            rows = tuple(row for row in table.rows
                         if marks_in(row[1 if numbered else 0]) & self.known & set(here))
            if not rows and numbered:   # a key to the figures in a column of another table
                name = table.title.partition(",")[0]
                cited = {mark for kept in out if name in kept.columns for row in kept.rows
                         for mark in marks_in(row[kept.columns.index(name)])}
                rows = tuple(row for row in table.rows if row[0] in cited)
            if rows:
                out.append(replace(table, rows=rows))
        return out

    def notes(self, here: Collection[str]) -> list[str]:
        """The sheet's notes that name one of the marks ``here``."""
        return [line for block in self.content.blocks if isinstance(block, NoteBlock)
                for line in block.notes if marks_in(line) & self.known & set(here)]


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
