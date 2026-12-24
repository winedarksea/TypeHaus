"""The walks, drives and patios a section cuts outdoors, each with the base it lies on.

Lettered where the drawing has the room, and always in a note beside it: a wall section's crop
stops a foot past the paving.
"""

from __future__ import annotations

import textwrap
from collections.abc import Iterator
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Polygon, box

from typehaus.emit.draw.key_marks import KEY_LAYER
from typehaus.emit.draw.layer_words import _build_up
from typehaus.emit.draw.lineweights import REFERENCE
from typehaus.emit.draw.scene import Polyline, SceneBuilder
from typehaus.emit.draw.schedule_block import NoteBlock
from typehaus.emit.draw.section_stone import _WRAPS, _in_soil, _letter, _pitch, _set
from typehaus.emit.draw.typography import TAG_PT
from typehaus.quantities import M_PER_IN
from typehaus.resolve.overlay import difference, union_all
from typehaus.resolve.slab_layers import CATEGORY as SUB_SLAB
from typehaus.resolve.solid_categories import is_pour_slab

if TYPE_CHECKING:
    from typehaus.emit.draw.section_keys import Key
    from typehaus.emit.draw.section_place import ClearPaper
    from typehaus.emit.draw.section_poche import Cut
    from typehaus.resolve.model import ResolvedModel


def _paving(model: ResolvedModel, cut: Cut, keys: list[Key]) -> Iterator[tuple[str, Polygon]]:
    """``(its build-up in words, its cut)``, each kind once; not one the table has by its mark."""
    inside = [Polygon(r.clear_face) for r in model.rooms if len(r.clear_face) >= 3]
    based = {s.tag.partition(":")[0] for s in model.solids if s.category == SUB_SLAB}
    said = {key.build_up for key in keys}
    for solid in sorted(model.solids, key=lambda s: s.tag):
        ring = cut.by_uid.get(solid.uid) if is_pour_slab(solid.category) else None
        if ring is None or ring.is_empty or not solid.assembly or solid.tag not in based \
                or any(Polygon(solid.outline).intersects(room) for room in inside):
            continue
        words = _build_up(model, solid.assembly, "")
        if words and words not in said:
            said.add(words)
            yield words.replace(", ", " on ", 1), max(getattr(ring, "geoms", (ring,)),
                                                      key=lambda part: part.area)


def paving_note(model: ResolvedModel, cut: Cut, keys: list[Key]) -> list[NoteBlock]:
    lines = tuple(f"Outside the wall: {words}." for words, _ring in _paving(model, cut, keys))
    return [NoteBlock("Paving", lines, numbered=False)] if lines else []


def name_paving(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, cut: Cut,
                crop, keys: list[Key]) -> None:
    """Each named at the cut where there is room; :func:`paving_note` has them all."""
    span = (cut.bounds[0], cut.bounds[2]) if crop is None else tuple(
        sorted(u / M_PER_IN for u, _z in crop))
    stone = [cut.by_uid[s.uid] for s in model.solids
             if s.category == SUB_SLAB and s.uid in cut.by_uid]
    plain = difference(cut.earth, union_all([*stone, *cut.drains]).buffer(1.0))
    for words, ring in _paving(model, cut, keys):
        # Only under its own paving: beyond the wall the words would name the floor there.
        u0, _z0, u1, top = ring.bounds
        low = plain.bounds[1] if not plain.is_empty else top
        if not _in_soil(b, paper, words, ring, plain.intersection(box(u0, low, u1, top))):
            _over(b, paper, words, ring, span)


def _over(b: SceneBuilder, paper: ClearPaper, words: str, ring: Polygon,
          span: tuple[float, float]) -> bool:
    """``words`` in the open air over ``ring``, led down to it, no wider than ``span``."""
    u0, _z0, u1, top = ring.bounds
    for wrap in _WRAPS:
        lines = textwrap.wrap(words, wrap)
        half = max(paper.text_size(line, TAG_PT)[0] for line in lines) / 2.0
        for up in (0.25, 0.45, 0.7, 1.0):
            foot = top + paper.inches(up)
            for share in (0.5, 0.3, 0.7, 0.1, 0.9):
                u = u0 + share * (u1 - u0)
                for lean in (0.0, 0.6, -0.6, 0.95, -0.95):
                    out = _set(paper, lines, (u + lean * half,
                                              foot + len(lines) * _pitch(paper) / 2.0))
                    lead = LineString([(u, top), (u, foot)])
                    spots = [paper.text_box(at, line, TAG_PT) for at, line in out]
                    if all(span[0] <= s.bounds[0] and s.bounds[2] <= span[1] and paper.free(s)
                           for s in spots) and paper.free(lead, True):
                        _letter(b, paper, out)
                        paper.take_line(lead)
                        b.add(Polyline(points=tuple(lead.coords), layer=KEY_LAYER,
                                       lineweight=REFERENCE))
                        return True
    return False
