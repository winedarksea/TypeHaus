"""The details a task page draws: each its sheet's own, framed again for a cell of the page."""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from typehaus.emit.draw.detail_components.opening_cover import (
    UNSTATED,
    by_depth,
    frame_depth_text,
    scheduled_depth_only,
)
from typehaus.emit.draw.detail_derive import _condition_opening
from typehaus.emit.draw.detail_enlarged import head_and_sill
from typehaus.emit.draw.detail_flashing import ORDER_HEAD
from typehaus.emit.draw.detail_lines import line_key
from typehaus.emit.draw.field.content import Content
from typehaus.emit.draw.field.drawing import Drawing
from typehaus.emit.draw.field.tasks.crop import TaskCaption
from typehaus.emit.draw.field.tiles import inside
from typehaus.emit.draw.plan_marks import opening_type_marks
from typehaus.emit.draw.schedule_block import NoteBlock
from typehaus.emit.draw.sheet_frame import set_view_scale
from typehaus.emit.draw.sheet_geometry import PAD_IN, overlaps
from typehaus.emit.draw.sheet_spec import SheetView
from typehaus.emit.draw.view_index import ViewIndex

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

#: The cells a detail is tried in, narrowest first, at each scale: width × height, inches.
_ENLARGED = (((1.5, "1-1/2\" = 1'-0\""), ((5.9, 2.9), (6.6, 3.1), (6.6, 4.0), (6.6, 4.9))),
             ((1.0, "1\" = 1'-0\""), ((5.4, 2.4), (6.2, 2.7), (6.2, 3.6), (6.2, 4.6))))
_SECTIONS = (((1.0, "1\" = 1'-0\""), ((4.4, 4.6), (5.2, 5.2), (6.0, 6.6), (7.4, 7.2))),
             ((0.75, "3/4\" = 1'-0\""), ((4.2, 4.4), (5.2, 5.2), (6.0, 6.6), (7.4, 7.2))),
             ((0.5, "1/2\" = 1'-0\""), ((5.2, 5.2), (7.4, 7.2))))
_LEAST_IN = 3.0
_OVER_IN = 0.06          #: lettering may stand this far past its cell
_ENDS = ("head", "sill")


