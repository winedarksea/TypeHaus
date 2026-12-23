"""Marks a section and an elevation share: a boxed or round key led to what it names, and the
roof-pitch triangle."""

from __future__ import annotations

import math
from collections.abc import Mapping

from shapely.geometry import LineString, box
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.lineweights import CUT, LIGHT, REFERENCE
from typehaus.emit.draw.scene import Polyline, Pt, SceneBuilder, Text
from typehaus.emit.draw.section_place import ClearPaper, leader
from typehaus.emit.draw.typography import TAG_PT
from typehaus.resolve.model import ResolvedModel, ResolvedRoof

KEY_LAYER = "A-ANNO-KEYN"
KEY_HALF_IN = 0.115      #: half a key box, paper inches
_KEY_REACH_IN = 1.5
_PITCH_RUN_IN = 0.45
_PITCH_ROOF_IN = 60.0
#: Places along the roof to try, and which way it climbs there: right, then left.
_PITCH_AT = ((0.28, 1.0), (0.72, -1.0), (0.12, 1.0), (0.88, -1.0), (0.4, 1.0), (0.6, -1.0))


def draw_key(b: SceneBuilder, paper: ClearPaper, text: str, at: Pt, *,
             round_: bool = False, boxed: bool = True) -> None:
    """``text`` in a box (a table's mark), a circle (a note's number) or bare at ``at``."""
    half = paper.inches(KEY_HALF_IN)
    wide = _half_width(paper, text)
    u, z = at
    ring = (tuple((u + half * math.cos(k * math.pi / 12.0), z + half * math.sin(k * math.pi / 12.0))
                  for k in range(24)) if round_ else
            ((u - wide, z - half), (u + wide, z - half), (u + wide, z + half),
             (u - wide, z + half)))
    if boxed:
        b.add(Polyline(points=ring, closed=True, layer=KEY_LAYER, lineweight=LIGHT))
    b.add(Text(anchor=at, content=text, height=TAG_PT * paper.per_pt, height_pt=TAG_PT,
               align="center", layer=KEY_LAYER))
    paper.take(box(u - wide, z - half, u + wide, z + half))


def _half_width(paper: ClearPaper, text: str) -> float:
    return max(paper.inches(KEY_HALF_IN),
               paper.text_size(text, TAG_PT)[0] / 2.0 + paper.inches(0.03))


def lead_key(b: SceneBuilder, paper: ClearPaper, text: str, target: Pt,
             prefer: Pt = (0.0, 0.0), *, round_: bool = False, boxed: bool = True,
             reaches: tuple[float, ...] = (1.0, 2.5)) -> bool:
    """The key (or a bare name) on clear paper near ``target``, led to a dot on it; ``False``
    finds no room."""
    half, dot = paper.inches(KEY_HALF_IN), paper.inches(0.022)
    wide = half if round_ else _half_width(paper, text)
    tall = None if boxed else half
    room = wide * 1.2 if boxed else wide
    at = paper.either(lambda: next((spot for reach in reaches if (spot := paper.beside(
        target, room, paper.inches(reach * _KEY_REACH_IN), prefer=prefer,
        near=wide * 1.8 if boxed else 0.0, tall=tall)) is not None), None))
    if at is None:
        return False
    line = leader(target, at, wide, tall)
    draw_key(b, paper, text, at, round_=round_, boxed=boxed)
    paper.take_line(line)
    b.add(Polyline(points=tuple(line.coords), layer=KEY_LAYER, lineweight=REFERENCE))
    b.add(Polyline(points=tuple((target[0] + dot * math.cos(k * math.pi / 4.0),
                                 target[1] + dot * math.sin(k * math.pi / 4.0))
                                for k in range(8)),
                   closed=True, layer=KEY_LAYER, lineweight=CUT))
    return True


def pitch_marks(b: SceneBuilder, paper: ClearPaper, model: ResolvedModel, axis: str,
                shapes: Mapping[str, BaseGeometry]) -> list[ResolvedRoof]:
    """The rise-over-run triangle over each roof whose slope runs along ``axis``; ``shapes``
    are the roofs as drawn, by uid. Returns the roofs with no clear paper for one."""
    missed = []
    for roof in model.roofs:
        shape = shapes.get(roof.uid)
        pitch = getattr(model.plan.by_tag(roof.tag), "pitch", None)
        if shape is None or pitch is None or (roof.ridge_direction == axis):
            continue
        u0, _z0, u1, _z1 = shape.bounds
        if u1 - u0 < _PITCH_ROOF_IN:
            continue   # a sliver at a crop's edge shows no slope
        run = paper.inches(_PITCH_RUN_IN)
        rise = run * pitch.rise / pitch.run
        for share, way in _PITCH_AT:
            u = u0 + share * (u1 - u0)
            chord = shape.intersection(LineString([(u, -1e6), (u, 1e6)]))
            if chord.is_empty:
                continue
            pad = paper.inches(0.24)
            # Clear of the roof's line at the uphill end of the mark, where it is highest.
            under = shape.intersection(box(u - run / 2.0 - pad, -1e6, u + run / 2.0 + pad, 1e6))
            low = (u - way * run / 2.0, under.bounds[3] + paper.inches(0.16))
            corner = (low[0], low[1] + rise)
            far = (low[0] + way * run, corner[1])
            spot = box(min(low[0], far[0]) - pad, low[1], max(low[0], far[0]) + pad,
                       corner[1] + pad)
            if not paper.free(spot):
                continue
            b.add(Polyline(points=(low, corner, far), closed=True, layer="A-ANNO-DIMS",
                           lineweight=REFERENCE))
            up = 0.75 * TAG_PT * paper.per_pt
            for text, at in ((f"{pitch.run:g}", ((low[0] + far[0]) / 2.0, corner[1] + up)),
                             (f"{pitch.rise:g}", (low[0] - way * 1.1 * up,
                                                  (low[1] + corner[1]) / 2.0))):
                b.add(Text(anchor=at, content=text, height=TAG_PT * paper.per_pt,
                           height_pt=TAG_PT, align="center", layer="A-ANNO-DIMS"))
            paper.take(spot)
            break
        else:
            missed.append(roof)
    return missed


def slope_words(model: ResolvedModel, roof: ResolvedRoof) -> str:
    pitch = getattr(model.plan.by_tag(roof.tag), "pitch", None)
    return f"SLOPE {pitch.rise:g}:{pitch.run:g}" if pitch is not None else ""
