"""What each shared detail sheet is called: its series, and what is on it where the series
takes several sheets, in the words its own captions use."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence

from typehaus.emit.draw.callouts import DetailPage
from typehaus.model.enums import ConditionKind

SERIES_TITLES = {
    ConditionKind.WALL_FOUNDATION: "Wall to foundation details",
    ConditionKind.WALL_SLAB: "Wall at slab details",
    ConditionKind.STOREY_STACK: "Floor line details",
    ConditionKind.STACK_WIDTH_CHANGE: "Stack width change details",
    ConditionKind.ASSEMBLY_CHANGE: "Assembly jog details",
    ConditionKind.OPENING_PERIMETER: "Opening details",
    ConditionKind.WALL_ROOF: "Wall to roof details",
    ConditionKind.ROOF_RIDGE: "Roof ridge details",
}
_OPENING_KINDS = {(True, True): "Window and door details", (True, False): "Window details",
                  (False, True): "Door details"}
#: Caption words that say no more than the series does.
_GENERIC = frozenset({"framed", "wall", ""})
_OPENING_WORDS = (" opening", " window", " door")


def page_titles(model, pages: Sequence[DetailPage],
                captions: Mapping[tuple[str, None], str]) -> dict[str, str]:
    """``sheet -> title``, no two alike. ``captions`` are ``view_titles.detail_titles``."""
    many = {kind for kind, n in Counter(page.kind for page in pages).items() if n > 1}
    titles = {}
    for page in pages:
        title = _series(model, page)
        if page.kind in many:
            words = [_place(captions[(item.key, None)], page.kind)
                     for _cell, item in page.cells]
            title += ": " + _joined(list(dict.fromkeys(words)))
        titles[page.sheet] = title
    count, seen = Counter(titles.values()), Counter()
    for sheet, title in titles.items():
        if count[title] > 1:
            seen[title] += 1
            titles[sheet] = f"{title}, {seen[title]} of {count[title]}"
    return titles


def _series(model, page: DetailPage) -> str:
    from typehaus.emit.draw.detail_components.geometry import condition_opening

    title = SERIES_TITLES.get(page.kind,
                              page.kind.value.replace("_", " ").capitalize() + " details")
    if page.kind is not ConditionKind.OPENING_PERIMETER:
        return title
    drawn = [condition_opening(model, item.condition) for _cell, item in page.cells]
    return _OPENING_KINDS.get((any(o is not None and o.kind == "window" for o in drawn),
                               any(o is not None and o.is_door for o in drawn)), title)


def _place(caption: str, kind: ConditionKind) -> str:
    """``Garage opening, door: 2x6 wall ...`` as ``garage``; a plain framed opening by its
    wall's siding, ``PBR panel``."""
    head, _, wall = caption.partition(": ")
    word = head.partition(",")[0]
    if kind is ConditionKind.OPENING_PERIMETER:
        for tail in _OPENING_WORDS:
            word = word.removesuffix(tail)
    if word.lower() not in _GENERIC:
        return (word[:1].lower() + word[1:]).replace("-wall", " wall")
    body, _, siding = wall.partition(",")[0].partition(" with ")
    words = siding.split()
    if not words:
        return body
    return " ".join(words if len(words) < 4 else (words[0], words[-1]))


def _joined(words: list[str]) -> str:
    return " and ".join([", ".join(words[:-1]), words[-1]] if len(words) > 1 else words)
