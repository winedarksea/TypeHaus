"""Keyed-note bubbles: the K1 on the drawing that points at the K1 in the legend.

A general note applies to the whole detail and needs no pointer. A keyed note is *about a
place* — this flashing, that block — and a construction set says so with a bubble on the
drawing carrying the key, and the same key against the note text in the notes column. That
pairing is the whole of NCS keynoting, and this module draws half of it; the other half is
``SheetNoteSet.sheet_lines``, which already prints the keys.

**A bubble is a Polyline, never a Symbol.** ``plan_marks`` documents why and it is worth
restating: both writers dispatch ``Symbol`` off a closed vocabulary of names, and a name
that is not in it falls through to the ``else`` branch — where it renders as *a window glass
bar*. A six-point polyline plus a centred ``Text`` needs no writer change at all and cannot
render as something else.

Keys are minted **per note file, in authored order**, not per sheet.
``basement_to_framed_wall_detail.md`` reaches six details; numbering per sheet would give
the same note K3 on one and K7 on the next, and a builder cross-referencing two sheets of
the same wall would be reading two different schemes.

No new ``Scene`` field. ``model_dump_json`` emits defaults, so any field added to ``Scene``
would append a line to all 87 goldens — including the 66 with no notes at all. The legend
lives in ``Scene.notes`` and the bubbles in ``Scene.nodes``, both shapes that already exist.
"""

from __future__ import annotations

import math
import re
from collections.abc import Sequence

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.scene import Polyline, Scene, Text
from typehaus.emit.draw.typography import CHAR_ASPECT, TAG_PT, model_in_per_pt

#: The bubbles' own layer, so a writer or a viewer can switch them independently of the
#: leader text they sit beside.
KEY_LAYER = "A-ANNO-KEYN"

#: A circle drawn as a polygon. Sixteen sides is what ``plan_marks`` uses for its window
#: bubble and it reads as a circle at every scale a detail prints at.
_SEGMENTS = 16

#: How far the bubble stands off the anchor point, in bubble radii, along +u. Far enough
#: that the outline never sits on the thing it points at.
_STANDOFF_RADII = 2.2


#: The bubble a printed sheet draws, paper inches: two digits and air.
PRINT_RADIUS_IN = 0.16


def print_bubble(key: str, at: tuple[float, float], scale: float) -> list:
    """One bubble at the size a sheet prints it, centred at ``at``."""
    radius = PRINT_RADIUS_IN * 12.0 / scale
    ring = tuple((at[0] + radius * math.cos(2 * math.pi * i / 24),
                  at[1] + radius * math.sin(2 * math.pi * i / 24)) for i in range(24))
    return [Polyline(points=ring, layer=KEY_LAYER, closed=True, lineweight=LIGHT),
            Text(anchor=at, content=key, height_pt=TAG_PT, layer=KEY_LAYER, align="center")]


def bubble_radius_in(scale: float | None = None) -> float:
    """Bubble radius in **model** inches: three characters of ``TAG_PT`` lettering.

    Three because ``K10`` is the widest key a file's note budget allows. Derived the way
    ``plan_marks.BUBBLE_RADIUS_IN`` is, but taking the *drawing's* scale rather than
    ``PLAN_RESERVATION_SCALE``, because a detail is not a plan: at 1-1/2" = 1'-0" a bubble
    sized off the plan reservation is eight times too big and swallows the junction it is
    pointing at. Falling back to the plan scale keeps a scaleless caller working.
    """
    return 3.0 * TAG_PT * CHAR_ASPECT * model_in_per_pt(scale or PLAN_RESERVATION_SCALE)


def bubble_nodes(key: str, at: tuple[float, float], scale: float | None = None) -> list:
    """The outline and the lettering for one bubble centred at ``at`` (model inches)."""
    ux, uz = at
    radius = bubble_radius_in(scale)
    points = tuple(
        (ux + radius * math.cos(2 * math.pi * i / _SEGMENTS),
         uz + radius * math.sin(2 * math.pi * i / _SEGMENTS))
        for i in range(_SEGMENTS)
    )
    return [
        Polyline(points=points, layer=KEY_LAYER, closed=True, lineweight=LIGHT),
        Text(anchor=(ux, uz), content=key, height_pt=TAG_PT, layer=KEY_LAYER,
             align="center"),
    ]


def bubble_extent(at: tuple[float, float],
                  scale: float | None = None) -> tuple[float, float, float, float]:
    """``(u0, z0, u1, z1)`` the bubble occupies — what the dodger has to keep clear of."""
    ux, uz = at
    radius = bubble_radius_in(scale)
    return (ux - radius, uz - radius, ux + radius, uz + radius)


def standoff(point: tuple[float, float], scale: float | None = None) -> tuple[float, float]:
    """Where a bubble anchored at ``point`` sits: outboard along +u, at the same height."""
    return (point[0] + _STANDOFF_RADII * bubble_radius_in(scale), point[1])


_KEYED = re.compile(r"^(K\d+)\s+(.*)$")
_CITED = re.compile(r"\bK(\d+)(?:-K(\d+))?\b")


def one_numbering(scenes: Sequence[Scene]) -> tuple[list[Scene], list[str]]:
    """Several views on one sheet share one keyed list: the same note takes the same number,
    in the order the views show them. Returns the scenes, their keyed lines taken out, and
    the list. A general note repeating a keyed one is dropped: the list says it."""
    number: dict[str, str] = {}
    maps: list[dict[str, str]] = []
    for scene in scenes:
        said = {m.group(1): m.group(2) for line in scene.notes
                if (m := _KEYED.match(str(line).strip()))}
        maps.append({key: number.setdefault(text, f"K{len(number) + 1}")
                     for key, text in said.items()})
    out, listed = [], {}
    for scene, own in zip(scenes, maps, strict=True):
        general = []
        for line in scene.notes:
            text = str(line).strip()
            keyed = _KEYED.match(text)
            if keyed:
                listed.setdefault(number[keyed.group(2)], _recite(keyed.group(2), own))
            elif text.removeprefix("\u2022 ") not in number:
                general.append(_recite(str(line), own))
        nodes = tuple(n.model_copy(update={"content": own.get(n.content, n.content)})
                      if isinstance(n, Text) and n.layer == KEY_LAYER else n
                      for n in scene.nodes)
        out.append(scene.model_copy(update={"nodes": nodes, "notes": tuple(general)}))
    return out, [f"{key}  {text}" for key, text in
                 sorted(listed.items(), key=lambda kv: int(kv[0][1:]))]


def _recite(text: str, own: dict[str, str]) -> str:
    """"per K4-K6" under the sheet's numbers."""
    def swap(match: re.Match) -> str:
        first, last = int(match.group(1)), int(match.group(2) or match.group(1))
        return ", ".join(own.get(f"K{i}", f"K{i}") for i in range(first, last + 1))

    return _CITED.sub(swap, text)
