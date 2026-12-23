"""The provisional words of a detail as numbered open items.

Recipes and note files mark an unsettled part in place ("PROVISIONAL", "bracket pending"). On a
sheet each such mark cites its item in the register instead, and ``detail_open_items`` lists
those items for it.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from typing import TYPE_CHECKING, Any

from typehaus.emit.draw.open_items import OpenItem, item_ref

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_STRIP = OpenItem("Roof eave: the width of the strip-in membrane is not confirmed. The width "
                  "drawn is provisional.", "Membrane supplier, before ordering",
                  key="detail.eave_strip")
_HANGER = OpenItem("Eave gutter: the hanger bracket and its sealed fastener are not chosen.",
                   "Designer, before ordering", key="detail.gutter_hanger")
_RIB_FILL = OpenItem("Eave: the maker's guide gives no depth for the sealant in the notched roof "
                     "ribs. The depth drawn is an allowance.",
                     "Roof panel supplier, before framing", key="detail.rib_fill")
_BAFFLE = OpenItem("Attic eaves: the vent baffle in each truss bay is not chosen.",
                   "Designer, before ordering", key="detail.vent_baffle")

#: What a detail prints -> its item, and what it prints instead round the item's number.
_KNOWN: tuple[tuple[re.Pattern[str], OpenItem, str], ...] = (
    (re.compile(r"PROVISIONAL(?:, width to be confirmed with \w+| \(width: \w+\))"), _STRIP,
     "wide, {}"),
    (re.compile(r"(?i)^(?:PROVISIONAL )?gutter hanger: bracket and sealed fastener pending"),
     _HANGER, "Gutter hanger: bracket and sealed fastener are {}"),
    (re.compile(r"(?i)^(?:PROVISIONAL )?gutter hanger, pending bracket selection"), _HANGER,
     "Gutter hanger, {}"),
    (re.compile(r"\bbracket pending\b"), _HANGER, "bracket is {}"),
    (re.compile(r"\bproduct not chosen\b"), _BAFFLE, "product is {}"),
    (re.compile(r"fill is an ALLOWANCE, the guide gives no depth"), _RIB_FILL,
     "fill, depth is {}"),
)
#: An authored note that opens with the word: its first sentence is the item.
_AUTHORED = re.compile(r"^(?P<lead>(?:•|K\d+)\s+)?PROVISIONAL: (?P<what>[^.]+\.)")


def _items(text: str) -> Iterator[tuple[re.Match[str], OpenItem, str]]:
    for pattern, item, words in _KNOWN:
        if (match := pattern.search(text)) is not None:
            yield match, item, words
    if (match := _AUTHORED.search(text)) is not None:
        what = match["what"][:1].upper() + match["what"][1:]
        yield match, OpenItem(what, "Designer"), f"{match['lead'] or ''}{{}}: {what}"


def with_numbers(text: str) -> str:
    """``text`` citing the register where it marks something provisional."""
    for match, item, words in _items(text):
        said = words.format(item_ref(item.same))
        said = said if match.start() else re.sub(
            r"^((?:•|K\d+)\s+)?(\w)", lambda m: (m[1] or "") + m[2].upper(), said)
        text = text[:match.start()] + said + text[match.end():]
    return text


def detail_open_items(model: ResolvedModel, scene: Any) -> list[OpenItem]:
    """The items of one detail, off its recipe's words and its notes: no section is cut."""
    said = getattr(scene, "keywords", {})
    texts = (_derived_texts(model, said["derived"]) if "derived" in said
             else _authored_texts(model, said["view"]) if "view" in said else ())
    return [item for text in texts for _match, item, _words in _items(text)]


def _derived_texts(model: ResolvedModel, derived: Any) -> Iterable[str]:
    from typehaus.emit.draw.detail_annotations import _notes_lines
    from typehaus.emit.draw.details import _overlay_components

    return [*_notes_lines(model, derived), *_lettering(_overlay_components(model, derived))]


def _authored_texts(model: ResolvedModel, view: Any) -> Iterable[str]:
    from typehaus.emit.draw.detail_components import (
        eave_overlay_for_slice,
        ridge_overlay_for_slice,
    )
    from typehaus.emit.draw.details import _claimed_notes

    over = [*eave_overlay_for_slice(model, view), *ridge_overlay_for_slice(model, view)]
    return [*_claimed_notes(model, view), *_lettering(over)]


def _lettering(nodes: Iterable[Any]) -> list[str]:
    return [" ".join(text.split()) for node in nodes
            if (text := getattr(node, "text", None) or getattr(node, "content", None))]
