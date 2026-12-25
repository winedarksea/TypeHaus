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

from typehaus.emit.draw.callouts import detail_view_id, sheet_sort_key
from typehaus.emit.draw.detail_derive import derive_detail_slices
from typehaus.emit.draw.paper import scale_for_label
from typehaus.emit.draw.pdf_navigation import DISCIPLINES
from typehaus.emit.draw.sheet_sets import in_set, is_number_prefix, named
from typehaus.emit.draw.sheet_spec import SheetSpec, SheetView
from typehaus.emit.draw.view_index import ViewIndex, ViewRef
from typehaus.preferences.print_layout import PrintLayoutError, SheetLayout

if TYPE_CHECKING:
    from typehaus.preferences import Preferences

_COVER = "general.cover"
_ORDER = {letter: place for place, letter in enumerate(DISCIPLINES)}


def lay_out(base: list[SheetSpec], layout: Iterable[SheetLayout],
            cells: Iterable[SheetView] = ()) -> list[SheetSpec]:
    """``base`` with the house's sheets in place of the ones whose views they take, in order.

    ``cells`` are derived details already left out of ``base``'s shared pages because the
    layout lists them.
    """
    layout = tuple(layout)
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
    return in_order(out)


def drawn_ids(model, preferences: Preferences | None) -> Preferences | None:
    """``preferences`` with each detail that repeats another's drawing named as that other.

    Which of two alike is drawn follows the geometry, so a house may list either.
    """
    options = preferences.print_options if preferences is not None else None
    if options is None:
        return preferences
    asked = {*(view_id for sheet in options.sheets for view_id, _scale in sheet.views),
             *options.permit_add, *options.permit_drop}
    if not any(name.startswith("detail.") for name in asked):
        return preferences
    drawn = {f"detail.{d.key}": detail_view_id(d) for d in derive_detail_slices(model)
             if d.twin_of}
    if not asked & set(drawn):
        return preferences
    sheets, placed = [], set()
    for sheet in options.sheets:   # both of a pair listed: the first keeps the drawing
        views = []
        for view_id, scale in sheet.views:
            view_id = drawn.get(view_id, view_id)
            if view_id not in placed:
                placed.add(view_id)
                views.append((view_id, scale))
        if views:
            sheets.append(replace(sheet, views=tuple(views)))
    return replace(preferences, print_options=replace(
        options, sheets=tuple(sheets),
        permit_add=tuple(drawn.get(name, name) for name in options.permit_add),
        permit_drop=tuple(drawn.get(name, name) for name in options.permit_drop)))


def in_order(sheets: Iterable[SheetSpec]) -> list[SheetSpec]:
    """As the set is bound: by discipline, then number."""
    return sorted(sheets, key=lambda spec: (
        _ORDER.get(spec.number.partition("-")[0], len(_ORDER)), sheet_sort_key(spec.number)))


def _where(sheet: SheetLayout) -> str:
    return f"preferences.toml [[print.sheets]] {sheet.number}"


def _sheet(sheet: SheetLayout, views: dict[str, SheetView],
           home: dict[str, SheetSpec]) -> SheetSpec:
    placed, drawings = [], 0
    for view_id, scale in sheet.views:
        view = views[view_id]
        if view.id == _COVER and sheet.number != home[_COVER].number:
            raise PrintLayoutError(f"{_where(sheet)}: the cover stays on {home[_COVER].number}")
        if view.scene is None and view.blocks is None and len(sheet.views) > 1:
            raise PrintLayoutError(f"{_where(sheet)}: {view_id} is a page of its own and shares "
                                   "its sheet with nothing")
        drawings += view.scene is not None   # only a drawing has a bubble to number
        placed.append(replace(view, bubble=str(max(1, drawings)),
                              scale=_scale(sheet, view, scale)))
    sets = frozenset().union(*(view.sets for view in placed))
    placed = [replace(view, sets=sets) for view in placed]
    first = home.get(placed[0].id)
    if len(placed) == 1 and first is not None and placed[0].scene is None:
        return replace(first, number=sheet.number, title=sheet.title, views=tuple(placed))
    return SheetSpec(sheet.number, sheet.title, views=tuple(placed),
                     north_arrow=placed[0].north_arrow if len(placed) == 1 else False,
                     keywords=first.keywords if first is not None else {},
                     sets=sets)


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


def left_out(sheets: Iterable[SheetSpec], preferences: Preferences | None) -> list[str]:
    """What the house lists that this set does not print, for ``haus print`` to say.

    The rule: a laid-out sheet prints whole in every set one of its views belongs to, so a
    detail listed beside a permit drawing is in the permit set with it. A sheet of full-set
    views alone stays out of the permit set until ``permit_add`` names it. ``permit_drop`` is
    the house's own word and is not repeated back.
    """
    options = preferences.print_options if preferences is not None else None
    if options is None:
        return []
    printed = {view.id for spec in sheets for view in spec.views}
    return [f"{sheet.number} {sheet.title}: every view on it is full set only; permit_add = "
            f'["{sheet.number}"] under [print] puts it in the permit set'
            for sheet in options.sheets
            if not any(view_id in printed or named(options.permit_drop, sheet.number, view_id)
                       for view_id, _scale in sheet.views)]


def distinct(sheets: list[SheetSpec]) -> list[SheetSpec]:
    """``sheets``, once no laid-out number is also a page some schedule continues on to."""
    titles: dict[str, str] = {}
    for spec in sheets:
        if spec.number in titles:
            raise PrintLayoutError(
                f"preferences.toml [[print.sheets]] {spec.number}: {titles[spec.number]!r} and "
                f"{spec.title!r} both come to {spec.number}; give the listed sheet another number")
        titles[spec.number] = spec.title
    return sheets


def index_of(sheets: Iterable[SheetSpec], every: Iterable[SheetSpec]) -> ViewIndex:
    """The references of a set printing ``sheets`` out of the house's ``every`` sheet.

    ``alone`` reads the whole sheet, so "3/A-501" says the same in both sets; tables have
    headings, not bubbles, and go by their sheet's number. A continuation
    page repeats its view: the reference is to the base sheet, ``pages`` keeps them all.
    """
    shared = {view.id: view.scene is not None and (
        sum(v.scene is not None for v in spec.views) > 1
        or (view.detail is not None and spec.page is not None))
        for spec in every for view in spec.views}
    refs: dict[str, ViewRef] = {}
    pages: dict[str, list[str]] = {}
    titles: dict[str, str] = {}
    for spec in sheets:
        titles.setdefault(spec.number, spec.title)
        for view in spec.views:
            refs.setdefault(view.id, ViewRef(view.bubble, spec.number,
                                             alone=not shared[view.id]))
            pages.setdefault(view.id, []).append(spec.number)
    return ViewIndex(refs=refs, known=frozenset(shared),
                     pages={view_id: tuple(found) for view_id, found in pages.items()},
                     titles=titles)
