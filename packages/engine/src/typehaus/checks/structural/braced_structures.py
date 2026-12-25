"""Which knee braces stand on one freestanding structure, and what else stands with them."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

from typehaus.model.floors import FloorSystem
from typehaus.model.spatial import Roof
from typehaus.model.structure import Beam, KneeBrace, Post


@dataclass(frozen=True)
class BracedStructure:
    name: str  #: its deck's or roof's tag, else the posts its braces stand on
    braces: tuple[KneeBrace, ...]
    tags: frozenset[str]  #: every brace, post, beam, deck and roof joined to it


def _links(plan: Any) -> Iterator[tuple[str, list[str]]]:
    """Each carried element and what it names under it. A wall joins nothing: two decks hung
    on one house are two structures."""
    posts = [e for e in plan.all_elements() if isinstance(e, Post)]
    for element in plan.all_elements():
        if isinstance(element, KneeBrace):
            named = list(element.connects) or [
                p.tag for p in posts if p.position.xy_m == element.position.xy_m]
        elif isinstance(element, Beam):
            named = list(element.bearing_refs or ())
        elif isinstance(element, FloorSystem):
            named = list(element.joists.bearing_refs or ())
        elif isinstance(element, Roof):
            named = list(element.bearing_refs or ())
        else:
            continue
        yield element.tag, [tag for tag in named if isinstance(
            plan.by_tag(tag), (Post, Beam, FloorSystem, Roof))]


def braced_structures(plan: Any) -> list[BracedStructure]:
    """Connected components over ``KneeBrace.connects`` and ``bearing_refs`` that hold a brace."""
    groups: list[set[str]] = []
    for tag, named in _links(plan):
        joined = {tag, *named}
        apart = []
        for group in groups:
            if group & joined:
                joined |= group
            else:
                apart.append(group)
        groups = [*apart, joined]
    braces = [e for e in plan.all_elements() if isinstance(e, KneeBrace)]
    out = []
    for group in groups:
        here = tuple(b for b in braces if b.tag in group)
        if not here:
            continue
        carried = sorted(t for t in group if isinstance(plan.by_tag(t), (FloorSystem, Roof)))
        stood_on = sorted(t for b in here for t in b.connects
                          if isinstance(plan.by_tag(t), Post))
        name = ", ".join(carried) or f"the frame at {', '.join(stood_on or [here[0].tag])}"
        out.append(BracedStructure(name, here, frozenset(group)))
    return sorted(out, key=lambda s: s.name)
