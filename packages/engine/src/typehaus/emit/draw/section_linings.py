"""The board that parts a garage from the house: its words, how far up it runs, its name on a cut.

The board is a wall of its own (a ``role="lining"`` assembly on the garage face, decision #171),
so a section draws it as a line nobody would know is there.
"""

from __future__ import annotations

import logging
from functools import partial
from textwrap import wrap
from typing import TYPE_CHECKING

from shapely.geometry import LineString, Point, Polygon

from typehaus.emit.draw.key_marks import KEY_LAYER
from typehaus.emit.draw.layer_words import _layer_words, _layers
from typehaus.emit.draw.lineweights import CUT, REFERENCE
from typehaus.emit.draw.print_report import report
from typehaus.emit.draw.scene import Polyline, Text
from typehaus.emit.draw.typography import TAG_PT
from typehaus.quantities import M_PER_IN
from typehaus.resolve.solid_categories import is_pour_slab

if TYPE_CHECKING:
    from typehaus.emit.draw.scene import SceneBuilder
    from typehaus.emit.draw.section_place import ClearPaper
    from typehaus.emit.draw.section_poche import Cut
    from typehaus.resolve.geometry_slice import CutPlane
    from typehaus.resolve.model import ResolvedModel, ResolvedWall

_LOG = logging.getLogger(__name__)
_MEETS_M = 1.5 * M_PER_IN    #: a board this close to a level stops at it
_ACROSS_IN = 12.0            #: wider than this at the cut, it is seen along
_WRAP = 36
_HEIGHTS = (0.86, 0.74, 0.94, 0.62, 0.5, 0.4, 0.3)   #: how far up the board its name is tried


def board_words(model: ResolvedModel, lining: ResolvedWall) -> str:
    """``1/2" standard-weight gypsum board``: what the board is, its paint left out."""
    words = (_layer_words(model, la, "studs") for la in _layers(model, lining.assembly))
    return ", ".join(filter(None, words))


def board_extent(model: ResolvedModel, lining: ResolvedWall) -> str:
    """``foundation wall to roof deck``: where the board starts and stops."""
    from typehaus.emit.draw.elevation_annotate import feet_inches_signed
    from typehaus.model.refs import ToRoof

    top = "roof deck" if isinstance(getattr(model.plan.by_tag(lining.tag), "top", None), ToRoof) \
        else feet_inches_signed(lining.z1_m)
    low = lining.z0_m
    floors = [Polygon(r.clear_face).representative_point() for r in model.rooms
              if str(r.occupancy) == "garage" and len(r.clear_face) >= 3]
    if any(is_pour_slab(s.category) and abs(s.z1_m - low) < _MEETS_M
           and any(Polygon(s.outline).contains(at) for at in floors) for s in model.solids):
        foot = "slab"
    elif any(w.is_foundation and abs(w.z1_m - low) < _MEETS_M for w in model.walls):
        foot = "top of foundation wall"
    else:
        foot = feet_inches_signed(low)
    return f"{foot} to {top}"


def lining_walls(model: ResolvedModel) -> list[ResolvedWall]:
    library = model.plan.library
    return [w for w in model.walls if w.assembly
            and getattr(library.resolve_assembly(w.assembly), "role", None) == "lining"]


def name_linings(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, plane: CutPlane,
                 cut: Cut) -> None:
    """Each lining the cut crosses, named on the garage side with where it stops."""
    for wall in lining_walls(model):
        shape = cut.by_uid.get(wall.uid)
        if shape is None or shape.is_empty or shape.bounds[2] - shape.bounds[0] > _ACROSS_IN:
            continue
        lines = tuple(wrap(f"{board_words(model, wall)}, garage face, "
                           f"{board_extent(model, wall)}", _WRAP))
        way = _garage_side(model, plane, shape.bounds)
        if not paper.either(partial(_letter, b, paper, lines, shape.bounds, way)):
            at = (shape.bounds[0], shape.bounds[3])
            report(_LOG, "lost", " ".join(lines), "no clear paper",
                   "no clear paper to name the %s", lines[0], box=(*at, *at))


def _garage_side(model: ResolvedModel, plane: CutPlane, bounds) -> float:
    """Which way the garage lies from the board: 1 to the right, -1 to the left."""
    us = [p[plane.u_index] / M_PER_IN for r in model.rooms if str(r.occupancy) == "garage"
          for p in r.clear_face]
    return 1.0 if us and sum(us) / len(us) > bounds[0] else -1.0


def _letter(b: SceneBuilder, paper: ClearPaper, lines: tuple[str, ...], bounds,
            way: float) -> bool | None:
    """``lines`` beside the board, high up first, a leader to a dot on it."""
    u0, z0, u1, z1 = bounds
    face, middle = (u1 if way > 0 else u0), (u0 + u1) / 2.0
    pitch, side = 1.3 * TAG_PT * paper.per_pt, "left" if way > 0 else "right"
    for off in (0.3, 0.6, 0.9, 1.2):
        for share in _HEIGHTS:
            top = z0 + share * (z1 - z0)
            start = face + way * paper.inches(off)
            spots = [paper.text_box((start, top - k * pitch), text, TAG_PT, side, pad_pt=1.0)
                     for k, text in enumerate(lines)]
            lead = LineString([(middle, top), (start - way * paper.inches(0.03), top)])
            if not all(map(paper.free, spots)) or not paper.free(lead, True):
                continue
            for k, (text, spot) in enumerate(zip(lines, spots, strict=True)):
                b.add(Text(anchor=(start, top - k * pitch), content=text, align=side,
                           height=TAG_PT * paper.per_pt, height_pt=TAG_PT, layer=KEY_LAYER))
                paper.take(spot)
            b.add(Polyline(points=tuple(lead.coords), layer=KEY_LAYER, lineweight=REFERENCE))
            dot = Point(middle, top).buffer(paper.inches(0.022), quad_segs=2)
            b.add(Polyline(points=tuple(dot.exterior.coords[:-1]), closed=True, layer=KEY_LAYER,
                           lineweight=CUT))
            paper.take_line(lead)
            return True
    return None
