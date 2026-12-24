"""Joints by task: a detail bubbled on a foundation, floor or roof framing plan, the plan round
the bubble, and the schedule rows of the marks lettered there."""

from __future__ import annotations

import logging
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from itertools import product

from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.pages import FieldPage, FieldSheet
from typehaus.emit.draw.field.tasks.crop import TaskCaption
from typehaus.emit.draw.field.tasks.details import DetailBook
from typehaus.emit.draw.field.tasks.marked import FixedCrop, MarkedPlan, in_order, without_key
from typehaus.emit.draw.field.tasks.page import compose
from typehaus.emit.draw.field.write import folded
from typehaus.emit.draw.print_report import on_sheet, report
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.sheet_geometry import Rect
from typehaus.emit.draw.sheet_spec import SheetSpec

_LOG = logging.getLogger(__name__)

#: The floor shown round a bubble, inches: the most first, and the least worth showing.
_ROUND = ((9.0, 7.6), (8.0, 7.6), (8.0, 6.4), (7.0, 6.4), (7.0, 5.2), (6.0, 5.2))
_LEAST = ((5.2, 4.4), (4.6, 3.6), (4.0, 3.2))
#: Beside a tall detail and over its notes, when the rows are on a page of their own.
_WIDE = ((8.0, 4.4), (8.0, 3.8), (8.0, 3.2), (6.4, 3.2))
_RING_IN = 0.35        #: a bubble's ring outside its lettering


@dataclass(frozen=True)
class Kind:
    views: str           #: the family of plans
    phase: str
    trades: frozenset[str]
    shared: bool = False     #: one plan's sheet schedules the marks of the others too


KINDS = (
    Kind("foundation.plan", "Phase: foundation and sills, before the pour and the first plate",
         frozenset({"concrete", "framing"}), shared=True),
    Kind("framing.", "Phase: floor framing, before the subfloor", frozenset({"framing"})),
    Kind("roof_framing.", "Phase: roof framing, before the roof deck", frozenset({"framing"})),
)


def joint_tasks(sheets: Sequence[SheetSpec], contents: Mapping[str, Content],
                book: DetailBook) -> Iterator[FieldSheet]:
    """A task a detail of each plan, once: a continuation sheet has the plan's blocks again."""
    groups = folded(sheets)
    for spec, more in groups:
        for drawing in contents[spec.number].drawings if spec.number in contents else ():
            kind = next((k for k in KINDS if drawing.id.startswith(k.views)), None)
            if kind is not None:
                own = contents[spec.number]
                also = {(other.number, *on): _others(own, contents[other.number])
                        for other, on in groups
                        if kind.shared and other is not spec and other.number in contents
                        and any(v.id.startswith(kind.views) for v in other.views)}
                also = {numbers: blocks for numbers, blocks in also.items() if blocks}
                plan = MarkedPlan(without_key(drawing), replace(
                    own, blocks=(*own.blocks, *(b for some in also.values() for b in some))))
                yield from _Joints(spec, plan, book, kind, (
                    *more, *(number for numbers in also for number in numbers))).sheets()


def _others(own: Content, other: Content) -> list[ScheduleBlock]:
    """What ``other`` schedules or says and ``own`` does not."""
    has = {block.title for block in own.blocks if isinstance(block, ScheduleTable)}
    return [block for block in other.blocks if block not in own.blocks and (
        isinstance(block, NoteBlock) or block.title not in has)]


