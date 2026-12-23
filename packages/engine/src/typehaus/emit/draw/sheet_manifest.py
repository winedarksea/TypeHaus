"""The permit set's sheet index, as JSON beside the PDF.

``haus print`` composes one multi-page vector PDF and, until now, said nothing on disk about
what is on which page. A reader — the viewer's Drawings tab, a plan-check clerk, a script —
then had no way to jump to "S-101" short of paging through the whole set.

Pure: it takes the index ``write_permit_set`` already returns and the stamp the command
already decided, and returns a dict. No matplotlib, no model, no filesystem beyond the one
explicit writer at the bottom.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from typehaus.emit.draw.print_report import PrintIssue


class IndexEntry(tuple):
    """``(number, title)``, carrying the ``views`` drawn on that sheet."""

    views: tuple[dict[str, Any], ...]

    def __new__(cls, number: str, title: str,
                views: Iterable[dict[str, Any]] = ()) -> IndexEntry:
        entry = super().__new__(cls, (number, title))
        entry.views = tuple(views)
        return entry


def index_entry(sheet: Any, scales: Mapping[tuple[str, str], str]) -> IndexEntry:
    """One composed ``SheetSpec``, each view with the scale it was drawn at (a table: none)."""
    return IndexEntry(sheet.number, sheet.title, (
        {"id": view.id, "title": view.title, "bubble": view.bubble,
         "scale": scales.get((sheet.number, view.id))} for view in sheet.views))


def sheet_manifest(index: Iterable[tuple[str, str]], *, pdf_name: str, paper: str,
                   issue: str, printed_at: str, engine_version: str,
                   content_hash: str, issues: Iterable[PrintIssue] = ()) -> dict[str, Any]:
    """``{sheets, pdf, paper, issue, printed_at, engine_version, content_hash, issues}``.

    ``index`` is ``write_permit_set``'s ``(number, title)`` sequence, in composed order.
    Page numbers are that order, 1-based: every sheet spec ends in exactly one
    ``save_sheet``, so position *is* the page.

    Each sheet lists its ``views`` as ``{id, title, bubble, scale}``: the id is the one that
    survives a sheet being renumbered. ``issues`` is what the print could not show as wanted
    (``print_report``), worst first; ``issue`` is the set's stamp.
    """
    sheets = [{"number": entry[0], "title": entry[1], "page": page,
               "views": [dict(view) for view in getattr(entry, "views", ())]}
              for page, entry in enumerate(index, start=1)]
    return {
        "content_hash": content_hash,
        "engine_version": engine_version,
        "issue": issue,
        "issues": [found.as_row() for found in issues],
        "paper": paper,
        "pdf": pdf_name,
        "printed_at": printed_at,
        "sheets": sheets,
    }


def write_sheet_manifest(path: Path, manifest: dict[str, Any]) -> Path:
    """Write the manifest byte-deterministically, so two prints of one model diff cleanly."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return path
