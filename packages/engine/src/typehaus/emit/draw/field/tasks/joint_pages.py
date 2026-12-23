"""Joints by task: a detail bubbled on a foundation, floor or roof framing plan, the plan round
the bubble, and the schedule rows of the marks lettered there."""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from itertools import product

from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.pages import FieldPage, FieldSheet
from typehaus.emit.draw.field.tasks.crop import TaskCaption
from typehaus.emit.draw.field.tasks.details import DetailBook
from typehaus.emit.draw.field.tasks.marked import FixedCrop, MarkedPlan, in_order
from typehaus.emit.draw.field.tasks.page import compose
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock
from typehaus.emit.draw.sheet_geometry import Rect
from typehaus.emit.draw.sheet_spec import SheetSpec

#: The floor shown round a bubble, inches: the most first, and the least worth showing.
_ROUND = ((9.0, 7.6), (8.0, 7.6), (8.0, 6.4), (7.0, 6.4), (7.0, 5.2), (6.0, 5.2))
_LEAST = ((5.2, 4.4), (4.6, 3.6), (4.0, 3.2))
_RING_IN = 0.35        #: a bubble's ring outside its lettering


@dataclass(frozen=True)
class Kind:
    views: str           #: the family of plans
    phase: str
    trades: frozenset[str]


KINDS = (
    Kind("foundation.plan", "Phase: foundation and sills, before the pour and the first plate",
         frozenset({"concrete", "framing"})),
    Kind("framing.", "Phase: floor framing, before the subfloor", frozenset({"framing"})),
    Kind("roof_framing.", "Phase: roof framing, before the roof deck", frozenset({"framing"})),
)


def joint_tasks(sheets: Sequence[SheetSpec], contents: Mapping[str, Content],
                book: DetailBook) -> Iterator[FieldSheet]:
    for spec in sheets:
        for drawing in contents[spec.number].drawings if spec.number in contents else ():
            kind = next((k for k in KINDS if drawing.id.startswith(k.views)), None)
            if kind is not None:
                plan = MarkedPlan(drawing, contents[spec.number])
                yield from _Joints(spec, plan, book, kind).sheets()


@dataclass(frozen=True)
class _Joints:
    spec: SheetSpec
    plan: MarkedPlan
    book: DetailBook
    kind: Kind

    def sheets(self) -> Iterator[FieldSheet]:
        for ref in dict.fromkeys(ref for _box, ref in self.plan.bubbles):
            sizes = self.book.sizes(ref)
            if sizes and (found := self._page(ref, sizes)) is not None:
                page, marks = found
                caption = sizes[0].caption
                yield FieldSheet(
                    "", f"{self._name}: {caption.title[:1].lower()}{caption.title[1:]}",
                    (page,), parents=(self.spec.number, ref.partition("/")[2]),
                    covers=", ".join(in_order(marks)), phase=self.kind.phase,
                    trades=self.kind.trades)

    @property
    def _name(self) -> str:
        return self.spec.title.removesuffix(" plan")

    def _page(self, ref: str, sizes: Sequence) -> tuple[FieldPage, set[str]] | None:
        """The detail as large as leaves room to show the plan, then less of the plan."""
        for rounds in (_ROUND, _LEAST):
            for drawn in sizes:
                for size in rounds:
                    rect = max((rect for box, other in self.plan.bubbles if other == ref
                                for rect in self._round(box, size)),
                               key=lambda r: len(self.plan.marks(r)))
                    marks = self.plan.marks(rect)
                    caption = TaskCaption("A", f"{self.spec.title}, part",
                                          self.plan.drawing.frame.scale_label,
                                          self.plan.drawing.frame.scale, source=self.spec.number)
                    page = compose([[(FixedCrop(rect), self.plan.drawing, caption)]], [(drawn,)],
                                   self._choices(ref, marks))
                    if page is not None:
                        return page, marks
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

    def _choices(self, ref: str, marks: set[str]) -> list[list[ScheduleBlock]]:
        ends = [(ref, "")]
        tables, keyed = self.plan.rows(marks), self.book.keyed(ends)
        drawn = self.book.sizes(ref)[0]
        own = [str(note).strip() for note in drawn.scene.notes
               if not (str(note).strip()[:1] == "K" and str(note).strip()[1:2].isdigit())]
        rest = (f"The rows are of the marks lettered on this part. The other rows and the "
                f"general notes are on {self.spec.number}.")
        said = self.plan.notes(marks)
        return [[*tables, *([NoteBlock(f"DETAIL {ref}", tuple(own), numbered=False)]
                            if own else []), NoteBlock("NOTES", (*said, rest)), *keyed],
                [*tables, NoteBlock("NOTES", (*said, rest, *self.book.cited(ends))), *keyed]]
