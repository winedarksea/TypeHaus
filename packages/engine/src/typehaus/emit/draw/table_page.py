"""The envelope of a table page: figure, heading, chrome, save, close."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING

from typehaus.emit.draw.paper import LEDGER, NTS_LABEL, paper_for
from typehaus.emit.draw.sheet_frame import current_paper
from typehaus.emit.draw.title_block import _draw_chrome

if TYPE_CHECKING:  # pragma: no cover
    from typehaus.resolve.model import ResolvedModel


@contextmanager
def schedule_sheet(pdf, model: ResolvedModel, number: str, name: str, *,
                   size: tuple[float, float] = LEDGER,
                   heading: str | None = None,
                   heading_xy: tuple[float, float] = (0.04, 0.945)) -> Iterator:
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
        fig.text(*heading_xy, heading, fontsize=16, family="monospace")
    try:
        yield fig
    except BaseException:
        plt.close(fig)
        raise
    sheet_chrome(fig, model, number, name, size=size)
    pdf.savefig(fig)
    plt.close(fig)


def section(fig, x: float, y: float, title: str, *, fontsize: float = 10, **kwargs):
    """A block header on a table page — bold monospace, one call rather than four kwargs.

    Repeated 23 times across the schedules with the styling spelled out each time, which
    is how the lettering drifted between sheets.
    """
    return fig.text(x, y, title, fontsize=fontsize, family="monospace", weight="bold",
                    **kwargs)


def sheet_chrome(fig, model: ResolvedModel, number: str, title: str,
                 scale_label: str = NTS_LABEL,
                 size: tuple[float, float] = LEDGER) -> None:
    """Normalize an existing figure to the paper preset and draw border + title block.

    For table/cover pages that lay out their own matplotlib content: they keep their
    figure, gain the same paper identity as the scene sheets. Content must stay above
    ``y ≈ (margin + title strip) / height`` — in figure fraction, above ~0.10 on ledger.
    """
    fig.set_size_inches(*size, forward=True)
    _draw_chrome(fig, model, number, title, scale_label, size)