@dataclass(frozen=True)
class _Joints:
    spec: SheetSpec
    plan: MarkedPlan
    book: DetailBook
    kind: Kind
    also: tuple[str, ...] = ()     #: its continuation sheets, and others its rows are on

    def sheets(self) -> Iterator[FieldSheet]:
        for ref in dict.fromkeys(ref for _box, ref in self.plan.bubbles):
            sizes = self.book.sizes(ref)
            if not sizes:   # a cut the house has authored: its sheet alone frames it
                continue
            found = self._page(ref, sizes) or self._page(ref, sizes, apart=True)
            if found is None:
                with on_sheet(self.spec.number):
                    report(_LOG, "lost", f"detail {ref}", "fits no task page",
                           "%s: detail %s fits no task page", self.spec.number, ref)
                continue
            pages, marks = found
            caption = sizes[0].caption
            yield FieldSheet(
                "", f"{self._name}: {caption.title[:1].lower()}{caption.title[1:]}",
                pages, parents=(self.spec.number, *self.also, ref.partition("/")[2]),
                covers=", ".join(m for m in in_order(marks) if " " not in m),
                phase=self.kind.phase, trades=self.kind.trades)

    @property
    def _name(self) -> str:
        return self.spec.title.removesuffix(" plan")

    def _page(self, ref: str, sizes: Sequence, apart: bool = False,
              ) -> tuple[tuple[FieldPage, ...], set[str]] | None:
        """The detail as large as leaves room to show the plan with a mark on it, then less of
        the plan; without a mark only where no part has one. ``apart``, its rows are on a
        second page."""
        bare = None
        for rounds in ((*_ROUND, *_WIDE), _LEAST) if apart else (_ROUND, _LEAST):
            for drawn in sizes:
                if self._shown(ref, drawn, rounds[-1], apart) is None:
                    continue   # with the least of the plan it does not fit
                for size in rounds:
                    found = self._shown(ref, drawn, size, apart, marked=bare is not None)
                    if found is not None and found[1]:
                        return found
                    bare = bare or found
        return bare

    def _shown(self, ref: str, drawn: Drawing, size: tuple[float, float], apart: bool,
               marked: bool = False) -> tuple[tuple[FieldPage, ...], set[str]] | None:
        """The pages with ``size`` of the plan; ``None`` where they do not hold it, or for no
        mark on it when it is to be ``marked``."""
        ways = [(self.plan.by(box), rect) for box, other in self.plan.bubbles if other == ref
                for rect in self._round(box, size)]
        frame = self.plan.drawing.frame
        caption = TaskCaption("A", f"{self.spec.title}, part", frame.scale_label, frame.scale,
                              source=self.spec.number)
        # The part with the mark next to the bubble and the most others, or where their rows
        # are too many the bubble's middle.
        fullest = max(ways, key=lambda way: (way[0] <= self.plan.marks(way[1]),
                                             len(self.plan.marks(way[1]))))
        for _by, rect in (fullest, ways[0]):
            marks = self.plan.marks(rect)
            if marked and not marks:
                continue
            for first, second in (self._apart(ref, marks) if apart
                                  else [(self._choices(ref, marks), None)]):
                rows = compose([[]], [], second) if second else None
                if second and rows is None:
                    continue
                page = compose([[(FixedCrop(rect), self.plan.drawing, caption)]], [(drawn,)],
                               first)
                if page is not None:
                    return (page,) if rows is None else (page, rows), marks
        return None

    def _round(self, box: Rect, size: tuple[float, float]) -> Iterator[Rect]:
        """``size`` of the plan with the bubble at ``box`` in it, the nearest to its middle
        first."""
        ink, has, spans = self.plan.drawing.ink, self.plan.drawing.subject, []
        for axis in (0, 1):
            low = max(ink[axis], has[axis] - _RING_IN)
            high = min(ink[axis + 2], has[axis + 2] + _RING_IN)
            long = min(size[axis], high - low)
            first = max(low, box[axis + 2] + _RING_IN - long)
            last = max(first, min(high - long, box[axis] - _RING_IN))
            middle = max(first, min(last, (box[axis] + box[axis + 2] - long) / 2.0))
            spans.append([(at, at + long) for at in sorted(
                {middle, *(first + (last - first) * k / 6.0 for k in range(7))},
                key=lambda at: abs(at - middle))])
        for (a, c), (b, d) in product(*spans):
            yield a, b, c, d

    def _apart(self, ref: str, marks: set[str]) -> list[tuple[list[list[ScheduleBlock]],
                                                              list[list[ScheduleBlock]]]]:
        """What stands by the drawings and what on the page after them: the notes with the
        rows, else by the drawings."""
        blocks, out = self._choices(ref, marks)[0], []
        for said, there in (("The rows and notes for", ("NOTES",)), ("The rows for", ())):
            def rows(block: ScheduleBlock, there: tuple[str, ...] = there) -> bool:
                return isinstance(block, ScheduleTable) or block.title in there

            first = NoteBlock("ROWS", (f"{said} the marks on this part are on page 2.",),
                              numbered=False)
            out.append(([[*(b for b in blocks if not rows(b)), first]],
                        [[b for b in blocks if rows(b)]]))
        return out

    def _choices(self, ref: str, marks: set[str]) -> list[list[ScheduleBlock]]:
        ends = [(ref, "")]
        tables, keyed = self.plan.rows(marks), self.book.keyed(ends)
        drawn = self.book.sizes(ref)[0]
        own = [line for line in (str(note).strip() for note in drawn.scene.notes)
               if not (line[:1] == "K" and line[1:2].isdigit())
               and not (line.endswith(":") and line.isupper())]   # a head of its sheet's notes
        *first, last = (self.spec.number, *self.also)
        on = f"{', '.join(first)} and {last}" if first else last
        rest = (f"The rows are of the marks lettered on this part. The other rows and the "
                f"general notes are on {on}.")
        said = self.plan.notes(marks)
        return [[*tables, *([NoteBlock(f"DETAIL {ref}", tuple(own), numbered=False)]
                            if own else []), NoteBlock("NOTES", (*said, rest)), *keyed],
                [*tables, NoteBlock("NOTES", (*said, rest, *self.book.cited(ends))), *keyed]]
