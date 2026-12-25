"""``[[print.sheets]]``: the sheets a house arranges for itself.

    [[print.sheets]]
    number = "A-201"
    title = "North and south elevations"
    views = ["elevation.north", {id = "elevation.south", scale = "1/4"}]

A sheet may take drawings, tables (``schedule.*``, ``general.*``, ``notes.*``) or both. Tables
flow in the order given, round the drawings; what does not fit runs on to ``A-201.1``.

Only the shape is read here. Whether an id names a view of this house needs the resolved
model, so ``emit/draw/house_layout.py`` answers that when the sheet list is built.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from typehaus.findings import HouseInputError

_NUMBER = re.compile(r"^[A-Z]{1,2}-\d{3}(\.\d+)?$")
_KEYS = {"number", "title", "views"}


class PrintLayoutError(HouseInputError):
    """``[print]`` asks for a set that cannot be drawn."""


@dataclass(frozen=True)
class SheetLayout:
    number: str
    title: str
    #: ``(view id, scale label or None)``, in bubble order.
    views: tuple[tuple[str, str | None], ...]


def parse_sheet_layouts(rows: Iterable[Mapping[str, Any]]) -> tuple[SheetLayout, ...]:
    out: list[SheetLayout] = []
    sheet_of: dict[str, str] = {}
    for index, row in enumerate(rows, start=1):
        number = str(row.get("number", ""))
        where = f"preferences.toml [[print.sheets]] {number or f'entry {index}'}"
        if missing := sorted(_KEYS - set(row)):
            raise PrintLayoutError(f"{where}: missing {', '.join(missing)}")
        if extra := sorted(set(row) - _KEYS):
            raise PrintLayoutError(f"{where}: unknown key {', '.join(extra)}")
        if not _NUMBER.match(number):
            raise PrintLayoutError(f"{where}: a sheet number reads like A-201 or A-301.2")
        if any(number == other.number for other in out):
            raise PrintLayoutError(f"{where}: this number is used twice")
        if not isinstance(row["views"], list):
            raise PrintLayoutError(f"{where}: views is a list, got {row['views']!r}")
        views = tuple(_view(item, where) for item in row["views"])
        if not views:
            raise PrintLayoutError(f"{where}: views is empty")
        for view_id, _scale in views:
            if view_id in sheet_of:
                raise PrintLayoutError(f"{where}: view {view_id} is already on "
                                       f"{sheet_of[view_id]}")
            sheet_of[view_id] = number
        out.append(SheetLayout(number, str(row["title"]), views))
    return tuple(out)


def _view(item: Any, where: str) -> tuple[str, str | None]:
    if isinstance(item, str):
        return item, None
    if isinstance(item, Mapping) and "id" in item and set(item) <= {"id", "scale"}:
        return str(item["id"]), str(item["scale"]) if "scale" in item else None
    raise PrintLayoutError(f"{where}: a view is an id, or {{id = ..., scale = ...}}; "
                           f"got {item!r}")
