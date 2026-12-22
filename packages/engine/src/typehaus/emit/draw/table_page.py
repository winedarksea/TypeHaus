"""A table page's envelope: figure, heading, chrome, save, close.

Lay content out in ``table_box(size)``, paper inches, and off ``keep_out(size)``. A page still
written in figure fractions draws through :func:`fraction_page`, which maps the band those
fractions were tuned for onto the same box.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING

from typehaus.emit.draw.paper import LEDGER, NTS_LABEL, paper_for
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.sheet_geometry import content_box, overlaps, stamp_box, table_box
from typehaus.emit.draw.sheet_style import HEADING, SHEET_TITLE, text_kw
from typehaus.emit.draw.title_block import _draw_chrome

if TYPE_CHECKING:  # pragma: no cover
    from typehaus.resolve.model import ResolvedModel

_LOG = logging.getLogger(__name__)

#: Figure-fraction band (x0, y0, x1, y1) the fraction-tuned pages lay out in.
_FRACTION_BAND = (0.03, 0.11, 0.97, 0.945)


class FractionPage:
    """A figure seen through :data:`_FRACTION_BAND`: its fractions land in the table box.

    ``get_size_inches`` answers the size those fractions are true at, so a table that sizes
    its lettering from ``fraction x size`` still gets real inches.
    """

    def __init__(self, fig) -> None:
        self._fig = fig
        width, height = fig.get_size_inches()
        x0, y0, x1, y1 = table_box((width, height))
        bx0, by0, bx1, by1 = _FRACTION_BAND
        self._virtual = ((x1 - x0) / (bx1 - bx0), (y1 - y0) / (by1 - by0))
        self._scale = (self._virtual[0] / width, self._virtual[1] / height)
        self._origin = (x0 / width - bx0 * self._scale[0], y0 / height - by0 * self._scale[1])

    def _at(self, x: float, y: float) -> tuple[float, float]:
        return (self._origin[0] + x * self._scale[0], self._origin[1] + y * self._scale[1])

    def get_size_inches(self) -> tuple[float, float]:
        return self._virtual

    def text(self, x: float, y: float, content: str, **kwargs):
        return self._fig.text(*self._at(x, y), content, **kwargs)

    def add_axes(self, rect, **kwargs):
        return self._fig.add_axes((*self._at(rect[0], rect[1]), rect[2] * self._scale[0],
                                   rect[3] * self._scale[1]), **kwargs)


def fraction_page(fig) -> FractionPage:
    return FractionPage(fig)


@contextmanager
def schedule_sheet(pdf, model: ResolvedModel, number: str, name: str, *,
                   size: tuple[float, float] = LEDGER,
                   heading: str | None = None) -> Iterator:
    """Open a table page, hand back the figure, then chrome/save/close it.

    Every ``_write_*`` schedule repeated the same six lines — create the figure at the
    paper preset, letter the sheet number, draw the body, apply ``sheet_chrome``, save,
    close. Two of them silently dropped the chrome call *and* passed a portrait figsize
    to a landscape preset, shipping two untitled sheets in the wrong orientation. Making
    the envelope a context manager makes that omission unrepresentable: the size the
    figure is opened at is the size the chrome is drawn at, by construction.

    ``heading`` defaults to ``"{number} · {name}"``; pass ``""`` for a page that letters
    its own title (the cover), or an explicit string to override it.

    ``size`` names a *preset*, and by the time it gets here only its orientation still
    matters: the set writer has parked the paper the whole set is printing on in
    ``set_paper``, and the two are resolved by ``paper_for``. That is what lets E-602 stay
    portrait on 24x36 without every schedule writer growing a paper argument.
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
    sheet_chrome(fig, model, number, name, size=size)
    pdf.savefig(fig)
    plt.close(fig)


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
        _LOG.warning("%s: %d table or text block(s) in the review-stamp space", number, hits)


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
