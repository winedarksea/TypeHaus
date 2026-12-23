"""What each shared detail sheet is called: its series, and what is on it where the series
takes several sheets, in the words its own captions use."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence

from typehaus.emit.draw.callouts import TYPICAL_KEYS, DetailPage
from typehaus.emit.draw.detail_names import place
from typehaus.model.enums import ConditionKind

SERIES_TITLES = {
    ConditionKind.WALL_FOUNDATION: "Wall to foundation details",
    ConditionKind.WALL_SLAB: "Wall at slab details",
    ConditionKind.STOREY_STACK: "Floor line details",
    ConditionKind.STACK_WIDTH_CHANGE: "Wall step details",
    ConditionKind.ASSEMBLY_CHANGE: "Wall change details",
    ConditionKind.OPENING_PERIMETER: "Opening details",
    ConditionKind.WALL_ROOF: "Wall to roof details",
    ConditionKind.ROOF_RIDGE: "Roof ridge details",
}
#: Caption words that say no more than the series does.
_GENERIC = frozenset({"framed", "wall", ""})
#: Library titles as the page title says them.
_PLAIN = {"rim band": "exterior wall", "interior rim": "interior wall",
          "stack shelf": "exterior wall", "interior stack shelf": "interior wall",
          "wall on foundation": "exterior wall"}
_OPENING_WORDS = (" opening", " window", " door")
_METALS = ("steel", "aluminum")


def page_titles(model, pages: Sequence[DetailPage],
                captions: Mapping[tuple[str, None], str]) -> dict[str, str]:
    """``sheet -> title``, no two alike. ``captions`` are ``view_titles.assembly_titles``."""
    many = {kind for kind, n in Counter(page.kind for page in pages).items() if n > 1}
    sidings = {kind: {_siding(captions[(item.key, None)]) for page in pages
                      if page.kind is kind for _cell, item in page.cells} for kind in many}
    titles = {page.sheet: _title(model, page, captions, sidings.get(page.kind)) for page in pages}
    count, seen = Counter(titles.values()), Counter()
    for sheet, title in titles.items():
        if count[title] > 1:
            seen[title] += 1
            titles[sheet] = f"{title}, {seen[title]} of {count[title]}"
    return titles


def _title(model, page: DetailPage, captions, sidings: set[str] | None) -> str:
    """The series alone for its only sheet (``sidings`` None), else what this one shows:
    ``Opening details: garage windows; exterior and interior doors``."""
    series = SERIES_TITLES.get(page.kind,
                               page.kind.value.replace("_", " ").capitalize() + " details")
    opening = page.kind is ConditionKind.OPENING_PERIMETER
    by_unit: dict[str, dict[str, None]] = {}
    for _cell, item in page.cells:
        if item.key in TYPICAL_KEYS:
            continue
        unit = _unit(model, item) if opening else ""
        where = _place(captions[(item.key, None)], opening, sidings or set())
        if where.startswith("unheated wall"):
            where = place(model, item).lower() or where
        by_unit.setdefault(unit, {})[where] = None
    if len(by_unit) == 1 and (unit := next(iter(by_unit))):
        series = f"{unit.capitalize()} details"
    if sidings is None:
        return series
    if len(by_unit) == 1:
        return f"{series}: " + ", ".join(*by_unit.values())
    return f"{series}: " + "; ".join(f"{_joined(list(by_unit[unit]))} {unit}s"
                                     for unit in sorted(by_unit, reverse=True))


def _unit(model, item) -> str:
    from typehaus.emit.draw.detail_components.geometry import condition_opening

    drawn = condition_opening(model, item.condition)
    return "window" if drawn is not None and drawn.kind == "window" else "door"


def _head(caption: str, opening: bool) -> str:
    """``Garage opening, door: 2x6 wall ...`` as ``garage``; "" for a plain framed one."""
    word = caption.partition(":")[0].partition(",")[0]
    for tail in _OPENING_WORDS if opening else ():
        word = word.removesuffix(tail)
    word = _PLAIN.get(word.lower(), word)
    return "" if word.lower() in _GENERIC else word[:1].lower() + word[1:]


def _siding(caption: str) -> str:
    """The siding of a plain framed opening's wall, short: ``steel panel``, ``LP panel``."""
    if _head(caption, True):
        return ""
    words = caption.partition(": ")[2].partition(",")[0].partition(" with ")[2].split()
    if len(words) > 3:
        words = [next((w for w in words if w in _METALS), words[0]), words[-1]]
    return " ".join(words).replace(" and ", "-and-")


def _place(caption: str, opening: bool, sidings: set[str]) -> str:
    """Where the condition is. The siding tells two framed walls apart; where the house has
    one, the wall is simply the exterior one."""
    if head := _head(caption, opening):
        return head
    siding = _siding(caption)
    if len(sidings - {""}) > 1 and siding:
        return siding
    return "exterior" if siding else caption.partition(": ")[2].partition(",")[0]


def _joined(words: list[str]) -> str:
    return " and ".join([", ".join(words[:-1]), words[-1]] if len(words) > 1 else words)
