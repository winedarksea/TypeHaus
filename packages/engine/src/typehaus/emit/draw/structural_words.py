"""How the structural sheets say a member, a support and a part: ``11.875 TJI 230`` prints as
``11-7/8" TJI 230``, and a wall or a post by what it is, never by its tag."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from typing import TYPE_CHECKING

from typehaus.emit.draw._shared import masonry_word
from typehaus.emit.draw.typography import inches_16th
from typehaus.resolve.assembly_material import (
    assembly_structure_material,
    structure_is_concrete,
)

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

_PLIES = re.compile(r"^(\d+)-(?=[\d.]+x)")
_PAIR = re.compile(r"^([\d.]+)x([\d.]+)(.*)$")
_DEPTH = re.compile(r"^([\d.]+) (.+)$")
#: Species and treatment suffixes a member's profile carries, in words.
_STOCK = {"kdat": "treated", "spf": "SPF"}
_SHAPES = {"rim": "rim board", "round": "round"}


def member_words(profile: str) -> str:
    """``3-2x12:kdat`` -> ``(3) 2x12 treated``; ``9.5 TJI 110`` -> ``9-1/2" TJI 110``."""
    body, _, stock = profile.partition(":")
    plies = ""
    if match := _PLIES.match(body):
        plies, body = f"({match.group(1)}) ", body[match.end():]
    if match := _PAIR.match(body):
        a, b, rest = match.groups()
        nominal = "." not in a and "." not in b
        size = f"{a}x{b}" if nominal else f"{inches_16th(float(a))} x {inches_16th(float(b))}"
        body = f"{size}{_shape(rest)}"
    elif match := _DEPTH.match(body):
        depth, rest = match.groups()
        body = f"{inches_16th(float(depth))}{_shape(' ' + rest)}"
    return f"{plies}{body}" + (f" {_STOCK.get(stock, stock)}" if stock else "")


def _shape(rest: str) -> str:
    word = rest.strip()
    return f" {_SHAPES.get(word, word)}" if word else ""


def structure_words(model: ResolvedModel, ref: str) -> str:
    """The material of an assembly's structure, by its own name's first words."""
    from typehaus.emit.draw.section_keys import _words
    from typehaus.model.enums import LayerFunction

    assembly = model.plan.library.resolve_assembly(ref) if ref else None
    layer = next((la for la in assembly.layers if la.function is LayerFunction.STRUCTURE), None
                 ) if assembly is not None else None
    return _words(model, layer.material_ref) if layer is not None else ""


def support_words(model: ResolvedModel, tag: str, marks: Mapping[str, str]) -> str:
    """What stands under a member: its mark where the sheet gives one, else what it is."""
    if tag in marks:
        return marks[tag]
    wall = model.wall(tag)
    if wall is not None:
        if not wall.is_foundation:
            return "Bearing wall"
        body = masonry_word(model.plan,
                            assembly_structure_material(model.plan, wall.assembly) or "")
        return f"{(body or 'foundation').capitalize()} wall"
    element = model.plan.by_tag(tag)
    kind = getattr(element, "element_kind", "")
    if kind == "Beam":
        return f"{member_words(element.size)} beam"
    if kind == "Post":
        if structure_is_concrete(model.plan, element.assembly):
            return f"{member_words(element.size)} concrete column"
        return f"{member_words(element.size)} post"
    return {"Footing": "Footing", "Pad": "Concrete pad", "Slab": "Concrete slab",
            "FloorSystem": "Floor framing"}.get(kind, "")


def counted(words: Iterable[str]) -> str:
    """``Bearing wall, Bearing wall`` -> ``Bearing walls``; other words joined once each."""
    seen: dict[str, int] = {}
    for word in words:
        if word:
            seen[word] = seen.get(word, 0) + 1
    return ", ".join(f"{word}s" if n > 1 and word.endswith("wall") else word
                     for word, n in seen.items())


def fastener_words(text: str) -> str:
    """The schedule out of a catalog's fastener note: its first clause, asides left out."""
    said = re.sub(r"\s*\((?!\d+\))[^)]*\)", "", text.split(";")[0])
    return re.sub(r"(\d) in\b", r'\1"', said)