@dataclass
class DetailBook:
    """Every derived detail of the set by its printed reference, drawn at most once a size."""

    model: ResolvedModel
    index: ViewIndex
    contents: Mapping[str, Content]                      #: sheet number -> what it says
    views: Mapping[str, SheetView]
    _drawn: dict[tuple[str, str], tuple[Drawing, ...]] = field(default_factory=dict)

    def named(self, ref: str) -> str:
        """The view printed as ``ref``, "" for words that name none."""
        return next((view for view, at in self.index.refs.items()
                     if str(at) == ref and view.startswith("detail.")), "")

    def sizes(self, ref: str, end: str = "") -> tuple[Drawing, ...]:
        """The detail at ``ref`` as this page may print it, the best first; with ``end``
        (``head``, ``sill``) that end of a section its sheet draws whole."""
        if (ref, end) not in self._drawn:
            view = self.named(ref)
            self._drawn[ref, end] = tuple(self._fit(view, ref, end)) if view else ()
        return self._drawn[ref, end]

    def _fit(self, view: str, ref: str, end: str) -> Iterator[Drawing]:
        content = self.contents.get(self.index.refs[view].sheet)
        old = next((d for d in content.drawings if d.id == view), None) if content else None
        if content is None or old is None or old.caption is None:
            return
        title = f"{old.caption.title}: {end}" if end else old.caption.title
        end = end or view.rpartition(".")[2]
        derived = self.views[view].detail
        if derived is None:   # a cut the house has authored: its sheet alone frames it
            return
        best: list[tuple[int, Drawing]] = []
        for scale, cells in _ENLARGED if end in _ENDS else _SECTIONS:
            tried = []
            for cell in cells:
                with set_view_scale(scale[1]):
                    part = None
                    if end in _ENDS and (part := next((
                            p for p in head_and_sill(self.model, replace(derived, part=None))
                            if p.part == end), None)) is None:
                        return
                    new = content.refit(old, cell, part)
                if new is None or new.caption is None or new.frame.scale != scale[0]:
                    break
                if part is not None and part.part == end:
                    new = new.with_scene(scheduled_depth_only(self.model, _condition_opening(
                        self.model, part.condition), new.scene))
                new = _roomy(new)
                tried.append((_faults(new, old), new))
                if not tried[-1][0]:
                    break
            if tried:
                best.append(min(tried, key=lambda pair: pair[0]))
        least = min((faults for faults, _new in best), default=0)
        for faults, new in best:
            if faults == least:
                assert new.caption is not None
                yield replace(new, caption=TaskCaption(
                    new.caption.bubble, title, new.caption.scale_label, None, source=ref))

    def of(self, ref: str):
        """The opening its section is cut through."""
        view = self.named(ref)
        return _condition_opening(self.model, self.views[view].detail.condition) if view else None

    # --- their notes --------------------------------------------------------------------
    def keyed(self, ends: Sequence[tuple[str, str]]) -> list[NoteBlock]:
        """The notes bubbled on the details drawn, a list a sheet: each sheet numbers its own."""
        marks: dict[str, set[str]] = {}
        for ref, end in ends:
            for drawing in self.sizes(ref, end)[:1]:
                marks.setdefault(self.index.refs[self.named(ref)].sheet, set()).update(
                    drawing.marks())
        return [NoteBlock(f"KEYED NOTES, {sheet}", tuple(
            line for line in self.contents[sheet].keyed if line.split()[0] in found),
            numbered=False) for sheet, found in marks.items() if found]

    def lines(self, ends: Sequence[tuple[str, str]]) -> list[NoteBlock]:
        """What the heavy lines of the details drawn are, as their own sheet keys them."""
        said = tuple(line_key([node for ref, end in ends for drawing in self.sizes(ref, end)[:1]
                               for node in drawing.scene.nodes]))
        return [NoteBlock("DETAIL LINES", said, numbered=False)] if said else []

    def frames(self, ends: Mapping[str, Sequence]) -> list[NoteBlock]:
        """``ends`` is reference -> the openings here it is for: their frame depths where a
        detail draws another than theirs, and then the one it draws."""
        marks = opening_type_marks(self.model)
        said: dict[tuple, list[str]] = {}
        for ref, openings in ends.items():
            drawn = self.of(ref)
            depth = frame_depth_text(self.model, drawn) if drawn is not None else ""
            here = by_depth(self.model, openings)
            here.pop(UNSTATED, None)
            if depth and here and set(here) != {depth}:
                said.setdefault((depth, marks.get(drawn.tag, ""), tuple(here.items())),
                                []).append(ref)
        lines = [line for (depth, mark, here), refs in said.items() for line in (
            " \u00b7 ".join(f"{found} {deep}" for deep, found in here),
            f"  {' and '.join(refs)} draw{'s' if len(refs) == 1 else ''} "
            f"{', '.join(filter(None, (mark, depth)))}.")]
        return [NoteBlock("FRAME DEPTH HERE", tuple(lines), numbered=False)] if lines else []

    def cited(self, ends: Sequence[tuple[str, str]]) -> list[str]:
        """Where the details' own general notes are."""
        sheets = dict.fromkeys(self.index.refs[view].sheet for ref, _end in ends
                               if (view := self.named(ref)))
        steps = any(str(note).startswith(ORDER_HEAD) for ref, end in ends
                    for drawing in self.sizes(ref, end)[:1] for note in drawing.scene.notes)
        return [f"Details: the numbered ones, drawn here smaller or in part. Their general notes "
                f"{'and flashing steps ' if steps else ''}are on {', '.join(sheets)}."
                ] if sheets else []


def _roomy(new: Drawing) -> Drawing:
    """``new`` with room for lettering that starts in its crop and runs past the edge."""
    assert new.box is not None
    x0, y0, x1, y1 = (v * new.per for v in new.box)
    for a, b, c, d in (letters for letters, _w in new.letters.values()
                       if overlaps(letters, (x0, y0, x1, y1))):
        x0, y0, x1, y1 = min(x0, a), min(y0, b), max(x1, c), max(y1, d)
    return replace(new, box=tuple(v / new.per for v in (x0, y0, x1, y1)))


def _faults(new: Drawing, old: Drawing) -> int:
    """What the cell costs the drawing: words its sheet letters, words past its edge, words
    that run into each other."""
    def lost(drawing: Drawing) -> set[tuple[str, str]]:
        return {(found.kind, found.what) for found in drawing.scene.print_issues
                if found.kind in ("lost", "overlap")}

    x0, y0, x1, y1 = new.ink
    cell = (x0 - _OVER_IN, y0 - _OVER_IN, x1 + _OVER_IN, y1 + _OVER_IN)
    over = sum(not inside(letters, cell) for letters, _w in new.letters.values()
               if overlaps(letters, new.ink))
    return 10 * len(lost(new) - lost(old)) + over + new.crowded()


def footprint(drawing: Drawing) -> tuple[float, float]:
    """The cell it takes, caption and all."""
    wide = max(drawing.size[0], _LEAST_IN)
    under = drawing.caption.size(wide)[1] + PAD_IN if drawing.caption else 0.0
    return wide, drawing.size[1] + under


__all__ = ["DetailBook", "footprint"]
