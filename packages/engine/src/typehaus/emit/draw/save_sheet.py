"""The one step every printed page ends in: read, linked, saved, closed.

``fig`` is final here, its lettering at print size, so this is where a page's words can be read::

    with read_sheets(lambda number, fig: ...):   # called before each page is saved
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from typehaus.emit.draw.pdf_writer import _close
from typehaus.emit.draw.sheet_references import link_references

SheetReader = Callable[[str, Any], None]   #: ``(sheet number, figure)``

_READERS: ContextVar[tuple[SheetReader, ...]] = ContextVar("_READERS", default=())


@contextmanager
def read_sheets(reader: SheetReader) -> Iterator[None]:
    """Show ``reader`` every page saved in the block."""
    token = _READERS.set((*_READERS.get(), reader))
    try:
        yield
    finally:
        _READERS.reset(token)


def sheet_texts(fig: Any) -> list[str]:
    """Every string lettered on ``fig``, less the strip's related sheets: a signpost to a sheet
    is not a reference the drawing rests on."""
    from matplotlib.text import Text

    from typehaus.emit.draw.title_cells import RELATED_GID

    return [text.get_text() for text in fig.findobj(Text) if text.get_gid() != RELATED_GID]


def save_sheet(pdf: Any, fig: Any, number: str) -> None:
    """``fig`` onto ``pdf`` as sheet ``number``."""
    for reader in _READERS.get():
        reader(number, fig)
    link_references(number, fig)
    pdf.savefig(fig)
    _close(fig)
