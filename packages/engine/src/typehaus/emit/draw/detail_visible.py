"""The part of each labelled layer left showing: a leader ends on what its words name, never
on the buck, plate or header drawn over it."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import replace

from typehaus.emit.draw.detail_columns import Callout
from typehaus.emit.draw.scene import IRNode, Polyline
from typehaus.emit.draw.section_beyond import BEYOND_LAYER
from typehaus.emit.draw.section_poche import _polygon
from typehaus.resolve.overlay import difference, union_all

#: The members that are a framed layer, not something set in it, by what the layer frames.
OWN = {"studs": r"(stud|king|jack|sister|cripple|carrier|backing)-",
       "rafters": r"(rafter|truss)-", "furring": r"(strapping|ladder|girt|furring)",
       "joists": r"(joist|sister)-", "deck": r"deck$"}
_ALWAYS = re.compile(r".*-closure-")   #: the wall's own skins carried over a rim
_LEAST = 0.05            #: less of a layer showing than this share of it, and it is not named


def visible(callouts: Sequence[Callout], nodes: Iterable[IRNode]) -> list[Callout]:
    """``callouts``, each band less the pieces of other things drawn over it; one that is
    covered has nothing to point at and goes."""
    pieces = []
    for node in nodes:
        if not isinstance(node, Polyline) or not node.closed or node.layer == BEYOND_LAYER:
            continue
        tag = node.tag or ""
        if "/" in tag or not tag and node.layer == "A-WALL" or _ALWAYS.match(tag):
            continue   # a layer's own outline, or the stone and soil under it all
        if (ring := _polygon(node.points)) is not None:
            pieces.append((tag, ring))
    return [left for item in callouts if (left := _showing(item, pieces)) is not None]


def _showing(item: Callout, pieces) -> Callout | None:
    if item.shape is None or item.shape.area <= 0.0:
        return item
    over = [ring for tag, ring in pieces if ring.intersects(item.shape)
            and not (item.own and re.match(item.own, tag))
            and not _same(ring, item.shape)]
    if not over:
        return item
    left = difference(item.shape, union_all(over))
    if left.area < _LEAST * item.shape.area:
        return None
    return replace(item, shape=left)


def _same(ring, shape) -> bool:
    shared = ring.intersection(shape).area
    return shared > 0.9 * ring.area and shared > 0.9 * shape.area
