"""Bracing by task: the braced wall lines of a floor, each as a strip of its plan, with the rows
of its line and panels."""

from __future__ import annotations

import logging
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass

from typehaus.emit.draw.braced_wall_schedule import HOLD_DOWNS
from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.pages import FieldPage, FieldSheet
from typehaus.emit.draw.field.tasks.crop import TaskCaption
from typehaus.emit.draw.field.tasks.marked import FixedCrop, MarkedPlan, in_order
from typehaus.emit.draw.field.tasks.page import Captioned, compose
from typehaus.emit.draw.field.tiles import cuts, inside
from typehaus.emit.draw.open_items import TITLE as OPEN_ITEMS
from typehaus.emit.draw.paper import LEDGER
from typehaus.emit.draw.print_report import on_sheet, report
from typehaus.emit.draw.scene import Polyline, Text
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock
from typehaus.emit.draw.sheet_geometry import Rect, content_box
from typehaus.emit.draw.sheet_spec import SheetSpec
from typehaus.emit.draw.typography import and_list

_LOG = logging.getLogger(__name__)

_PHASE = "Phase: wall sheathing, before it is covered"
_LAYER = "S-WALL-BRCE"
_HOLD_TABLES = (HOLD_DOWNS, OPEN_ITEMS)   #: a line too long for one page has these on a second
_BESIDE_IN = 0.75      #: shown each side of a line, its panels' lengths among it
_PAST_IN = 0.35        #: and past its ends
_SHOWN_IN = 0.30       #: past a cut
_BUBBLE_IN = 2.5       #: a line's bubble this near its panels is shown with them
_CAPTION_IN = 0.75


def bracing_tasks(sheets: Sequence[SheetSpec],
                  contents: Mapping[str, Content]) -> Iterator[FieldSheet]:
    for spec in sheets:
        for drawing in contents[spec.number].drawings if spec.number in contents else ():
            if drawing.id.startswith("bracing."):
                yield from _Lines(spec, MarkedPlan(drawing, contents[spec.number])).sheets()


