"""A printed detail's words: the drafting shorthand its recipes emit, as plain sentences."""

from __future__ import annotations

import re
from collections.abc import Iterable

from typehaus.emit.draw.detail_holds import with_numbers

_COLOR = "[color]: the maker's two-digit code for the selected finish."
_COLOR_CODE = re.compile(r"\b(\d{5})XX\b")
_MARKS = re.compile(r"(\S+) \((HEAD|SILL)\)")

_NOTES = (
    (re.compile(r"^FTG SIZES AND BEARING LEVELS: SEE (.+)$"),
     lambda m: f"Footing sizes and bearing levels: see {m[1]}."),
    (re.compile(r"^FTG (.+?)(?: · TOES (.+?))?(?: · BRG EL\. (.+))?$"),
     lambda m: f"Footing {m[1]}" + (f", toes {m[2].replace(' / ', ' and ')}" if m[2] else "")
     + (f", bearing level: {m[3].replace('SEE ', 'see ')}" if m[3] else "") + "."),
    (re.compile(r"^FLOOR BAND (.+?): (.+?) JOIST(?: \+ (.+?) SUBFLOOR)?$"),
     lambda m: f"Floor band {m[1]}: {m[2]} joist" + (f" and {m[3]} subfloor" if m[3] else "")
     + "."),
    (re.compile(r"^R\.O\. HEIGHTS IN THIS ASSEMBLY (.+?) – (.+?)(?:: SEE (.+))?$"),
     lambda m: f"Rough openings in this wall are {m[1]} to {m[2]} high"
     + (f", see {m[3]}." if m[3] else ".")),
    (re.compile(r"^CASING (.+?) x (\S.*?) (\S+), (.+) REVEAL TO JAMB$"),
     lambda m: f"Casing {m[1]} x {m[2]} {_material(m[3])}, {m[4]} reveal to the jamb."),
    (re.compile(r"^EXTERIOR HEAD AND SILL AS (.+)$"),
     lambda m: "Exterior " + ", ".join(
         f"{where.lower()} as {ref}" for ref, where in _MARKS.findall(m[1])) + "."),
    (re.compile(r"^THRESHOLD CREST (.+)$"),
     lambda m: "Threshold crest: " + m[1].replace("ABOVE LANDING", "above the landing")
     .replace("ABOVE FIN. FLOOR", "above the finished floor") + "."),
)

_ANY = (
    (_COLOR_CODE, r"\1-[color]"),
    (re.compile(r"\s*->\s*"), ", then "),
    (re.compile(r"\bN outlet\b"), "north outlet"),
    (re.compile(r"(\w)- (?=in\b)"), r"\1-"),
)

_DIMS = ((" thr. above fin. floor", " threshold above floor"),
         (" thr. above landing", " threshold above landing"), ("gutter proj.", "gutter"))


def _material(ref: str) -> str:
    return " ".join(w.upper() if w in ("pvc", "mdf", "pt") else w for w in ref.split("-"))


def plain_text(text: str) -> str:
    """One label or note line."""
    for pattern, words in _NOTES:
        match = pattern.match(text.strip())
        if match:
            return words(match)
    for pattern, new in _ANY:
        text = pattern.sub(new, text)
    return with_numbers(text)


def plain(lines: Iterable[str], labels: Iterable[str] = ()) -> list[str]:
    """The notes in plain words, once each, with a key for a colour code any of them use."""
    out = list(dict.fromkeys(plain_text(str(line)) for line in lines))
    if any("-[color]" in line for line in (*out, *labels)):
        out.append(_COLOR)
    return out


def plain_dimension(text: str) -> str:
    text = re.sub(r"\((\d+) EQ\.\)", r"(\1 equal)", text)
    for old, new in _DIMS:
        text = text.replace(old, new)
    return text


def sentence(text: str) -> str:
    """``VALVE (BEYOND)`` as ``Valve (beyond)``; mixed case is left alone."""
    if text != text.upper():
        return text[:1].upper() + text[1:]
    text = text.lower()
    for short in ("gwb", "pvc", "mdf"):
        text = re.sub(rf"\b{short}\b", {"gwb": "gypsum board"}.get(short, short.upper()), text)
    return text[:1].upper() + text[1:]
