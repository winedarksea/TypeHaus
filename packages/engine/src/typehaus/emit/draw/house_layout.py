"""The house's own arrangement of its sheets (``[[print.sheets]]``), laid over the defaults.

Every view starts on a sheet of its own at a default number. A sheet the house lists takes the
views it names, in that order; a view nobody lists stays where it was. Runs before any page is
counted or drawn, so an id that names nothing fails here rather than half way down a print.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace
from difflib import get_close_matches
from typing import TYPE_CHECKING

from typehaus.checks.print_layout import PrintLayoutError, SheetLayout
from typehaus.emit.draw.callouts import sheet_sort_key
from typehaus.emit.draw.paper import scale_for_label
from typehaus.emit.draw.sheet_sets import in_set, is_number_prefix
from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
from typehaus.emit.draw.view_index import ViewIndex, ViewRef

if TYPE_CHECKING:
    from typehaus.checks.registry import Preferences

_COVER = "general.cover"
_DISCIPLINES = "GCSAPME"


def lay_out(base: list[SheetSpec], layout: Iterable[SheetLayout],
            cells: Iterable[SheetView] = ()) -> list[SheetSpec]:
    """``base`` with the house's sheets in place of the ones whose views they take.

    ``cells`` are derived details already left out of ``base``'s shared pages because the
    layout lists them.
    """
    layout = tuple(layout)
    if not layout:
        return base
    home = {view.id: spec for spec in base for view in spec.views}
    views = {**{view.id: view for spec in base for view in spec.views},
             **{view.id: view for view in cells}}
    for sheet in layout:
        for view_id, _scale in sheet.views:
            if view_id not in views:
                raise PrintLayoutError(f"{_where(sheet)}: {_unknown(view_id, views)}")
    listed = {view_id for sheet in layout for view_id, _scale in sheet.views}
    out = [spec for spec in base if not any(view.id in listed for view in spec.views)]
    taken = {spec.number: spec.title for spec in out}
    for sheet in layout:
        if sheet.number in taken:
            raise PrintLayoutError(f"{_where(sheet)}: {taken[sheet.number]!r} is already on "
                                   f"{sheet.number}; give it another number or list its view")
        out.append(_sheet(sheet, views, home))
    return sorted(out, key=lambda spec: (_DISCIPLINES.find(spec.number[0]),
                                         sheet_sort_key(spec.number)))


def _where(sheet: SheetLayout) -> str:
    return f"preferences.toml [[print.sheets]] {sheet.number}"


def _sheet(sheet: SheetLayout, views: dict[str, SheetView],
           home: dict[str, SheetSpec]) -> SheetSpec:
    placed = []
    for bubble, (view_id, scale) in enumerate(sheet.views, start=1):
        view = views[view_id]
        if view.id == _COVER and sheet.number != home[_COVER].number:
            raise PrintLayoutError(f"{_where(sheet)}: the cover stays on {home[_COVER].number}")
        if view.scene is None and len(sheet.views) > 1:
            raise PrintLayoutError(f"{_where(sheet)}: {view_id} is a table page and shares its "
                                   "sheet with nothing")
        placed.append(replace(view, bubble=str(bubble), scale=_scale(sheet, view, scale)))
    first = home.get(placed[0].id)
    if len(placed) == 1 and first is not None and placed[0].scene is None:
        return replace(first, number=sheet.number, title=sheet.title, views=tuple(placed))
    return SheetSpec(sheet.number, sheet.title, views=tuple(placed),
                     north_arrow=placed[0].north_arrow if len(placed) == 1 else False,
                     keywords=first.keywords if first is not None else {},
                     sets=frozenset().union(*(view.sets for view in placed)))


def _scale(sheet: SheetLayout, view: SheetView, scale: str | None) -> str | None:
    """The full ladder label for ``1/4`` / ``1/4"`` / ``1/4" = 1'-0"``."""
    if scale is None:
        return None
    if view.scene is None:
        raise PrintLayoutError(f"{_where(sheet)}: {view.id} is a table and takes no scale")
    short = scale.strip().rstrip('"')
    found = scale_for_label(scale) or scale_for_label(f"{short}\" = 1'-0\"")
    if found is None:
        raise PrintLayoutError(f"{_where(sheet)}: {view.id}: {scale!r} is not a standard scale")
    return found[1]


def _unknown(view_id: str, known: Iterable[str]) -> str:
    near = get_close_matches(view_id, list(known), n=3, cutoff=0.5)
    return f"no view {view_id!r} in this house" + (
        f"; did you mean {', '.join(near)}?" if near else "")


def checked_overrides(sheets: list[SheetSpec], preferences: Preferences | None) -> None:
    """``permit_add`` / ``permit_drop`` name views this house has."""
    options = preferences.print_options if preferences is not None else None
    if options is None:
        return
    known = [view.id for spec in sheets for view in spec.views]
    for name, entries in (("permit_add", options.permit_add),
                          ("permit_drop", options.permit_drop)):
        for entry in entries:
            if not is_number_prefix(entry) and entry not in known:
                raise PrintLayoutError(f"preferences.toml [print] {name}: "
                                       f"{_unknown(entry, known)}")


def kept(spec: SheetSpec, chosen: str, preferences: Preferences | None) -> SheetSpec | None:
    """``spec`` with the views the chosen set prints, or ``None`` when that is none of them."""
    views = tuple(view for view in spec.views
                  if in_set(spec, chosen, preferences, view.id, view.sets))
    if not views:
        return None
    return spec if len(views) == len(spec.views) else replace(spec, views=views)


def index_of(sheets: Iterable[SheetSpec], every: Iterable[SheetSpec]) -> ViewIndex:
    """The references of a set printing ``sheets`` out of the house's ``every`` sheet.

    ``alone`` reads the whole sheet, so "3/A-501" says the same in both sets.
    """
    shared = {view.id: len(spec.views) > 1 or view.detail is not None
              for spec in every for view in spec.views}
    refs: dict[str, ViewRef] = {}
    for spec in sheets:
        for view in spec.views:  # a continuation page repeats its view: the base sheet wins
            refs.setdefault(view.id, ViewRef(view.bubble, spec.number,
                                             alone=not shared[view.id]))
    return ViewIndex(refs=refs, known=frozenset(shared))