@dataclass(frozen=True)
class _Lines:
    spec: SheetSpec
    plan: MarkedPlan

    def sheets(self) -> Iterator[FieldSheet]:
        """Neighbouring lines together while a page holds them; a long one on two, by its length
        or by its panels and then its hold-downs."""
        pages: list[tuple[list[str], tuple[FieldPage, ...]]] = []
        for line in self._strips:
            if pages and len(pages[-1][1]) == 1 and (
                    page := self._page([*pages[-1][0], line])) is not None:
                pages[-1] = [*pages[-1][0], line], (page,)
            elif (page := self._page([line])) is not None:
                pages.append(([line], (page,)))
            elif (both := self._two(line)) is not None:
                pages.append(([line], both))
            else:
                with on_sheet(self.spec.number):
                    report(_LOG, "moved", f"braced wall line {line}", "does not fit a task page",
                           "%s: braced wall line %s does not fit a task page",
                           self.spec.number, line)
        for lines, shown in pages:
            yield FieldSheet("", f"{self._name}, {_lines(lines)}", shown,
                             parents=(self.spec.number,), covers=", ".join(in_order(
                                 mark for line in lines for mark in self._panels(line))),
                             phase=_PHASE, trades=frozenset({"framing"}))

    def _two(self, line: str) -> tuple[FieldPage, ...] | None:
        """``line`` by its two lengths, else its panels on one page and its hold-downs on one."""
        ways = [[self._page([line], holds=holds) for holds in (False, True)]]
        if len(self._strips[line]) == 2:
            ways.insert(0, [self._page([line], only=i) for i in (0, 1)])
        return next((tuple(page for page in way if page) for way in ways if all(way)), None)

    @property
    def _name(self) -> str:
        caption = self.plan.drawing.caption
        title = caption.title if caption is not None else self.spec.title
        return title.removesuffix(" plan") + "s"

    @property
    def _strips(self) -> dict[str, list[Rect]]:
        """Line -> its strip of the plan, in as many lengths as a page takes."""
        out = {}
        for line in in_order({mark.partition(".")[0] for _box, found in self._braced
                              for mark in found if "." in mark}):
            x0, y0, x1, y1 = self._extent(line)
            across = x1 - x0 >= y1 - y0
            dx, dy = (_PAST_IN, _BESIDE_IN) if across else (_BESIDE_IN, _PAST_IN)
            ink = self.plan.drawing.ink
            whole = (max(ink[0], x0 - dx), max(ink[1], y0 - dy),
                     min(ink[2], x1 + dx), min(ink[3], y1 + dy))
            out[line] = self._lengths(whole, 0 if across else 1)
        return out

    def _extent(self, line: str) -> Rect:
        """Round the panels of ``line`` and their lettering, and the line's bubble by them."""
        per, panels = self.plan.drawing.per, self._panels(line)
        boxes = [box for box, found in self._braced if found & panels]
        for node in self.plan.drawing.scene.nodes:
            if isinstance(node, Polyline) and node.layer == _LAYER and node.tag in panels:
                us, vs = zip(*((x * per, y * per) for x, y in node.points), strict=True)
                boxes.append((min(us), min(vs), max(us), max(vs)))
        has = _round(boxes)
        near = (has[0] - _BUBBLE_IN, has[1] - _BUBBLE_IN, has[2] + _BUBBLE_IN,
                has[3] + _BUBBLE_IN)
        return _round([has, *(box for box, found in self._braced
                              if line in found and inside(box, near))])

    @property
    def _braced(self) -> list[tuple[Rect, set[str]]]:
        drawing = self.plan.drawing
        return [(box, {node.content}) for i, (box, _w) in drawing.letters.items()
                if isinstance(node := drawing.scene.nodes[i], Text) and node.layer == _LAYER]

    def _lengths(self, whole: Rect, axis: int) -> list[Rect]:
        x0, y0, x1, y1 = content_box(LEDGER)
        room = x1 - x0 if axis == 0 else y1 - y0 - _CAPTION_IN
        spans = [(b[axis], b[axis + 2], w) for b, w in self.plan.drawing.letters.values()
                 if b[1 - axis] < whole[3 - axis] and b[3 - axis] > whole[1 - axis]]
        ends = [whole[axis], *cuts(whole[axis], whole[axis + 2], room, spans), whole[axis + 2]]
        out = []
        for a, b in zip(ends, ends[1:], strict=False):
            a, b = max(whole[axis], a - _SHOWN_IN), min(whole[axis + 2], b + _SHOWN_IN)
            out.append((a, whole[1], b, whole[3]) if axis == 0 else (whole[0], a, whole[2], b))
        return out if axis == 0 else out[::-1]

    def _panels(self, line: str) -> set[str]:
        return {mark for _box, found in self._braced for mark in found
                if mark.partition(".")[0] == line and "." in mark}

    def _page(self, lines: Sequence[str], only: int | None = None,
              holds: bool | None = None) -> FieldPage | None:
        """``lines`` on one page, or the strip ``only`` of one with the rows of its panels, or
        what its hold-downs need (``holds``) or do not."""
        crops: list[Captioned] = []
        drawing = self.plan.drawing
        rects = [(line, i, rect, len(self._strips[line])) for line in lines
                 for i, rect in enumerate(self._strips[line]) if only in (None, i)]
        for n, (line, i, rect, of) in enumerate(rects):
            crops.append((FixedCrop(rect), drawing, TaskCaption(
                "ABCDEFGHJKLM"[n], f"Line {line}" + (f", {i + 1} of {of}" if of > 1 else ""),
                drawing.frame.scale_label, drawing.frame.scale, source=self.spec.number)))
        seen = self.plan.marks(*(rect for _l, _i, rect, _n in rects))
        here = {mark for line in lines for mark in (line, *(
            m for m in self._panels(line) if only is None or m in seen))}
        held = {mark for mark in seen
                if not mark[:1].isdigit() and len(mark) > 1 and "." not in mark}
        # How a required length was worked out is the inspector's, on the numbered sheet.
        tables = [table for table in self.plan.rows(here | held)
                  if table.columns[0] != "LINES"
                  and holds in (None, table.title in _HOLD_TABLES)]
        notes = [self.plan.about(block, here | held) for block in self.plan.content.blocks
                 if isinstance(block, NoteBlock) and block.title != "PLAN KEY"]
        some: list[ScheduleBlock] = [NoteBlock("NOTES", (
            f"How to fasten and build the panels: the notes on {self.spec.number}.",))]
        return compose([crops], [], [[*tables, *notes], [*tables, *some]])


def _round(boxes: Sequence[Rect]) -> Rect:
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def _lines(lines: Sequence[str]) -> str:
    return f"line{'s' if len(lines) > 1 else ''} {and_list(lines)}"
