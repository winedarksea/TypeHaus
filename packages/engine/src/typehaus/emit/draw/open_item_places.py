"""The sheets each open item prints on, continuation pages too, read off the set's laid-out
tables. A drawing's own lettering is not read: its views say what they cite.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.open_items import TITLE

if TYPE_CHECKING:
    from typehaus.emit.draw.sheet_spec import SheetSpec
    from typehaus.emit.draw.view_index import ViewIndex

_CITED = re.compile(r"\bopen item(?: \d+|s \d+(?:, \d+)*(?: and \d+)?)", re.I)


def place_items(index: ViewIndex, sheets: Sequence[SheetSpec]) -> None:
    """Fill in the register's ``places`` from ``sheets``, every one but the register's own."""
    held = index.holds
    if held is None:
        return
    read = [(spec, _numbers(spec.prints)) for spec in sheets]
    for hold in held.holds:
        on = [spec for spec, numbers in read if hold.number in numbers]
        seen = {view.id for spec in on for view in spec.views}
        base = [index.refs[view].sheet for view in hold.views
                if view in index.refs and view not in seen]
        held.places[hold.number] = tuple(dict.fromkeys([*(s.number for s in on), *base]))


def _numbers(tables: Iterable[Any]) -> set[int]:
    """The item numbers these tables, or parts of tables, print."""
    found: set[int] = set()
    for table in tables:
        block = getattr(table, "block", table)
        rows = _rows(table)
        if getattr(block, "title", "") == TITLE:
            found |= {int(row[0]) for row in rows if row and row[0].isdigit()}
            continue
        for row in rows:
            for cited in _CITED.findall(" ".join(row)):
                found |= {int(n) for n in re.findall(r"\d+", cited)}
    return found


def _rows(table: Any) -> list[tuple[str, ...]]:
    laid = getattr(table, "laid", None)
    if laid is not None:
        rows = [tuple(glyph.text for glyph in row.glyphs)
                for row in laid.rows[table.start:table.stop]]
        return [laid.title, *rows]
    return [(str(getattr(table, "title", "")),),
            *((row,) if isinstance(row, str) else row if isinstance(row, tuple) else ()
              for row in getattr(table, "rows", ())),
            *((note,) for note in getattr(table, "notes", ()))]
