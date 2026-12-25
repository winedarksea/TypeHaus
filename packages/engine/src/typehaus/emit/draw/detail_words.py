"""A printed detail's words. The recipes write their own notes as sentences for a sheet; what is
cleaned here is a house's authored text, catalog codes and labels broken across lines."""

from __future__ import annotations

import re
from collections.abc import Iterable

from typehaus.emit.draw.detail_holds import with_numbers

_COLOR = "[color]: the maker's two-digit code for the selected finish."
_COLOR_CODE = re.compile(r"\b(\d{5})XX\b")

#: "strip- in": a hyphenated word that ``wrap_label`` broke after its hyphen.
_SPLIT_WORD = re.compile(r"(\w)- (?=in\b)")


def plain_text(text: str) -> str:
    """One label or note line."""
    text = _COLOR_CODE.sub(r"\1-[color]", text)
    return with_numbers(_SPLIT_WORD.sub(r"\1-", text))


def plain(lines: Iterable[str], labels: Iterable[str] = ()) -> list[str]:
    """The notes in plain words, once each, with a key for a colour code any of them use."""
    out = list(dict.fromkeys(plain_text(str(line)) for line in lines))
    if any("-[color]" in line for line in (*out, *labels)):
        out.append(_COLOR)
    return out


def plain_dimension(text: str) -> str:
    """A string a house authored: "(4 EQ.)" and "gutter proj." in full."""
    return re.sub(r"\((\d+) EQ\.\)", r"(\1 equal)", text).replace("gutter proj.", "gutter")


def sentence(text: str) -> str:
    """``VALVE (BEYOND)`` as ``Valve (beyond)``; mixed case is left alone."""
    if text != text.upper():
        return text[:1].upper() + text[1:]
    text = text.lower()
    for short in ("gwb", "pvc", "mdf"):
        text = re.sub(rf"\b{short}\b", {"gwb": "gypsum board"}.get(short, short.upper()), text)
    return text[:1].upper() + text[1:]
