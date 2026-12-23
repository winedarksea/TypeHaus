"""Which mark on which plan an element is: ``C2`` on ``S-100``, ``BM3`` on ``S-101.1``."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING

from shapely.geometry import Polygon

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.view_index import view_index

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel


def element_places(model: ResolvedModel) -> dict[str, tuple[str, str]]:
    """``tag -> (sheet, mark)`` for what the foundation and framing plans mark; the framing
    plan first, since a post is its and only its footing is the foundation's."""
    return memo(model, ("element_places", id(view_index(model))), lambda: _places(model))


def _places(model: ResolvedModel) -> dict[str, tuple[str, str]]:
    from typehaus.emit.draw.datum import model_at_level
    from typehaus.emit.draw.foundation_marks import foundation_marks
    from typehaus.emit.draw.foundation_views import view_at
    from typehaus.emit.draw.framing_levels import framed_levels
    from typehaus.emit.draw.roof_framing_level import roof_frame

    index = view_index(model)
    out: dict[str, tuple[str, str]] = {}
    if index.cite("foundation.plan"):
        marks = foundation_marks(model)
        north = {s.tag: Polygon(s.outline).centroid.y for s in model.solids}
        north |= {w.tag: (w.axis[0][1] + w.axis[1][1]) / 2.0 for w in model.walls}
        for tag, mark in {**marks.concrete, **marks.column}.items():
            view = view_at(model, north[tag]) if tag in north else "foundation.plan"
            out[tag] = (index.cite(view), mark)
    for view_id, ref in index.refs.items():
        family, _, tag = view_id.partition(".")
        if family == "framing":
            for level in framed_levels(model_at_level(model, tag), tag):
                for element in (*(b for b, _s in level.beams), *level.posts):
                    out.setdefault(element.tag, (str(ref), level.marks[element.tag]))
                if mark := level.marks.get(f"{level.floor.tag}/category:joist"):
                    out.setdefault(level.floor.tag, (str(ref), f"{mark} joists"))
        elif family == "roof_framing" and (frame := roof_frame(model, tag.split("+"))) is not None:
            for element in (*(b for b, _s in frame.beams), *frame.posts):
                out.setdefault(element.tag, (str(ref), frame.marks[element.tag]))
    return out


def where_words(places: dict[str, tuple[str, str]], tags: Iterable[str]) -> str:
    """``C1, C2 on S-100; BM1 on S-101.1`` for the tags a plan marks."""
    by_sheet: dict[str, dict[str, None]] = {}
    for tag in tags:
        if tag in places:
            sheet, mark = places[tag]
            by_sheet.setdefault(sheet, {})[mark] = None
    return "; ".join(f"{', '.join(marks)} on {sheet}" for sheet, marks in by_sheet.items())
