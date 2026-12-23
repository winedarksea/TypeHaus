"""A table page's envelope: figure, heading, chrome, save, close.

Lay content out in ``table_box(size)``, paper inches, and off ``keep_out(size)``.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING

from typehaus.emit.draw.paper import LEDGER, NTS_LABEL, paper_for
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.save_sheet import save_sheet
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.sheet_geometry import content_box, overlaps, stamp_box
from typehaus.emit.draw.sheet_style import HEADING, SHEET_TITLE, text_kw
from typehaus.emit.draw.title_block import _draw_chrome

if TYPE_CHECKING:  # pragma: no cover
    from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

@contextmanager
def schedule_sheet(pdf, model: ResolvedModel, number: str, name: str, *,
                   size: tuple[float, float] = LEDGER,
                   heading: str | None = None,
                   scale_label: str = NTS_LABEL) -> Iterator:
    """Open a table page, hand back the figure, then chrome/save/close it.

    Every ``_write_*`` schedule repeated the same six lines — create the figure at the
    paper preset, letter the sheet number, draw the body, apply ``sheet_chrome``, save,
    close. Two of them silently dropped the chrome call *and* passed a portrait figsize
    to a landscape preset, shipping two untitled sheets in the wrong orientation. Making
    the envelope a context manager makes that omission unrepresentable: the size the
    figure is opened at is the size the chrome is drawn at, by construction.

    ``heading`` defaults to ``"{number} · {name}"``; pass ``""`` for a page that letters
    its own title (the cover), or an explicit string to override it.

    ``size`` names a *preset*; only its orientation matters, since the paper is the set's own
    (``set_paper``).
    """
    import matplotlib.pyplot as plt

    size = paper_for(current_paper(), portrait=size[1] > size[0])
    fig = plt.figure(figsize=size)
    if heading is None:
        heading = f"{number} · {name}"
    if heading:
        x0, _y0, _x1, y1 = content_box(size)
        fig.text(x0 / size[0], y1 / size[1], heading, va="top",
                 **text_kw(SHEET_TITLE))
    try:
        yield fig
    except BaseException:
        plt.close(fig)
        raise
    _warn_stamp(fig, number, size)
    sheet_chrome(fig, model, number, name, scale_label, size=size)
    save_sheet(pdf, fig, number)


def _warn_stamp(fig, number: str, size: tuple[float, float]) -> None:
    """Name a page whose tables or lettering enter the review-stamp space."""
    box = stamp_box(size)
    if box is None:
        return
    renderer = fig.canvas.get_renderer()
    # An axes over the whole sheet is a drawing surface: what counts is what it letters.
    page = [ax for ax in fig.axes if ax.get_position().width >= 1.0]
    items = [ax.get_window_extent(renderer) for ax in fig.axes if ax not in page]
    items += [text.get_window_extent(renderer)
              for text in (*fig.texts, *(text for ax in page for text in ax.texts))]
    hits = sum(overlaps(tuple(v / fig.dpi for v in item.extents), box) for item in items)
    if hits:
        report(_LOG, "note", f"{hits} table or text block(s)", "in the review-stamp space",
               "%s: %d table or text block(s) in the review-stamp space", number, hits,
               crop=box, sheet=number)


def section(fig, x: float, y: float, title: str, *, fontsize: float = 10, **kwargs):
    """A block header on a table page, one call rather than four kwargs.

    Repeated 23 times across the schedules with the styling spelled out each time, which
    is how the lettering drifted between sheets.
    """
    return fig.text(x, y, title, **text_kw(HEADING, fontsize=fontsize, **kwargs))


def sheet_chrome(fig, model: ResolvedModel, number: str, title: str,
                 scale_label: str = NTS_LABEL,
                 size: tuple[float, float] = LEDGER) -> None:
    """Normalize an existing figure to the paper preset and draw border + title block.

    For table/cover pages that lay out their own matplotlib content: they keep their
    figure, gain the same paper identity as the scene sheets. Content stays in
    ``content_box(size)``.
    """
    fig.set_size_inches(*size, forward=True)
    _draw_chrome(fig, model, number, title, scale_label, size)
